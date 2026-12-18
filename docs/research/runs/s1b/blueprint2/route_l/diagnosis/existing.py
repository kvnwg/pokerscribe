"""Re-reads the LBR6 reports already in the repository (PREREG.md, section 5), reported only.

    python existing.py [--json OUT] > OUT.txt

A1: the crossover's LBR6-wide-T (three trainings an arm, 6,000 deals on one seed for every file):
Vlm minus C at each rung, by players at the flop and by LBR6's position, the mean of the three
trainings' differences, SE from those three (2 degrees of freedom).
A2: Route L's free check's LBR6-fcpa6 at 1,024M (one training an arm, 20,000 deals, C's
preflop), Vlm minus C, unpaired (SE = sqrt(SE1^2 + SE2^2)).

Contributions are bb/100 over all hands, all-in equity (`by_players_at_flop`); positions are
`by_seat`, bb/100 in that seat's own hands (A6, as the report gives them).
"""
from __future__ import annotations

import argparse
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
XO = os.path.join(HERE, "..", "..", "crossover", "results")
FREE = os.path.join(HERE, "..", "free_check", "results", "readings")
RUNGS = [64, 256, 512, 1024, 2048]
POSITIONS = ["BTN", "SB", "BB", "UTG", "HJ", "CO"]


def cells(r: dict) -> dict:
    out = {"total": r["all_in_equity"]["bb_per_100"], "total a6": r["a6"]["bb_per_100"]}
    se = {"total": r["all_in_equity"]["se"], "total a6": r["a6"]["se"]}
    hands = {}
    three = 0.0
    three_var = 0.0  # unpaired within a file: the cells are not independent, so only for show
    for p in r["by_players_at_flop"]:
        k = f"players {p['players']}" if p["players"] < 4 else "players 4+"
        out[k] = out.get(k, 0.0) + p["contribution"]["bb_per_100"]
        se[k] = math.sqrt(se.get(k, 0.0) ** 2 + p["contribution"]["se"] ** 2)
        hands[k] = hands.get(k, 0) + p["hands"]
        if p["players"] >= 3:
            three += p["contribution"]["bb_per_100"]
            three_var += p["contribution"]["se"] ** 2
            hands["players 3+"] = hands.get("players 3+", 0) + p["hands"]
    out["players 3+"] = three
    se["players 3+"] = math.sqrt(three_var)
    for s in r["by_seat"]:
        out[f"seat {s['position']}"] = s["bb_per_100"]
        se[f"seat {s['position']}"] = s["se"]
    return {"value": out, "se": se, "hands": hands}


NAMES = ["total", "total a6", "players 0", "players 2", "players 3", "players 4+", "players 3+"] + \
        [f"seat {p}" for p in POSITIONS]


def a1() -> dict:
    out = {}
    for n in RUNGS:
        diffs = {k: [] for k in NAMES}
        hands = {"C": {}, "Vlm": {}}
        ok = True
        for t in "abc":
            files = {arm: os.path.join(XO, f"{arm}_{t}", f"E-{n}000000.json") for arm in ("C", "Vlm")}
            if not all(os.path.exists(f) for f in files.values()):
                ok = False
                break
            c = {arm: cells(json.load(open(f))) for arm, f in files.items()}
            for k in NAMES:
                diffs[k].append(c["Vlm"]["value"].get(k, 0.0) - c["C"]["value"].get(k, 0.0))
            for arm in ("C", "Vlm"):
                for k, h in c[arm]["hands"].items():
                    hands[arm][k] = hands[arm].get(k, 0) + h
        if not ok:
            continue
        row = {}
        for k, d in diffs.items():
            m = sum(d) / 3
            sd = math.sqrt(sum((x - m) ** 2 for x in d) / 2)
            row[k] = {"mean": m, "se": sd / math.sqrt(3), "each": d}
        out[f"{n}M"] = {"Vlm-C": row, "hands (3 files)": hands}
    return out


def a2() -> dict:
    f = {arm: os.path.join(FREE, f"E-{arm}.json") for arm in ("C", "Vlm")}
    if not all(os.path.exists(x) for x in f.values()):
        return {}
    c = {arm: cells(json.load(open(x))) for arm, x in f.items()}
    row = {}
    for k in NAMES:
        v = c["Vlm"]["value"].get(k, 0.0) - c["C"]["value"].get(k, 0.0)
        s = math.sqrt(c["Vlm"]["se"].get(k, 0.0) ** 2 + c["C"]["se"].get(k, 0.0) ** 2)
        row[k] = {"mean": v, "se": s}
    return {"1024M": {"Vlm-C": row, "C": c["C"], "Vlm": c["Vlm"]}}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    a = ap.parse_args()
    out = {"A1 crossover wide-T": a1(), "A2 free check fcpa6": a2()}
    print("A1: crossover LBR6-wide-T, Vlm minus C, mean of the three trainings' differences "
          "(SE from the three)\n")
    rungs = list(out["A1 crossover wide-T"])
    print(f"{'cell':12s} " + " ".join(f"{r:>18s}" for r in rungs))
    for k in NAMES:
        print(f"{k:12s} " + " ".join(
            f"{out['A1 crossover wide-T'][r]['Vlm-C'][k]['mean']:+8.2f} ± {out['A1 crossover wide-T'][r]['Vlm-C'][k]['se']:5.2f}"
            for r in rungs))
    print(f"{'3+ hands C':12s} " + " ".join(
        f"{out['A1 crossover wide-T'][r]['hands (3 files)']['C'].get('players 3+', 0):>18d}" for r in rungs))
    print(f"{'3+ hands Vlm':12s} " + " ".join(
        f"{out['A1 crossover wide-T'][r]['hands (3 files)']['Vlm'].get('players 3+', 0):>18d}" for r in rungs))
    if out["A2 free check fcpa6"]:
        r = out["A2 free check fcpa6"]["1024M"]
        print("\nA2: Route L free check LBR6-fcpa6, 1,024M, Vlm minus C (unpaired)\n")
        for k in NAMES:
            print(f"{k:12s} C {r['C']['value'].get(k, 0):+8.2f}  Vlm {r['Vlm']['value'].get(k, 0):+8.2f}  "
                  f"Vlm-C {r['Vlm-C'][k]['mean']:+8.2f} ± {r['Vlm-C'][k]['se']:5.2f}")
        print(f"3+ hands: C {r['C']['hands'].get('players 3+', 0)}, Vlm {r['Vlm']['hands'].get('players 3+', 0)}")
    if a.json:
        with open(a.json, "w") as f:
            json.dump(out, f, indent=1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
