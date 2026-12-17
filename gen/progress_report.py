# -*- coding: utf-8 -*-
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOT = os.environ.get('SHOT_PY', '')   # 需要浏览器渲染：指向上面的 shot.py
if not SHOT:
    sys.exit('这个报表要跑页面里的统计，请先把 SHOT_PY 指向能无头渲染页面的 shot.py（见 README 的开发工具链一节）。')
png = os.path.join(os.environ.get('TEMP', '/tmp'), 'audit2.png')
r = subprocess.run([sys.executable, SHOT, os.path.join(ROOT, '日语背单词原型.html'),
                    '--eval-file', os.path.join(ROOT, 'gen', 'report_full.js'),
                    '--only', 'mobile', png],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
line = ''
for ln in (r.stdout or '').splitlines():
    if ln.strip().startswith('eval:'):
        line = ln.strip()[5:].strip()
if not line:
    print(r.stdout[-1200:]); sys.exit(2)
p = json.loads(line)
d = p.get('result', p) if isinstance(p, dict) else p
if isinstance(d, str):
    d = json.loads(d)
print('总词条 %d 达标 %d (%.1f%%) 待改 %d' % (d['total'], d['done'], 100.0*d['done']/d['total'], d['need']))
print('例句 %d 平均 %.1f' % (d['exTotal'], d['exTotal']/float(d['total'])))
print('无标签句子 %d 条 / %d 词' % (d['unlabeled'], d['unlabWords']))
print('')
for pos, b in sorted(d['byPos'].items(), key=lambda kv: -kv[1]['n']):
    print('%-6s 词%3d 达标%3d 例句%4d 目标%s 未达标%s 无标签词%s' % (
        pos, b['n'], b['ok'], b['ex'], b['tgt'] or '-',
        d['belowPos'].get(pos, 0), d['unlabPos'].get(pos, 0)))
print('')
print('其他/未知 %d 词:' % len(d['otherList']))
print(' ', ' '.join(d['otherList']))
