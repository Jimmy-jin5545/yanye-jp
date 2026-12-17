# -*- coding: utf-8 -*-
"""核对 HTML 内联 WORDS 条目与三个数据文件是否有重复词头"""
import io, os, re, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'C:\Users\jimmy\Desktop\study\Doubao\言叶'
R = os.path.join(ROOT, 'data')

h = io.open(os.path.join(ROOT, '日语背单词原型.html'), encoding='utf-8').read()
i = h.find('const WORDS = [')
seg = h[i:]
end = seg.find('].concat')
seg = seg[:end]
inline = re.findall(r"\{k:'([^']+)'", seg)
print('HTML 内联词条', len(inline), inline[:10])


def keys(f, name):
    s = io.open(os.path.join(R, f), encoding='utf-8').read()
    j = s.find('window.' + name + ' = [')
    return re.findall(r'k:"([^"]+)"', s[j:])


n5 = keys('lex_n5.js', '__DATA_LEX_N5')
n4 = keys('lex_n4.js', '__DATA_LEX_N4')
lex = keys('lex.js', '__DATA_LEX')
data = n5 + n4 + lex
print('数据文件', len(data))
c = collections.Counter(inline + data)
d = {k: v for k, v in c.items() if v > 1}
print('重复', len(d))
for k in d:
    print(' ', k, 'inline' if k in inline else '', 'N5' if k in n5 else '', 'N4' if k in n4 else '', 'LEX' if k in lex else '')
print('页面应有', len(inline) + len(lex + n5 + n4))
