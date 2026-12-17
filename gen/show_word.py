# -*- coding: utf-8 -*-
"""打印某个词条在数组里的完整原文：python show_word.py 集まる [LEX_N4]

数据已拆到 data/*.js，这里用 lexsrc 把「页面代码 + 数据」合成一份文本再按词条切段。
"""
import os, io, re, sys
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lexsrc

s = lexsrc.load()
t = sys.argv[1]
arrs = sys.argv[2:] or ["LEX", "LEX_N4", "LEX_N5"]
found = False
for name in arrs:
    key = "const %s = [" % name
    if key not in s:
        continue
    i = s.index(key)
    j = s.index("\n];", i)
    block = s[i:j]
    for m in re.finditer(r'\{k:"%s"' % re.escape(t), block):
        st = m.start()
        nxt = block.find('\n  {k:"', st + 5)
        print("=== %s ===" % name)
        print(block[st:nxt if nxt > 0 else st + 2000])
        found = True
if not found:
    print("没找到：%s" % t)
