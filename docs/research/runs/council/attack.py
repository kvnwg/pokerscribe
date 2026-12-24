#!/usr/bin/env python3
"""Reads part 4's runs of `search lbr6`: `attack.py DIR` (several strategies, the same deals) and
`attack.py --strikes DIR PRICES` (the two-step attack). `attack.py --short DIR` reads the same attack after 10 and 25 hands,
where each session has its own deals. The deal is the unit; differences are paired.

DIR holds `NAME.json` and `NAME.csv` (`--out`, `--deal-rows`) as `runs/council/PLAN.md`, part 4, names them.
PRICES is a file with a line "KIND HANDS BIG_BLINDS SE" for each half of acting weak (`warm`).
"""
import csv
import json
import math
import re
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
        for name in ["random", "drawn", "council", "with", "cap", "pure", "hundredth", "thousandth"]:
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


def worth(bb, se, gain, error, hands, session=300):
    """The attack over the whole session, in bb/100: what acting weak costs and what the strike wins more."""
    left = session - hands
    return (bb + gain * left / 100) / session * 100, math.hypot(se, error * left / 100) / session * 100


def short(folder):
    """DIR holds `warm.log` (the prices), `KIND_SESSION_HANDS`, and the plain file: `plain_KIND_SESSION`, or
    `plain_SESSION` where all kinds share a session's deals."""
    folder = Path(folder)
    price = {}
    for kind, hands, bb, se in re.findall(r"^([\w:]+) for (\d+) hands: (\S+) ± (\S+) big blinds", (folder / "warm.log").read_text(), re.M):
        price[kind.replace(":", ""), int(hands)] = (float(bb), float(se))
    load = lambda p: deals(p.with_suffix(".csv"), json.loads(p.read_text()))
    by = {}
    shared = any(folder.glob("plain_[0-9]*.json"))
    for path in sorted(folder.glob("[!p]*_*_*.json")):
        kind, session, hands = path.stem.split("_")
        plain = folder / (f"plain_{session}.json" if shared else f"plain_{kind}_{session}.json")
        by.setdefault((kind, int(hands)), []).extend(minus(load(path), load(plain)))
    for hands in sorted({h for _, h in by}):
        lines = []
        for kind in sorted({k for k, h in by if h == hands}):
            (bb, se), (m, e) = price[kind, hands], read(by[kind, hands])
            lines.append((bb, se, m, e, kind))
            print(f"{hands:3} hands {kind:8} {len(by[kind, hands])} deals  acting weak {bb:+6.1f} ± {se:4.1f} bb   the strike wins {show(m, e)} more   worth {show(*worth(bb, se, m, e, hands))}")
        weak = [k for k in ("amateur", "formula", "learned") if (k, hands) in by]
        lines, n = [x for x in lines if x[4] in weak], len(weak)
        if not weak:
            continue
        bb, m = (sum(x[k] for x in lines) / n for k in (0, 2))
        se, e = (math.sqrt(sum(x[k] ** 2 for x in lines)) / n for k in (1, 3))
        if shared:
            e = read([sum(x) / n for x in zip(*(by[k, hands] for k in weak))])[1]
        print(f"{hands:3} hands, the {n} weak kinds: acting weak {bb:+6.1f} ± {se:4.1f} bb   the strike wins {show(m, e)} more   worth {show(*worth(bb, se, m, e, hands))}")


if __name__ == "__main__":
    {"--strikes": strikes, "--short": short}[sys.argv[1]](*sys.argv[2:]) if sys.argv[1].startswith("--") else main(sys.argv[1])
