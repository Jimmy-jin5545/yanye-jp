# -*- coding: utf-8 -*-
import io, re, collections, json
import lexsrc
s = lexsrc.load()
res = {}
info = collections.defaultdict(list)
for arr in ['LEX', 'LEX_N4', 'LEX_N5']:
    i = s.index('const %s = [' % arr)
    j = s.index('\n];', i)
    b = s[i:j]
    # 按对象切
    parts = re.split(r'\n  (?=\{k:")', b)
    for p in parts:
        m = re.match(r'\{k:"([^"]+)"', p)
        if not m:
            continue
        k = m.group(1)
        n = p.count('["')
        info[k].append((arr, len(re.findall(r'\["', p.split('exs:')[-1]))))
print({a: len([1 for v in info.values() for x in v if x[0] == a]) for a in ['LEX', 'LEX_N4', 'LEX_N5']})
dups = {k: v for k, v in info.items() if len(v) > 1}
print('重复词', len(dups))
for k, v in dups.items():
    print(k, v)
