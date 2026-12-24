#!/usr/bin/env python3
"""Reads part 4's runs of `search lbr6`: `attack.py DIR` (several strategies, the same deals) and
`attack.py --strikes DIR PRICES` (the two-step attack). The deal is the unit; differences are paired.

DIR holds `NAME.json` and `NAME.csv` (`--out`, `--deal-rows`) as `runs/council/PLAN.md`, part 4, names them.
PRICES is a file with a line "KIND HANDS BIG_BLINDS SE" for each half of acting weak (`warm`).
"""
import csv
import json
import math
import sys
from pathlib import Path

DEALS = {"fcpa6": 100_000, "wide-t": 22_000}  # the exam's sizes


def deals(path, report):
    """Each deal's winnings in bb/100, all-in equity. The report's own figure must come out."""
    rows = {int(r["deal"]): float(r["all_in_equity"]) / int(r["hands"]) for r in csv.DictReader(open(path))}
    mean = sum(rows.values()) / len(rows)
    figure = report["all_in_equity"]["bb_per_100"]
    chips = 100.0  # chips a big blind; bb/100 hands and chips a hand are then the same number
    assert abs(mean * 100 / chips - figure) < 1e-3 * max(1, abs(figure)) + 1e-3, (path, mean, figure)
    return rows


def read(xs):
    n = len(xs)
    m = sum(xs) / n
    return m, math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1) / n)


def minus(a, b):
    """Deal by deal; the second may have more deals."""
    assert a.keys() <= b.keys()
    return [a[k] - b[k] for k in a]


def show(m, e):
    return f"{m:+8.2f} ± {e:5.2f}"


def main(folder):
    for settings, full in DEALS.items():
        first = None
        for name in ["random", "drawn", "council", "pure", "hundredth", "thousandth"]:
            path = Path(folder) / f"{settings}_{name}.json"
            if not path.exists():
                continue
            report = json.loads(path.read_text())
            rows = deals(path.with_suffix(".csv"), report)
            first = first or rows
            other = sum(rows[k] != first[k] for k in rows) / len(rows)
            hours = report["seconds"] * report["threads"] / 3600 / len(rows) * full
            print(f"{settings:7} {name:8} {len(rows)} deals {show(*read(list(rows.values())))}  minus the first {show(*read(minus(rows, first)))}  other result in {other:.1%} of deals  core hours for {full}: {hours:.1f}")
            for who in (report.get("council") or {}).values():
                for street in ["preflop", "flop", "turn", "river"]:
                    new = who.get(f"{street}_new", 0)
                    if new:
                        print(f"          {street:8} {new:6.0f} spots, {who[f'{street}_seconds'] / new:.3f} s each, {who.get(f'{street}_judged', 0):.0f} hands judged, the others hold {who.get(f'{street}_seldom', 0):.2%} of what we may hold")


def strikes(folder, prices):
    price = {}
    for line in open(prices):
        kind, hands, bb, se = line.split()
        price[kind, int(hands)] = (float(bb), float(se))
    load = lambda p: deals(p.with_suffix(".csv"), json.loads(p.read_text()))
    plain = load(Path(folder) / "plain.json")
    by = {}
    for path in Path(folder).glob("*_*_*.json"):
        kind, session, hands = path.stem.split("_")
        by.setdefault((kind, int(hands)), {})[int(session)] = minus(load(path), plain)
    print(f"the plain file: {show(*read(list(plain.values())))}")
    for hands in sorted({h for _, h in by}):
        every = []
        for kind in sorted({k for k, h in by if h == hands}):
            runs = list(by[kind, hands].values())
            # the sessions are struck at with the same deals: a deal's average over them is the unit
            gain = [sum(x) / len(x) for x in zip(*runs)]
            every.append((kind, gain))
            m, e = read(gain)
            left = 300 - hands or 300
            bb, se = price[kind, hands]
            worth = (bb + m * left / 100) / (hands + left) * 100
            error = math.hypot(se, e * left / 100) / (hands + left) * 100
            each = " ".join(f"{read(x)[0]:+.1f}" for x in runs)
            print(f"{hands:4} hands {kind:8} acting weak {bb:+7.1f} ± {se:4.1f} bb   the strike wins {show(m, e)} more ({each})   worth {show(worth, error)}")
        whole = [sum(x) / len(x) for x in zip(*(g for _, g in every))]
        print(f"{hands:4} hands, the three kinds: the strike wins {show(*read(whole))} more")


if __name__ == "__main__":
    strikes(*sys.argv[2:]) if sys.argv[1] == "--strikes" else main(sys.argv[1])
