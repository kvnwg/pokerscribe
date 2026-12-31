# Where the seconds of an exam's evenings go: the candidate's thinking, the pricing by play-outs, and the rest (the other bot's own evening, the table).
import json, glob, os, sys, re
from collections import defaultdict
root = sys.argv[1]
def rows_of(d):
    out = {}
    for f in glob.glob(os.path.join(d, "**", "*.jsonl"), recursive=True):
        for line in open(f):
            line = line.strip()
            if line:
                r = json.loads(line)
                if "arms" in r: out[r["number"]] = r
    return list(out.values())
G = defaultdict(lambda: [0, 0, 0, 0, 0, 0])
for d in sorted(os.listdir(root)):
    base = re.sub(r"\.from.*", "", d); base = re.sub(r"-[12]$", "", base)
    b = re.sub(r"-(small|second|bot|big-tree)$", "", base) if base.startswith(("formula", "amateur", "learned")) else base
    for r in rows_of(os.path.join(root, d)):
        g = G[b]; g[0] += 1; g[1] += r["hands"]; g[2] += r.get("seconds", 0)
        g[3] += sum(a.get("thinking", 0) for a in r["arms"]); g[4] += sum(a.get("pricing", 0) for a in r["arms"]); g[5] += sum(a.get("forks", 0) for a in r["arms"])
print("%-24s %6s %8s %8s %8s %8s %8s  forks/100 hands, seconds a fork priced" % ("part", "sess", "sec/sess", "arms' thinking", "pricing", "rest", "share rest"))
T = [0] * 6
for b, g in sorted(G.items(), key=lambda x: -x[1][2]):
    n = g[0]; rest = g[2] - g[3] - g[4]
    print("%-24s %6d %8.0f %8.0f %8.0f %8.0f %7.0f%%  %6.1f %6.2f" % (b, n, g[2] / n, g[3] / n, g[4] / n, rest / n, 100 * rest / g[2] if g[2] else 0, 100 * g[5] / g[1], g[4] / g[5] if g[5] else 0))
    T = [x + y for x, y in zip(T, g)]
print("all: %.0f core h, thinking of the arms %.0f, pricing %.0f, rest %.0f" % (T[2] / 3600, T[3] / 3600, T[4] / 3600, (T[2] - T[3] - T[4]) / 3600))
