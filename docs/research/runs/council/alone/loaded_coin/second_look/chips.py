"""chips.py FOLDER: the coin's bot less the plain file in plain chips, each evening of 300 hands one figure, bb/100; each stranger's evenings once (by seed and session)."""
import csv, glob, math, os, sys
F = sys.argv[1]
def m(v): a = sum(v) / len(v); return "%+.1f ± %.1f (%d)" % (a, math.sqrt(sum((x - a) ** 2 for x in v) / (len(v) - 1) / len(v)), len(v))
def lead(files):
    out = {}
    for f in files:
        by = {}
        for r in csv.DictReader(open(os.path.join(F, f))):
            by.setdefault((r["seed"], r["session"]), {}).setdefault("plain" if r["arm"] == "plain" else r["arm"], (float(r["played"]), float(r["hands"])))
        for k, v in by.items():
            coin = [x for a, x in v.items() if a != "plain" and a.endswith("coin=0.2")]
            if coin: out[k] = (coin[0][0] - v["plain"][0]) * (100 / v["plain"][1] if TOTAL else 1)
    return out
TOTAL = True
names = sorted(os.path.basename(x) for x in glob.glob(F + "/*.csv"))
if __name__ == "__main__":
    sets = {"five copies": [n for n in names if n.startswith("chips-mwi") or n in ("chips0.csv", "t1-mwi.csv")], "the other file": [n for n in names if n.startswith("chips-lean") or n in ("t1-lean.csv", "think-0.csv", "think-8.csv", "think-16.csv")]}
    if "first" in sys.argv: sets = {"five copies": ["chips0.csv", "t1-mwi.csv"] + [f"chips-mwi-{x}.csv" for x in (0, 50, 100, 150)], "the other file": [x for x in sets["the other file"] if "chips" not in x]}
    got = {k: list(lead(v).values()) for k, v in sets.items()}
    for k, v in got.items(): print(k, m(v))
    print("together", m(sum(got.values(), [])))
