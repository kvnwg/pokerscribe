# Reads the counted hands once, by the rule on the page.
# In this folder: python3 read.py
import gzip, json, math
L = {"ask-all": "asking, everywhere", "ask-raised": "asking, after a raise", "lean-981": "leaning, first", "lean-982": "leaning, second"}
def rows(f): return [json.loads(l) for l in gzip.open(f"data/{f}.rows.gz", "rt")]
def name(k): return k.split("/")[-1].replace(".book", "")
def est(x):  # sums of 1,000 hands in big blinds -> bb/100
    x = [v / 10 for v in x]; n = len(x); m = sum(x) / n
    return m, math.sqrt(sum((v - m) ** 2 for v in x) / (n - 1) / n)
W = {"outside": .5, "A": .25, "B": .25}
won, more = {}, {}
for t in ["outside", "A", "B", "coarse"]:
    r = [{name(k): v for k, v in x["won"].items()} for x in rows(f"table-{t}")]
    won[t] = {"blocks": len(r), **{a: est([x[a] for x in r]) for a in ["file", *L]}}
    more[t] = {a: est([x[a] - x["file"] for x in r]) for a in L}
    d = {(a, b): est([x[a] - x[b] for x in r]) for a in ["lean-981", "lean-982"] for b in ["ask-all", "ask-raised"]}
    print(t, len(r), "file %.2f ± %.2f" % won[t]["file"], {a: "%+.2f ± %.2f" % more[t][a] for a in L})
w = {a: (sum(W[t] * more[t][a][0] for t in W), math.sqrt(sum((W[t] * more[t][a][1]) ** 2 for t in W))) for a in L}
print("W", {a: "%+.3f ± %.3f" % w[a] for a in L})
def x(file):
    by = {}
    for r in rows(file): by.setdefault(name(r["from"]), {})[r["block"]] = r["won"]
    f = by["file"]
    out = {}
    for a in (a for a in L if a in by): out[a] = est([by[a][b]["he"] - f[b]["he"] for b in f])
    print(file, "he wins from the file %.2f ± %.2f, more than the file in his chair %+.2f ± %.2f" % (*est([v["he"] for v in f.values()]), *est([v["he"] - v["the file"] for v in f.values()])))
    print("X", {a: "%+.2f ± %.2f" % v for a, v in out.items()})
    return out
X = x("attack")
try: x("alone")
except FileNotFoundError: pass
best = max(["ask-all", "ask-raised"], key=lambda a: w[a][0])
print("the better asking form:", best)
for a in ["lean-981", "lean-982"]:
    (m, e), (xl, xe), (xa, ae) = w[a], X[a], X[best]
    behind = {t: more[t][a][0] / more[t][a][1] for t in more}
    harm = xa + 2 * ae >= 1
    yes = m > 2.5 * e and m >= .5 and m >= 2 / 3 * w[best][0] and min(behind.values()) > -2 and (not harm or xl <= xa / 2)
    no = m + 2 * e < .5 or behind["coarse"] <= -2.5 or (harm and xa - xl < 2.5 * math.hypot(xe, ae))
    print(a, "YES" if yes else "NO" if no else "BETWEEN", {"W/asking": round(m / w[best][0], 2), "errors from the file": {t: round(v, 1) for t, v in behind.items()}, "is there harm": harm})
