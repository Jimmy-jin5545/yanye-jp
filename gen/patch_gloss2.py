# -*- coding: utf-8 -*-
"""批量补 GLOSS 键：python patch_gloss2.py 后按 GLOSS_ADD 执行。"""
import os, io
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

P = os.path.join(ROOT, '日语背单词原型.html')

# 词 : (释义, 读音, 词性)
GLOSS_ADD = {
    "同僚": ("同事", "どうりょう", "名詞"),
}

s = io.open(P, encoding="utf-8").read()
anchor = "const GLOSS = {\n"
add = ""
for k, (m, r, p) in GLOSS_ADD.items():
    if "'%s':{" % k not in s:
        add += "  '%s':{m:'%s',k:'%s',p:'%s'},\n" % (k, m, r, p)
if add:
    i = s.index(anchor) + len(anchor)
    s = s[:i] + add + s[i:]
    io.open(P, "w", encoding="utf-8").write(s)
print("新增键", add.count("{"), "总字节", len(s.encode("utf-8")))
