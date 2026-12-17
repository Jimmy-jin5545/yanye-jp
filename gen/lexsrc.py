# -*- coding: utf-8 -*-
"""词库源码读取：index.html 的代码 + data/*.js 的数据合成一份文本。

data 里的字面量在页面中写作 `window.__DATA_LEX_N4 = [...]`，这里还原成
`const LEX_N4 = [...]`，好让仍按正则扫描的老脚本（has / dupfind /
miss_list / audio_add_all）原样工作。
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = os.path.join(ROOT, '日语背单词原型.html')
DATA_FILES = ['gloss.js', 'exbank.js', 'lex.js', 'lex_n5.js', 'lex_n4.js', 'relkana.js']
NAMES = ['GLOSS', 'EXBANK', 'LEX', 'LEX_N5', 'LEX_N4', 'RELKANA']


def load():
    s = io.open(HTML, encoding='utf-8').read()
    # 页面里只剩 `const LEX_N4 = window.__DATA_LEX_N4;` 这样的取用行，
    # 先抹掉，避免老脚本把它当成数据块
    for n in NAMES:
        s = s.replace('const %s = window.__DATA_%s;' % (n, n), '')
    for f in DATA_FILES:
        p = os.path.join(ROOT, 'data', f)
        if not os.path.exists(p):
            continue
        t = io.open(p, encoding='utf-8').read()
        for n in NAMES:
            t = t.replace('window.__DATA_%s = ' % n, 'const %s = ' % n)
        s += '\n' + t
    return s


def path_of(rel):
    return os.path.join(ROOT, rel)
