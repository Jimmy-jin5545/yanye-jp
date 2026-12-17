# -*- coding: utf-8 -*-
"""把全站“例句式”字符串（以。？！结尾）补登记进语音映射，并输出缺失清单"""
import io, json, os, re
import lexsrc
MAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ex_texts_all.json')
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

data = json.load(io.open(MAP, encoding='utf-8'))
added = 0
for t in ja:
    if t not in data:
        data[t] = h36(t)
        added += 1
json.dump(data, io.open(MAP, 'w', encoding='utf-8'), ensure_ascii=False)
print('例句式', len(ja), '新增', added, '总数', len(data))
