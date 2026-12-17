import re, sys, json
import lexsrc
H = lexsrc.load()

def block(name):
    key = "const %s = " % name
    i = H.index(key)
    j = i
    depth = 0
    while True:
        c = H[j]
        if c in "[{":
            depth += 1
        elif c in "]}":
            depth -= 1
            if depth == 0:
                break
        j += 1
    return H[i:j+1]

def keys(name):
    b = block(name)
    ks = re.findall(r'k:["\']([^"\']+)["\']', b)
    ks += re.findall(r'\n\s*["\']([^"\']+)["\']\s*:\s*\{', b)
    return ks

allk = {}
for name in ["WORDS", "LEX", "LEX_N4", "LEX_N5", "GLOSS", "EXBANK", "ADD", "X"]:
    try:
        for k in keys(name):
            allk.setdefault(k, []).append(name)
    except ValueError:
        print("skip", name)

words = sys.argv[1].split()
for w in words:
    print(("%-8s %s" % (w, ",".join(allk.get(w, ["缺失"])))))
print("总键", len(allk))
