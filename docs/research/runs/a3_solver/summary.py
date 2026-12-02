"""The tables of A3 (`docs/research/experiments.md`, "A3") from the files `measure.sh` wrote
into results/: the same answers as main, speed, iterations to the target, warm starts.

Speed: each figure is the mean of two rounds (ABBA: main, every rule and storage, the same
again, main); "x" is how many times faster than main. Run: python3 summary.py [results]
"""

import csv
import glob
import os
import sys
from collections import defaultdict
from statistics import mean

R = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
SETS = {"keys-river": "the 30 answer-key rivers, 0.2%", "keys-turn": "the 10 answer-key turns, 0.2%",
        "turns": "the search's 4 turn spots, 2% (300 at most)", "rivers": "the search's 3 river spots, 0.5%"}


def rows(path):
    return [r for r in csv.DictReader(open(path), delimiter="\t") if r["spot"] != "all"]


def set_of(spot, kind):
    if kind == "keys":
        return "keys-turn" if spot.startswith("t") else "keys-river"
    return kind


def main():
    # main's build: per set, its time in each round, its iterations, its fingerprints in order
    main_ms, main_it, main_fp = defaultdict(list), {}, {}
    for rnd in (1, 2):
        for kind in ("keys", "turns", "rivers"):
            tot, its = defaultdict(float), defaultdict(int)
            for i, r in enumerate(rows(f"{R}/main-{kind}-{rnd}.tsv")):
                s = set_of(r["spot"], kind)
                tot[s] += float(r["ms_median"])
                its[s] += int(r["iterations"])
                main_fp[(kind, i)] = r["fingerprint"]
            for s in tot:
                main_ms[s].append(tot[s])
                main_it[s] = its[s]
    ms, it, conv, worst = defaultdict(list), {}, {}, {}
    same = defaultdict(lambda: [0, 0])
    for p in sorted(glob.glob(f"{R}/a3-*-*-*.tsv")):
        _, kind, prec, rnd = os.path.basename(p)[:-4].split("-")
        tot, its, ok, n, ex = (defaultdict(float), defaultdict(int), defaultdict(int),
                               defaultdict(int), defaultdict(float))
        seen = defaultdict(int)
        for r in rows(p):
            i = seen[r["method"]]
            seen[r["method"]] += 1
            s = set_of(r["spot"], kind)
            k = (s, r["method"], prec)
            tot[k] += float(r["ms"])
            its[k] += int(r["iterations"])
            n[k] += 1
            ok[k] += r["converged"] == "true"
            ex[k] = max(ex[k], float(r["nashconv_pct"]))
            if r["method"] == "dcfr" and prec == "f64":
                same[s][0] += main_fp[(kind, i)] == r["fingerprint"]
                same[s][1] += 1
        for k in tot:
            ms[k].append(tot[k])
            it[k] = its[k]
            conv[k] = f"{ok[k]}/{n[k]}"
            worst[k] = ex[k]
    print("Default rule, f64 storage, the same answer as main's build bit for bit (both rounds):")
    for s, (a, b) in same.items():
        print(f"- {SETS[s]}: {a} of {b}")
    print()
    print("| Spots | Rule | Storage | Iterations | ms | x main | Converged | Largest NashConv, % of pot |")
    print("| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |")
    for s in SETS:
        m = mean(main_ms[s])
        print(f"| {SETS[s]} | main | f64 | {main_it[s]:,} | {m:,.0f} | 1.00 | | |")
        for k in sorted(k for k in ms if k[0] == s):
            v = mean(ms[k])
            print(f"| | {k[1]} | {k[2]} | {it[k]:,} | {v:,.0f} | {m / v:.2f} | {conv[k]} | {worst[k]:.3f} |")
    print()
    print("Iterations to the target, the average checked after every iteration (f64):")
    print()
    print("| Spots | dcfr | dcfr+ | pcfr+ | pdcfr+ |")
    print("| --- | ---: | ---: | ---: | ---: |")
    exact = defaultdict(dict)
    for kind in ("keys", "turns", "rivers"):
        for r in rows(f"{R}/exact-{kind}.tsv"):
            s = set_of(r["spot"], kind)
            exact[s][r["method"]] = exact[s].get(r["method"], 0) + int(r["exact_iterations"])
    for s in SETS:
        e = exact[s]
        print(f"| {SETS[s]} | " + " | ".join(f"{e[m]:,} ({e[m] / e['dcfr']:.2f})" for m in ("dcfr", "dcfr+", "pcfr+", "pdcfr+")) + " |")
    print()
    print("Warm starts: iterations and ms (the solve and the carrying over) summed over the spots:")
    print()
    print("| Scenario | Spots | Start | Iterations | x cold | ms | x cold |")
    print("| --- | --- | --- | ---: | ---: | ---: | ---: |")
    for p in sorted(glob.glob(f"{R}/warm-*.tsv")):
        name = os.path.basename(p)[5:-4]
        it_, ms_ = defaultdict(int), defaultdict(float)
        for r in rows(p):
            k = ("turn" if r["spot"].startswith("t") else "river", r["start"])
            it_[k] += int(r["iterations"])
            ms_[k] += float(r["ms"]) + float(r["map_ms"])
        for street in ("river", "turn"):
            if (street, "cold") not in it_:
                continue
            c_it, c_ms = it_[(street, "cold")], ms_[(street, "cold")]
            for k in sorted(k for k in it_ if k[0] == street):
                print(f"| {name} | {street} | {k[1]} | {it_[k]:,} | {it_[k] / c_it:.2f} | {ms_[k]:,.0f} | {ms_[k] / c_ms:.2f} |")


if __name__ == "__main__":
    main()
