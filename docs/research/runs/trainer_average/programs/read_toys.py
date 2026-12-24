"""The exact games: python3 -I read_toys.py FILE.jsonl... (toy_averages' lines). For each game and number of rounds, the mean
distance from perfect play over the seeds, and each average minus A, paired by seed, with its standard error."""
import collections, json, math, sys

got = collections.defaultdict(dict)
for path in sys.argv[1:]:
    for line in open(path):
        r = json.loads(line)
        got[r["players"], r["rounds"], r["average"]][r["seed"]] = r["nash_conv"]
names = {"A": "A", "B": "B", "C": "C", "D": "D", "E": "C in one round of 4", "last": "Last"}
def mean(x): return sum(x) / len(x)
def se(x): return math.sqrt(sum((v - mean(x)) ** 2 for v in x) / (len(x) - 1) / len(x)) if len(x) > 1 else float("nan")
print("| Leduc | Rounds | Seeds | A |" + "".join(f" {n} |" for k, n in names.items() if k != "A"))
print("| --- " * (3 + len(names)) + "|")
for players, rounds in sorted({k[:2] for k in got}):
    a = got[players, rounds, "A"]; cells = []
    for k in list(names)[1:]:
        b = got[players, rounds, k]; d = [b[s] - a[s] for s in a if s in b]
        cells.append(f" {mean(list(b.values())):.4f} ({mean(d):+.4f} ± {se(d):.4f}) |")
    print(f"| {players} players | {rounds:,} | {len(a)} | {mean(list(a.values())):.4f} |" + "".join(cells))
