# -*- coding: utf-8 -*-
"""按 mp3 实际文件找缺口，输出 miss_sents.json"""
import io, json, os, re
import lexsrc
V = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'v')
LIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'miss_sents.json')
src = lexsrc.load()
kana = re.compile(r'[ぁ-んァ-ヶ]')


def h36(s):
    h = 2166136261
    for ch in s:
        h = (h ^ ord(ch)) & 0xFFFFFFFF
        h = (h * 16777619) & 0xFFFFFFFF
    x = h
    d = '0123456789abcdefghijklmnopqrstuvwxyz'
    if x == 0:
        return '0'
    o = ''
    while x:
        o = d[x % 36] + o
        x //= 36
    return o


ja = set()
for m in re.finditer(r'\[\s*"([^"\\]*)"\s*,', src):
    t = m.group(1).strip()
    if kana.search(t) and t[-1] in '。？！':
        ja.add(t)
for m in re.finditer(r"\[\s*'([^'\\]*)'\s*,", src):
    t = m.group(1).strip()
    if kana.search(t) and t[-1] in '。？！':
        ja.add(t)

miss = []
for t in ja:
    p = os.path.join(V, h36(t) + '.mp3')
    if not (os.path.exists(p) and os.path.getsize(p) > 500):
        miss.append(t)
json.dump(sorted(miss), io.open(LIST, 'w', encoding='utf-8'), ensure_ascii=False)
print('句库', len(ja), '缺口', len(miss))
for t in miss[:10]:
    print('  缺:', t)
