# Is the priced count (own way) the same in the mean as plain chips? Session by session, the difference with its own error.
import json, glob, os, sys, math, re
from collections import defaultdict
root = sys.argv[1]; way = int(sys.argv[2]) if len(sys.argv) > 2 else 1
def rows_of(d):
    out = {}
    for f in glob.glob(os.path.join(d, "**", "*.jsonl"), recursive=True):
        for line in open(f):
            line = line.strip()
            if not line: continue
            r = json.loads(line)
            if "arms" in r: out[r["number"]] = r
    return [out[k] for k in sorted(out)]
def ms(x):
    n = len(x); m = sum(x) / n; v = sum((y - m) ** 2 for y in x) / (n - 1); return m, math.sqrt(v / n)
G = defaultdict(list)
for d in sorted(os.listdir(root)):
    rows = rows_of(os.path.join(root, d))
    if not rows or d.startswith(("again", "shown", "check")): continue
    name = re.sub(r"\.from.*", "", d)
    base = re.sub(r"-[12]$", "", name)
    for i in range(len(rows[0]["arms"])):
        for r in rows:
            a = r["arms"][i]
            if len(a["ways"]) <= way: continue
            G[(base, i)].append((a["ways"][way] / r["hands"], a["chips"] / r["hands"]))
tot = defaultdict(list)
for (base, i), v in sorted(G.items()):
    if len(v) < 5: continue
    p = ms([x[0] for x in v]); c = ms([x[1] for x in v]); q = ms([x[0] - x[1] for x in v])
    if p[1] == 0 and c[1] == 0: continue
    print("%-26s arm %d n %4d  priced %+7.2f ± %5.2f  chips %+7.2f ± %5.2f  priced less chips %+6.2f ± %5.2f (%+.1f)" % (base, i, len(v), *p, *c, *q, q[0] / q[1] if q[1] else 0))
    tot[i].append((base, p, c, q))
print()
def pool(name, pick):
    for i in sorted(tot):
        L = [t for t in tot[i] if pick(t[0])]
        if not L: continue
        k = len(L); m = sum(t[3][0] for t in L) / k; s = math.sqrt(sum(t[3][1] ** 2 for t in L)) / k
        P = sum(t[1][0] for t in L) / k; C = sum(t[2][0] for t in L) / k
        print("%-22s arm %d: %d tables, priced %+.2f, chips %+.2f, priced less chips %+.2f ± %.2f (%.1f errors)" % (name, i, k, P, C, m, s, m / s if s else 0))
weak = ("formula", "amateur", "learned")
pool("five weak", lambda b: b in weak)
pool("mixed", lambda b: b.startswith(weak) and b not in weak)
pool("strong", lambda b: not b.startswith(weak) and b in ("small", "second", "bot", "big-tree", "five"))
