# -*- coding: utf-8 -*-
"""查同名词在哪些数组里重复。python dup_word.py 词1 词2"""
import os, io, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

sys.stdout.reconfigure(encoding="utf-8")
P = os.path.join(ROOT, '日语背单词原型.html')
s = io.open(P, encoding="utf-8").read()
targets = sys.argv[1:]
for name in ("LEX", "LEX_N4", "LEX_N5"):
    i = s.index("const %s = [" % name)
    j = s.index("\n];", i)
    block = s[i:j]
    for t in targets:
        reg = re.compile(r'\{k:"%s",' % re.escape(t))
        ms = [m.start() for m in reg.finditer(block)]
        if ms:
            for st in ms:
                seg = block[st:st + 400]
                n = len(re.findall(r'\["', seg.split("conj:")[0]))
                print(name, t, "例句", n, "|", seg[:110].replace("\n", " "))
