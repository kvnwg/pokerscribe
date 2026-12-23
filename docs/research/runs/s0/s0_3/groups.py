#!/usr/bin/env python3
"""S0.3: the decision rule by stratum group, from `bank errors --summary --json` (PREREG.md, 8).

    python3 groups.py summary-stage1.json > groups-stage1.md

Each group's bb/100 adds its strata's (SEs in quadrature, strata sampled apart), as
`bank::errors::totals` does for all of them. An error **dominates** a group where its total
exceeds each other's by more than 2 SE of the paired difference; otherwise the errors within
2 SE of the leader are **not separated**. Primary reading: Route L's translation rule; Mark 3's
beside it.
"""

import json
import math
import sys

ERRORS = ["bucket", "menu", "translation-route-l", "translation-mark3"]
NAMES = {
    "bucket": "card buckets",
    "menu": "bet menu",
    "translation-route-l": "translation (Route L's rule)",
    "translation-mark3": "translation (Mark 3's rule)",
}


def groups_of(stratum):
    street, rest = stratum[0], stratum[1:]
    players, pot, status = rest.split("-")
    street = {"t": "turn", "r": "river"}[street]
    return [
        "all",
        street,
        f"{players} players",
        f"{street}, {players} players",
        pot,
        f"facing a bet off the menu ({status})" if status == "off" else "on the menu (on)",
    ]


def add(acc, m):
    acc["n"] += m["n"]
    acc["mean"] += m["mean"]
    acc["se"] = math.hypot(acc["se"], m["se"])


def new():
    return {"n": 0, "mean": 0.0, "se": 0.0}


def diff(pairs, a, b):
    """a minus b, from the summary's paired comparisons (`errors::PAIRS`)."""
    if f"{a} - {b}" in pairs:
        return pairs[f"{a} - {b}"]
    if f"{b} - {a}" in pairs:
        d = pairs[f"{b} - {a}"]
        return {"n": d["n"], "mean": -d["mean"], "se": d["se"]}
    return None


def verdict(errors, pairs, rule):
    names = ["bucket", "menu", rule]
    have = [e for e in names if e in errors]
    if not have:
        return "nothing measured"
    lead = max(have, key=lambda e: errors[e]["mean"])
    close = []
    for other in have:
        if other == lead:
            continue
        d = diff(pairs, lead, other)
        if d is None or d["mean"] <= 2 * d["se"]:
            close.append(other)
    if not close:
        return f"**{NAMES[lead]} dominates**"
    return "not separated: " + ", ".join(NAMES[e] for e in [lead] + close)


def fmt(m, digits=2):
    return f"{m['mean']:.{digits}f} ± {m['se']:.{digits}f}"


def main(path):
    summary = json.load(open(path))
    order, errors, pairs, spots = [], {}, {}, {}
    for s in summary["strata"]:
        for g in groups_of(s["stratum"]):
            if g not in errors:
                order.append(g)
                errors[g], pairs[g], spots[g] = {}, {}, 0
            spots[g] += s["spots"]
            for name, e in s["errors"].items():
                if e.get("bb_per_100") is not None:
                    add(errors[g].setdefault(name, new()), e["bb_per_100"])
            for name, d in s.get("pairs_per_100", {}).items():
                add(pairs[g].setdefault(name, new()), d)
    rank = ["all", "turn", "river", "2 players", "3 players", "turn, 2 players",
            "river, 2 players", "river, 3 players", "limped", "raised", "3bet",
            "on the menu (on)", "facing a bet off the menu (off)"]
    order.sort(key=lambda g: rank.index(g) if g in rank else len(rank))
    print("| Group | Spots | Card buckets | Bet menu | Translation, Route L | Translation, Mark 3 "
          "| Reading (Route L's rule) | Reading (Mark 3's rule) |")
    print("| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |")
    for g in order:
        cells = [fmt(errors[g][e]) if e in errors[g] else "" for e in ERRORS]
        print(f"| {g} | {spots[g]} | " + " | ".join(cells)
              + f" | {verdict(errors[g], pairs[g], 'translation-route-l')}"
              + f" | {verdict(errors[g], pairs[g], 'translation-mark3')} |")
    print()
    print("Paired differences, bb/100 (mean ± SE):")
    print()
    print("| Group | " + " | ".join(n for n in pairs["all"]) + " |")
    print("| --- | " + " | ".join("---:" for _ in pairs["all"]) + " |")
    for g in order:
        print(f"| {g} | " + " | ".join(fmt(pairs[g][n]) if n in pairs[g] else ""
                                      for n in pairs["all"]) + " |")


if __name__ == "__main__":
    main(sys.argv[1])
