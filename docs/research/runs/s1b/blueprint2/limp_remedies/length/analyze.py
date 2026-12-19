"""The training-length addendum's reading, as ../PREREG_LENGTH.md fixes it (sections 8 and 9).

    python analyze.py --figures K --raw DIR            # seed K's figures from its local rows
    python analyze.py --raw DIR [--json OUT] > OUT.txt  # the reading, pooled over seeds
    python analyze.py --selftest

- **Tab** (8.1): from limp_tables.py's per-hand values (--raw/tables/), each figure a linear
  combination of an arm's per-deck sums: a level (M or L2 against S at a rung, or L2 - M deck by
  deck), a change between rungs, or a least-squares slope on log2 of the rung. Pooled over the
  seven tables as limp_tables.py pools them (the mean of the tables, each deck one unit); the
  level is checked against limp_tables.py's own pooled figure.
- **F** (8.3): from LBR6-fcpa6's per-hand rows (--raw/fcpa6/), by the diagnosis's per_deal and
  cells (all-in equity chips): each arm less S of the same seed and rung deal by deal, L2 - M,
  and S on its own; the same combinations; the seat split of unraised limped flops of three or
  more players.
- **Over seeds**: SE^2 = s^2 / n + c, c the mean evaluation covariance of two seeds' figures
  (seeds 1 and 2's measured from their rows; pairs with seed 3 at the same correlation);
  t on n - 1 degrees of freedom; the evaluation-only SE and sigma_T beside.
- **R** (8.2): the crossover's analyze.py functions (run scores, the pooled two-sample t with
  the Welch guard, per-run changes and slopes, sigma_T); the crossover's C and Vlm runs pooled
  with S and M when results/equivalence.json passes.
- **Self** (8.4): the self-play shares, the mean over seeds and their spread.
- Seeds 3 and 4 come from results/figures-seed3.json and figures-seed4.json when their rows
  are not in --raw (the helpers' containers).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import random
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, *[".."] * 7))
BP2 = os.path.join(REPO, "docs", "research", "runs", "s1b", "blueprint2")
RESULTS = os.path.join(HERE, "results")
REMEDY = os.path.join(BP2, "limp_remedies", "results", "analysis.json")


def _load(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


xo = _load("crossover_analyze", os.path.join(BP2, "crossover", "analyze.py"))
diag = _load("diagnosis_analyze", os.path.join(BP2, "route_l", "diagnosis", "analyze.py"))

M = 1_000_000
RUNGS = [64 * M, 128 * M, 256 * M, 512 * M]
R_RUNGS = [64 * M, 256 * M, 512 * M]
SEEDS = [1, 2, 3, 4]
XO_RUNS = {"S": ["C_a", "C_b", "C_c"], "M": ["Vlm_a", "Vlm_b", "Vlm_c"]}
EDGE = 2.0
HEAD = "players 3+"
SEAT_CELLS = [f"seat {p} & line limped & players 3+" for p in diag.POSITIONS]
SHOW = ["total", "players 2", "players 3+", "line sb-limped", "line limped", "line limp-raised",
        "line raised", "line limped & players 3+", "line limp-raised & players 3+",
        "line raised & players 3+", "position BB", "position BB & players 3+"] + SEAT_CELLS
SCALE = 100.0 / diag.BIG_BLIND


def mill(r: int) -> str:
    return f"{r // M}M"


def lsq(rungs: list) -> list:
    return xo.lsq_weights([math.log2(r) for r in rungs])


# ---- the combinations: levels, changes, slopes -------------------------------------------------

def combos(arms: list, rungs: list) -> dict:
    """key -> [(coefficient, arm, rung)] over the rungs present. An arm "A-B" expands to A - B."""
    out = {}

    def expand(arm, coef, r):
        if "-" in arm:
            a, b = arm.split("-")
            return [(coef, a, r), (-coef, b, r)]
        return [(coef, arm, r)]

    for arm in arms:
        for r in rungs:
            out[f"level|{arm}|{mill(r)}"] = expand(arm, 1.0, r)
        pairs = list(zip(rungs, rungs[1:])) + [(rungs[0], r) for r in rungs[2:]]
        for r1, r2 in pairs:
            out[f"change|{arm}|{mill(r1)}|{mill(r2)}"] = expand(arm, 1.0, r2) + expand(arm, -1.0, r1)
        for top in rungs[2:]:
            rs = [r for r in rungs if r <= top]
            terms = []
            for w, r in zip(lsq(rs), rs):
                terms += expand(arm, w, r)
            out[f"slope|{arm}|{mill(rs[0])}|{mill(top)}"] = terms
    return out


# ---- Tab: limp_tables.py's per-hand values ------------------------------------------------------

def tab_load(raw: str, arm: str, seed, rung: int):
    """{table: (decks, deck sums, deck sizes, hands)} and limp_tables.py's pooled figure."""
    path = os.path.join(raw, "tables", f"{arm}_{seed}-{mill(rung)}.json")
    if not os.path.exists(path):
        return None
    d = json.load(open(path))
    out = {}
    for t, row in d["tables"].items():
        ph = row["per_hand"]
        sums, sizes = {}, {}
        for v, deck in zip(ph["resampled"], ph["decks"]):
            sums[deck] = sums.get(deck, 0.0) + v
            sizes[deck] = sizes.get(deck, 0) + 1
        decks = sorted(sums)
        out[t] = (decks, np.array([sums[x] for x in decks]), np.array([sizes[x] for x in decks], float),
                  len(ph["resampled"]))
    return out, d["pooled"]["replayed6"]


def tab_combine(terms: list, data: dict) -> dict:
    out = {}
    for coef, arm, r in terms:
        for t, (decks, sums, sizes, n) in data[arm, r].items():
            if t not in out:
                out[t] = [decks, coef * sums, sizes, n]
            else:
                if out[t][0] != decks or out[t][3] != n:
                    raise SystemExit(f"Tab {arm} {mill(r)} {t}: decks differ between the combined readings")
                out[t][1] = out[t][1] + coef * sums
    return out


def tab_figure(comb: dict) -> list:
    ms, ses = [], []
    for t in sorted(comb):
        _, s, size, n = comb[t]
        g = len(s)
        m = s.sum() / n
        ms.append(100 * m)
        ses.append(100 * math.sqrt(((s - size * m) ** 2).sum() * g / (g - 1)) / n)
    return [float(np.mean(ms)), float(math.sqrt(sum(x * x for x in ses)) / len(ses))]


def tab_cov(c1: dict, c2: dict) -> float:
    tot, k = 0.0, 0
    for t in sorted(c1):
        d1, s1, z1, n1 = c1[t]
        d2, s2, z2, n2 = c2[t]
        if d1 != d2 or n1 != n2:
            raise SystemExit(f"Tab {t}: two seeds' decks differ")
        g = len(s1)
        m1, m2 = s1.sum() / n1, s2.sum() / n2
        tot += 1e4 * ((s1 - z1 * m1) * (s2 - z2 * m2)).sum() * g / (g - 1) / (n1 * n2)
        k += 1
    return tot / k ** 2


# ---- F: LBR6-fcpa6's per-hand rows ------------------------------------------------------------

def f_load(raw: str, arm: str, seed, rung: int):
    import pandas as pd
    path = os.path.join(raw, "fcpa6", f"{arm}_{seed}-{mill(rung)}.lines.csv.gz")
    if not os.path.exists(path):
        return None
    vals, counts, n = diag.per_deal(path)
    f = pd.read_csv(path)
    idx = f["deal"].values - f["deal"].values.min()
    hands = np.bincount(idx, minlength=n).astype(float)
    x = f["all_in_equity"].values
    cell = (f["line"].values == "limped") & (f["players"].values >= 3)
    for pos in diag.POSITIONS:
        m = cell & (f["position"].values == pos)
        vals[f"seat {pos} & line limped & players 3+"] = np.bincount(idx, weights=np.where(m, x, 0.0), minlength=n) / hands
        counts[f"seat {pos} & line limped & players 3+"] = int(m.sum())
    return {c: vals[c] for c in SHOW}, {c: counts[c] for c in SHOW}


def f_vector(terms: list, data: dict, cell: str) -> np.ndarray:
    """An F combination's per-deal values: arms M and L2 are each less S of the same rung."""
    v = None
    for coef, arm, r in terms:
        x = data[arm, r][cell] if arm == "S" else data[arm, r][cell] - data["S", r][cell]
        v = coef * x if v is None else v + coef * x
    return v


def f_cov(v1: np.ndarray, v2: np.ndarray) -> float:
    if len(v1) != len(v2):
        raise SystemExit("F: two seeds' deals differ")
    return float(np.cov(v1, v2, ddof=1)[0, 1] / len(v1) * SCALE ** 2)


# ---- Self -------------------------------------------------------------------------------------

def self_fig(results: str, arm: str, seed, rung: int) -> dict | None:
    path = os.path.join(results, "self", f"{arm}_{seed}-{mill(rung)}.json")
    if not os.path.exists(path):
        return None
    d = json.load(open(path))
    lines = {x["line"]: x for x in d["lines"]}
    limped = lines.get("limped", {"hands": 0, "three_or_more": 0})
    return {"three_or_more_share_of_hands": d["three_or_more_share_of_hands"],
            "three_or_more_share_of_flops": d["three_or_more_share_of_flops"],
            "limped_share_of_hands": limped["hands"] / d["hands"],
            "limped_three_or_more_share_of_hands": limped["three_or_more"] / d["hands"],
            "limps_per_hand": sum(p.get("limps_per_hand", 0.0) for p in d["by_position"])}


# ---- one seed ---------------------------------------------------------------------------------

def seed_data(seed, raw: str, results: str):
    """Seed's figures (JSON-ready) and its vectors (for the covariance between local seeds)."""
    tab, tab_checks = {}, {}
    for arm in ("M", "L2"):
        for r in RUNGS:
            got = tab_load(raw, arm, seed, r)
            if got:
                tab[arm, r], tab_checks[f"{arm}|{mill(r)}"] = got
    f = {}
    for arm in ("S", "M", "L2"):
        for r in RUNGS:
            got = f_load(raw, arm, seed, r)
            if got:
                f[arm, r] = got[0]
                f.setdefault("counts", {})[f"{arm}|{mill(r)}"] = got[1]
    figs = {"seed": seed, "Tab": {}, "F": {c: {} for c in SHOW}, "Self": {}, "F_hands": f.pop("counts", {})}
    vecs = {"Tab": {}, "F": {c: {} for c in SHOW}}
    tab_rungs = [r for r in RUNGS if ("M", r) in tab and ("L2", r) in tab]
    if tab_rungs:
        for k, terms in combos(["M", "L2", "L2-M"], tab_rungs).items():
            comb = tab_combine(terms, tab)
            figs["Tab"][k] = tab_figure(comb)
            vecs["Tab"][k] = comb
        for arm in ("M", "L2"):
            for r in tab_rungs:
                own = tab_checks[f"{arm}|{mill(r)}"]
                mine = figs["Tab"][f"level|{arm}|{mill(r)}"]
                if abs(own[0] - mine[0]) > 1e-6 or abs(own[1] - mine[1]) > 1e-6:
                    raise SystemExit(f"Tab {arm}_{seed} {mill(r)}: {mine} is not limp_tables.py's {own}")
    f_rungs = [r for r in RUNGS if all((a, r) in f for a in ("S", "M", "L2"))]
    if f_rungs:
        for k, terms in combos(["S", "M", "L2", "L2-M"], f_rungs).items():
            for c in SHOW:
                v = f_vector(terms, f, c)
                figs["F"][c][k] = diag.figure(v)
                vecs["F"][c][k] = v
    for arm in ("S", "M", "L2"):
        for r in RUNGS:
            s = self_fig(results, arm, seed, r)
            if s:
                figs["Self"].setdefault(arm, {})[mill(r)] = s
    figs["rungs"] = {"Tab": [mill(r) for r in tab_rungs], "F": [mill(r) for r in f_rungs]}
    return figs, vecs


# ---- over seeds -------------------------------------------------------------------------------

def over_seeds(per: dict, c12: float | None, rho: float | None) -> dict:
    """per: {seed: [value, evaluation SE]}. Section 8.1's rule."""
    seeds = sorted(per)
    n = len(seeds)
    vals = [per[s][0] for s in seeds]
    es = [per[s][1] for s in seeds]
    mean = sum(vals) / n
    out = {"seeds": seeds, "per_seed": [per[s] for s in seeds], "mean": mean, "n": n}
    cs, how = [], []
    for i in range(n):
        for j in range(i + 1, n):
            if (seeds[i], seeds[j]) == (1, 2) and c12 is not None:
                cs.append(c12)
                how.append("measured")
            elif rho is not None:
                cs.append(rho * es[i] * es[j])
                how.append("rho")
            else:
                cs.append(0.0)
                how.append("none")
    out["rho"] = rho
    out["covariance_from"] = how
    out["se_eval"] = math.sqrt(max(sum(e * e for e in es) + 2 * sum(cs), 0.0)) / n
    if n < 2:
        out.update({"se": None, "lo": None, "hi": None, "sigma_T": None, "df": 0})
        return out
    s2 = sum((v - mean) ** 2 for v in vals) / (n - 1)
    cbar = sum(cs) / len(cs)
    se2 = s2 / n + cbar
    out["se"] = math.sqrt(max(se2, 0.0))
    out["df"] = n - 1
    q = xo.t_quantile(0.975, n - 1)
    out["t"] = q
    out["lo"], out["hi"] = mean - q * out["se"], mean + q * out["se"]
    out["sigma_T"] = math.sqrt(max(s2 - sum(e * e for e in es) / n + cbar, 0.0))
    return out


def gap_reads(g: dict) -> dict:
    if g.get("lo") is None:
        return {"reads": "one seed: no interval", "within_2": None}
    v = "ahead" if g["lo"] > 0 else "behind" if g["hi"] < 0 else "no clear difference"
    return {"reads": v, "within_2": g["lo"] > -EDGE and g["hi"] < EDGE}


def change_reads(g: dict, up="grows", down="shrinks") -> str:
    if g.get("lo") is None:
        return "one seed: no interval"
    return up if g["lo"] > 0 else down if g["hi"] < 0 else "no clear change"


def pooled(figsets: dict, vecsets: dict) -> dict:
    """Every Tab and F key over the seeds that have it."""
    out = {"Tab": {}, "F": {c: {} for c in SHOW}}
    keys = sorted({k for f in figsets.values() for k in f["Tab"]})
    for k in keys:
        per = {s: f["Tab"][k] for s, f in figsets.items() if k in f["Tab"]}
        c12 = rho = None
        if 1 in vecsets and 2 in vecsets and k in vecsets[1]["Tab"] and k in vecsets[2]["Tab"]:
            c12 = tab_cov(vecsets[1]["Tab"][k], vecsets[2]["Tab"][k])
            den = figsets[1]["Tab"][k][1] * figsets[2]["Tab"][k][1]
            rho = c12 / den if den > 0 else None
        out["Tab"][k] = over_seeds(per, c12, rho)
    for c in SHOW:
        keys = sorted({k for f in figsets.values() for k in f["F"][c]})
        for k in keys:
            per = {s: f["F"][c][k] for s, f in figsets.items() if k in f["F"][c]}
            c12 = rho = None
            if 1 in vecsets and 2 in vecsets and k in vecsets[1]["F"][c] and k in vecsets[2]["F"][c]:
                c12 = f_cov(vecsets[1]["F"][c][k], vecsets[2]["F"][c][k])
                den = figsets[1]["F"][c][k][1] * figsets[2]["F"][c][k][1]
                rho = c12 / den if den > 0 else None
            out["F"][c][k] = over_seeds(per, c12, rho)
    return out


# ---- R ----------------------------------------------------------------------------------------

def r_scores(res: str, run: str, rung: int):
    t = xo.load_t(res, run, rung)
    if t is None:
        return None
    v, n = xo.deck_vector(t)
    score, se = xo.cluster(v, n)
    return {"score": score, "se": se, "vec": v, "hands": n}


def r_section(results: str, xo_results: str, pool_xo: bool, seeds: list) -> dict:
    res = os.path.join(results, "R")
    runs = {arm: [(res, f"{arm}_{k}") for k in seeds] for arm in ("S", "M", "L2")}
    if pool_xo:
        for arm, xs in XO_RUNS.items():
            runs[arm] += [(xo_results, x) for x in xs]
    sc = {}
    for arm, xs in runs.items():
        for where, x in xs:
            for r in R_RUNGS:
                got = r_scores(where, x, r)
                if got:
                    sc[x, r] = got
    out = {"runs": {f"{x}|{mill(r)}": [v["score"], v["se"]] for (x, r), v in sc.items()},
           "pooled_with_crossover": pool_xo, "per_rung": {}, "changes": {}, "slopes": {}, "rule3": {}}
    contrasts = [("M", "S"), ("L2", "S"), ("L2", "M")]

    def have(arm, rs):
        return [x for _, x in runs[arm] if all((x, r) in sc for r in rs)]

    for r in R_RUNGS:
        pr = {"sigma_T": {}}
        for arm in runs:
            xs = have(arm, [r])
            if len(xs) >= 2:
                cov = xo.eval_cov([sc[x, r]["vec"] for x in xs], sc[xs[0], r]["hands"])
                pr["sigma_T"][arm] = xo.sigma_t([sc[x, r]["score"] for x in xs], cov)
        for a, b in contrasts:
            xa, xb = have(a, [r]), have(b, [r])
            if len(xa) >= 2 and len(xb) >= 2:
                g = xo.two_arm([sc[x, r]["score"] for x in xa], [sc[x, r]["score"] for x in xb])
                g["runs"] = {a: xa, b: xb}
                g.update(gap_reads(g))
                pr[f"{a}-{b}"] = g
        out["per_rung"][mill(r)] = pr
    pairs = [(R_RUNGS[0], R_RUNGS[1]), (R_RUNGS[1], R_RUNGS[2]), (R_RUNGS[0], R_RUNGS[2])]
    for r1, r2 in pairs:
        ch = {}
        for arm in runs:
            xs = have(arm, [r1, r2])
            ch[arm] = {x: sc[x, r2]["score"] - sc[x, r1]["score"] for x in xs}
        block = {"per_run": ch}
        for a, b in contrasts:
            if len(ch[a]) >= 2 and len(ch[b]) >= 2:
                g = xo.two_arm(list(ch[a].values()), list(ch[b].values()))
                g["reads"] = change_reads(g)
                block[f"{a}-{b}"] = g
        out["changes"][f"{mill(r1)}|{mill(r2)}"] = block
    for top in R_RUNGS[1:]:
        rs = [r for r in R_RUNGS if r <= top]
        w = lsq(rs)
        sl = {arm: {x: sum(wi * sc[x, r]["score"] for wi, r in zip(w, rs)) for x in have(arm, rs)} for arm in runs}
        block = {"per_run": sl}
        for a, b in contrasts:
            if len(sl[a]) >= 2 and len(sl[b]) >= 2:
                block[f"{a}-{b}"] = xo.two_arm(list(sl[a].values()), list(sl[b].values()))
        out["slopes"][f"{mill(rs[0])}|{mill(top)}"] = block
    return out


# ---- the reading ------------------------------------------------------------------------------

def reading(figsets: dict, vecsets: dict, results: str, xo_results: str) -> dict:
    out = {"seeds": sorted(figsets), "rungs": {s: f["rungs"] for s, f in figsets.items()}}
    eq_path = os.path.join(results, "equivalence.json")
    eq = json.load(open(eq_path)) if os.path.exists(eq_path) else None
    out["equivalence"] = {"present": eq is not None, "pass": bool(eq and eq.get("pass"))}
    p = pooled(figsets, vecsets)
    out["pooled"] = p
    tab_common = [r for r in RUNGS if all(mill(r) in f["rungs"]["Tab"] for f in figsets.values())]
    f_common = [r for r in RUNGS if all(mill(r) in f["rungs"]["F"] for f in figsets.values())]
    rules = {"Tab": {}, "F": {}}
    for name, common, block in (("Tab", tab_common, p["Tab"]), ("F", f_common, p["F"][HEAD])):
        if not common:
            continue
        top = common[-1]
        arms = ["M", "L2", "L2-M"] + (["S"] if name == "F" else [])
        for arm in arms:
            r = {"top": mill(top)}
            r["1_gap"] = {mill(x): {**gap_reads(block[f"level|{arm}|{mill(x)}"])} for x in common}
            if len(common) > 1:
                c = block[f"change|{arm}|{mill(common[0])}|{mill(top)}"]
                up, down = ("rises", "falls") if name == "F" else ("grows", "shrinks")
                r["2_growth"] = change_reads(c, up, down)
            if 256 * M in common and 512 * M in common:
                c = block[f"change|{arm}|256M|512M"]
                r["4_top"] = "still rising" if c.get("lo") is not None and c["lo"] > 0 else "not shown to be rising"
            rules[name][arm] = r
        if len(common) > 1:
            c = block[f"change|L2-M|{mill(common[0])}|{mill(top)}"]
            rules[name]["3_L2_growth_against_M"] = (
                "one seed: no interval" if c.get("lo") is None else
                "grows less than M" if c["hi"] < 0 else "grows more than M" if c["lo"] > 0 else "no clear difference")
    out["rules"] = rules
    seeds = sorted(figsets)
    out["R"] = {"this_study": r_section(results, xo_results, False, seeds)}
    if out["equivalence"]["pass"]:
        out["R"]["pooled"] = r_section(results, xo_results, True, seeds)
        rr = out["R"]["pooled"]
    else:
        rr = out["R"]["this_study"]
    out["R"]["crossover_only"] = r_section(results, xo_results, True, [])
    rule3 = {}
    ch = rr["changes"].get("64M|512M") or rr["changes"].get("64M|256M")
    if ch and "L2-M" in ch:
        g = ch["L2-M"]
        rule3 = {"over": "64M|512M" if "64M|512M" in rr["changes"] and "L2-M" in rr["changes"]["64M|512M"] else "64M|256M",
                 "reads": "grows less than M" if g["hi"] < 0 else "grows more than M" if g["lo"] > 0 else "no clear difference",
                 "diff": g["diff"], "lo": g["lo"], "hi": g["hi"]}
    out["R"]["rule3"] = rule3
    # Self: mean over seeds and the spread.
    selfs = {}
    for arm in ("S", "M", "L2"):
        for r in RUNGS:
            rows = [f["Self"][arm][mill(r)] for f in figsets.values() if mill(r) in f["Self"].get(arm, {})]
            if rows:
                selfs.setdefault(arm, {})[mill(r)] = {
                    k: {"mean": float(np.mean([x[k] for x in rows])),
                        "spread": float(np.std([x[k] for x in rows], ddof=1)) if len(rows) > 1 else None,
                        "n": len(rows)} for k in rows[0]}
    out["Self"] = selfs
    # Replication (rule 7).
    rep = {}
    if os.path.exists(REMEDY):
        a = json.load(open(REMEDY))
        for arm in ("M", "L2"):
            k = f"level|{arm}|64M"
            if k in p["Tab"]:
                g = p["Tab"][k]
                rep[f"Tab {arm} 64M"] = {"this": [g["mean"], g["se"] if g["se"] is not None else g["se_eval"]],
                                         "remedy": a["tables"]["T"][arm]["pooled"]}
            if k in p["F"][HEAD]:
                g = p["F"][HEAD][k]
                rep[f"X3 {arm} 64M"] = {"this": [g["mean"], g["se"] if g["se"] is not None else g["se_eval"]],
                                        "remedy": a["fcpa6"]["De"][arm]["pooled"][HEAD]}
    out["replication"] = rep
    return out


# ---- text -------------------------------------------------------------------------------------

def f2(x) -> str:
    return "   n/a" if x is None else f"{x:+6.2f}"


def line(label: str, g: dict) -> str:
    se = "  n/a" if g.get("se") is None else f"{g['se']:5.2f}"
    iv = "" if g.get("lo") is None else f"  [{g['lo']:+6.2f}, {g['hi']:+6.2f}] t{g['df']}"
    per = " ".join(f"{v[0]:+6.2f}" for v in g["per_seed"])
    st = "" if g.get("sigma_T") is None else f"  sT {g['sigma_T']:4.2f}"
    return f"  {label:34s} {g['mean']:+6.2f} ± {se} (eval {g['se_eval']:4.2f}){iv}  seeds {per}{st}"


def text(out: dict) -> str:
    L = [f"Seeds {out['seeds']}; rungs read {out['rungs']}",
         f"Equivalence check (7.3): {out['equivalence']}", ""]
    p = out["pooled"]
    L.append("Tab: against S at the seven tuning tables, bb/100 (mean over seeds ± SE with training noise)")
    for k, g in p["Tab"].items():
        L.append(line(k, g))
    L.append("")
    L.append(f"F: LBR6-fcpa6's win less its win against S, bb/100; cell '{HEAD}' (X3), then 'total'")
    for c in (HEAD, "total"):
        for k, g in p["F"][c].items():
            L.append(line(f"{c} {k}", g))
    L.append("")
    L.append("F, the seat split of unraised limped flops of 3+ (levels)")
    for c in SEAT_CELLS:
        for k, g in p["F"][c].items():
            if k.startswith("level"):
                L.append(line(f"{c} {k}", g))
    L.append("")
    for which in ("pooled", "this_study", "crossover_only"):
        rr = out["R"].get(which)
        if not rr:
            continue
        L.append(f"R ({which}): gaps, bb/100")
        for r, pr in rr["per_rung"].items():
            for c in ("M-S", "L2-S", "L2-M"):
                if c in pr:
                    g = pr[c]
                    L.append(f"  {r:5s} {c:5s} {g['diff']:+6.2f} ± {g['se']:4.2f} [{g['lo']:+6.2f}, {g['hi']:+6.2f}] "
                             f"{g['method']} df {g['df']:.1f}  {g['reads']}{' within 2' if g['within_2'] else ''}")
            L.append(f"        sigma_T {', '.join(f'{a} {v:.2f}' for a, v in pr['sigma_T'].items())}")
        for pr_k, blk in rr["changes"].items():
            for c in ("M-S", "L2-S", "L2-M"):
                if c in blk:
                    g = blk[c]
                    L.append(f"  change {pr_k:10s} {c:5s} {g['diff']:+6.2f} ± {g['se']:4.2f} [{g['lo']:+6.2f}, {g['hi']:+6.2f}] {g['reads']}")
        for pr_k, blk in rr["slopes"].items():
            for c in ("M-S", "L2-S", "L2-M"):
                if c in blk:
                    g = blk[c]
                    L.append(f"  slope  {pr_k:10s} {c:5s} {g['diff']:+6.2f} ± {g['se']:4.2f} a doubling")
        L.append("")
    L.append(f"R rule 3 (L2's growth against M's): {out['R'].get('rule3')}")
    L.append("")
    L.append("Rules (section 9):")
    L.append(json.dumps(out["rules"], indent=1))
    L.append("")
    L.append("Self (mean over seeds):")
    for arm, per in out["Self"].items():
        for r, d in per.items():
            L.append(f"  {arm:3s} {r:5s} " + "  ".join(f"{k} {v['mean']:.4f}" for k, v in d.items()))
    L.append("")
    L.append("Replication at 64M (rule 7): " + json.dumps(out["replication"]))
    return "\n".join(L)


# ---- self-test --------------------------------------------------------------------------------

def selftest() -> int:
    sys.path.insert(0, os.path.join(REPO, "tools"))
    import compare
    rng = random.Random(7)
    # 1. tab_figure is limp_tables.py's pooling of compare.summary over the tables.
    data, figs = {}, []
    for t in ("a", "b", "c"):
        decks = [d for d in range(200) for _ in range(6)]
        vals = [rng.gauss(0.1, 3.0) for _ in decks]
        figs.append(compare.summary(vals, decks))
        sums = {}
        for v, d in zip(vals, decks):
            sums[d] = sums.get(d, 0.0) + v
        data[t] = (sorted(sums), np.array([sums[d] for d in sorted(sums)]), np.full(200, 6.0), len(vals))
    mine = tab_figure(data)
    want = [sum(f[0] for f in figs) / 3, math.sqrt(sum(f[1] ** 2 for f in figs)) / 3]
    assert abs(mine[0] - want[0]) < 1e-9 and abs(mine[1] - want[1]) < 1e-9, (mine, want)
    # 2. tab_cov of a figure with itself is its variance.
    assert abs(tab_cov(data, data) - mine[1] ** 2) < 1e-9
    # 3. over_seeds: equal figures, no covariance -> sigma_T 0, SE 0.
    g = over_seeds({1: [1.0, 0.5], 2: [1.0, 0.5]}, 0.0, 0.0)
    assert g["se"] == 0.0 and g["sigma_T"] == 0.0 and abs(g["se_eval"] - 0.5 / math.sqrt(2)) < 1e-12
    # 4. The R statistics reproduce the crossover's Vlm - C at 256M (README: +2.08 +- 0.36).
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, "R"))
        xres = os.path.join(BP2, "crossover", "results")
        for arm, xs in XO_RUNS.items():
            for k, x in enumerate(xs, 1):
                os.symlink(os.path.join(xres, x), os.path.join(tmp, "R", f"{arm}_{k}"))
        rr = r_section(tmp, xres, False, [1, 2, 3])
        g = rr["per_rung"]["256M"]["M-S"]
        assert abs(g["diff"] - 2.08) < 0.005 and abs(g["se"] - 0.36) < 0.005, g
        g64 = rr["per_rung"]["64M"]["M-S"]
        assert abs(g64["diff"] - 0.28) < 0.005 and abs(g64["se"] - 0.63) < 0.005, g64
    print("selftest ok: tables pooling, covariance, over-seeds rule, crossover's Vlm - C at 64M and 256M")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw")
    ap.add_argument("--results", default=RESULTS)
    ap.add_argument("--figures", type=int)
    ap.add_argument("--json")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if a.figures:
        figs, _ = seed_data(a.figures, a.raw, a.results)
        path = os.path.join(a.results, f"figures-seed{a.figures}.json")
        json.dump(figs, open(path, "w"), indent=1)
        print(f"wrote {path}: Tab rungs {figs['rungs']['Tab']}, F rungs {figs['rungs']['F']}")
        return 0
    figsets, vecsets = {}, {}
    for s in SEEDS:
        if a.raw and (os.path.exists(os.path.join(a.raw, "tables", f"M_{s}-64M.json"))
                      or os.path.exists(os.path.join(a.raw, "fcpa6", f"S_{s}-64M.lines.csv.gz"))):
            figsets[s], vecsets[s] = seed_data(s, a.raw, a.results)
        elif os.path.exists(os.path.join(a.results, f"figures-seed{s}.json")):
            figsets[s] = json.load(open(os.path.join(a.results, f"figures-seed{s}.json")))
    out = reading(figsets, vecsets, a.results, os.path.join(BP2, "crossover", "results"))
    json.dump(out, open(a.json or os.path.join(a.results, "analysis.json"), "w"), indent=1)
    print(text(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
