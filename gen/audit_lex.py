#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""词库体检：调用页面执行 gen/audit_lex.js，按 spec.md 的配额判定，输出报告。

用法：
    python gen/audit_lex.py            # 体检并打印摘要
    python gen/audit_lex.py --json     # 只打印原始 JSON
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HTML = os.path.join(ROOT, '日语背单词原型.html')
JS = os.path.join(HERE, 'audit_lex.js')
SHOT = os.environ.get('SHOT_PY', '')   # 可选：html skill 的 shot.py，只有截图才需要
OUT_DIR = os.path.join(ROOT, 'audit')

# spec.md 第二节的配额
QUOTA = {
    '動詞': (13, 14),
    'い形容詞': (10, 12),
    'な形容詞': (8, 10),
    '名詞': (8, 10),
    '副詞': (6, 8),
    '接続詞': (4, 6),
    '連体詞': (4, 6),
    '感嘆詞': (4, 6),
}


def run():
    if not SHOT:
        sys.exit('体检需要浏览器渲染：请把 SHOT_PY 指向一个能无头打开页面并回传 eval 结果的脚本\n'
                 '（本仓库开发时用的是一个基于 Chrome DevTools 协议的 shot.py：\n'
                 ' python shot.py <html> --eval-file <js> --only mobile <png>，stdout 里打印 eval: <json>）。')
    png = os.path.join(os.environ.get('TEMP', '/tmp'), 'audit.png')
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
    d = run()
    if '--json' in sys.argv:
        print(json.dumps(d, ensure_ascii=False, indent=2))
        return

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, 'lex-audit.json'), 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=2)

    print('词条 %d · 例句 %d · 平均 %.1f 句/词' % (
        d['words'], d['exTotal'], d['exTotal'] / max(1, d['words'])))
    print('')
    print('%-8s %5s %7s %6s %6s %6s' % ('词性', '词数', '例句数', '均', '最少', '最多'))
    for pos, b in sorted(d['byPos'].items(), key=lambda kv: -kv[1]['n']):
        print('%-8s %5d %7d %6.1f %6d %6d' % (pos, b['n'], b['ex'], b['ex'] / max(1, b['n']), b['min'], b['max']))

    below = []
    for pos, b in d['byPos'].items():
        lo = QUOTA.get(pos, (0, 0))[0]
        if lo and b['min'] < lo:
            below.append('%s 最低 %d 句（标准 %d）' % (pos, b['min'], lo))
    print('')
    print('== 配额 ==')
    if below:
        for x in below:
            print('  ✗ ' + x)
    else:
        print('  ✓ 各词性例句数都达标')

    print('')
    print('== 硬伤 ==')
    print('  无例句的词: %d %s' % (len(d['noEx']), d['noEx'][:8]))
    print('  例句不足 6 句: %d' % len(d['fewEx']))
    print('  解释有缺口的句子: %d' % d['gapSentences'])
    print('  重复的句子: %d' % len(d['dups']))
    print('  目标词没出现: %d' % len(d['targetMiss']))
    print('  动词形态不全: %d' % len(d['formBad']))

    if d['gaps']:
        print('')
        print('== 缺口样例（最多 10 条）==')
        for g in d['gaps'][:10]:
            print('  ' + g)
    if d['formBad']:
        print('')
        print('== 形态不全（最多 10 条）==')
        for g in d['formBad'][:10]:
            print('  ' + g)

    print('')
    print('报告写到 audit/lex-audit.json')


if __name__ == '__main__':
    main()
