"""Reads the remedies' results once, as PREREG.md (sections 4 and 5) fixes it.

    python analyze.py --raw DIR --lab-raw DIR [--json OUT] > OUT.txt

- **Tables** (4.1). T(Y) is each comparison's pooled "replayed 6" figure, from
  results/tables/. T(Y) - T(M) is taken deck by deck from the two comparisons' per-hand values
  in --raw/tables/ (the same decks and the same S), with the SE over decks (compare.summary),
  then the mean of the seven tables.
- **LBR6-fcpa6** (4.2), from the per-hand rows:
  - S, M and E are the diagnosis's (--lab-raw/fcpa6/);
  - F, L2, L1 and M_nl are this folder's (--raw/fcpa6/).
  - De(Y) is Y minus S of the same seed by deal, and D3(Y) = Y minus M in hands with three or
    more at the flop.
- **wide-T** against M_nl_1 (4.3) and the search arm on its first N deals (4.5): the same
  figures, reported.
- **Pooling**: the two seeds pooled as the mean, with SE sqrt(SE1^2 + SE2^2) / 2.
- **Rules**: R1 and R2 of section 5.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, *[".."] * 6))
_spec = importlib.util.spec_from_file_location(
    "diagnosis_analyze", os.path.join(HERE, "..", "route_l", "diagnosis", "analyze.py"))
diag = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(diag)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tools"))

RESULTS = os.path.join(HERE, "results")
SEEDS = [1, 2]
TABLE_ARMS = ["M", "E", "F", "L2", "L1", "M_nl"]
REMEDIES = ["F", "L2", "L1", "M_nl"]
LBR_ARMS = ["M", "E", "F", "L2", "L1", "M_nl"]
LAB = ("S", "M", "E")
# The cells reported (the diagnosis's names).
SHOW = ["total", "players 0", "players 2", "players 3+", "line sb-limped", "line limped",
        "line limp-raised", "line raised", "line limped & players 3+", "line limp-raised & players 3+",
        "line raised & players 3+", "position BB", "position BB & line limped", "position BB & players 3+"]
SIZE = {"S": 1.00, "M": 2.49, "E": 7.32, "F": 2.16, "L2": 1.05, "L1": 1.03, "M_nl": 2.49}

pool, z, fmt, figure = diag.pool, diag.z, diag.fmt, diag.figure


def both(per_seed: list, pooled: list) -> bool:
    """Each seed's figure has the pooled figure's sign."""
    return all((f[0] > 0) == (pooled[0] > 0) for f in per_seed)


# ---- the tables -------------------------------------------------------------------------------

def table_figures(raw: str) -> dict:
    import compare  # noqa: E402 (needs the repository's tools on the path)
    out = {"T": {}, "T_minus_M": {}, "by_table": {}, "class_A": {}, "own_limps": {}}
    full = {}
    for arm in TABLE_ARMS:
        for s in SEEDS:
            path = os.path.join(RESULTS, "tables", f"{arm}_{s}.json")
            if not os.path.exists(path):
                continue
            d = json.load(open(path))
            out["T"].setdefault(arm, {})[s] = list(d["pooled"]["replayed6"])
            out["by_table"].setdefault(arm, {})[s] = {t: list(r["replayed6"]) for t, r in d["tables"].items()}
            out["class_A"].setdefault(arm, {})[s] = {
                "share": float(np.mean([r["classes"]["A"]["share"] for r in d["tables"].values()])),
                "contribution": list(d["pooled"]["classes"]["A"])}
            out["own_limps"].setdefault(arm, {})[s] = {
                k: sum(r["own_limps"][k] or 0 for r in d["tables"].values()) for k in ("base", "other")}
            fp = os.path.join(raw, "tables", f"{arm}_{s}.json")
            if os.path.exists(fp):
                full[(arm, s)] = json.load(open(fp))["tables"]
    for arm in TABLE_ARMS:
        if arm == "M":
            continue
        for s in SEEDS:
            if (arm, s) not in full or ("M", s) not in full:
                continue
            figs = []
            for table, row in full[(arm, s)].items():
                m = full[("M", s)][table]["per_hand"]
                y = row["per_hand"]
                assert y["decks"] == m["decks"], f"{arm}_{s} {table}: the decks differ from M's"
                diff = [a - b for a, b in zip(y["resampled"], m["resampled"])]
                units = [(table, d) for d in y["decks"]]
                figs.append(list(compare.summary(diff, units)))
            k = len(figs)
            out["T_minus_M"].setdefault(arm, {})[s] = [sum(f[0] for f in figs) / k,
                                                      math.sqrt(sum(f[1] ** 2 for f in figs)) / k]
    for key in ("T", "T_minus_M"):
        for arm, per in out[key].items():
            if all(s in per for s in SEEDS):
                per["pooled"] = pool(per[1], per[2])
    return out


# ---- LBR6 ------------------------------------------------------------------------------------

def rows(raw: str, lab_raw: str, settings: str, arm: str, seed: int) -> str:
    base = lab_raw if arm in LAB else raw
    return os.path.join(base, settings, f"{arm}_{seed}-64M.lines.csv.gz")


def deal_values(path: str, deals: int | None = None) -> dict:
    vals, _, n = diag.per_deal(path)
    if deals is not None:
        assert n >= deals, (path, n, deals)
        vals = {k: v[:deals] for k, v in vals.items()}
    return vals


def lbr_figures(raw: str, lab_raw: str) -> dict:
    out = {"De": {}, "minus_M": {}, "absolute": {}}
    for s in SEEDS:
        v = {arm: deal_values(rows(raw, lab_raw, "fcpa6", arm, s))
             for arm in ["S", *LBR_ARMS] if os.path.exists(rows(raw, lab_raw, "fcpa6", arm, s))}
        for arm, vals in v.items():
            out["absolute"].setdefault(arm, {})[s] = {c: figure(vals[c]) for c in SHOW}
            if arm == "S":
                continue
            out["De"].setdefault(arm, {})[s] = {c: figure(vals[c] - v["S"][c]) for c in SHOW}
            if arm != "M":
                out["minus_M"].setdefault(arm, {})[s] = {c: figure(vals[c] - v["M"][c]) for c in SHOW}
    for key in ("De", "minus_M"):
        for arm, per in out[key].items():
            if all(s in per for s in SEEDS):
                per["pooled"] = {c: pool(per[1][c], per[2][c]) for c in SHOW}
    return out


def seat_split(raw: str, lab_raw: str) -> dict:
    """Added after F_1's figure, not pre-registered (README says so): LBR6-fcpa6's winnings in
    unraised limped pots with three or more players at the flop, by LBR6's seat, for every arm.
    S has no such hands (only its small blind limps), so each figure is also Y minus S there.
    The contribution is bb/100 over all hands, by deal; bb a hand is the cell's chips over its
    own hands."""
    import pandas as pd
    out = {}
    for arm in ["M", "E", "F", "L2", "L1", "M_nl"]:
        for s in SEEDS:
            path = rows(raw, lab_raw, "fcpa6", arm, s)
            if not os.path.exists(path):
                continue
            f = pd.read_csv(path)
            idx = f["deal"].values - f["deal"].values.min()
            n = int(idx.max()) + 1
            hands = np.bincount(idx, minlength=n).astype(float)
            x = f["all_in_equity"].values
            cell = (f["line"].values == "limped") & (f["players"].values >= 3)
            per = {}
            for pos in diag.POSITIONS:
                m = cell & (f["position"].values == pos)
                v = np.bincount(idx, weights=np.where(m, x, 0.0), minlength=n) / hands
                k = int(m.sum())
                per[pos] = {"hands": k, "contribution": figure(v),
                            "bb_a_hand": float(x[m].sum() / k / diag.BIG_BLIND) if k else None}
            out.setdefault(arm, {})[s] = per
    return out


def single_figures(raw: str, lab_raw: str, settings: str, arm_path: str, deals: int | None) -> dict:
    """One file against S_1 and M_1 of the diagnosis on the same deals (wide-T, the search arm)."""
    y = deal_values(arm_path, deals)
    s = deal_values(rows(raw, lab_raw, settings, "S", 1), deals)
    m = deal_values(rows(raw, lab_raw, settings, "M", 1), deals)
    return {"deals": len(y["total"]),
            "absolute": {c: figure(y[c]) for c in SHOW},
            "minus_S": {c: figure(y[c] - s[c]) for c in SHOW},
            "minus_M": {c: figure(y[c] - m[c]) for c in SHOW},
            "M_minus_S": {c: figure(m[c] - s[c]) for c in SHOW}}


# ---- the rules -------------------------------------------------------------------------------

def rules(t: dict, l: dict) -> dict:
    out = {}
    tm = t["T"].get("M", {})
    if "pooled" in tm:
        p = tm["pooled"]
        out["R1 M beats S"] = bool(z(p) >= 2.5 and both([tm[1], tm[2]], p))
    te = t["T"].get("E", {})
    if "pooled" in te:
        p = te["pooled"]
        out["R1 E beats S (reported)"] = bool(z(p) >= 2.5 and both([te[1], te[2]], p))
    x3m = l["De"].get("M", {}).get("pooled", {}).get("players 3+")
    for arm in REMEDIES:
        r = {}
        de = l["De"].get(arm, {}).get("pooled")
        d3 = l["minus_M"].get(arm, {}).get("pooled")
        ty = t["T"].get(arm, {})
        tym = t["T_minus_M"].get(arm, {}).get("pooled")
        if de and d3 and x3m:
            r["X3(Y) <= 0.5 X3(M)"] = bool(de["players 3+"][0] <= 0.5 * x3m[0])
            r["D3(Y) < 0 at z <= -2.5"] = bool(z(d3["players 3+"]) <= -2.5)
            r["removes the excess"] = r["X3(Y) <= 0.5 X3(M)"] and r["D3(Y) < 0 at z <= -2.5"]
        if tym:
            r["keeps M's strength (z of T(Y) - T(M) > -2)"] = bool(z(tym) > -2)
        if "pooled" in ty:
            r["beats S"] = bool(z(ty["pooled"]) >= 2.5 and both([ty[1], ty[2]], ty["pooled"]))
        if all(k in r for k in ("removes the excess", "keeps M's strength (z of T(Y) - T(M) > -2)", "beats S")) \
                and "R1 M beats S" in out:
            r["answers the question"] = bool(r["removes the excess"] and r["keeps M's strength (z of T(Y) - T(M) > -2)"]
                                             and (r["beats S"] or not out["R1 M beats S"]))
        out[arm] = r
    return out


# ---- the report ------------------------------------------------------------------------------

def show(per: dict, label: str) -> str:
    cols = [fmt(per[s]) if s in per else " " * 14 for s in SEEDS]
    p = per.get("pooled")
    pooled = f"{fmt(p)}  z {z(p):+6.2f}" if p else ""
    return f"  {label:28s} s1 {cols[0]}   s2 {cols[1]}   pooled {pooled}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    ap.add_argument("--lab-raw", required=True)
    ap.add_argument("--json")
    a = ap.parse_args()
    t = table_figures(a.raw)
    l = lbr_figures(a.raw, a.lab_raw)
    out = {"tables": t, "fcpa6": l}
    print("== The seven tuning tables: T(Y) = Y minus S, bb/100, replayed 6 times ==")
    for arm in TABLE_ARMS:
        if arm in t["T"]:
            print(show(t["T"][arm], f"T({arm})  [size {SIZE[arm]:.2f}]"))
    print("\n== T(Y) - T(M), deck by deck ==")
    for arm in TABLE_ARMS:
        if arm in t["T_minus_M"]:
            print(show(t["T_minus_M"][arm], f"T({arm}) - T(M)"))
    print("\n== By table (seed 1 / seed 2) ==")
    for arm in TABLE_ARMS:
        if arm in t["by_table"]:
            per = t["by_table"][arm]
            names = list(next(iter(per.values())).keys())
            cells = "  ".join(f"{n} " + "/".join(f"{per[s][n][0]:+.1f}" for s in SEEDS if s in per) for n in names)
            print(f"  {arm:5s} {cells}")
    print("\n== Class A (a bot limped before the agent's first action): share and Y - S there; own limps ==")
    for arm in TABLE_ARMS:
        if arm in t["class_A"]:
            for s, c in t["class_A"][arm].items():
                ol = t["own_limps"][arm][s]
                print(f"  {arm}_{s}: share {100 * c['share']:.1f}%, A {fmt(c['contribution'])}, "
                      f"own limps S {ol['base']}, {arm} {ol['other']}")
    print("\n== LBR6-fcpa6: De(Y) = LBR6 against Y minus against S, bb/100 over all hands, paired by deal ==")
    for arm in LBR_ARMS:
        if arm in l["De"]:
            print(f" {arm}  [size {SIZE[arm]:.2f}]")
            for c in SHOW:
                print(show({k: v[c] for k, v in l["De"][arm].items()}, c))
    print("\n== LBR6-fcpa6: Y minus M (D3(Y) is the 3+ row) ==")
    for arm in LBR_ARMS:
        if arm in l["minus_M"]:
            print(f" {arm}")
            for c in SHOW:
                print(show({k: v[c] for k, v in l["minus_M"][arm].items()}, c))
    wt = os.path.join(a.raw, "widet", "M_nl_1-64M.lines.csv.gz")
    if os.path.exists(wt):
        w = single_figures(a.raw, a.lab_raw, "widet", wt, None)
        out["widet_M_nl"] = w
        print(f"\n== LBR6-wide-T against M_nl_1, {w['deals']} deals (reported) ==")
        for c in SHOW:
            print(f"  {c:28s} M_nl-S {fmt(w['minus_S'][c])}   M_nl-M {fmt(w['minus_M'][c])}   "
                  f"M-S {fmt(w['M_minus_S'][c])}")
    wt = os.path.join(a.raw, "widet", "L2_1-64M.lines.csv.gz")
    if os.path.exists(wt):
        w = single_figures(a.raw, a.lab_raw, "widet", wt, None)
        out["widet_L2"] = w
        print(f"\n== Added after L2's fcpa6 figures, not pre-registered: LBR6-wide-T against L2_1, "
              f"{w['deals']} deals ==")
        for c in SHOW:
            print(f"  {c:28s} L2-S {fmt(w['minus_S'][c])}   L2-M {fmt(w['minus_M'][c])}   "
                  f"M-S {fmt(w['M_minus_S'][c])}")
    run = os.path.join(RESULTS, "search", "run.json")
    if os.path.exists(run):
        rr = json.load(open(run))
        out["search"] = {"run": rr}
        if rr.get("run"):
            sf = single_figures(a.raw, a.lab_raw, "fcpa6", os.path.join(a.raw, "search", "Ms_1-64M.lines.csv.gz"),
                                rr["deals"])
            out["search"].update(sf)
            print(f"\n== The search arm Ms against M_1, its first {sf['deals']} deals (reported) ==")
            for c in SHOW:
                print(f"  {c:28s} Ms-S {fmt(sf['minus_S'][c])}   Ms-M {fmt(sf['minus_M'][c])}   "
                      f"M-S {fmt(sf['M_minus_S'][c])}")
        else:
            print(f"\n== The search arm: not run ({rr.get('why')}) ==")
    sp = seat_split(a.raw, a.lab_raw)
    out["seat_split"] = sp
    print("\n== Added after F_1's figure, not pre-registered: LBR6-fcpa6 in limped pots with 3+ at "
          "the flop, by LBR6's seat ==")
    print("   (hands; contribution in bb/100 over all hands; bb a hand in those hands. S has none.)")
    for arm, per in sp.items():
        for s, cells in per.items():
            text = "  ".join(f"{p} {c['hands']:5d} {c['contribution'][0]:+6.2f}"
                             + (f" ({c['bb_a_hand']:+5.1f})" if c["bb_a_hand"] is not None else "        ")
                             for p, c in cells.items())
            print(f"  {arm}_{s:<3} {text}")
    r = rules(t, l)
    out["rules"] = r
    print("\n== The readings (PREREG.md, section 5) ==")
    for k, v in r.items():
        if isinstance(v, dict):
            print(f"  {k}: " + "; ".join(f"{kk}: {vv}" for kk, vv in v.items()))
        else:
            print(f"  {k}: {v}")
    if a.json:
        json.dump(out, open(a.json, "w"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
