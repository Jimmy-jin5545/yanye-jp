# -*- coding: utf-8 -*-
"""列出 LEX_N4 每词例句数，找出不达标项。"""
import os, io, re, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

P = os.path.join(ROOT, '日语背单词原型.html')
s = io.open(P, encoding="utf-8").read()
for name in ("LEX_N4", "LEX_N5"):
    i = s.index("const %s = [" % name)
    j = s.index("\n];", i)
    block = s[i:j]
    rows = []
    for ln in block.split("\n"):
        m = re.search(r'\{k:"([^"]+)",r:"([^"]+)".*?pos:"([^"]*)".*?exs:\[(.*?)\],conj:', ln)
        if not m:
            continue
        k, r, pos, body = m.group(1), m.group(2), m.group(3), m.group(4)
        n = len(re.findall(r'\["', body))
        rows.append((k, r, pos, n))
    print("==", name, len(rows), "词")
    bad = [x for x in rows if x[3] < 6]
    print("不足6句", len(bad), "→", " ".join("%s(%d)" % (x[0], x[3]) for x in bad[:40]))
    if name == "LEX_N4":
        print("全部:", " ".join("%s:%d" % (x[0], x[3]) for x in rows))
