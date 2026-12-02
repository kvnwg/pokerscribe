"""S0-min item 7 (the roadmap of 2 Dec 2026, 4.0): G4's loss split on a table blueprint, from
`docs/research/runs/phase8/g4_diagnosis/diag.py` runs as built (`r-<table>`) and without raises
read as all in (`n-<table>`, the counterfactual: main's read rule `never-all-in`, which is G4's
`no_all_in_reads.patch`).

    python split.py ROOT [--out split.json]

ROOT holds `r-<table>` and `n-<table>` for each table run. For each table and for the training
and the held-out tables pooled (`tools/simulate.py`'s TUNING_TABLES and HELD_OUT_TABLES): the
blueprint minus B0 as built and in the counterfactual ("replayed 6 times", bb/100), the gain
(paired, the same hands and draws) and the reading's share of the loss, gain / -as built, with
a 95% interval (2,000 bootstrap draws of whole decks). Every run uses one seed, so the tables
share their decks: a deck (six hands, hand index // 6) is one unit everywhere, pooled or not.

The split, as the roadmap asks: the reading's share is the part of the loss that goes when no
raise is read as all in (and so, nearly always, no call off the tree); the rest is the
strategy's (or reading the roadmap doesn't count here: limps read as opens, which
`analyze.py`'s lines by hand show). The decision line (the roadmap's proposal, item 7) reads
the training tables only: if the strategy's share is over half, opponent adaptation (L3) goes
to Kevin as a candidate before S1b.0 ranks. The held-out tables are reported, never a choice.

Run with the project's Python (`.venv/bin/python`): the table sets come from `tools/simulate.py`.
"""
import argparse
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "..", "tools"))
import simulate as sim  # noqa: E402

PLAYERS = 6


def load(path):
    with open(os.path.join(path, "run.json")) as f:
        return json.load(f)["resampled"]


def clustered(values, units):
    """Mean and SE in bb/100, values that share a unit counted as one draw."""
    n = len(values)
    mean = sum(values) / n
    sums, sizes = {}, {}
    for x, u in zip(values, units):
        sums[u] = sums.get(u, 0.0) + x
        sizes[u] = sizes.get(u, 0) + 1
    g = len(sums)
    ss = sum((sums[u] - sizes[u] * mean) ** 2 for u in sums)
    se = (ss * g / max(1, g - 1)) ** 0.5 / n
    return round(100 * mean, 2), round(100 * se, 2)


def reading(tables, root, rng):
    """The figures of `tables` (each with both runs) pooled, decks as units."""
    a_all, n_all, units = [], [], []
    for t in tables:
        a, b = load(os.path.join(root, f"r-{t}")), load(os.path.join(root, f"n-{t}"))
        assert len(a) == len(b), f"{t}: the two runs have {len(a)} and {len(b)} hands"
        a_all += a
        n_all += b
        units += [i // PLAYERS for i in range(len(a))]
    d = [y - x for x, y in zip(a_all, n_all)]
    out = {"hands": len(a_all), "as_built": clustered(a_all, units),
           "no_all_in_reads": clustered(n_all, units), "gained": clustered(d, units),
           "hands_changed": sum(1 for x in d if abs(x) > 1e-9)}
    loss = -sum(a_all)
    if loss <= 0:
        out["reading_share"] = None
        out["note"] = "no loss to split: the blueprint is not behind B0 here"
        return out
    by = {}
    for u, x, g in zip(units, a_all, d):
        s = by.setdefault(u, [0.0, 0.0])
        s[0] += x
        s[1] += g
    decks = list(by.values())
    draws = []
    for _ in range(2000):
        pick = [decks[rng.randrange(len(decks))] for _ in decks]
        lo = -sum(p[0] for p in pick)
        if lo > 0:
            draws.append(sum(p[1] for p in pick) / lo)
    draws.sort()
    share = sum(d) / loss
    out["reading_share"] = round(share, 3)
    out["reading_share_95"] = [round(draws[int(0.025 * len(draws))], 3),
                               round(draws[int(0.975 * len(draws)) - 1], 3)]
    out["strategy_share"] = round(1 - share, 3)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("root")
    ap.add_argument("--out")
    args = ap.parse_args()
    rng = random.Random(1)
    ran = sorted(name[2:] for name in os.listdir(args.root)
                 if name.startswith("r-") and os.path.isdir(os.path.join(args.root, "n-" + name[2:])))
    result = {"tables": {}, "pooled": {}}
    for t in ran:
        result["tables"][t] = reading([t], args.root, rng)
        result["tables"][t]["set"] = ("training" if t in sim.TUNING_TABLES else
                                      "held-out" if t in sim.HELD_OUT_TABLES else "other")
    for name, group in (("training", sim.TUNING_TABLES), ("held-out", sim.HELD_OUT_TABLES)):
        have = [t for t in group if t in ran]
        if have:
            result["pooled"][name] = reading(have, args.root, rng)
            result["pooled"][name]["tables"] = have
    tr = result["pooled"].get("training")
    if tr and tr.get("strategy_share") is not None:
        lo, hi = (1 - tr["reading_share_95"][1], 1 - tr["reading_share_95"][0])
        verdict = ("over half" if lo > 0.5 else "under half" if hi < 0.5 else "not clear of half")
        result["decision"] = (f"training tables: the strategy's share of the loss is {tr['strategy_share']:.2f} "
                              f"(95% {lo:.2f} to {hi:.2f}), {verdict}; over half sends L3 to Kevin as a "
                              f"candidate (roadmap item 7, proposed)")
    elif tr:
        result["decision"] = "training tables: " + tr.get("note", "no split")
    print(f"{'table':<10} {'set':<9} {'hands':>6} {'as built':>16} {'no all-in reads':>16} "
          f"{'gained':>15} {'reading share (95%)':>24}")
    rows = [(t, r) for t, r in result["tables"].items()]
    rows += [(f"pooled", dict(r, set=n)) for n, r in result["pooled"].items()]
    for t, r in rows:
        share = ("" if r.get("reading_share") is None else
                 f"{r['reading_share']:.2f} ({r['reading_share_95'][0]:.2f} to {r['reading_share_95'][1]:.2f})")
        print(f"{t:<10} {r['set']:<9} {r['hands']:>6} {r['as_built'][0]:>8.1f} ± {r['as_built'][1]:<5.1f} "
              f"{r['no_all_in_reads'][0]:>8.1f} ± {r['no_all_in_reads'][1]:<5.1f} "
              f"{r['gained'][0]:>+7.1f} ± {r['gained'][1]:<5.1f} {share:>24}")
    if "decision" in result:
        print(result["decision"])
    if args.out:
        with open(args.out, "w") as f:
            json.dump(result, f, indent=1)


if __name__ == "__main__":
    main()
