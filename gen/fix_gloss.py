# -*- coding: utf-8 -*-
"""修复 GLOSS 插入位置：把上一次插错位置的键挪到对象开头。"""
import os, io
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

P = os.path.join(ROOT, '日语背单词原型.html')
KEYS = ["いくら", "暖房", "掛かろ", "掛かろう"]

s = io.open(P, encoding="utf-8").read()
lines = s.split("\n")
out = []
moved = 0
for ln in lines:
    if any(ln.startswith("  '%s':" % k) for k in KEYS):
        moved += 1
        continue
    out.append(ln)
s = "\n".join(out)

anchor = "const GLOSS = {\n"
assert s.count(anchor) == 1
add = [
    ("いくら", "多少钱、多少", "いくら", "副词"),
    ("暖房", "暖气、取暖设备", "だんぼう", "名词"),
    ("掛かろ", "要花、要挂（掛かる的意志形词干）", "かかろ", "动词"),
    ("掛かろう", "要花、要挂（掛かる的意志形）", "かかろう", "动词"),
]
add_lines = "".join("  '%s':{m:'%s',k:'%s',p:'%s'},\n" % x for x in add)
s = s.replace(anchor, anchor + add_lines, 1)
io.open(P, "w", encoding="utf-8", newline="").write(s)
print("removed", moved, "added", len(add))
