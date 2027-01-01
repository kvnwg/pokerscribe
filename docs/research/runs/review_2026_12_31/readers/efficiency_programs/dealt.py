# Same sessions, same two bots: how loud is the count that asks only the dealt hand (way 0) beside the one that asks every hand we could hold (way 1)?
import json, glob, os, sys, math, re
from collections import defaultdict
def rows_of(d):
    out = {}
    for f in glob.glob(os.path.join(d, "**", "*.jsonl"), recursive=True):
        for line in open(f):
            line = line.strip()
            if line:
                r = json.loads(line)
                if "arms" in r: out[r["number"]] = r
    return list(out.values())
def ms(x):
    n = len(x); m = sum(x) / n; v = sum((y - m) ** 2 for y in x) / (n - 1); return m, math.sqrt(v), math.sqrt(v / n)
for root in sys.argv[1:]:
    G = defaultdict(list)
    for d in sorted(os.listdir(root)):
        base = re.sub(r"-[12]$", "", re.sub(r"\.from.*", "", d))
        if base.startswith(("check", "again", "shown")): continue
        for r in rows_of(os.path.join(root, d)):
            for i, a in enumerate(r["arms"]):
                if a["ways"][0] or a["ways"][1]:
                    G[(base, i)].append([w / r["hands"] for w in a["ways"]] + [a["chips"] / r["hands"]])
    print("==", root)
    for (b, i), v in sorted(G.items()):
        if len(v) < 30 or not any(x[0] for x in v): continue
        z = [ms([x[k] for x in v]) for k in range(4)]
        print("%-18s arm %d n %4d | dealt hand alone %+7.2f sd %6.1f | own way, all hands %+7.2f sd %6.1f | every way %+7.2f sd %6.1f | chips %+7.2f sd %6.1f | variance dealt/own %.2f" % (b, i, len(v), z[0][0], z[0][1], z[1][0], z[1][1], z[2][0], z[2][1], z[3][0], z[3][1], (z[0][1] / z[1][1]) ** 2 if z[1][1] else 0))
