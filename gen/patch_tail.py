# -*- coding: utf-8 -*-
"""收尾补丁：
1) gloss.js 补 8 个假名形形容词（删掉重复词条后，例句里仍会用到这些写法）
2) 把 電話 里缺目标词的例句换掉，并给出待合成语音清单
"""
import io, json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'C:\Users\jimmy\Desktop\study\Doubao\言叶'
G = os.path.join(ROOT, 'data', 'gloss.js')
N5 = os.path.join(ROOT, 'data', 'lex_n5.js')

ADD = [
    ('こわい', '可怕的'), ('すずしい', '凉爽的'), ('うれしい', '高兴的'),
    ('やさしい', '温柔的；容易的'), ('あたたかい', '暖和的'), ('あぶない', '危险的'),
    ('うつくしい', '美丽的'), ('かなしい', '悲伤的'),
]

s = io.open(G, encoding='utf-8').read()
lines = []
for k, m in ADD:
    if ("'" + k + "':") in s:
        continue
    lines.append("  '%s':{m:'%s',k:'%s',p:'形容詞（い）'}," % (k, m, k))
if lines:
    i = s.rfind('};')
    s = s[:i] + '\n'.join(lines) + '\n' + s[i:]
    io.open(G, 'w', encoding='utf-8').write(s)
print('gloss 补词', len(lines))

t = io.open(N5, encoding='utf-8').read()
OLD = '["番号を押す。","按号码。","原形"]'
NEW = '["電話の番号を教えてください。","请告诉我电话号码。","原形"]'
if OLD in t:
    t = t.replace(OLD, NEW)
    io.open(N5, 'w', encoding='utf-8').write(t)
    print('例句已替换')
else:
    print('没找到旧例句，请检查')

miss = os.path.join(ROOT, 'gen', 'miss_sents.json')
json.dump(['電話の番号を教えてください。'], io.open(miss, 'w', encoding='utf-8'), ensure_ascii=False)
print('待合成 1 条')
