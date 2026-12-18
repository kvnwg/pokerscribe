"""Reads the diagnosis's LBR6 readings once, as PREREG.md (section 4) fixes it.

    python analyze.py --raw DIR [--settings fcpa6|widet] [--json OUT] > OUT.txt

From the per-hand rows (`lbr6 --line-rows`, gzipped in --raw by readings.py): for every training
seed and stage, each arm's contribution in every cell (bb/100 over all hands, all-in equity, SE
over deals), the paired differences M - S, E - S and M - E by deal, the two seeds pooled (the
mean of the two, SE = sqrt(SE1^2 + SE2^2) / 2), the 64M minus 32M changes, and the rules of
section 4.2 at 64M. wide-T (seed 1 only) gets the same tables without the rules.
"""
from __future__ import annotations

import argparse
import json
import math
import os

import numpy as np
import pandas as pd

LINES = ["no-flop", "sb-limped", "limped", "limp-raised", "raised"]
POSITIONS = ["BTN", "SB", "BB", "UTG", "HJ", "CO"]
STAGES = [32, 64]
ARMS = ["S", "M", "E"]
PAIRS = [("M", "S"), ("E", "S"), ("M", "E")]
BIG_BLIND = 100.0  # chips; bb/100 = mean chips a hand * 100 / BIG_BLIND


def cells() -> dict:
    """Cell name -> a function of the rows frame giving the mask of the hands it takes."""
    c = {"total": lambda f: np.ones(len(f), bool)}
    groups = {"0": lambda p: p == 0, "2": lambda p: p == 2, "3": lambda p: p == 3,
              "4+": lambda p: p >= 4, "3+": lambda p: p >= 3}
    for g, test in groups.items():
        c[f"players {g}"] = (lambda t: lambda f: t(f["players"].values))(test)
    for line in LINES:
        c[f"line {line}"] = (lambda l: lambda f: f["line"].values == l)(line)
        for g in ("2", "3+"):
            c[f"line {line} & players {g}"] = (
                lambda l, t: lambda f: (f["line"].values == l) & t(f["players"].values))(line, groups[g])
    for pos in POSITIONS:
        c[f"position {pos}"] = (lambda p: lambda f: f["position"].values == p)(pos)
    for line in LINES:
        c[f"position BB & line {line}"] = (
            lambda l: lambda f: (f["position"].values == "BB") & (f["line"].values == l))(line)
    c["position BB & players 3+"] = lambda f: (f["position"].values == "BB") & (f["players"].values >= 3)
    return c


CELLS = cells()


def per_deal(path: str) -> tuple[dict, dict, int]:
    """Each cell's value by deal (chips a hand: the cell's chips over the deal's hands) and its
    hands, from one file's rows."""
    f = pd.read_csv(path)
    deals = f["deal"].values
    first = deals.min()
    idx = deals - first
    n = int(idx.max()) + 1
    hands = np.bincount(idx, minlength=n).astype(float)
    assert (hands > 0).all(), f"{path}: a deal without hands"
    x = f["all_in_equity"].values
    a6 = f["a6"].values
    vals, counts = {}, {}
    for name, mask_of in CELLS.items():
        m = mask_of(f)
        vals[name] = np.bincount(idx, weights=np.where(m, x, 0.0), minlength=n) / hands
        counts[name] = int(m.sum())
    # Reported beside the rules only: each position in A6, as the report's by_seat.
    for pos in POSITIONS:
        m = f["position"].values == pos
        vals[f"a6 position {pos}"] = np.bincount(idx, weights=np.where(m, a6, 0.0), minlength=n) / hands
        counts[f"a6 position {pos}"] = int(m.sum())
    return vals, counts, n


def figure(v: np.ndarray) -> list:
    """[bb/100, SE] of per-deal chips a hand."""
    scale = 100.0 / BIG_BLIND
    return [float(v.mean() * scale), float(v.std(ddof=1) / math.sqrt(len(v)) * scale)]


def pool(a: list, b: list) -> list:
    return [(a[0] + b[0]) / 2, math.sqrt(a[1] ** 2 + b[1] ** 2) / 2]


def z(f: list) -> float:
    return f[0] / f[1] if f[1] > 0 else float("nan")


def fmt(f: list) -> str:
    return f"{f[0]:+7.2f} ± {f[1]:4.2f}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    ap.add_argument("--settings", default="fcpa6")
    ap.add_argument("--json")
    a = ap.parse_args()
    base = os.path.join(a.raw, a.settings)
    seeds = [1, 2] if a.settings == "fcpa6" else [1]
    stages = STAGES if a.settings == "fcpa6" else [64]
    data = {}
    for s in seeds:
        for n in stages:
            for arm in ARMS:
                path = os.path.join(base, f"{arm}_{s}-{n}M.lines.csv.gz")
                if os.path.exists(path):
                    data[(s, n, arm)] = per_deal(path)
    out = {"settings": a.settings, "absolute": {}, "differences": {}, "pooled": {}, "change": {}}
    names = list(CELLS) + [f"a6 position {p}" for p in POSITIONS]
    for (s, n, arm), (vals, counts, nd) in sorted(data.items()):
        all_hands = sum(counts[f"position {p}"] for p in POSITIONS)
        out["absolute"][f"{arm}_{s}-{n}M"] = {
            c: {"figure": figure(vals[c]), "hands": counts[c],
                # bb/100 in the cell's own hands (the contribution scaled by all hands over the
                # cell's), for description only: the cells' pots differ in size between arms.
                "in_these": figure(vals[c] * all_hands / counts[c]) if counts[c] else None}
            for c in names} | {"deals": nd}
    for s in seeds:
        for n in stages:
            for x, y in PAIRS:
                if (s, n, x) in data and (s, n, y) in data:
                    vx, vy = data[(s, n, x)][0], data[(s, n, y)][0]
                    out["differences"][f"{x}-{y} seed {s} {n}M"] = {c: figure(vx[c] - vy[c]) for c in names}
    for n in stages:
        for x, y in PAIRS:
            keys = [f"{x}-{y} seed {s} {n}M" for s in seeds]
            if all(k in out["differences"] for k in keys):
                if len(keys) == 2:
                    d1, d2 = (out["differences"][k] for k in keys)
                    out["pooled"][f"{x}-{y} {n}M"] = {c: pool(d1[c], d2[c]) for c in names}
                else:
                    out["pooled"][f"{x}-{y} {n}M"] = out["differences"][keys[0]]
    # 64M minus 32M, paired by deal, for the rule figures (fcpa6 only).
    if len(stages) == 2:
        for x, y in PAIRS:
            per_seed = []
            for s in seeds:
                need = [(s, 64, x), (s, 64, y), (s, 32, x), (s, 32, y)]
                if all(k in data for k in need):
                    v = {k: data[k][0] for k in need}
                    per_seed.append({c: figure((v[need[0]][c] - v[need[1]][c]) - (v[need[2]][c] - v[need[3]][c]))
                                     for c in names})
            if len(per_seed) == 2:
                out["change"][f"{x}-{y}"] = {c: pool(per_seed[0][c], per_seed[1][c]) for c in names}
                out["change"][f"{x}-{y} by seed"] = per_seed

    # The rules (section 4.2), fcpa6 at 64M with both seeds.
    verdict = None
    if a.settings == "fcpa6" and all(f"{p[0]}-{p[1]} 64M" in out["pooled"] for p in PAIRS):
        P = out["pooled"]
        D = out["differences"]

        def both(pair: str, cell: str, sign: float) -> bool:
            return all(np.sign(D[f"{pair} seed {s} 64M"][cell][0]) == sign for s in seeds)

        X3M, X3E = P["M-S 64M"]["players 3+"], P["E-S 64M"]["players 3+"]
        D3 = P["M-E 64M"]["players 3+"]
        D3R = P["M-E 64M"]["line limp-raised & players 3+"]
        r = {
            "X3(M)": X3M, "X3(E)": X3E, "D3": D3, "D3R": D3R,
            "X3L(M)": P["M-S 64M"]["line limped & players 3+"],
            "X3R(M)": P["M-S 64M"]["line limp-raised & players 3+"],
            "X3L(E)": P["E-S 64M"]["line limped & players 3+"],
            "X3R(E)": P["E-S 64M"]["line limp-raised & players 3+"],
        }
        reproduced = z(X3M) >= 2.5 and both("M-S", "players 3+", 1.0)
        e_excess = z(X3E) >= 2.5 and both("E-S", "players 3+", 1.0)
        d3_pos = z(D3) >= 2.5 and both("M-E", "players 3+", 1.0)
        checks = {
            "reproduced (X3(M) z >= 2.5, both seeds positive)": reproduced,
            "X3(E) z >= 2.5, both seeds positive": e_excess,
            "D3 z >= 2.5, both seeds positive": d3_pos,
            "D3R >= 0.5 D3": D3R[0] >= 0.5 * D3[0],
            "X3(E) <= 0.5 X3(M)": X3E[0] <= 0.5 * X3M[0],
            "X3(E) >= 0.5 X3(M)": X3E[0] >= 0.5 * X3M[0],
            "D3 z >= 2.5 (sign of the seeds aside)": z(D3) >= 2.5,
        }
        if not reproduced:
            verdict = "inconclusive at this scale (not reproduced)"
        elif d3_pos and D3R[0] >= 0.5 * D3[0] and X3E[0] <= 0.5 * X3M[0]:
            verdict = "merging is the cause"
        # "D3 is not above 0 at z >= 2.5" (PREREG 4.2): z alone, whatever the seeds' signs.
        elif e_excess and X3E[0] >= 0.5 * X3M[0] and not z(D3) >= 2.5:
            verdict = "limping itself is the cause"
        elif e_excess and d3_pos:
            verdict = "both"
        else:
            verdict = "inconclusive"
        out["rules"] = {"figures": r, "z": {k: z(v) for k, v in r.items()}, "checks": checks,
                        "verdict": verdict,
                        "shares": {"X3L(M)/X3(M)": r["X3L(M)"][0] / X3M[0] if X3M[0] else None,
                                   "X3R(M)/X3(M)": r["X3R(M)"][0] / X3M[0] if X3M[0] else None,
                                   "X3L(E)/X3(E)": r["X3L(E)"][0] / X3E[0] if X3E[0] else None,
                                   "X3R(E)/X3(E)": r["X3R(E)"][0] / X3E[0] if X3E[0] else None}}

    # Text.
    print(f"LBR6-{a.settings} by preflop line, all-in equity, bb/100 over all hands (SE over deals)\n")
    show = ["total", "players 0", "players 2", "players 3", "players 4+", "players 3+"] + \
           [f"line {l}" for l in LINES] + \
           [f"line {l} & players 3+" for l in ("limped", "limp-raised", "raised")] + \
           [f"position {p}" for p in POSITIONS] + \
           [f"position BB & line {l}" for l in LINES] + ["position BB & players 3+"] + \
           [f"a6 position {p}" for p in POSITIONS]
    for n in stages:
        print(f"== {n}M ==")
        cols = [k for k in out["absolute"] if k.endswith(f"-{n}M")]
        print(f"{'cell':34s} " + " ".join(f"{k:>20s}" for k in cols))
        for c in show:
            print(f"{c:34s} " + " ".join(f"{fmt(out['absolute'][k][c]['figure']):>20s}" for k in cols))
        print(f"{'hands':34s} " + " ".join(f"{'':>20s}" for _ in cols))
        for c in ["players 2", "players 3+", "line sb-limped", "line limped", "line limp-raised",
                  "line raised", "line limped & players 3+", "line limp-raised & players 3+",
                  "line raised & players 3+"]:
            print(f"  {c:32s} " + " ".join(f"{out['absolute'][k][c]['hands']:>20d}" for k in cols))
        print(f"{'bb/100 in these hands':34s} " + " ".join(f"{'':>20s}" for _ in cols))
        for c in ["players 2", "players 3+", "line limped & players 3+", "line limp-raised & players 3+",
                  "line raised & players 3+", "position BB"]:
            print(f"  {c:32s} " + " ".join(
                f"{fmt(out['absolute'][k][c]['in_these']) if out['absolute'][k][c]['in_these'] else '':>20s}"
                for k in cols))
        print(f"{'A6 by seat, bb/100 in own hands':34s} " + " ".join(f"{'':>20s}" for _ in cols))
        for p in POSITIONS:
            c = f"a6 position {p}"
            print(f"  {p:32s} " + " ".join(f"{fmt(out['absolute'][k][c]['in_these']):>20s}" for k in cols))
        keys = [k for k in out["differences"] if k.endswith(f" {n}M")] + \
               ([k for k in out["pooled"] if k.endswith(f" {n}M")] if len(seeds) == 2 else [])
        print(f"\n{'difference':34s} " + " ".join(f"{k.replace(' seed ', ' s'):>20s}" for k in keys))
        for c in show:
            row = [out["differences"].get(k, out["pooled"].get(k)) for k in keys]
            print(f"{c:34s} " + " ".join(f"{fmt(r[c]):>20s}" for r in row))
        print()
    if out["change"]:
        print("== 64M minus 32M (pooled over seeds, paired by deal) ==")
        for pair in ("M-S", "E-S", "M-E"):
            ch = out["change"].get(pair)
            if ch:
                print(f"{pair}: players 3+ {fmt(ch['players 3+'])}; limped 3+ "
                      f"{fmt(ch['line limped & players 3+'])}; limp-raised 3+ "
                      f"{fmt(ch['line limp-raised & players 3+'])}; total {fmt(ch['total'])}")
        print()
    if "rules" in out:
        print("== The rules (PREREG.md, 4.2), 64M, pooled ==")
        for k, v in out["rules"]["figures"].items():
            print(f"{k:8s} {fmt(v)}  z {z(v):+.2f}")
        for k, v in out["rules"]["checks"].items():
            print(f"  {k}: {v}")
        for k, v in out["rules"]["shares"].items():
            print(f"  {k}: {v if v is None else round(v, 3)}")
        print(f"VERDICT: {out['rules']['verdict']}")
    if a.json:
        with open(a.json, "w") as f:
            json.dump(out, f, indent=1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
