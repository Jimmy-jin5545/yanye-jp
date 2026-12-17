# -*- coding: utf-8 -*-
"""补 GLOSS 键：python patch_gloss.py"""
import os, io
import re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

P = os.path.join(ROOT, '日语背单词原型.html')

ADD = [
    ("びしょびしょ", "湿透、湿淋淋", "びしょびしょ", "副词"),
    ("いくら", "多少钱、多少", "いくら", "副词"),
    ("暖房", "暖气、取暖设备", "だんぼう", "名词"),
    ("掛かろ", "要花、要挂（掛かる的意志形词干）", "かかろ", "动词"),
    ("掛かろう", "要花、要挂（掛かる的意志形）", "かかろう", "动词"),
    ("飾っ", "装饰（飾る的促音形）", "かざっ", "动词"),
]

s = io.open(P, encoding="utf-8").read()

# 例句里不用单字「金」，避免给词典加噪音
s = s.replace("冬は暖房に金が掛かる。", "冬は暖房にお金が掛かる。")

anchor = "const GLOSS = {\n"
assert s.count(anchor) == 1, "锚点不唯一"
head = s.index(anchor) + len(anchor)
block_end = s.index("\n};", head)
block = s[head:block_end]
lines = []
for key, m, k, p in ADD:
    if ("'%s':" % key) in block:
        continue
    lines.append("  '%s':{m:'%s',k:'%s',p:'%s'},\n" % (key, m, k, p))
s = s[:block_end] + "".join(lines) + s[block_end:]
io.open(P, "w", encoding="utf-8", newline="").write(s)
print("added", len(lines))
