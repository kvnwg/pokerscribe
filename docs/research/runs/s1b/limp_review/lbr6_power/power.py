"""Item 6 of the limp review: the S1b gate's statistical power (PREREG.md, section 5).

    python power.py [--lab results/lab_sd.json] [--json results/power.json] > results/power.txt

Every input is a figure already in the repository (section 5.1), listed in INPUTS with its
source. --lab adds this lane's own lab readings (the SDs and the third replicate of the fcpa6
excess), written by analyze.py. numpy and tools/sequential.py only.

The model (section 5.2):

- An exploiter condition passes when D + 1.96 SE < Te. For one file, D ~ N(Delta_f, SE^2); a
  fresh training of a configuration whose mean is mu gives Delta_f ~ N(mu, tau^2). So
  P(pass) = Phi((Te - 1.96 SE - mu) / sqrt(SE^2 + tau^2)).
- Strength passes when z >= 2.5 on the primary and again on the repeat with fresh decks: both
  reads share the file's effect, so P = E[p(mu_f)^2] with p the one-read power; or, with rule
  1's group-sequential design (strength only), each read is four equal looks with Nmax 1.02 N.
- The whole gate: the file's three effects drawn together (a common factor with correlation
  rho, -1, 0 or +1), each condition's chance given them, multiplied, averaged by Monte Carlo
  (seed 1,316,216).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, *[".."] * 6))
sys.path.insert(0, os.path.join(REPO, "tools"))
import sequential  # noqa: E402

SEED = 1316216
Z95 = 1.96
TE = {"fcpa6": 10.0, "wide-t": 20.0}


def phi(x):
    return 0.5 * math.erfc(-x / math.sqrt(2))


def phi_inv(p):
    return sequential.norm_ppf(p)


# ------------------------------------------------------------------ the inputs (section 5.1)
# (SE in bb/100, deals or hands a table at which it was read, source)
INPUTS = {
    "fcpa6": [
        (3.38, 20_000, "Route L, De against L4096 (experiments.md, 17 Dec)"),
        (2.84, 20_000, "A0, De against Mark 3's 4,096M"),
        (2.50, 20_000, "A0, De against Mark 3's 2,048M"),
        (1.00, 100_000, "lab, M - S pooled over 2 seeds (diagnosis), so x sqrt(2) a seed"),
    ],
    "wide-t": [
        (8.64, 6_000, "Route L, De against L4096"),
        (6.59, 6_000, "A0, De against Mark 3's 4,096M"),
        (5.81, 6_000, "A0, De against Mark 3's 2,048M"),
        (9.49, 6_000, "lab, M_1 - S_1 (diagnosis, seed 1)"),
        (8.68, 6_000, "lab, L2_1 - S_1 (remedies)"),
    ],
    # strength: SE of the mean over the seven tables, at N hands a table
    "strength": [
        (0.45, 120_000, "Route L x4, L4096 - Mark 3's 4,096M"),
        (0.71, 60_000, "Route L d, L4096 - R+"),
        (0.60, 60_000, "A0 d4, Mark 3's 4,096M - R+"),
        (0.64, 60_000, "A0 d4', the repeat on fresh decks"),
        (0.51, 60_000, "A0 d2, Mark 3's 2,048M - R+"),
    ],
}
# The lab's per-seed fcpa6 excesses over S (total, bb/100, SE): the diagnosis's two M
# replicates and the remedies' two L2 replicates, all on deals 1,316,047 (so their evaluation
# noise is shared in part; the tau below is then a lower estimate).
LAB_REPLICATES = {
    "M": [(7.407, 1.418), (7.613, 1.413)],
    "L2": [(4.156, 1.366), (2.887, 1.379)],
    "E": [(4.788, 1.403), (8.711, 1.422)],
}
# The crossover's per-run figures (reading-2048.json), three runs an arm on the same decks:
# their spread within an arm is training noise plus the unshared part of the evaluation noise,
# so it bounds tau from above.
CROSSOVER = os.path.join(REPO, "docs/research/runs/s1b/blueprint2/crossover/results/reading-2048.json")


# Core-seconds a unit, measured at lab scale on this container's machine class (4 cores):
# the remedies' readings (limp_remedies/results/steps.jsonl): fcpa6, 100,000 deals in 395 to
# 577 s on 4 threads; wide-T, 6,000 deals in 1,487 to 1,696 s; the seven tuning tables, 12,006
# hands a table (both agents), 596 to 1,464 s. Central values; analyze.py's --lab adds this
# lane's own.
COST = {"fcpa6": 4 * 460 / 100_000, "wide-t": 4 * 1_590 / 6_000, "strength": 4 * 1_250 / (7 * 12_006),
        "source": "the remedies' lab readings"}
DOLLARS_PER_HOUR = 1.579   # c4a-highcpu-64 Spot (route_l/dry_run_final/README.md)
VCPUS = 64


def A0_LAB_CORE_HOURS(cost: dict) -> float:
    """A0's reading at lab rates, in core-hours (the arena matches left out)."""
    return (3 * 7 * 60_000 * cost["strength"] + 3 * 20_000 * cost["fcpa6"]
            + 3 * 6_000 * cost["wide-t"]) / 3600


def sd_per_unit(se: float, n: int) -> float:
    return se * math.sqrt(n)


def crossover_taus() -> dict:
    d = json.load(open(CROSSOVER))["runs"]
    out = {"strength": [], "wide-t": []}
    for rung in ("256000000", "512000000", "1024000000", "2048000000"):
        for arm in ("C", "Vlm", "Vre"):
            t = [d[f"{arm}_{x}"][rung]["T"]["bb100"] for x in "abc"]
            w = [d[f"{arm}_{x}"][rung]["E_a6"]["bb_per_100"] for x in "abc"]
            out["strength"].append(float(np.var(t, ddof=1)))
            out["wide-t"].append(float(np.var(w, ddof=1)))
    # pooled within-arm variance (2 degrees of freedom each), its sd and an 80% upper bound
    res = {}
    for k, v in out.items():
        df = 2 * len(v)
        pooled = float(np.mean(v))
        # chi-square 20% quantile by Wilson-Hilferty
        z = phi_inv(0.2)
        q = df * (1 - 2 / (9 * df) + z * math.sqrt(2 / (9 * df))) ** 3
        res[k] = {"sd": math.sqrt(pooled), "upper80": math.sqrt(pooled * df / q), "df": df}
    return res


def replicate_tau(reps) -> dict:
    """tau from replicates (mean, SE): between variance minus the mean evaluation variance."""
    m = np.array([r[0] for r in reps])
    s2 = np.array([r[1] ** 2 for r in reps])
    between = float(np.var(m, ddof=1))
    tau2 = max(0.0, between - float(np.mean(s2)))
    df = len(reps) - 1
    z = phi_inv(0.2)
    q = max(df * (1 - 2 / (9 * df) + z * math.sqrt(2 / (9 * df))) ** 3, 1e-9)
    upper = max(0.0, between * df / q - float(np.mean(s2)))
    return {"tau": math.sqrt(tau2), "upper80": math.sqrt(upper), "between_sd": math.sqrt(between),
            "eval_se": math.sqrt(float(np.mean(s2))), "replicates": len(reps)}


# ------------------------------------------------------------------ one condition
def p_exploiter(mu: float, se: float, te: float, tau: float = 0.0) -> float:
    return phi((te - Z95 * se - mu) / math.sqrt(se * se + tau * tau))


def deals_for(power: float, mu: float, te: float, sd: float) -> float:
    """Deals for P(pass) = power with no training noise."""
    se = (te - mu) / (Z95 + phi_inv(power))
    return (sd / se) ** 2


def p_strength_fixed(mu: float, se: float, tau: float = 0.0, reads: int = 2, n: int = 2001) -> float:
    if tau <= 0:
        return phi(mu / se - 2.5) ** reads
    x = np.linspace(-6, 6, n)
    w = np.exp(-x * x / 2)
    w /= w.sum()
    p = np.array([phi((mu + tau * xi) / se - 2.5) for xi in x])
    return float(np.sum(w * p ** reads))


T4 = np.arange(1, 5) / 4
BARS4 = None


def bars4():
    global BARS4
    if BARS4 is None:
        BARS4 = sequential.spending_bars(T4)
    return BARS4


def seq_read(mu: float, se_fixed: float, futility: bool) -> tuple[float, float]:
    """One group-sequential read sized at Nmax = 1.02 N (N the fixed design's hands): the chance
    it passes and the expected share of the fixed N it plays."""
    se_max = se_fixed / math.sqrt(1.02)
    fut = sequential.futility_bars(4) if futility else None
    o = sequential.run(T4, bars4(), mu / se_max, fut, points=401)
    return o.passes, o.expected_t * 1.02


def p_strength_seq(mu: float, se: float, tau: float, futility: bool, n: int = 41) -> tuple[float, float]:
    """Both reads sequential: P(both pass) and the expected hands of the two, as a share of 2N."""
    if tau <= 0:
        p, e = seq_read(mu, se, futility)
        # the repeat is read only after the primary passes
        return p * p, (e + p * e) / 2
    x = np.linspace(-4, 4, n)
    w = np.exp(-x * x / 2)
    w /= w.sum()
    pp, ee = 0.0, 0.0
    for xi, wi in zip(x, w):
        p, e = seq_read(mu + tau * xi, se, futility)
        pp += wi * p * p
        ee += wi * (e + p * e) / 2
    return pp, ee


# ------------------------------------------------------------------ the whole gate
def gate_mc(design: dict, mus: dict, taus: dict, rho: float, draws: int = 200_000,
            sequential_strength: bool = False, futility: bool = False) -> float:
    """P(every condition passes) for one fresh training. design: deals/hands per condition and
    the SD per unit. rho: correlation of the file's standardized 'goodness' between strength
    and the two exploiters (the exploiters +1 with each other when rho != 0)."""
    rng = np.random.default_rng(SEED)
    z0 = rng.standard_normal(draws)
    z1 = rng.standard_normal(draws)
    if rho == 0:
        zs, zf, zw = z0, z1, rng.standard_normal(draws)
    else:
        zs, zf, zw = z0, rho * z0, rho * z0
    ms = mus["strength"] + taus["strength"] * zs
    # goodness up = exploitability down, so the exploiters' Delta moves against z
    mf = mus["fcpa6"] - taus["fcpa6"] * zf
    mw = mus["wide-t"] - taus["wide-t"] * zw
    sef = design["fcpa6"]["sd"] / math.sqrt(design["fcpa6"]["n"])
    sew = design["wide-t"]["sd"] / math.sqrt(design["wide-t"]["n"])
    ses = design["strength"]["sd"] / math.sqrt(design["strength"]["n"])
    pf = 0.5 * np.vectorize(math.erfc)(-((TE["fcpa6"] - Z95 * sef - mf) / sef) / math.sqrt(2))
    pw = 0.5 * np.vectorize(math.erfc)(-((TE["wide-t"] - Z95 * sew - mw) / sew) / math.sqrt(2))
    if sequential_strength:
        grid = np.linspace(ms.min(), ms.max(), 121)
        table = np.array([seq_read(m, ses, futility)[0] for m in grid])
        ps1 = np.interp(ms, grid, table)
    else:
        ps1 = 0.5 * np.vectorize(math.erfc)(-((ms / ses) - 2.5) / math.sqrt(2))
    return float(np.mean(ps1 * ps1 * pf * pw))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lab", help="this lane's lab SDs and replicate (analyze.py's lab_sd.json)")
    ap.add_argument("--json")
    a = ap.parse_args()
    out = {}
    pr = print

    pr("# Item 6: the S1b gate's power (PREREG.md, section 5)\n")
    pr("## 1. SD per deal (exploiters, paired) and per sqrt(hand a table) (strength)\n")
    sds = {}
    for k, rows in INPUTS.items():
        sds[k] = []
        for se, n, src in rows:
            sd = sd_per_unit(se, n)
            if "x sqrt(2)" in src:
                sd *= math.sqrt(2)
            sds[k].append((sd, src))
            pr(f"- {k}: SE {se} at {n:,} -> SD {sd:,.0f}  ({src})")
    lab = None
    if a.lab and os.path.exists(a.lab):
        lab = json.load(open(a.lab))
        for k, v in lab.get("sd", {}).items():
            pr(f"- {k} (this lane, lab): SD {v['sd']:,.0f}  ({v['what']})")
    out["sd"] = {k: [{"sd": s, "source": src} for s, src in v] for k, v in sds.items()}
    plan = {"fcpa6": sds["fcpa6"][0][0], "wide-t": sds["wide-t"][0][0], "strength": sds["strength"][0][0]}
    alt = {"fcpa6": sds["fcpa6"][1][0], "wide-t": sds["wide-t"][1][0], "strength": sds["strength"][1][0]}
    pr(f"\nPlanning SDs (Route L's, the limp candidate): fcpa6 {plan['fcpa6']:.0f}, wide-T "
       f"{plan['wide-t']:.0f}, strength {plan['strength']:.0f}; the alternative (A0's 4,096M; "
       f"strength d's): {alt['fcpa6']:.0f}, {alt['wide-t']:.0f}, {alt['strength']:.0f}.")

    pr("\n## 2. Training-seed SD (tau)\n")
    ct = crossover_taus()
    reps = {k: replicate_tau(v) for k, v in LAB_REPLICATES.items()}
    if lab and "replicates" in lab:
        for k, extra in lab["replicates"].items():
            reps[k + " (with this lane's)"] = replicate_tau(LAB_REPLICATES[k] + [tuple(extra)])
    for k, v in ct.items():
        pr(f"- crossover, {k}: within-arm sd {v['sd']:.2f} (80% upper {v['upper80']:.2f}, "
           f"{v['df']} df; an upper bound on tau: the runs share decks)")
    for k, v in reps.items():
        pr(f"- lab fcpa6 excess {k} - S: between-replicate sd {v['between_sd']:.2f}, evaluation SE "
           f"{v['eval_se']:.2f}, tau {v['tau']:.2f} (80% upper {v['upper80']:.2f}), "
           f"{v['replicates']} replicates")
    # A replicate of Y - S has two trainings in it; the gate's incumbent is a fixed file, so
    # only the candidate's training counts: tau / sqrt(2) when the two arms vary alike.
    # With this lane's replicate (PREREG 5.1: three replicates of M - S and of L2 - S), those
    # figures are the input; before it, the two-replicate ones.
    use = [k for k in reps if k.startswith(("M", "L2")) and "with this lane" in k] or \
        [k for k in reps if k.startswith(("M", "L2"))]
    pair = max(reps[k]["upper80"] for k in use)
    taus = {"strength": ct["strength"]["sd"], "wide-t": ct["wide-t"]["sd"],
            "fcpa6": pair / math.sqrt(2)}
    pr(f"\nPlanning tau (the candidate's training alone): strength {taus['strength']:.2f}, wide-T "
       f"{taus['wide-t']:.2f} (both the crossover's within-arm sd, an upper bound), fcpa6 "
       f"{taus['fcpa6']:.2f} (the largest 80% upper bound of M - S and L2 - S, {pair:.2f}, over "
       f"sqrt(2); the point estimates are 0).")
    out["tau"] = {"crossover": ct, "lab_fcpa6": reps, "planning": taus}

    pr("\n## 3. The external review's claims\n")
    claims = {}
    se_f = INPUTS["fcpa6"][0][0]
    c1 = p_exploiter(4, se_f, 10)
    c1_alt = p_exploiter(4, INPUTS["fcpa6"][1][0], 10)
    c1_tau = p_exploiter(4, se_f, 10, taus["fcpa6"])
    claims["C1"] = {"claim": 0.43, "route_l_sd": c1, "a0_sd": c1_alt, "route_l_sd_with_tau": c1_tau}
    pr(f"- C1 (43% at +4, 20,000 deals): {c1:.3f} with Route L's SE; {c1_alt:.3f} with A0's; "
       f"{c1_tau:.3f} with tau.")
    c2 = deals_for(0.8, 4, 10, plan["fcpa6"])
    c2_alt = deals_for(0.8, 4, 10, alt["fcpa6"])
    claims["C2"] = {"claim": 50_000, "route_l_sd": c2, "a0_sd": c2_alt}
    pr(f"- C2 (fcpa6 about 50,000 deals, 80% at +4): {c2:,.0f} with Route L's SD; {c2_alt:,.0f} "
       f"with A0's.")
    c3 = {mu: (deals_for(0.8, mu, 20, plan["wide-t"]), deals_for(0.8, mu, 20, alt["wide-t"]))
          for mu in (10, 12)}
    claims["C3"] = {"claim": {"10": 36_000, "12": 55_000},
                    "route_l_sd": {str(k): v[0] for k, v in c3.items()},
                    "a0_sd": {str(k): v[1] for k, v in c3.items()}}
    pr(f"- C3 (wide-T about 36,000 at +10, 55,000 at +12): {c3[10][0]:,.0f} and {c3[12][0]:,.0f} "
       f"with Route L's SD; {c3[10][1]:,.0f} and {c3[12][1]:,.0f} with A0's.")
    drift = 2.5 + phi_inv(math.sqrt(0.8))
    c4 = {src: (sd / (2 / drift)) ** 2 for sd, src in sds["strength"]}
    claims["C4"] = {"claim": 110_000, "by_source": c4, "drift_each_read": drift}
    pr(f"- C4 (strength about 110,000 hands a table, twice, at +2; each read at power "
       f"{math.sqrt(0.8):.3f}, expected z {drift:.2f}):")
    for src, n in c4.items():
        pr(f"  - {n:,.0f} with {src}'s SE")
    out["claims"] = claims

    pr("\n## 4. One condition: P(pass) at the deals given (planning SD; tau 0 / planning tau)\n")
    tables = {}
    for cond, mus, ns in (("fcpa6", (0, 2, 4, 6, 8), (20_000, 35_000, 50_000, 75_000, 100_000, 150_000)),
                          ("wide-t", (0, 5, 10, 12, 15), (6_000, 12_000, 24_000, 36_000, 55_000, 80_000))):
        sd = plan[cond]
        pr(f"### {cond} (Te {TE[cond]:.0f}, SD {sd:.0f}, tau {taus[cond]:.2f})\n")
        pr("| true Delta | " + " | ".join(f"{n:,}" for n in ns) + " | limit, N to infinity |")
        pr("| --- | " + " | ".join("---" for _ in ns) + " | --- |")
        tab = {}
        for mu in mus:
            cells = []
            for n in ns:
                se = sd / math.sqrt(n)
                p0 = p_exploiter(mu, se, TE[cond])
                p1 = p_exploiter(mu, se, TE[cond], taus[cond])
                cells.append(f"{p0:.2f} / {p1:.2f}")
                tab[f"{mu}@{n}"] = [p0, p1]
            lim = phi((TE[cond] - mu) / taus[cond]) if taus[cond] > 0 else 1.0 if mu < TE[cond] else 0.0
            pr(f"| {mu:+} | " + " | ".join(cells) + f" | {lim:.2f} |")
        tables[cond] = tab
        pr(f"\nTe / SE at the gate's deals: {TE[cond] / (sd / math.sqrt(ns[0])):.2f} "
           f"(ROADMAP 2.2 sizes Te >= 3.6 SE for four exploiter conditions at a 20% family-wise "
           f"false-fail rate: that needs {(3.6 * sd / TE[cond]) ** 2:,.0f} deals)\n")

    pr("### strength (z >= 2.5 on the primary and on the repeat; tau 0 / planning tau)\n")
    sd = plan["strength"]
    ns = (60_000, 85_000, 110_000, 120_000, 150_000, 200_000)
    pr("| true edge | " + " | ".join(f"{n:,}" for n in ns) + " |")
    pr("| --- | " + " | ".join("---" for _ in ns) + " |")
    tab = {}
    for mu in (1, 1.5, 2, 3, 4.6):
        cells = []
        for n in ns:
            se = sd / math.sqrt(n)
            p0 = p_strength_fixed(mu, se)
            p1 = p_strength_fixed(mu, se, taus["strength"])
            cells.append(f"{p0:.2f} / {p1:.2f}")
            tab[f"{mu}@{n}"] = [p0, p1]
        pr(f"| {mu:+} | " + " | ".join(cells) + " |")
    tables["strength"] = tab
    out["one_condition"] = tables

    pr("\n### strength, group-sequential (rule 1: four equal looks, Nmax 1.02 N; tau planning)\n")
    pr("| true edge | N a table | fixed, both reads | sequential | expected hands, share of fixed | with futility | expected share |")
    pr("| --- | --- | --- | --- | --- | --- | --- |")
    seq = {}
    for mu in (0, 1, 2, 3, 4.6):
        for n in (85_000, 120_000):
            se = sd / math.sqrt(n)
            pf = p_strength_fixed(mu, se, taus["strength"])
            ps, es = p_strength_seq(mu, se, taus["strength"], False)
            pfu, efu = p_strength_seq(mu, se, taus["strength"], True)
            # fixed design: the repeat is read only after the primary passes
            p1 = p_strength_fixed(mu, se, taus["strength"], reads=1)
            fixed_share = (1 + p1) / 2
            seq[f"{mu}@{n}"] = {"fixed": pf, "seq": ps, "seq_share": es, "fixed_share": fixed_share,
                                "fut": pfu, "fut_share": efu}
            pr(f"| {mu:+} | {n:,} | {pf:.3f} | {ps:.3f} | {es:.2f} (fixed {fixed_share:.2f}) | {pfu:.3f} | {efu:.2f} |")
    out["sequential"] = seq

    pr("\n## 5. Family-wise\n")
    fw = {}
    for nf, nw in ((20_000, 6_000), (50_000, 36_000), (75_000, 50_000)):
        sef = plan["fcpa6"] / math.sqrt(nf)
        sew = plan["wide-t"] / math.sqrt(nw)
        ff = 1 - p_exploiter(0, sef, 10, taus["fcpa6"])
        fwf = 1 - p_exploiter(0, sew, 20, taus["wide-t"])
        both = 1 - (1 - ff) * (1 - fwf)
        fw[f"{nf}/{nw}"] = {"fcpa6": ff, "wide-t": fwf, "either": both}
        pr(f"- An equally robust candidate (Delta 0) at fcpa6 {nf:,} and wide-T {nw:,} deals fails "
           f"fcpa6 {ff:.3f}, wide-T {fwf:.3f}, either {both:.3f} (tau planning).")
    for m in (1, 2, 3, 5):
        pass_at_te = {}
        for cond, n in (("fcpa6", 20_000), ("wide-t", 6_000)):
            se = plan[cond] / math.sqrt(n)
            p = p_exploiter(TE[cond], se, TE[cond], taus[cond])
            pass_at_te[cond] = 1 - (1 - p) ** m
        fw[f"m={m}"] = pass_at_te
        pr(f"- {m} candidate(s), each exactly at Te: at least one passes fcpa6 {pass_at_te['fcpa6']:.3f}, "
           f"wide-T {pass_at_te['wide-t']:.3f} (each condition alone; with tau)")
    for m in (2, 3, 5):
        x = np.random.default_rng(SEED).standard_normal((200_000, m)).max(axis=1)
        pr(f"- Winner's curse: the best of {m} equal candidates by strength reads {x.mean():.2f} SE high "
           f"on its screen; the fresh-deck repeat is not biased by the pick.")
        fw[f"curse_{m}"] = float(x.mean())
    out["family_wise"] = fw

    pr("\n## 6. The whole gate: P(all pass) for one fresh training\n")
    pr("Strength +2 on the primary and repeat (fixed N), fcpa6 and wide-T as given; rho -1 / 0 / +1.\n")
    pr("| scenario (fcpa6 Delta, wide-T Delta, strength) | today's 20,000 / 6,000 / 120,000 | 50,000 / 36,000 / 120,000 | 75,000 / 50,000 / 120,000 |")
    pr("| --- | --- | --- | --- |")
    whole = {}
    designs = [(20_000, 6_000, 120_000), (50_000, 36_000, 120_000), (75_000, 50_000, 120_000)]
    for mus in ((0, 0, 2), (2, 5, 2), (4, 10, 2), (0, 0, 4.6), (4, 10, 4.6), (7.5, 1.6, 4.6)):
        cells = []
        for nf, nw, ns_ in designs:
            design = {"fcpa6": {"n": nf, "sd": plan["fcpa6"]}, "wide-t": {"n": nw, "sd": plan["wide-t"]},
                      "strength": {"n": ns_, "sd": plan["strength"]}}
            m = {"fcpa6": mus[0], "wide-t": mus[1], "strength": mus[2]}
            ps = [gate_mc(design, m, taus, rho, draws=50_000) for rho in (-1, 0, 1)]
            whole[f"{mus}@{nf}/{nw}/{ns_}"] = ps
            cells.append(" / ".join(f"{p:.2f}" for p in ps))
        pr(f"| {mus[0]:+}, {mus[1]:+}, {mus[2]:+} | " + " | ".join(cells) + " |")
    out["whole_gate"] = whole

    pr("\n## 7. Cost, and the cheapest design at the planning scenario (Delta 0, 0; strength +2)\n")
    cost = dict(COST)
    if lab and "cost" in lab:
        cost.update(lab["cost"])
    usd = DOLLARS_PER_HOUR / VCPUS / 3600  # a vCPU second
    pr(f"Core-seconds a unit (lab, this container's class of machine): fcpa6 {cost['fcpa6']:.4f} a "
       f"deal, wide-T {cost['wide-t']:.3f} a deal, strength {cost['strength']:.4f} a hand a table; "
       f"$ at {DOLLARS_PER_HOUR} an hour for {VCPUS} vCPUs ({cost['source']}).")
    pr(f"A0's whole reading (3 strength comparisons at 60,000 hands a table, 3 fcpa6 at 20,000 and 3 "
       f"wide-T at 6,000 deals, 2 arena matches) took 18 minutes on 64 vCPUs, about $0.47: at these "
       f"rates it would take {A0_LAB_CORE_HOURS(cost):.1f} core-hours against A0's 19.2, so full-scale "
       f"rates are about the lab's (factor {19.2 / A0_LAB_CORE_HOURS(cost):.2f}).\n")

    def dollars(nf, nw, ns_, both_exploiter_sides=True):
        k = 2 if both_exploiter_sides else 1
        core = k * (cost["fcpa6"] * nf + cost["wide-t"] * nw) + 2 * 7 * cost["strength"] * ns_
        return core * usd

    def p_plan(nf, nw, ns_, mus=(0, 0, 2)):
        sef = plan["fcpa6"] / math.sqrt(nf)
        sew = plan["wide-t"] / math.sqrt(nw)
        ses = plan["strength"] / math.sqrt(ns_)
        return (p_exploiter(mus[0], sef, 10, taus["fcpa6"]) * p_exploiter(mus[1], sew, 20, taus["wide-t"])
                * p_strength_fixed(mus[2], ses, taus["strength"]))

    pr(f"- Today's design (20,000 / 6,000 / 120,000): P {p_plan(20_000, 6_000, 120_000):.3f}, "
       f"${dollars(20_000, 6_000, 120_000):.2f} of reading.")
    best = None
    for nf in range(20_000, 300_001, 10_000):
        for nw in range(6_000, 150_001, 2_000):
            for ns_ in range(60_000, 400_001, 10_000):
                p = p_plan(nf, nw, ns_)
                if p >= 0.80:
                    c = dollars(nf, nw, ns_)
                    if best is None or c < best[0]:
                        best = (c, nf, nw, ns_, p)
                    break
    if best:
        c, nf, nw, ns_, p = best
        pr(f"- Cheapest with P >= 0.80 (rho 0): fcpa6 {nf:,} deals, wide-T {nw:,} deals, strength "
           f"{ns_:,} hands a table a read; P {p:.3f}; ${c:.2f} of reading (the candidate's and the "
           f"incumbent's exploiter readings, both strength reads).")
        out["recommended"] = {"fcpa6": nf, "wide-t": nw, "strength": ns_, "p": p, "usd": c}
        design = {"fcpa6": {"n": nf, "sd": plan["fcpa6"]}, "wide-t": {"n": nw, "sd": plan["wide-t"]},
                  "strength": {"n": ns_, "sd": plan["strength"]}}
        for rho in (-1, 1):
            pr(f"  - the same design at rho {rho:+}: "
               f"{gate_mc(design, {'fcpa6': 0, 'wide-t': 0, 'strength': 2}, taus, rho):.3f}")
        # cost per point of power, one condition at a time, at the design
        pts = {}
        for cond, step in (("fcpa6", 10_000), ("wide-t", 2_000), ("strength", 10_000)):
            n2 = {"fcpa6": nf, "wide-t": nw, "strength": ns_}
            n3 = dict(n2)
            n3[cond] += step
            dp = p_plan(n3["fcpa6"], n3["wide-t"], n3["strength"]) - p
            dc = dollars(n3["fcpa6"], n3["wide-t"], n3["strength"]) - c
            pts[cond] = dc / (100 * dp) if dp > 0 else float("inf")
            pr(f"  - one more point of whole-gate power through {cond}: ${pts[cond]:.3f}")
        out["cost_per_point"] = pts
    else:
        pr("- No design on the grid reaches 0.80.")
    for label, mus in (("+2 strength, Delta 0", (0, 0, 2)), ("+4.6, Delta 0", (0, 0, 4.6)),
                       ("+2, fcpa6 +4, wide-T +10", (4, 10, 2))):
        pr(f"- {label}: limit of P as every N grows: "
           f"{p_plan(10**9, 10**9, 10**9, mus):.3f}")
    pr(f"- For scale: Route L's training to 4,096M cost about $10.57; one full-scale training to "
       f"16,384M about $60 (PLAN.md). The reading is about {100 * dollars(100_000, 50_000, 200_000) / 10.57:.0f}% "
       f"of a 4,096M training even at 100,000 / 50,000 / 200,000.")
    if a.json:
        with open(a.json, "w") as f:
            json.dump(out, f, indent=1, default=float)
            f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
