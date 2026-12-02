"""Hands a gate needs, by estimator, from the real gate matches' own reports.

Reads the arena reports of the Phase 8 gate, part 1 (six-max `six-lean-1` blueprints at
100bb, 11 matches, `runs/phase8/results/gate1/`) and of the Phase 7 gate (heads-up at 200bb,
search against the blueprint, the pilot and 30 matches of 2,000 deals, `runs/phase7/results/`),
and prints the sd of one hand for each estimator a report has (plain play, duplicate in real
chips, main, AIVAT), pooled over the matches, and the hands an edge of 3, 5, 10 and 20
bb/100 needs to sit at 2.5 SE. Standard library only.

    python docs/research/runs/variance/hands.py > docs/research/runs/variance/hands.md

The sd of one hand is the SE times the root of the hands played (every replay of a deal
counts: duplicate play pays for its replays). `plain_se` in a report is the SE plain play
would give over the same hands (real chips, each hand its own sample).
"""

import glob
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "..")
EFFECTS = (3, 5, 10, 20)
Z = 2.5


def phase8():
    out = []
    for path in sorted(glob.glob(os.path.join(RUNS, "phase8", "results", "gate1", "gate-*.json"))):
        d = json.load(open(path))
        if "line" not in d:
            continue
        rep = d["line"]["report"]
        lone = rep["config"]["lineup"][0]
        out.append((os.path.basename(path), rep, next(x for x in rep["results"] if x["index"] == lone)))
    return out


def phase7():
    out = []
    names = ["pilot.json"] + [f"{k}-{i:02d}.json" for k in ("match", "repeat") for i in range(1, 16)]
    for name in names:
        path = os.path.join(RUNS, "phase7", "results", name)
        if not os.path.exists(path):
            continue
        rep = json.load(open(path))
        out.append((name, rep, rep["results"][0]))
    return out


def pooled(matches):
    """sd of one hand per estimator, pooled over the matches (variance weighted by hands)."""
    keys = {
        "plain": lambda r: r["plain_se"],
        "duplicate": lambda r: r["actual_se"],
        "main": lambda r: r["se"],
        "aivat": lambda r: r["aivat"]["se"],
    }
    sd = {}
    hands = sum(rep["hands"] for _, rep, _ in matches)
    for k, f in keys.items():
        sd[k] = math.sqrt(sum(rep["hands"] * (f(r) ** 2 * rep["hands"]) for _, rep, r in matches) / hands)
    return sd, hands


def need(sd, effect):
    return (Z * sd / effect) ** 2


def main():
    print("# Hands for a 2.5 SE gate, from the gates' own reports\n")
    print("Written by `hands.py`. sd of one hand in bb/100 (the SE times the root of the hands")
    print("played, replays included), pooled over the matches; hands = (2.5 sd / edge) squared.\n")
    labels = {
        "plain": "Plain play (real chips)",
        "duplicate": "Duplicate, real chips",
        "main": "Main (duplicate, all-in equity)",
        "aivat": "AIVAT (duplicate)",
    }
    for title, matches in (
        ("Six-max, 100bb: the Phase 8 gate, part 1 (`six-lean-1` blueprints)", phase8()),
        ("Heads-up, 200bb: the Phase 7 gate (search against the blueprint)", phase7()),
    ):
        sd, hands = pooled(matches)
        print(f"## {title}\n")
        print(f"{len(matches)} matches, {hands:,} hands.\n")
        print("| Estimator | sd a hand | Hands, share of plain | Share of main | "
              + " | ".join(f"Hands at {e} bb/100" for e in EFFECTS) + " |")
        print("| --- | ---: | ---: | ---: | " + " | ".join("---:" for _ in EFFECTS) + " |")
        for k, label in labels.items():
            print(
                f"| {label} | {sd[k]:.0f} | {(sd[k] / sd['plain']) ** 2:.3f} | "
                f"{(sd[k] / sd['main']) ** 2:.3f} | "
                + " | ".join(f"{need(sd[k], e):,.0f}" for e in EFFECTS)
                + " |"
            )
        ratios = [(r["aivat"]["se"] / r["se"]) ** 2 for _, _, r in matches]
        print(f"\nAIVAT's hands over main's, match by match: {min(ratios):.3f} to {max(ratios):.3f}.\n")


if __name__ == "__main__":
    main()
