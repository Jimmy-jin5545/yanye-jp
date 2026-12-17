# -*- coding: utf-8 -*-
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOT = os.environ.get('SHOT_PY', '')   # 需要浏览器渲染：指向上面的 shot.py
if not SHOT:
    sys.exit('这个报表要跑页面里的统计，请先把 SHOT_PY 指向能无头渲染页面的 shot.py（见 README 的开发工具链一节）。')
png = os.path.join(os.environ.get('TEMP', '/tmp'), 'audit3.png')
r = subprocess.run([sys.executable, SHOT, os.path.join(ROOT, '日语背单词原型.html'),
                    '--eval-file', os.path.join(ROOT, 'gen', 'report_lv.js'),
                    '--only', 'mobile', png],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
line = ''
for ln in (r.stdout or '').splitlines():
    if ln.strip().startswith('eval:'):
        line = ln.strip()[5:].strip()
p = json.loads(line)
d = p.get('result', p) if isinstance(p, dict) else p
if isinstance(d, str):
    d = json.loads(d)
for k in ['N5', 'N4', 'N3']:
    b = d['lv'].get(k)
    if b:
        print('%s 词 %d 达标 %d 例句 %d' % (k, b['n'], b['ok'], b['ex']))
print('')
for k in ['N4']:
    print('%s 未达标 %d:' % (k, len(d['below'][k])))
    print('  ' + ' '.join(d['below'][k]))
