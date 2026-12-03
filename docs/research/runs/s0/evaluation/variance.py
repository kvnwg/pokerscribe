"""Training variance per metric from the stored runs (declared.md, D2; post hoc).

Model, per metric: the score of run k is m + T_k + E_k, with T_k the training effect (sd
sigma_T, independent across runs) and E_k the evaluation error (covariance Sigma_E across runs,
from the per-deal rows where they are kept, else from the reported standard errors).
With K runs, Q = sum_k (y_k - mean)^2 has expectation (K - 1) sigma_T^2 + tr(C Sigma_E),
C the centering matrix. Estimate: sigma_T^2 = max(0, (Q - tr(C Sigma_E)) / (K - 1)).
95% interval: every sigma_T on a grid whose simulated Q has the observed Q between its 2.5%
and 97.5% points.

Only runs of one algorithm enter: I and A (index layout) and D (dense layout, the full
average; equal to the index bit for bit on one thread), k10 lab spec, 64M iterations, seed 1,
4 threads (`runs/phase8b/s1a/`). Usage: python variance.py > variance.txt (writes
variance.json beside it).
"""

import csv
import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
S1A = os.path.join(HERE, "..", "..", "phase8b", "s1a")
FA = os.path.join(S1A, "full_average", "results")
FC = os.path.join(S1A, "free_check")


def mean(x):
    return sum(x) / len(x)


def cov(x, y):
    mx, my = mean(x), mean(y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (len(x) - 1)


def chol(a):
    n = len(a)
    l_ = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = a[i][j] - sum(l_[i][k] * l_[j][k] for k in range(j))
            l_[i][j] = math.sqrt(max(s, 0.0)) if i == j else (s / l_[j][j] if l_[j][j] > 0 else 0.0)
    return l_


def q_stat(y):
    m = mean(y)
    return sum((v - m) ** 2 for v in y)


def trace_c(sig):
    k = len(sig)
    tr = sum(sig[i][i] for i in range(k))
    tot = sum(sig[i][j] for i in range(k) for j in range(k))
    return tr - tot / k


def interval(q_obs, sig_e, grid, draws=20000, seed=1):
    """sigma_T values not rejected at 5% (two-sided) by the simulated Q."""
    rng = random.Random(seed)
    k = len(sig_e)
    keep = []
    for s in grid:
        cov_ = [[sig_e[i][j] + (s * s if i == j else 0.0) for j in range(k)] for i in range(k)]
        l_ = chol(cov_)
        qs = []
        for _ in range(draws):
            z = [rng.gauss(0, 1) for _ in range(k)]
            y = [sum(l_[i][j] * z[j] for j in range(i + 1)) for i in range(k)]
            qs.append(q_stat(y))
        qs.sort()
        lo, hi = qs[int(0.025 * draws)], qs[int(0.975 * draws) - 1]
        if lo <= q_obs <= hi:
            keep.append(s)
    return (min(keep), max(keep)) if keep else (None, None)


def estimate(name, y, sig_e, grid, note):
    k = len(y)
    q = q_stat(y)
    tc = trace_c(sig_e)
    s2 = max(0.0, (q - tc) / (k - 1))
    lo, hi = interval(q, sig_e, grid)
    # The evaluation error of one run's contrast with the others: the mean over runs of
    # (C Sigma_E C)_kk, the part of each run's deviation that is evaluation noise.
    ev = math.sqrt(tc / (k - 1))
    out = {
        "metric": name,
        "runs": k,
        "scores": [round(v, 3) for v in y],
        "Q": round(q, 3),
        "evaluation_part_of_Q": round(tc, 3),
        "sigma_T": round(math.sqrt(s2), 3),
        "sigma_T_95": [lo, hi],
        "evaluation_sd_per_run": round(ev, 3),
        "note": note,
    }
    print(
        f"{name}: runs {k}, scores {', '.join(f'{v:+.2f}' for v in y)}; "
        f"sigma_T {math.sqrt(s2):.2f} (95%: {lo} to {hi}); evaluation sd a run {ev:.2f}. {note}"
    )
    return out


def wide_t(column):
    rows = {}
    for k in "IAD":
        with open(os.path.join(FA, f"lbr6-widet-{k}-1301909.csv")) as f:
            rows[k] = [float(r[column]) / int(r["hands"]) for r in csv.DictReader(f)]
    n = len(rows["I"])
    y = [mean(rows[k]) for k in "IAD"]
    sig = [[cov(rows[a], rows[b]) / n for b in "IAD"] for a in "IAD"]
    return y, sig, n


def main():
    results = []
    grid_wide = [x * 0.5 for x in range(0, 241)]  # 0 to 120 bb/100
    for column, label in (("a6", "A6"), ("all_in_equity", "all-in equity"), ("actual", "actual")):
        y, sig, n = wide_t(column)
        results.append(
            estimate(
                f"LBR6-wide-T ({label}), 3,000 deals, seed 1,301,909",
                y,
                sig,
                grid_wide,
                f"Evaluation covariance from the {n} per-deal rows (paired by deal).",
            )
        )
    br6 = {}
    for k, path in (
        ("I", os.path.join(FC, "results", "br6-I.json")),
        ("A", os.path.join(FC, "results", "br6-A.json")),
        ("D", os.path.join(FA, "br6-D.json")),
    ):
        v = json.load(open(path))["value"]
        br6[k] = (v["bb_per_100"], v["std_err"])
    y = [br6[k][0] for k in "IAD"]
    grid_br = [x * 0.05 for x in range(0, 201)]
    results.append(
        estimate(
            "BR6 (256M iterations, 1M valuation hands)",
            y,
            [[br6[a][1] ** 2 if a == b else 0.0 for b in "IAD"] for a in "IAD"],
            grid_br,
            "Evaluation errors taken as independent (the valuation hands share a seed, so "
            "this overstates them and understates sigma_T); the best response's own training "
            "noise is not in its standard error and lands in sigma_T: an upper bound on "
            "training noise, given the evaluation part.",
        )
    )
    results.append(
        estimate(
            "BR6, evaluation error taken as zero",
            y,
            [[0.0] * 3 for _ in range(3)],
            grid_br,
            "The other extreme: all of the spread counted as training noise.",
        )
    )
    fc = json.load(open(os.path.join(FC, "free_check.json")))
    lb = fc["lbr6"]
    pooled = fc["lbr6_paired_pooled"]["A minus I"]
    print("LBR6 fcpa6 pooled A minus I:", pooled)
    d, se = pooled["a6"]["bb_per_100"], pooled["a6"]["se"]
    ia = [lb[f"fcpa6-{k}-1301905"]["a6"]["bb_per_100"] for k in "IA"]
    # Two runs: Q = d^2 / 2 and the evaluation part se^2 / 2, so the run scores are taken as
    # +-d/2 about their mean with that covariance.
    results.append(
        estimate(
            "LBR6 fcpa6, 2 x 20,000 deals (seeds 1,301,905 and 1,301,906), paired",
            [d / 2, -d / 2],
            [[se * se / 4, -se * se / 4], [-se * se / 4, se * se / 4]],
            [x * 0.1 for x in range(0, 401)],
            f"Two runs only (I {ia[0]:+.2f}, A {ia[1]:+.2f} on seed 1,301,905): one degree of freedom.",
        )
    )
    ar = fc["arena"]["A"]
    print("arena A:", {k: ar[k] for k in ar if not isinstance(ar[k], (list, dict))})
    for x, s, label in ((ar["x"], ar["se"], "plain"), (ar["aivat"], ar["aivat_se"], "AIVAT")):
        results.append(
            estimate(
                f"Arena, A at one seat among five I, 400,000 deals ({label})",
                [x / 2, -x / 2],
                [[s * s / 4, -s * s / 4], [-s * s / 4, s * s / 4]],
                [x_ * 0.01 for x_ in range(0, 401)],
                "One pair: x = T_A - T_I + E, so the same algebra as two runs.",
            )
        )
    json.dump(results, open(os.path.join(HERE, "variance.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
