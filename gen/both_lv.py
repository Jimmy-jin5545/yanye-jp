# -*- coding: utf-8 -*-
"""列出 LEX_N4 与 LEX_N5 同时存在的词，及各自例句数。"""
import os, io, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

P = os.path.join(ROOT, '日语背单词原型.html')
s = io.open(P, encoding="utf-8").read()


def arr(name):
    i = s.index("const %s = [" % name)
    j = s.index("\n];", i)
    return s[i:j]


def parse(block):
    out = {}
    for m in re.finditer(r'\{k:"([^"]+)",', block):
        k = m.group(1)
        st = m.start()
        nm = re.search(r'\n  \{k:"', block[st + 5:])
        en = st + 5 + nm.start() if nm else len(block)
        seg = block[st:en]
        i = seg.index("exs:[") + 4
        depth, q, p = 0, False, i
        while p < len(seg):
            c = seg[p]
            if q:
                if c == "\\":
                    p += 2
                    continue
                if c == '"':
                    q = False
            else:
                if c == '"':
                    q = True
                elif c == "[":
                    depth += 1
                elif c == "]":
                    depth -= 1
                    if depth == 0:
                        break
            p += 1
        body = seg[i:p]
        out[k] = len(re.findall(r'\["', body))
    return out


n4 = parse(arr("LEX_N4"))
n5 = parse(arr("LEX_N5"))
both = sorted(set(n4) & set(n5))
print("N4", len(n4), "N5", len(n5), "重叠", len(both))
for k in both:
    print("  %s N4=%d N5=%d" % (k, n4[k], n5[k]))
