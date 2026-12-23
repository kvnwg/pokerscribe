"""Which part of the menu carries the exploiter's edge (PREREG.md, section 9).

    python menu_split.py --rep 3=RAW3 [--rep 4=RAW4] [--deals 50000] [--out results/menu_split]

RAW is readings.py's --raw folder of a replicate: I3's fcpa6 rows (their first --deals deals) and
I5's fca6, menu6 and potbet6. All settings play S's preflop, so a hand has the same line and number of
players in all of them; that is checked. Writes OUT.json and OUT.txt. bb/100 is per 100 hands dealt to
LBR6, all-in equity, SE over deals; pooled is the mean of the replicates deal by deal.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from analyze import BIG_BLIND, Rows, figure, fmt, ratio, z  # noqa: E402

ARMS = ["S", "L2", "M"]
SETTINGS = ["fcpa6", "potbet6", "menu6", "fca6"]
CELLS = {
    "limped 3+": lambda r: (r.line == "limped") & (r.players >= 3),
    "all 3+": lambda r: r.players >= 3,
}
PARTS = {"first bet": ("potbet6", "menu6"), "raise": ("fcpa6", "potbet6"), "both": ("fcpa6", "menu6")}


def load(raw: str, deals: int) -> dict:
    """{(arm, setting): Rows}, every setting of an arm on the same hands."""
    out = {}
    for arm in ARMS:
        base = Rows(os.path.join(raw, "i3", f"{arm}-fcpa6.lines.csv.gz")).first(deals)
        out[arm, "fcpa6"] = base
        for setting in SETTINGS[1:]:
            r = Rows(os.path.join(raw, "i5", f"{arm}-{setting}.lines.csv.gz")).first(deals)
            same = (r.key() == base.key() and (r.line == base.line).all()
                    and (r.players == base.players).all() and r.hole == base.hole
                    and r.preflop == base.preflop)
            if not same:
                raise SystemExit(f"{raw} {arm} {setting}: not the hands of fcpa6")
            out[arm, setting] = r
    return out


def share(part: np.ndarray, total: np.ndarray) -> list:
    """[mean(part) / mean(total), SE] (delta method over deals)."""
    t = total.mean()
    q = part.mean() / t
    n = len(part)
    return [float(q), float((part - q * total).std(ddof=1) / math.sqrt(n) / abs(t))]


def split(per: dict, cell: str) -> dict:
    """The parts for M and L2, raw and over S, and for S raw (added after the reading, where S has
    such pots); per[(arm, setting, cell)] is chips a hand per deal."""
    out = {}
    for arm in ("M", "L2", "S"):
        out[arm] = {}
        for how in ("over S", "raw") if arm != "S" else ("raw",) if cell == "all 3+" else ():
            def v(setting):
                x = per[arm, setting, cell]
                return x - per["S", setting, cell] if how == "over S" else x
            d = {name: v(a) - v(b) for name, (a, b) in PARTS.items()}
            e = {name: figure(x) for name, x in d.items()}
            e["share of first bet"] = share(d["first bet"], d["both"])
            e["share of raise"] = share(d["raise"], d["both"])
            e["settings"] = {s: figure(v(s)) for s in SETTINGS}
            out[arm][how] = e
    return out


def verdict(e: dict) -> str:
    """The reading rule of section 9 on one arm's pooled `over S` entry."""
    said = []
    for name in ("first bet", "raise"):
        q = e[f"share of {name}"][0]
        shown = z(e[name]) >= 2.5
        if q >= 2 / 3:
            said.append(f"the {name} carries the edge" if shown else f"the {name} has the larger share, not shown")
        elif not shown:
            said.append(f"the {name} is not shown")
    return "; ".join(said) if said else "both"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rep", action="append", required=True, help="SEED=RAW")
    ap.add_argument("--deals", type=int, default=50_000)
    ap.add_argument("--out", default=os.path.join(HERE, "results", "menu_split"))
    a = ap.parse_args()
    res = {"deals": a.deals, "units": "bb/100 [figure, SE]; c in bb a reached hand", "replicates": {}}
    pers, sums = {}, {}
    for item in a.rep:
        rep, raw = item.split("=", 1)
        rows = load(raw, a.deals)
        per, sm = {}, {}
        for (arm, setting), r in rows.items():
            for cell, pick in CELLS.items():
                m = pick(r)
                per[arm, setting, cell] = r.per_deal(m)
                sm[arm, setting, cell] = (np.bincount(r.idx, weights=np.where(m, r.x, 0.0), minlength=r.n),
                                          np.bincount(r.idx, weights=m.astype(float), minlength=r.n), r.hands)
        pers[rep], sums[rep] = per, sm

    keys = list(next(iter(pers.values())))
    if len(pers) > 1:
        pers["pooled"] = {k: sum(p[k] for p in pers.values()) / len(pers) for k in keys}
        sums["pooled"] = {k: tuple(sum(s[k][i] for s in sums.values()) for i in range(3)) for k in keys}
    txt = []
    for rep in pers:
        e = {cell: {"split": split(pers[rep], cell), "side by side": {}} for cell in CELLS}
        for (arm, setting, cell) in keys:
            v, n, hands = sums[rep][arm, setting, cell]
            e[cell]["side by side"].setdefault(arm, {})[setting] = {
                "reached per 100": float(100 * n.sum() / hands.sum()),
                "c": ratio(v, n), "contribution": figure(pers[rep][arm, setting, cell])}
        res["replicates"][rep] = e
        for cell in CELLS:
            txt.append(f"REPLICATE {rep}, {cell} (bb/100, first {a.deals} deals)")
            for arm in ("M", "L2", "S"):
                for how, s in e[cell]["split"][arm].items():
                    txt.append(f"  {arm} {how}: first bet {fmt(s['first bet'])} (z {z(s['first bet']):+.1f}), raise "
                               f"{fmt(s['raise'])} (z {z(s['raise']):+.1f}), both {fmt(s['both'])}; share of the first "
                               f"bet {fmt(s['share of first bet'])}")
            for arm in ARMS:
                for setting in SETTINGS:
                    c = e[cell]["side by side"][arm][setting]
                    if c["reached per 100"] > 0:
                        txt.append(f"    {arm:2} {setting:7}: reached {c['reached per 100']:.2f} per 100, "
                                   f"{fmt(c['c'])} bb a hand, {fmt(c['contribution'])}")
    last = "pooled" if "pooled" in pers else list(pers)[-1]
    res["verdict"] = {arm: verdict(res["replicates"][last]["limped 3+"]["split"][arm]["over S"])
                      for arm in ("M", "L2")}
    txt.append(f"RULE ({last}, limped 3+, over S): " + "; ".join(f"{k}: {v}" for k, v in res["verdict"].items()))
    with open(a.out + ".json", "w") as f:
        json.dump(res, f, indent=1)
    with open(a.out + ".txt", "w") as f:
        f.write("\n".join(txt) + "\n")
    print("\n".join(txt))
    return 0


if __name__ == "__main__":
    assert BIG_BLIND == 100.0
    sys.exit(main())
