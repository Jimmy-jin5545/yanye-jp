# -*- coding: utf-8 -*-
"""例句注入器 v2：支持单行与多行词条，按对象边界整体替换 exs。
用法: python apply_exs2.py data.json --arr LEX_N5 --lv N5
"""
import io, json, os, re, sys

import lexsrc
ROOT = lexsrc.ROOT
# 词库已拆分到 data/ 下，指针跟着数组名走
DATA_OF = {"LEX_N5": "data\\lex_n5.js", "LEX_N4": "data\\lex_n4.js"}

ARR, LV = "LEX_N5", "N5"
files = []
for i, a in enumerate(sys.argv[1:], 1):
    if a == "--arr":
        ARR = sys.argv[i + 1]
    elif a == "--lv":
        LV = sys.argv[i + 1]
    elif not a.startswith("--") and sys.argv[i - 1] not in ("--arr", "--lv"):
        files.append(a)

P = lexsrc.path_of(DATA_OF.get(ARR, "日语背单词原型.html"))


def esc(x):
    return x.replace("\\", "\\\\").replace('"', '\\"')


def exs_text(exs):
    rows = []
    for e in exs:
        rows.append("[" + ",".join('"%s"' % esc(c) for c in e) + "]")
    return "exs:[" + ",\n        ".join(rows) + "]"


def match_close(s, i):
    """s[i] 是 '['，返回配对 ']' 之后的位置（跳过字符串内）"""
    depth = 0
    q = False
    while i < len(s):
        c = s[i]
        if q:
            if c == "\\":
                i += 2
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
                    return i + 1
        i += 1
    raise ValueError("未闭合")


s = io.open(P, encoding="utf-8").read()
# data/*.js 里写作 window.__DATA_LEX_N4 = [...]，这里统一成 const LEX_N4 = [...]
# 处理完写回时再还原（下面 VAR 那一步）
s = s.replace("window.__DATA_%s = " % ARR, "const %s = " % ARR)
ai = s.index("const %s = [" % ARR)
aj = s.index("\n];", ai)

added, updated = [], []

for path in files:
    data = json.load(io.open(path, encoding="utf-8"))
    for k, d in data.items():
        ai = s.index("const %s = [" % ARR)
        aj = s.index("\n];", ai)
        block = s[ai:aj]
        m = re.search(r'\{k:"%s",' % re.escape(k), block)
        if m:
            st = ai + m.start()
            nm = re.search(r'\n  \{k:"', s[st + 5:aj])
            en = st + 5 + nm.start() if nm else aj
            seg = s[st:en]
            seg = re.sub(r'pos:"[^"]*"', 'pos:"%s"' % esc(d["pos"]), seg, count=1)
            seg = re.sub(r'mean:"[^"]*"', 'mean:"%s"' % esc(d["mean"]), seg, count=1)
            if d.get("type"):
                if 'type:"' in seg:
                    seg = re.sub(r'type:"[^"]*"', 'type:"%s"' % d["type"], seg, count=1)
                else:
                    seg = seg.replace('mean:"', 'type:"%s",mean:"' % d["type"], 1)
            if 'ex:"' in seg:
                seg = re.sub(r'ex:"[^"]*"', 'ex:"%s"' % esc(d["exs"][0][0]), seg, count=1)
            if 'cn:"' in seg:
                seg = re.sub(r'cn:"[^"]*"', 'cn:"%s"' % esc(d["exs"][0][1]), seg, count=1)
            p = seg.index("exs:[") + 4
            q = match_close(seg, p)
            seg = seg[:seg.index("exs:[")] + exs_text(d["exs"]) + seg[q:]
            if d.get("conj"):
                cs = "conj:[" + ",".join('["%s","%s"]' % (esc(a), esc(b)) for a, b in d["conj"]) + "]"
                if "conj:[" in seg:
                    c0 = seg.index("conj:[") + 5
                    c1 = match_close(seg, c0)
                    seg = seg[:seg.index("conj:[")] + cs + seg[c1:]
                else:
                    seg = seg.replace("conj:[]", cs, 1)
            s = s[:st] + seg + s[en:]
            updated.append("%s(%d)" % (k, len(d["exs"])))
        else:
            aj = s.index("\n];", s.index("const %s = [" % ARR))
            head = s[:aj].rstrip()
            if not head.endswith(","):
                head += ","
            extra = ""
            if d.get("type"):
                extra += ',type:"%s"' % d["type"]
            if d.get("rel"):
                extra += ",rel:[%s]" % ",".join('["%s","%s"]' % (esc(a), esc(b)) for a, b in d["rel"])
            conj_txt = "conj:[]"
            if d.get("conj"):
                conj_txt = "conj:[" + ",".join('["%s","%s"]' % (esc(a), esc(b)) for a, b in d["conj"]) + "]"
            line = ('\n  {k:"%s",r:"%s",ac:-1,lv:"%s",pos:"%s"%s,mean:"%s",hi:"%s",'
                    'ex:"%s",cn:"%s",src:"",%s,%s},'
                    % (k, d["r"], LV, d["pos"], extra, esc(d["mean"]), k,
                       esc(d["exs"][0][0]), esc(d["exs"][0][1]), exs_text(d["exs"]), conj_txt))
            s = head + line + s[aj:]
            added.append("%s(%d)" % (k, len(d["exs"])))

# 写回 data/*.js 时还原成页面认得的 window.__DATA_x 形式
out = s.replace("const %s = [" % ARR, "window.__DATA_%s = [" % ARR, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(out)
print("更新", len(updated), " ".join(updated))
print("新增", len(added), " ".join(added))
