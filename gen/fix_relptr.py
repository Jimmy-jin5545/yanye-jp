import io, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'C:\Users\jimmy\Desktop\study\Doubao\言叶\data'
PAIRS = [('あたたかい', '暖かい'), ('あぶない', '危ない'), ('すずしい', '涼しい'),
         ('うつくしい', '美しい'), ('やさしい', '優しい'), ('うれしい', '嬉しい'),
         ('かなしい', '悲しい'), ('こわい', '怖い'),
         ('昼御飯', '昼ご飯'), ('朝御飯', '朝ご飯'), ('友だち', '友達')]
apply = '--apply' in sys.argv
for f in ['lex_n5.js', 'lex_n4.js']:
    p = os.path.join(ROOT, f)
    s = io.open(p, encoding='utf-8').read()
    orig = s
    for old, new in PAIRS:
        pat = '["' + old + '","'
        n = s.count(pat)
        if n:
            print('%s  %s -> %s  %d 处' % (f, old, new, n))
            s = s.replace(pat, '["' + new + '","')
    if apply and s != orig:
        io.open(p, 'w', encoding='utf-8').write(s)
print('已写入' if apply else '（dry-run）')
