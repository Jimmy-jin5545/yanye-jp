# -*- coding: utf-8 -*-
"""语音覆盖体检：页面里所有会被朗读的字符串（单词读音、例句、点词弹层读音、相关词读音），
逐个比对 v\\ 里有没有同名 mp3。

哈希一律用页面回传的（app 的 h36 按 UTF-16 码元算，Python 按码点算，遇到非 BMP 生僻字会不一致）。

用法：
    python gen/voice_cover.py            # 打印统计与缺口样例
    python gen/voice_cover.py --json     # 附带全量缺口 JSON
    python gen/voice_cover.py --write    # 把缺的写进 gen/miss_sents.json 供 gen_voice.py 补录
"""
import io
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HTML = os.path.join(ROOT, '日语背单词原型.html')
JS = os.path.join(HERE, 'voice_cover.js')
V = os.path.join(ROOT, 'v')
SHOT = os.environ.get('SHOT_PY', '')
sys.stdout.reconfigure(encoding='utf-8')


def py_h36(s):
    """和页面 h36 等价的实现：按 UTF-16 码元遍历（生僻字也不会算错）。"""
    b = s.encode('utf-16-le')
    units = [b[i] | (b[i + 1] << 8) for i in range(0, len(b), 2)]
    x = 2166136261
    for u in units:
        x = (x ^ u) & 0xFFFFFFFF
        x = (x * 16777619) & 0xFFFFFFFF
    d = '0123456789abcdefghijklmnopqrstuvwxyz'
    if x == 0:
        return '0'
    o = ''
    while x:
        o = d[x % 36] + o
        x //= 36
    return o


def collect():
    if not SHOT:
        sys.exit('需要 SHOT_PY 指向 html skill 的 shot.py（无头浏览器渲染页面并回传 eval 结果）')
    png = os.path.join(os.environ.get('TEMP', '/tmp'), 'voice_cover.png')
    r = subprocess.run([sys.executable, SHOT, HTML, '--eval-file', JS, '--only', 'mobile', png],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    line = ''
    for ln in (r.stdout or '').splitlines():
        if ln.strip().startswith('eval:'):
            line = ln.strip()[5:].strip()
    if not line:
        print('没有拿到 eval 结果：')
        print(r.stdout)
        print(r.stderr)
        sys.exit(2)
    payload = json.loads(line)
    if isinstance(payload, dict) and 'result' in payload:
        payload = payload['result']
    return json.loads(payload)


def main():
    data = collect()
    have = set(os.path.splitext(n)[0] for n in os.listdir(V) if n.endswith('.mp3'))
    report = {}
    for bucket in ('word', 'ex', 'gloss', 'rel'):
        items = data.get(bucket) or []
        miss = [(t, h) for t, h in items if h not in have]
        report[bucket] = {'total': len(items), 'miss': len(miss), 'all': miss}
        print('%-6s 共 %5d 条 · 缺 %4d 条' % (bucket, len(items), len(miss)))

    if '--json' in sys.argv:
        print(json.dumps({k: {'total': v['total'], 'miss': v['miss'],
                              'samples': [t for t, _ in v['all'][:12]]} for k, v in report.items()},
                         ensure_ascii=False, indent=2))

    for bucket in ('word', 'ex', 'gloss', 'rel'):
        if report[bucket]['miss']:
            print('')
            print('== %s 缺口样例（前 8 条）==' % bucket)
            for t, _ in report[bucket]['all'][:8]:
                print('  ' + t)

    if '--write' in sys.argv:
        need, seen = [], set()
        for bucket in ('ex', 'word', 'gloss', 'rel', 'word'):
            for t, _ in report[bucket]['all']:
                if t not in seen:
                    seen.add(t)
                    need.append(t)
        io.open(os.path.join(HERE, 'miss_sents.json'), 'w', encoding='utf-8').write(
            json.dumps(need, ensure_ascii=False))
        print('')
        print('已写 gen/miss_sents.json：%d 条' % len(need))


if __name__ == '__main__':
    main()
