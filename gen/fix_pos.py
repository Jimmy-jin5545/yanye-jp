# -*- coding: utf-8 -*-
"""修正词性标注：python fix_pos.py "昼=名詞・副詞" "服=名詞" "夜=名詞"""
import os, io, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

sys.stdout.reconfigure(encoding="utf-8")
P = os.path.join(ROOT, '日语背单词原型.html')
s = io.open(P, encoding="utf-8").read()

for arg in sys.argv[1:]:
    k, pos = arg.split("=", 1)
    pat = re.compile(r'\{k:"%s",' % re.escape(k))
    spans = []
    for m in pat.finditer(s):
        st = m.start()
        nxt = s.find('\n  {k:"', st + 5)
        seg = s[st:nxt if nxt > 0 else st + 3000]
        spans.append((st, seg))
    for st, seg in reversed(spans):
        new = re.sub(r'pos:"[^"]*"', 'pos:"%s"' % pos, seg, count=1)
        s = s[:st] + new + s[st + len(seg):]
    print(k, "→", pos, "改", len(spans), "处")

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
