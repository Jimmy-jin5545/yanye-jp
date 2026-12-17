# -*- coding: utf-8 -*-
"""合并重复词条：把「假名形 / 表记变体」词条里的 rel 与独有例句并进保留的词条，然后删掉重复条。
用法：python merge_dups.py        （先跑 dry-run 看清单）
      python merge_dups.py --apply
"""
import io, os, re, sys

ROOT = r'C:\Users\jimmy\Desktop\study\Doubao\言叶\data'
FILES = {'lex_n5.js': None, 'lex_n4.js': None}

# (删掉谁, 保留谁)
GROUPS = [
    ('あたたかい', '暖かい'), ('あぶない', '危ない'), ('すずしい', '涼しい'),
    ('うつくしい', '美しい'), ('やさしい', '優しい'), ('うれしい', '嬉しい'),
    ('かなしい', '悲しい'), ('こわい', '怖い'),
    ('昼御飯', '昼ご飯'), ('朝御飯', '朝ご飯'), ('友だち', '友達'),
]

for f in FILES:
    FILES[f] = io.open(os.path.join(ROOT, f), encoding='utf-8').read()

def find(s, key):
    """返回 (start, end)：从 {k:"key" 开始，到下一个 {k: 之前"""
    tag = '{k:"' + key + '"'
    i = s.find(tag)
    if i < 0:
        return None
    j = s.find('{k:', i + 5)
    return i, (j if j > 0 else s.rfind('];'))

def rel_of(seg):
    m = re.search(r'rel:\[(.*?)\]\s*,\s*(?:mean|exs)', seg, re.S)
    if not m:
        return []
    return re.findall(r'\["([^"]*)","([^"]*)"\]', m.group(1))

def exs_of(seg):
    i = seg.find('exs:[')
    if i < 0:
        return []
    i += 4
    depth = 0
    for p in range(i, len(seg)):
        if seg[p] == '[':
            depth += 1
        elif seg[p] == ']':
            depth -= 1
            if depth == 0:
                body = seg[i + 1:p]
                break
    else:
        return []
    return re.findall(r'\["((?:[^"\\]|\\.)*)","((?:[^"\\]|\\.)*)","([^"]*)"\]', body)

def block_end(seg, i):
    """i 指向 '['，返回配对 ']' 的下标"""
    depth = 0
    for p in range(i, len(seg)):
        if seg[p] == '[':
            depth += 1
        elif seg[p] == ']':
            depth -= 1
            if depth == 0:
                return p
    raise ValueError('括号不配对')

def exs_close(seg):
    return block_end(seg, seg.find('exs:[') + 4)

apply = '--apply' in sys.argv
report = []
for dele, keep in GROUPS:
    df = kf = None
    for f, s in FILES.items():
        if find(s, dele):
            df = f
        if find(s, keep):
            kf = f
    if not df or not kf:
        print('跳过（找不到）', dele, '->', keep, df, kf)
        continue
    ds = FILES[df]
    di, dj = find(ds, dele)
    dseg = ds[di:dj]
    ks = FILES[kf]
    ki, kj = find(ks, keep)
    kseg = ks[ki:kj]

    drel, krel = rel_of(dseg), rel_of(kseg)
    kset = set(x[0] for x in krel)
    add_rel = [x for x in drel if x[0] not in kset]

    kex = exs_of(kseg)
    kjp = set(x[0] for x in kex)
    # 只并入「原形以外」的例句（た形/ない形/て形…），避免同一句式重复堆叠；
    # 假名条目的句子若通篇是假名，按词干换成汉字形，保证「目标词出现」检查过关
    kk = re.search(r'\{k:"([^"]*)"', kseg).group(1)
    kr = re.search(r',r:"([^"]*)"', kseg).group(1)
    stem = (kr[:-1], kk[:-1]) if (kk.endswith('い') and kr.endswith('い') and kk != kr) else None
    add_ex = []
    seen = set(kjp)
    for jp, cn, tag in exs_of(dseg):
        if tag == '原形' or jp in seen:
            continue
        if stem:
            jp = jp.replace(stem[0], stem[1])
            if jp in seen:
                continue
        seen.add(jp)
        add_ex.append((jp, cn, tag))

    new = kseg
    if add_rel:
        items = 'rel:[' + ','.join('["%s","%s"]' % (a, b) for a, b in krel + add_rel) + ']'
        pos = new.find('rel:[')
        if pos >= 0:                                  # 原来就有 rel：整块替换
            end = block_end(new, pos + 4)
            new = new[:pos] + items + new[end + 1:]
        else:                                         # 没 rel：插在 mean 前
            m = re.search(r',\s*(?=mean:"|exs:\[)', new)
            new = new[:m.start()] + ',' + items + new[m.start():]
    if add_ex:
        p = exs_close(new)
        tail = ''.join(',\n        ["%s","%s","%s"]' % e for e in add_ex)
        new = new[:p] + tail + new[p:]

    report.append((dele, keep, df, len(add_rel), len(add_ex), len(kex), len(kex) + len(add_ex)))
    if apply:
        FILES[kf] = ks[:ki] + new + ks[kj:]
        FILES[df] = ds[:di] + ds[dj:]

for r in report:
    print('%-8s -> %-8s  %-10s 并入相关词 %d 条 / 例句 %d 条（%d -> %d）' % r)

if apply:
    for f, s in FILES.items():
        io.open(os.path.join(ROOT, f), 'w', encoding='utf-8').write(s)
    print('已写入')
else:
    print('（dry-run，加 --apply 才写文件）')
