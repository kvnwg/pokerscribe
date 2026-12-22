"""Reads this lane's readings once, as PREREG.md (sections 4.1 and 4.2) fixes them.

    python analyze.py --raw DIR [--json results/analysis.json] [--lab results/lab_sd.json]
        > results/analysis.txt

From the rows readings.py kept in --raw: each reading's figure by cell (bb/100, all-in equity, SE
over deals), the paired differences of section 4.1 (Delta for e1, e2, fcpa-all, wide-T and ABR6;
C = e1 - e2; the off-diagonal cells of the matrix), wide-T pooled with the diagnosis's (M - S)
and the remedies' (L2 - S) by inverse variance, the rules A and B and the verdict for M_a and L2_a,
the proportions, R5's calibration (realized minus LBR6's estimate, by street, opponents and line)
and R6's population sum. --lab writes the SDs a deal, the third fcpa6 replicate and the measured
CPU seconds a deal that power.py takes.
"""
from __future__ import annotations

import argparse
import json
import math
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, *[".."] * 6))
RESULTS = os.path.join(HERE, "results")
FILES = ["S_a", "M_a", "L2_a"]
YS = ["M_a", "L2_a"]
DEALS = 100_000  # the matrix's deals (1,316,205), first deal 0
LINES = ["no-flop", "sb-limped", "limped", "limp-raised", "raised"]
# bb/100 = chips a hand * 100 / 100 (the big blind is 100 chips)
DIAGNOSIS_WIDET = os.path.join(REPO, "docs/research/runs/s1b/blueprint2/route_l/diagnosis/results/widet.json")
REMEDIES = os.path.join(REPO, "docs/research/runs/s1b/blueprint2/limp_remedies/results/analysis.json")


def cells() -> dict:
    c = {"total": lambda f: np.ones(len(f), bool),
         "players 0": lambda f: f["players"].values == 0,
         "players 2": lambda f: f["players"].values == 2,
         "players 3+": lambda f: f["players"].values >= 3}
    for line in LINES:
        c[f"line {line}"] = (lambda l: lambda f: f["line"].values == l)(line)
        c[f"line {line} & players 3+"] = (
            lambda l: lambda f: (f["line"].values == l) & (f["players"].values >= 3))(line)
    c["position BB"] = lambda f: f["position"].values == "BB"
    return c


CELLS = cells()


def per_deal_lines(path: str) -> tuple[dict, int, int]:
    f = pd.read_csv(path)
    idx = f["deal"].values - f["deal"].values.min()
    n = int(idx.max()) + 1
    hands = np.bincount(idx, minlength=n).astype(float)
    assert (hands > 0).all(), path
    x = f["all_in_equity"].values
    vals = {name: np.bincount(idx, weights=np.where(m(f), x, 0.0), minlength=n) / hands
            for name, m in CELLS.items()}
    return vals, n, int(f["deal"].values.min())


def per_deal_rows(path: str) -> np.ndarray:
    f = pd.read_csv(path)
    return (f["all_in_equity"] / f["hands"]).values


def fig(v: np.ndarray) -> list:
    return [float(v.mean()), float(v.std(ddof=1) / math.sqrt(len(v)))]


def z(f: list) -> float:
    return f[0] / f[1] if f[1] > 0 else float("nan")


def fmt(f: list | None) -> str:
    return "n/a" if f is None else f"{f[0]:+7.2f} ± {f[1]:5.2f} (z {z(f):+.2f})"


def inverse_variance(figs: list) -> list:
    if any(f[1] <= 0 for f in figs):  # an exact figure (identical files): it alone counts
        return list(next(f for f in figs if f[1] <= 0))
    w = [1 / f[1] ** 2 for f in figs]
    m = sum(wi * f[0] for wi, f in zip(w, figs)) / sum(w)
    return [m, math.sqrt(1 / sum(w))]


def load(raw: str, kind: str, name: str) -> dict | None:
    path = os.path.join(raw, kind, name + ".lines.csv.gz")
    if not os.path.exists(path):
        return None
    vals, n, first = per_deal_lines(path)
    return {"vals": vals, "deals": n, "first": first}


def diff(a: dict, b: dict) -> dict:
    """a - b by cell, paired by deal over the deals both played (the first ones)."""
    n = min(a["deals"], b["deals"])
    assert a["first"] == b["first"]
    return {c: fig(a["vals"][c][:n] - b["vals"][c][:n]) for c in CELLS}


def calibration(raw: str, name: str) -> dict | None:
    """R5: realized (all-in equity) minus LBR6's estimate of the action it took, in chips, by
    street, opponents in and line; SE clustered by deal. Also the sum a hand (bb/100)."""
    path = os.path.join(raw, "matrix", name + ".decisions.csv.gz")
    if not os.path.exists(path):
        return None
    f = pd.read_csv(path)
    f["r"] = f["realized_all_in_equity"] - f["chosen"]
    f["opp"] = np.where(f["opponents_in"] >= 2, "2+", "1")
    out = {"decisions": int(len(f))}

    def clustered(g: pd.DataFrame) -> list:
        s = g.groupby("deal")["r"].agg(["sum", "count"])
        m = s["sum"].sum() / s["count"].sum()
        k = len(s)
        if k < 2:
            return [float(m), float("nan"), int(s["count"].sum())]
        resid = s["sum"] - m * s["count"]
        se = math.sqrt((resid ** 2).sum() * k / (k - 1)) / s["count"].sum()
        return [float(m), float(se), int(s["count"].sum())]

    out["all"] = clustered(f)
    for keys in (["street"], ["street", "opp"], ["line", "opp"], ["action"], ["street", "action"]):
        for k, g in f.groupby(keys):
            k = k if isinstance(k, tuple) else (k,)
            out[" & ".join(f"{a} {b}" for a, b in zip(keys, k))] = clustered(g)
    # Per hand: the residuals' sum a deal over the deal's six hands (chips a hand = bb/100),
    # every deal of the reading counted (a deal with no local decision adds 0).
    per = f.groupby("deal")["r"].sum().reindex(range(DEALS), fill_value=0.0).values / 6.0
    out["sum a hand (bb/100)"] = fig(per)
    out["_per_deal"] = per
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    ap.add_argument("--json")
    ap.add_argument("--lab")
    ap.add_argument("--deals", type=int, default=100_000, help="the matrix's deals (a dry run's fewer)")
    ap.add_argument("--steps", default=os.path.join(RESULTS, "steps.jsonl"))
    a = ap.parse_args()
    global DEALS
    DEALS = a.deals
    out: dict = {}
    pr = print

    # ------------------------------------------------------------- the readings
    m = {(p, t): load(a.raw, "matrix", f"P{p}-{t}") for p in FILES for t in FILES}
    loc = {t: load(a.raw, "local", t) for t in FILES}
    wt = {t: load(a.raw, "widet", t) for t in FILES}
    ab, ab2 = {}, {}
    for t in FILES:
        p = os.path.join(a.raw, "abr6", t + ".deals.csv.gz")
        ab[t] = per_deal_rows(p) if os.path.exists(p) else None
        p = os.path.join(a.raw, "abr6", t + "-2.deals.csv.gz")  # the second seed (reported)
        ab2[t] = per_deal_rows(p) if os.path.exists(p) else None

    pr("# Limp review, item 4: the readings (bb/100, all-in equity, SE over deals)\n")
    pr("## W: each exploiter's winnings against each file\n")
    out["W"] = {}
    for (p, t), r in m.items():
        if r:
            out["W"][f"fcpa6 P={p} vs {t}"] = {c: fig(r["vals"][c]) for c in
                                               ("total", "players 3+", "line limped & players 3+")}
    for kind, d in (("fcpa-all", loc), ("wide-T", wt)):
        for t, r in d.items():
            if r:
                out["W"][f"{kind} vs {t}"] = {c: fig(r["vals"][c]) for c in
                                              ("total", "players 3+", "line limped & players 3+")}
    for t, v in ab.items():
        if v is not None:
            out["W"][f"ABR6 vs {t}"] = {"total": fig(v)}
    for t, v in ab2.items():
        if v is not None:
            out["W"][f"ABR6 seed 2 vs {t}"] = {"total": fig(v)}
    for k, v in out["W"].items():
        pr(f"- {k:24s} total {fmt(v['total'])}" + (
            f"; 3+ {fmt(v['players 3+'])}; limped 3+ {fmt(v['line limped & players 3+'])}"
            if "players 3+" in v else ""))

    pr("\n## Delta_e(Y) = W_e(Y) - W_e(S), paired by deal\n")
    out["Delta"] = {}
    base = m[("S_a", "S_a")]
    for y in YS:
        d = {}
        if base and m[("S_a", y)]:
            d["e1"] = diff(m[("S_a", y)], base)
        if base and m[(y, y)]:
            d["e2"] = diff(m[(y, y)], base)
        if m[("S_a", y)] and m[(y, y)]:
            d["C"] = diff(m[("S_a", y)], m[(y, y)])
        if loc["S_a"] and loc[y]:
            d["fcpa-all"] = diff(loc[y], loc["S_a"])
        if wt["S_a"] and wt[y]:
            d["wide-T"] = diff(wt[y], wt["S_a"])
        if ab["S_a"] is not None and ab[y] is not None:
            d["ABR6"] = {"total": fig(ab[y] - ab["S_a"])}
        if ab2["S_a"] is not None and ab2[y] is not None:  # reported; rule B uses the first seed
            d["ABR6 seed 2"] = {"total": fig(ab2[y] - ab2["S_a"])}
        out["Delta"][y] = d
        for e, v in d.items():
            line = f"- {y} {e:8s} total {fmt(v['total'])}"
            if "players 3+" in v:
                line += (f"; no flop {fmt(v['players 0'])}; 2 {fmt(v['players 2'])}; 3+ "
                         f"{fmt(v['players 3+'])}; limped 3+ {fmt(v['line limped & players 3+'])}")
            pr(line)

    pr("\n## The matrix's other cells: a limping preflop's winnings against each file\n")
    out["preflop"] = {}
    for p in YS:
        for t in FILES:
            if m[(p, t)] and m[("S_a", t)]:
                v = diff(m[(p, t)], m[("S_a", t)])
                out["preflop"][f"P={p} - P=S_a, vs {t}"] = v
                pr(f"- P={p} minus P=S_a, against {t}: total {fmt(v['total'])}; no flop "
                   f"{fmt(v['players 0'])}; 3+ {fmt(v['players 3+'])}")

    # wide-T pooled with the diagnosis's and the remedies' (independent trainings and deals)
    pr("\n## wide-T pooled (secondary, inverse variance)\n")
    out["wide-T pooled"] = {}
    earlier = {}
    try:
        dg = json.load(open(DIAGNOSIS_WIDET))["differences"]["M-S seed 1 64M"]
        earlier["M_a"] = {"total": dg["total"], "players 3+": dg["players 3+"]}
    except (OSError, KeyError):
        pass
    try:
        rm = json.load(open(REMEDIES))["widet_L2"]["minus_S"]
        earlier["L2_a"] = {"total": rm["total"], "players 3+": rm["players 3+"]}
    except (OSError, KeyError):
        pass
    for y in YS:
        mine = out["Delta"][y].get("wide-T")
        if mine and y in earlier:
            pooled = {c: inverse_variance([mine[c], earlier[y][c]]) for c in ("total", "players 3+")}
            out["wide-T pooled"][y] = {"this lane": {c: mine[c] for c in pooled},
                                       "earlier": earlier[y], "pooled": pooled}
            pr(f"- {y}: this lane total {fmt(mine['total'])}, 3+ {fmt(mine['players 3+'])}; earlier "
               f"total {fmt(earlier[y]['total'])}, 3+ {fmt(earlier[y]['players 3+'])}; pooled total "
               f"{fmt(pooled['total'])}, 3+ {fmt(pooled['players 3+'])}")

    # ------------------------------------------------------------- rules (section 4.2)
    pr("\n## Rules A and B, verdict (PREREG section 4.2)\n")
    out["rules"] = {}
    run = ["e1", "e2", "fcpa-all", "wide-T", "ABR6"]
    for y in YS:
        d = out["Delta"][y]
        pooled = out["wide-T pooled"].get(y, {}).get("pooled")
        a_parts = {"e1": d.get("e1") and z(d["e1"]["players 3+"]) >= 2.5 and d["e1"]["players 3+"][0] > 0,
                   "e2": d.get("e2") and z(d["e2"]["players 3+"]) >= 2.5 and d["e2"]["players 3+"][0] > 0,
                   "wide-T pooled": pooled is not None and z(pooled["players 3+"]) >= 2.0}
        A = all(bool(v) for v in a_parts.values())
        a_fails_e2_or_widet = not a_parts["e2"] or not a_parts["wide-T pooled"]
        zs = {e: z(d[e]["total"]) for e in run if e in d}
        B_holds = len(zs) > 0 and all(v >= 2.5 for v in zs.values())
        B_refuted = any(v <= -2.5 for v in zs.values())
        B = "holds" if B_holds else ("refuted" if B_refuted else "unresolved")
        if A and B == "holds":
            verdict = "real gap"
        elif a_fails_e2_or_widet and B == "refuted":
            verdict = "artefact"
        elif A and B in ("refuted", "unresolved"):
            verdict = "both"
        else:
            verdict = "unresolved"
        e1 = d.get("e1", {}).get("total")
        prop = {}
        if e1 and "C" in d:
            prop["C / Delta_e1"] = d["C"]["total"][0] / e1[0] if e1[0] else None
        if e1:
            prop["limped 3+ / Delta_e1"] = d["e1"]["line limped & players 3+"][0] / e1[0] if e1[0] else None
        out["rules"][y] = {"A parts": {k: bool(v) for k, v in a_parts.items()}, "A": A,
                           "B z": zs, "B": B, "verdict": verdict, "exploiters run": list(zs),
                           "proportions": prop}
        pr(f"- {y}: A {'holds' if A else 'fails'} ({', '.join(f'{k} {bool(v)}' for k, v in a_parts.items())}); "
           f"B {B} (z: {', '.join(f'{k} {v:+.2f}' for k, v in zs.items())}); verdict: {verdict}")
        for k, v in prop.items():
            pr(f"  - {k}: {v:.2f}" if v is not None else f"  - {k}: n/a")

    # e*: the highest mean W over the three files among the exploiters run
    means = {}
    for e, keys in (("e1", [f"fcpa6 P=S_a vs {t}" for t in FILES]),
                    ("e2", [f"fcpa6 P={t} vs {t}" for t in FILES]),
                    ("fcpa-all", [f"fcpa-all vs {t}" for t in FILES]),
                    ("wide-T", [f"wide-T vs {t}" for t in FILES]),
                    ("ABR6", [f"ABR6 vs {t}" for t in FILES])):
        if all(k in out["W"] for k in keys):
            means[e] = float(np.mean([out["W"][k]["total"][0] for k in keys]))
    if means:
        star = max(means, key=means.get)
        out["e*"] = {"means": means, "e*": star}
        pr(f"\n- e* (highest mean W over the three files): {star}; means "
           + ", ".join(f"{k} {v:+.1f}" for k, v in means.items()))
        for y in YS:
            d = out["Delta"][y]
            if star in d and "e1" in d and d["e1"]["total"][0]:
                r = d[star]["total"][0] / d["e1"]["total"][0]
                out["rules"][y]["proportions"]["Delta_e* / Delta_e1"] = r
                pr(f"  - {y}: Delta_e* / Delta_e1 = {r:.2f} (Delta_e* {fmt(d[star]['total'])})")

    # ------------------------------------------------------------- R5 calibration
    pr("\n## R5: realized minus LBR6's estimate (chips a decision, SE clustered by deal)\n")
    out["calibration"] = {}
    cal = {}
    for name in ("PS_a-S_a", "PS_a-M_a", "PS_a-L2_a", "PM_a-M_a", "PL2_a-L2_a"):
        c = calibration(a.raw, name)
        if c is None:
            continue
        cal[name] = c
        out["calibration"][name] = {k: v for k, v in c.items() if not k.startswith("_")}
        keys = ["all", "street preflop", "street flop", "street turn", "street river",
                "street flop & opp 1", "street flop & opp 2+", "line limped & opp 2+",
                "line raised & opp 1", "line limped & opp 1", "line raised & opp 2+"]
        pr(f"- {name}: {c['decisions']:,} decisions; sum a hand {fmt(c['sum a hand (bb/100)'])} bb/100")
        for k in keys:
            if k in c:
                v = c[k]
                pr(f"  - {k:24s} {v[0]:+8.1f} ± {v[1]:6.1f} chips ({v[2]:,} decisions)")
    for y, nm in (("M_a", "PS_a-M_a"), ("L2_a", "PS_a-L2_a")):
        if nm in cal and "PS_a-S_a" in cal:
            pa, pb = cal[nm]["_per_deal"], cal["PS_a-S_a"]["_per_deal"]
            n = min(len(pa), len(pb))
            f = fig(pa[:n] - pb[:n])
            out["calibration"][f"{y} - S, sum a hand"] = f
            pr(f"- {y} minus S, e1, the residuals' sum a hand: {fmt(f)} bb/100 (paired by deal)")

    # ------------------------------------------------------------- R6 population
    mix = {}
    for y in YS:
        r = [load(a.raw, "mix", f"{y}-at-{p}") for p in range(1, 6)]
        if all(r) and base:
            n = min(x["deals"] for x in r + [base])
            tot = sum(x["vals"]["total"][:n] - base["vals"]["total"][:n] for x in r)
            t3 = sum(x["vals"]["players 3+"][:n] - base["vals"]["players 3+"][:n] for x in r)
            mix[y] = {"D_mix total": fig(tot), "D_mix 3+": fig(t3),
                      "by place": [fig(x["vals"]["total"][:n] - base["vals"]["total"][:n]) for x in r]}
    if mix:
        pr("\n## R6: one Y at a time among four S (fcpa6, P = S_a)\n")
        out["mix"] = mix
        for y, v in mix.items():
            pr(f"- {y}: D_mix total {fmt(v['D_mix total'])}, 3+ {fmt(v['D_mix 3+'])}; e1's excess "
               f"{fmt(out['Delta'][y]['e1']['total'])}; by place "
               + ", ".join(f"{p + 1}: {f[0]:+.2f}" for p, f in enumerate(v["by place"])))

    # ------------------------------------------------------------- full scale, re-read
    # Route L's De readings reused A0's readings of R+ on the same deals (route_l configs:
    # fr and wr on 1,302,968 and 1,302,969), so L4096 - Mark 3's 4,096M = De(L) - De(M) exactly.
    # experiments.md, A0 and Route L: De fcpa6 +9.27 ± 3.38 (L) and +1.25 ± 2.84 (M); wide-T
    # +11.89 ± 8.64 (L) and +10.32 ± 6.59 (M).
    pr("\n## Full scale, re-read: L4096 minus Mark 3's 4,096M (no new run)\n")
    out["full scale"] = {}
    for e, (l, mm) in {"fcpa6": ((9.27, 3.38), (1.25, 2.84)),
                       "wide-T": ((11.89, 8.64), (10.32, 6.59))}.items():
        d = l[0] - mm[0]
        lo, hi, mid = abs(l[1] - mm[1]), l[1] + mm[1], math.hypot(l[1], mm[1])
        out["full scale"][e] = {"L - M": d, "SE low": lo, "SE high": hi, "SE independent": mid}
        pr(f"- {e}: L - M {d:+.2f}; SE between {lo:.2f} and {hi:.2f}, {mid:.2f} if independent "
           f"(z {d / mid:+.2f} at that SE)")

    # ------------------------------------------------------------- inputs for power.py
    if a.lab:
        lab = {"sd": {}, "replicates": {}, "cost": {}}
        for y, key in (("M_a", "M"), ("L2_a", "L2")):
            e1 = out["Delta"][y].get("e1")
            if e1:
                nd = m[("S_a", y)]["deals"]
                lab["sd"][f"fcpa6 lab {key} - S (e1)"] = {"sd": e1["total"][1] * math.sqrt(nd),
                                                         "what": f"{nd:,} deals, paired"}
                lab["replicates"][key] = e1["total"]
            w = out["Delta"][y].get("wide-T")
            if w:
                nd = wt[y]["deals"]
                lab["sd"][f"wide-t lab {key} - S"] = {"sd": w["total"][1] * math.sqrt(nd),
                                                     "what": f"{nd:,} deals, paired"}
        for t in FILES:
            r = m[("S_a", t)]
            if r:
                lab["sd"][f"fcpa6 lab W({t}) alone"] = {
                    "sd": fig(r["vals"]["total"])[1] * math.sqrt(r["deals"]), "what": "one reading"}
        steps = [json.loads(x) for x in open(a.steps)]
        cpu = {"fcpa6": [], "wide-t": []}
        for s in steps:
            if "cpu_seconds" not in s or s.get("exit") != 0:
                continue
            if s["step"].startswith("matrix "):
                cpu["fcpa6"].append(s["cpu_seconds"] / DEALS)
            if s["step"].startswith("widet "):
                cpu["wide-t"].append(s["cpu_seconds"] / 12_000)
        for k, v in cpu.items():
            if v:
                lab["cost"][k] = float(np.median(v))
        if lab["cost"]:
            lab["cost"]["source"] = ("this lane's readings' CPU seconds (fcpa6 with line and decision "
                                     "rows, wide-T); the remedies' strength reads")
        with open(a.lab, "w") as fh:
            json.dump(lab, fh, indent=1)
            fh.write("\n")
    if a.json:
        with open(a.json, "w") as fh:
            json.dump(out, fh, indent=1, default=float)
            fh.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
