# -*- coding: utf-8 -*-
"""按词筛选体检结果：python check.py 词1 词2 ..."""
import os, json, subprocess, sys, io
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

sys.stdout.reconfigure(encoding="utf-8")
out = subprocess.run([sys.executable, os.path.join(ROOT, 'gen/audit_lex.py'), "--json"],
                     capture_output=True)
d = json.loads(out.stdout.decode("utf-8"))
tgt = set(sys.argv[1:])
print("ex", d["exTotal"], "formBad", len(d["formBad"]), "gaps", d["gapSentences"], "dups", len(d["dups"]))
if tgt:
    print("FORM:", [x for x in d["formBad"] if x.split()[0] in tgt])
    print("DUP:", [x for x in d["dups"] if any(t in x for t in tgt)])
    for g in d["gaps"]:
        if g.split(" | ")[0] in tgt:
            print("GAP:", g)
    for t in sorted(tgt):
        print(t, d["formStats"].get(t, "缺失"))
