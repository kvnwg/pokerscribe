"""E1, analyses added after the pre-registered one had run (post hoc; experiments.md, "S0: E1, the
lab bank, results"). Usage, from this directory, after analyze.py:

    python3 posthoc.py > posthoc.txt

1. The training tables with their evaluation covariance from the saved per-hand rows.
   analyze.py's docstring says the tables keep no rows and takes their errors as independent.
   That was wrong: compare.py --save keeps, for every hand, the luck-adjusted difference averaged
   over the 6 replays ("resampled", whose mean is the "replayed 6 times" figure). Every B is read
   against R on the same hands (one seed per table), so the five contrasts' errors are
   correlated, and taking them as independent biases sigma_T down. Here Sigma_E is the
   cluster-robust covariance over decks (compare.py's own standard error, `summary`, extended to
   pairs), and two things are read per table:
   - sigma_T among B1 to B5 (variance.py's method with that Sigma_E);
   - the common offset: the mean of the five contrasts against 0. Its expectation is
     mean(T_B) - T_R, so with no training noise it is 0 up to the shared evaluation error; a
     large |z| says R (or the mean of the B's) sits away from the configuration's mean.
2. LBR6-wide-T on both deal sets (1,301,909 and 1,300,911; 6,000 deals) for R and B1 to B5: the
   mean of the two readings, Sigma_E from the rows of each (the two deal sets independent).
3. E2's readings against the budget. Every run is read at 16M, 32M and 64M on the same deals, so
   the change from one budget to another is paired. For each metric and budget: the mean of the
   six runs, its standard error from Sigma_E (the rows of all eighteen readings) and the runs'
   training sd at that budget. The same for the changes 64M minus 16M, 64M minus 32M and 32M
   minus 16M, run by run.
"""

import gzip
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
import analyze as A  # noqa: E402
import variance as V  # noqa: E402

TABLES = A.TABLES
BS = A.BS
NEW = A.NEW


def load_rows(k, t):
    p = os.path.join(A.RES, f"tables-{k}-{t}.json")
    f = open(p) if os.path.exists(p) else gzip.open(p + ".gz", "rt")
    d = json.load(f)["tables"][t]
    return d["resampled"], d["decks"]


def table_cov(t):
    """Scores (bb/100) and the cluster-robust covariance of B1 to B5's contrasts on table t."""
    rows, decks = {}, None
    for k in BS:
        r, u = load_rows(k, t)
        assert decks is None or u == decks, f"{k} {t}: different decks"
        decks = u
        rows[k] = r
    n = len(decks)
    ids = sorted(set(decks))
    g = len(ids)
    sums = {k: {u: 0.0 for u in ids} for k in BS}
    size = {u: 0 for u in ids}
    for i, u in enumerate(decks):
        size[u] += 1
        for k in BS:
            sums[k][u] += rows[k][i]
    mean = {k: sum(rows[k]) / n for k in BS}
    y = [100 * mean[k] for k in BS]
    dev = {k: {u: sums[k][u] - size[u] * mean[k] for u in ids} for k in BS}
    sig = [[1e4 * g / (g - 1) * sum(dev[a][u] * dev[b][u] for u in ids) / n**2 for b in BS] for a in BS]
    return y, sig


def check_against_out(t, y, sig):
    for i, k in enumerate(BS):
        v = A.table_value(os.path.join(A.RES, f"tables-{k}-{t}.out"))
        assert abs(v[0] - y[i]) < 0.051 and abs(v[1] - math.sqrt(sig[i][i])) < 0.051, (k, t, v, y[i], sig[i][i])


def offset(name, y, sig):
    k = len(y)
    m = sum(y) / k
    var = sum(sig[i][j] for i in range(k) for j in range(k)) / k**2
    z = m / math.sqrt(var)
    print(f"{name}: common offset (mean contrast with R) {m:+.2f} ± {math.sqrt(var):.2f}, z {z:+.2f}")
    return dict(metric=f"common offset, {name}", offset=round(m, 3), se=round(math.sqrt(var), 3), z=round(z, 3))


BUDGETS = ((16, "16M-"), (32, "32M-"), (64, ""))


def budget_trend(metric, kind, seed):
    """Means by budget and the paired changes between budgets, over R and B1 to B5."""
    paths = [os.path.join(A.RES, f"lbr6-{kind}-{k}-{tag}{seed}.csv") for _, tag in BUDGETS for k in NEW]
    y, sig, _ = A.from_rows(paths, "a6")  # bb/100, as in the .out files
    for i, p in enumerate(paths):
        with open(p[: -len(".csv")] + ".out") as f:
            v = float(re.search(r"A6 ([+-][0-9.]+) ±", f.read()).group(1))
        assert abs(v - y[i]) < 0.051, (p, v, y[i])
    k = len(NEW)
    res = []

    def contrast(name, w):
        """w: weights over the 18 readings, one row per run (the run's own value of the contrast).
        The runs' values have evaluation covariance W Sigma_E W' (the same deals throughout) and a
        training sd sigma_c, estimated by variance.py's method of moments. The mean's standard
        error counts both: sqrt(1' W Sigma_E W' 1 / k^2 + sigma_c^2 / k)."""
        n = len(y)
        per_run = [sum(wr[i] * y[i] for i in range(n)) for wr in w]
        sd = [[sum(wa[i] * wb[j] * sig[i][j] for i in range(n) for j in range(n)) for wb in w] for wa in w]
        m = V.mean(per_run)
        s2 = max(0.0, (V.q_stat(per_run) - V.trace_c(sd)) / (k - 1))
        ev = sum(sd[a][b] for a in range(k) for b in range(k)) / k**2
        se = math.sqrt(ev + s2 / k)
        runs = ", ".join(f"{v:+.1f}" for v in per_run)
        z = f"z {m / se:+.2f}; " if "minus" in name else ""
        print(f"{metric}, {name}: {m:+.2f} ± {se:.2f} ({z}evaluation alone ± {math.sqrt(ev):.2f}, "
              f"training sd of the runs' values {math.sqrt(s2):.2f}); by run (R, B1 to B5) {runs}")
        res.append(dict(metric=f"E2 {name}, {metric}", mean=round(m, 3), se=round(se, 3),
                        se_evaluation=round(math.sqrt(ev), 3), sigma_runs=round(math.sqrt(s2), 3),
                        runs=[round(v, 3) for v in per_run]))

    def unit(b, r):
        w = [0.0] * len(y)
        w[b * k + r] = 1.0
        return w

    for b, (it, _) in enumerate(BUDGETS):
        contrast(f"mean at {it}M", [unit(b, r) for r in range(k)])
    for (b1, it1), (b0, it0) in (((2, 64), (0, 16)), ((2, 64), (1, 32)), ((1, 32), (0, 16))):
        contrast(f"{it1}M minus {it0}M", [[a - c for a, c in zip(unit(b1, r), unit(b0, r))] for r in range(k)])
    corr = [sig[i][i + k] / math.sqrt(sig[i][i] * sig[i + k][i + k]) for i in range(k)]
    print(f"{metric}: correlation of a run's evaluation errors at 16M and 32M (same deals), mean {V.mean(corr):+.2f}")
    return res


def main():
    out = []
    print("# E1, post hoc analyses (posthoc.py)\n")
    print("## 1. Training tables, evaluation covariance from the saved per-hand rows\n")
    all_y, all_sig = [0.0] * len(BS), [[0.0] * len(BS) for _ in BS]
    for t in TABLES:
        y, sig = table_cov(t)
        check_against_out(t, y, sig)
        corr = A.corr_of(sig)
        print(f"Table {t}: scores {', '.join(f'{v:+.2f}' for v in y)}; mean correlation of the evaluation errors {corr:+.3f}")
        r = V.estimate(f"Table {t}, rows", y, sig, A.GRID_TB, "Contrasts with R; Sigma_E from the per-hand rows (decks as clusters).")
        out.append(r)
        out.append(offset(f"table {t}", y, sig))
        for i in range(len(BS)):
            all_y[i] += y[i] / len(TABLES)
            for j in range(len(BS)):
                all_sig[i][j] += sig[i][j] / len(TABLES) ** 2
        print()
    print(f"Mean of the seven tables: mean correlation of the evaluation errors {A.corr_of(all_sig):+.3f}")
    out.append(V.estimate("Mean of the seven tables, rows", all_y, all_sig, A.GRID_TB,
                          "Tables independent of each other (separate seeds); Sigma_E from the rows."))
    out.append(offset("mean of the seven tables", all_y, all_sig))
    print()

    print("## 2. LBR6-wide-T A6 on both deal sets (6,000 deals), R and B1 to B5\n")
    n1, y1, s1 = A.widet(1301909, NEW)
    n2, y2, s2 = A.widet(1300911, NEW)
    assert n1 == n2 == NEW
    y = [(a + b) / 2 for a, b in zip(y1, y2)]
    sig = [[(s1[i][j] + s2[i][j]) / 4 for j in range(len(NEW))] for i in range(len(NEW))]
    out.append(V.estimate("LBR6-wide-T A6, mean of 1,301,909 and 1,300,911 (R, B1 to B5)", y, sig, A.GRID_WIDE,
                          "Both deal sets' rows; the two sets independent."))
    print()

    print("## 3. E2: the readings against the budget, paired on the same deals (R and B1 to B5)\n")
    for metric, kind, seed in (("LBR6-wide-T A6, 3,000 deals", "widet", 1301909),
                               ("LBR6 fcpa6 A6, 20,000 deals", "fcpa6", 1301905)):
        out.extend(budget_trend(metric, kind, seed))
        print()
    json.dump(out, open(os.path.join(HERE, "posthoc.json") if "BANK_RES" not in os.environ
                        else os.path.join(os.path.dirname(A.JSON_OUT), "posthoc.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
