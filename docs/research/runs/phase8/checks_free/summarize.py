"""The free small version's tables (CHECKS.md, "The free small version"), from free.py's output
folders: per tuning table and pooled, the "replayed 6 times" figure (CAND minus BASE, each deck
of each table one unit, as tools/compare.py's ALL line) and each file's share of decisions off
the tree.

python summarize.py DIR [DIR ...]   (each DIR one free.py run; grouped by its CAND)"""
import glob
import json
import os
import sys


def stats(xs):
    m = sum(xs) / len(xs)
    se = (sum((x - m) ** 2 for x in xs) / len(xs)) ** 0.5 / len(xs) ** 0.5
    return m * 100, se * 100


def shares(folder):
    c = {}
    for path in glob.glob(os.path.join(folder, "dec-*.jsonl")):
        for line in open(path):
            d = json.loads(line)
            x = c.setdefault(d["who"], [0, 0, 0, 0, 0])
            x[0] += 1
            if "err" in d:
                x[4] += 1
                continue
            x[1] += not d["on_tree"]
            x[2] += d["street"] == 5
            x[3] += d["street"] == 5 and not d["on_tree"]
    return c


groups = {}
for folder in sys.argv[1:]:
    run = json.load(open(os.path.join(folder, "run.json")))
    groups.setdefault(run["cand"], []).append((folder, run))
for cand, runs in groups.items():
    print(f"\n{runs[0][1]['base']} -> {cand}\n")
    print("| Table | Hands | Cand minus base | z | Base off the tree | Cand off the tree "
          "| Base, river | Cand, river |")
    print("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    pooled, tot = [], {"base": [0] * 5, "cand": [0] * 5}
    for folder, run in runs:
        m, se = stats(run["resampled"])
        pooled += run["resampled"]
        c = shares(folder)
        for w in tot:
            tot[w] = [a + b for a, b in zip(tot[w], c.get(w, [0] * 5))]
        f = lambda w, k, n: f"{100 * c[w][k] / max(1, c[w][n]):.1f}%"
        print(f"| {run['table']} | {run['hands']:,} | {m:+.2f} ± {se:.2f} | {m / se:+.2f} | "
              f"{f('base', 1, 0)} | {f('cand', 1, 0)} | {f('base', 3, 2)} | {f('cand', 3, 2)} |")
    m, se = stats(pooled)
    g = lambda w, k, n: f"{100 * tot[w][k] / max(1, tot[w][n]):.1f}%"
    print(f"| **pooled** | {len(pooled):,} | **{m:+.2f} ± {se:.2f}** | **{m / se:+.2f}** | "
          f"{g('base', 1, 0)} | {g('cand', 1, 0)} | {g('base', 3, 2)} | {g('cand', 3, 2)} |")
    print(f"\nDecisions read: base {tot['base'][0]:,}, cand {tot['cand'][0]:,}; "
          f"not replayable (the app checks, or folds facing a bet): base {tot['base'][4]}, "
          f"cand {tot['cand'][4]}")
