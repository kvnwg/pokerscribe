"""E1 and E2's analysis, written before any bank result (experiments.md, "S0: E1 and E2, the lab
bank, pre-registered (3 Dec 2026)" and its amendment). Usage, from this directory:

    python3 analyze.py > analysis.txt        # also writes analysis.json

Method: `../variance.py` (declared.md, D2). A run's score is the configuration's mean plus a
training effect (sd sigma_T) plus evaluation error (covariance Sigma_E across runs). sigma_T by
the method of moments, its 95% interval by test inversion.

Choices fixed here, before the results:
- Runs read on the same deals share their deals' luck; Sigma_E comes from the per-deal rows
  where they are kept (LBR6, the new runs and I, A and D's wide-T rows).
- LBR6 fcpa6 is scored on 40,000 deals (seeds 1,301,905 and 1,301,906, averaged). I and A's
  rows were not kept: their variances come from their standard errors, their covariance from
  the free check's paired standard error of A minus I, and their covariance with a new run
  from the mean correlation of the new runs' evaluation errors.
- BR6, the arena and the training tables keep no rows: their evaluation errors are taken as
  independent (the variance.py default, which understates sigma_T when the errors are
  positively correlated, as on shared deals), and the other extreme (no evaluation error, all
  of the spread counted as training) is printed beside it.
- The arena and the tables give each B's contrast with R, so K = 5 there.
- Pooling check: on LBR6-wide-T (1,301,909) and BR6, the new runs' mean against I, A and D's,
  with the variance of that difference computed from the new runs' own sigma_T (K = 6) and the
  evaluation covariance. |z| over 2.5: I, A and D are reported but not pooled.
- Every metric is also given on the new runs alone (one build of the tables, one set of
  binaries).
- The counts of calibrate.py's tables 3 and 4 are recomputed with each metric's measured
  sigma_T (point and upper 95% end) and its measured evaluation sd a run.
"""

import csv
import glob
import gzip
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import variance as V  # noqa: E402

# BANK_RES and BANK_JSON point the script at results outside the repository while the bank runs.
RES = os.environ.get("BANK_RES", os.path.join(HERE, "results"))
JSON_OUT = os.environ.get("BANK_JSON", os.path.join(HERE, "analysis.json"))
S1A = os.path.join(HERE, "..", "..", "..", "phase8b", "s1a")
FA = os.path.join(S1A, "full_average", "results")
FC = os.path.join(S1A, "free_check")
NEW = ["R", "B1", "B2", "B3", "B4", "B5"]
BS = NEW[1:]
OLD = ["I", "A", "D"]
OUT = []


def have(path):
    return os.path.exists(path) or os.path.exists(path + ".gz")


def opn(path):
    """The file, or its gzip copy (sync.sh compresses result files over 100 kB)."""
    return open(path) if os.path.exists(path) else gzip.open(path + ".gz", "rt")


def deal_rows(path, column):
    with opn(path) as f:
        return [float(r[column]) / int(r["hands"]) for r in csv.DictReader(f)]


def from_rows(paths, column):
    """Scores and the evaluation covariance of runs read on the same deals."""
    rows = [deal_rows(p, column) for p in paths]
    n = len(rows[0])
    assert all(len(r) == n for r in rows), "runs read on different numbers of deals"
    y = [V.mean(r) for r in rows]
    sig = [[V.cov(a, b) / n for b in rows] for a in rows]
    return y, sig, n


def corr_of(sig):
    k = len(sig)
    out = []
    for i in range(k):
        for j in range(i + 1, k):
            out.append(sig[i][j] / math.sqrt(sig[i][i] * sig[j][j]))
    return sum(out) / len(out) if out else float("nan")


def est(name, y, sig, grid, note):
    if len(y) < 2:
        print(f"{name}: fewer than 2 runs, skipped")
        return None
    r = V.estimate(name, y, sig, grid, note)
    OUT.append(r)
    return r


def widet(seed, runs, column="a6"):
    paths, names = [], []
    for k in runs:
        p = os.path.join(FA if k in OLD else RES, f"lbr6-widet-{k}-{seed}.csv")
        if have(p):
            paths.append(p)
            names.append(k)
    if len(paths) < 2:
        return names, [], []
    y, sig, _ = from_rows(paths, column)
    return names, y, sig


GRID_WIDE = [x * 0.5 for x in range(0, 241)]
GRID_BR = [x * 0.05 for x in range(0, 201)]
GRID_FC = [x * 0.1 for x in range(0, 401)]
GRID_AR = [x * 0.01 for x in range(0, 401)]
GRID_TB = [x * 0.25 for x in range(0, 241)]


def section_widet():
    print("## LBR6-wide-T\n")
    res = {}
    for seed, runs in ((1301909, OLD + NEW), (1300911, NEW)):
        for column, label in (("a6", "A6"), ("all_in_equity", "all-in equity")):
            names, y, sig = widet(seed, runs, column)
            if y:
                r = est(f"LBR6-wide-T {label}, 3,000 deals, seed {seed:,} ({', '.join(names)})", y, sig,
                        GRID_WIDE, "Evaluation covariance from the per-deal rows.")
                res[(seed, column, "all")] = (names, y, sig, r)
            if seed == 1301909:
                names, y, sig = widet(seed, NEW, column)
                if y:
                    r = est(f"LBR6-wide-T {label}, seed {seed:,}, new runs only ({', '.join(names)})", y, sig,
                            GRID_WIDE, "One build of the tables.")
                    res[(seed, column, "new")] = (names, y, sig, r)
    # The two deal sets over the runs read on both.
    a = widet(1301909, NEW)
    b = widet(1300911, NEW)
    both = [k for k in a[0] if k in b[0]]
    if len(both) >= 3:
        ya = [a[1][a[0].index(k)] for k in both]
        yb = [b[1][b[0].index(k)] for k in both]
        ma, mb = V.mean(ya), V.mean(yb)
        r = sum((p - ma) * (q - mb) for p, q in zip(ya, yb)) / math.sqrt(
            sum((p - ma) ** 2 for p in ya) * sum((q - mb) ** 2 for q in yb))
        print(f"\nThe two deal sets, A6, over {', '.join(both)}: correlation {r:+.3f} "
              f"(1,301,909: {', '.join(f'{v:+.1f}' for v in ya)}; 1,300,911: {', '.join(f'{v:+.1f}' for v in yb)})")
        OUT.append({"metric": "LBR6-wide-T two deal sets", "runs": both, "corr": round(r, 3),
                    "scores_1301909": [round(v, 2) for v in ya], "scores_1300911": [round(v, 2) for v in yb]})
    print()
    return res


def fcpa6_scores():
    """40,000-deal A6 scores and Sigma_E for I, A and the new runs."""
    names, y, sig_new = [], [], None
    rows05 = [(k, os.path.join(RES, f"lbr6-fcpa6-{k}-1301905.csv")) for k in NEW]
    rows06 = [(k, os.path.join(RES, f"lbr6-fcpa6-{k}-1301906.csv")) for k in NEW]
    ks = [k for (k, p), (_, q) in zip(rows05, rows06) if have(p) and have(q)]
    if len(ks) >= 2:
        y5, s5, _ = from_rows([os.path.join(RES, f"lbr6-fcpa6-{k}-1301905.csv") for k in ks], "a6")
        y6, s6, _ = from_rows([os.path.join(RES, f"lbr6-fcpa6-{k}-1301906.csv") for k in ks], "a6")
        y = [(a + b) / 2 for a, b in zip(y5, y6)]
        sig_new = [[(s5[i][j] + s6[i][j]) / 4 for j in range(len(ks))] for i in range(len(ks))]
        names = ks
    fc = json.load(open(os.path.join(FC, "free_check.json")))
    lb = fc["lbr6"]
    old = {}
    for k in ("I", "A"):
        a5, a6_ = lb[f"fcpa6-{k}-1301905"]["a6"], lb[f"fcpa6-{k}-1301906"]["a6"]
        old[k] = ((a5["bb_per_100"] + a6_["bb_per_100"]) / 2, (a5["se"] ** 2 + a6_["se"] ** 2) / 4)
    pair = fc["lbr6_paired_pooled"]["A minus I"]["a6"]["se"]
    cov_ia = (old["I"][1] + old["A"][1] - pair**2) / 2
    return names, y, sig_new, old, cov_ia


def section_fcpa6():
    print("## LBR6 fcpa6, A6, 40,000 deals (seeds 1,301,905 and 1,301,906)\n")
    names, y, sig_new, old, cov_ia = fcpa6_scores()
    if not names:
        print("No new runs read yet.\n")
        return
    rho = corr_of(sig_new)
    rho_ia = cov_ia / math.sqrt(old["I"][1] * old["A"][1])
    print(f"Mean correlation of the new runs' evaluation errors {rho:.3f}; I and A's, from the paired SE, {rho_ia:.3f}.")
    est(f"LBR6 fcpa6, new runs only ({', '.join(names)})", y, sig_new, GRID_FC, "Rows kept.")
    allk = ["I", "A"] + names
    ally = [old["I"][0], old["A"][0]] + y
    v = [old["I"][1], old["A"][1]] + [sig_new[i][i] for i in range(len(names))]
    sig = [[0.0] * len(allk) for _ in allk]
    for i in range(len(allk)):
        for j in range(len(allk)):
            if i == j:
                sig[i][j] = v[i]
            elif i >= 2 and j >= 2:
                sig[i][j] = sig_new[i - 2][j - 2]
            elif {i, j} == {0, 1}:
                sig[i][j] = cov_ia
            else:
                sig[i][j] = rho * math.sqrt(v[i] * v[j])
    est(f"LBR6 fcpa6 ({', '.join(allk)})", ally, sig, GRID_FC,
        "I and A without rows: their covariances as described in the docstring.")
    print()


def br6_value(path):
    v = json.load(opn(path))["value"]
    return v["bb_per_100"], v["std_err"]


def section_br6():
    print("## BR6 (256M iterations, 1M valuation hands)\n")
    vals = {}
    for k, p in (("I", os.path.join(FC, "results", "br6-I.json")), ("A", os.path.join(FC, "results", "br6-A.json")),
                 ("D", os.path.join(FA, "br6-D.json"))):
        vals[k] = br6_value(p)
    for k in NEW:
        p = os.path.join(RES, f"br6-{k}.json")
        if have(p):
            vals[k] = br6_value(p)
    res = {}
    for label, ks in (("all", [k for k in OLD + NEW if k in vals]), ("new", [k for k in NEW if k in vals])):
        y = [vals[k][0] for k in ks]
        indep = [[vals[a][1] ** 2 if a == b else 0.0 for b in ks] for a in ks]
        r = est(f"BR6 ({', '.join(ks)})", y, indep, GRID_BR, "Evaluation errors independent.")
        est(f"BR6 ({', '.join(ks)}), no evaluation error", y, [[0.0] * len(ks) for _ in ks], GRID_BR,
            "All of the spread counted as training.")
        res[label] = (ks, y, indep, r)
    print()
    return res


def arena_value(path):
    """The candidate's result (agent 1, one seat among five R): the main figure (all-in equity,
    one sample a deal) as the plain one, and AIVAT beside it."""
    d = json.load(opn(path))
    d = d.get("report", d)  # --out writes the report itself; stdout wraps it in "report"
    r = [a for a in d["results"] if a["index"] == 1]
    assert len(r) == 1 and r[0]["seats"] == 1, path
    r = r[0]
    return dict(x=r["bb_per_100"], se=r["se"], aivat=r["aivat"]["bb_per_100"], aivat_se=r["aivat"]["se"])


def section_arena():
    print("## Arena, each B at one seat among five R, 400,000 deals (seed 1,301,903)\n")
    xs = {k: arena_value(os.path.join(RES, f"arena-{k}.json")) for k in BS if have(os.path.join(RES, f"arena-{k}.json"))}
    ks = list(xs)
    for k in ks:
        a = xs[k]
        print(f"{k}: plain {a['x']:+.3f} ± {a['se']:.3f}, AIVAT {a['aivat']:+.3f} ± {a['aivat_se']:.3f} bb/100")
    for key, sekey, label in (("x", "se", "plain"), ("aivat", "aivat_se", "AIVAT")):
        y = [xs[k][key] for k in ks]
        se = [xs[k][sekey] for k in ks]
        est(f"Arena {label} ({', '.join(ks)})", y, [[se[i] ** 2 if i == j else 0.0 for j in range(len(ks))] for i in range(len(ks))],
            GRID_AR, "Contrasts with R; evaluation errors independent.")
        est(f"Arena {label} ({', '.join(ks)}), no evaluation error", y, [[0.0] * len(ks) for _ in ks], GRID_AR,
            "All of the spread counted as training.")
    print()


REPLAYED = re.compile(r"replayed 6 times\s+([+-]?[\d.]+)\s+±\s+([\d.]+)")
TABLES = ["mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247"]


def table_value(path):
    for line in opn(path):
        if line.startswith("ALL"):
            m = REPLAYED.search(line)
            if m:
                return float(m.group(1)), float(m.group(2))
    return None


def section_tables():
    print("## Training tables, compare.py of each B against R, 6,000 hands, the replayed-6-times figure\n")
    per = {}
    for t in TABLES:
        vals = {}
        for k in BS:
            p = os.path.join(RES, f"tables-{k}-{t}.out")
            if have(p) and have(os.path.join(RES, f"tables-{k}-{t}.json")):
                v = table_value(p)
                if v:
                    vals[k] = v
        per[t] = vals
        ks = list(vals)
        y = [vals[k][0] for k in ks]
        est(f"Table {t} ({', '.join(ks)})", y, [[vals[a][1] ** 2 if a == b else 0.0 for b in ks] for a in ks], GRID_TB,
            "Contrasts with R; evaluation errors independent.")
    ks = [k for k in BS if all(k in per[t] for t in TABLES)]
    y = [V.mean([per[t][k][0] for t in TABLES]) for k in ks]
    se = [math.sqrt(sum(per[t][k][1] ** 2 for t in TABLES)) / len(TABLES) for k in ks]
    est(f"Mean of the seven tables ({', '.join(ks)})", y, [[se[i] ** 2 if i == j else 0.0 for j in range(len(ks))] for i in range(len(ks))],
        GRID_TB, "Tables independent of each other.")
    print()


def pooling_check(name, names, y, sig, new_sigma_t):
    if not all(k in names for k in OLD) or sum(k in names for k in NEW) < 2:
        print(f"Pooling check, {name}: not enough runs yet.")
        return
    w = [(-1 / 3 if k in OLD else 1 / sum(k in NEW for k in names)) for k in names]
    var = sum(w[i] * w[j] * (sig[i][j] + (new_sigma_t**2 if i == j else 0.0)) for i in range(len(w)) for j in range(len(w)))
    d = sum(wi * yi for wi, yi in zip(w, y))
    z = d / math.sqrt(var)
    verdict = "pooled" if abs(z) <= 2.5 else "NOT pooled (reported apart)"
    print(f"Pooling check, {name}: new runs' mean minus I, A and D's {d:+.2f} ± {math.sqrt(var):.2f}, z {z:+.2f}: {verdict}.")
    OUT.append({"metric": f"pooling check, {name}", "difference": round(d, 3), "se": round(math.sqrt(var), 3),
                "z": round(z, 3), "pooled": abs(z) <= 2.5})


def section_e2():
    print("## E2, training sd against the budget (R and B1 to B5)\n")
    rows = []
    for it, tag in ((16, "16M-"), (32, "32M-"), (64, "")):
        for metric, kind, seed, grid in (("LBR6-wide-T A6, 3,000 deals", "widet", 1301909, GRID_WIDE),
                                         ("LBR6 fcpa6 A6, 20,000 deals", "fcpa6", 1301905, GRID_FC)):
            paths = [os.path.join(RES, f"lbr6-{kind}-{k}-{tag}{seed}.csv") for k in NEW]
            ks = [k for k, p in zip(NEW, paths) if have(p)]
            if len(ks) < 2:
                continue
            y, sig, _ = from_rows([p for p in paths if have(p)], "a6")
            r = est(f"E2 {metric}, {it}M ({', '.join(ks)})", y, sig, grid, "")
            rows.append((metric, it, r["sigma_T"] if r else None))
    for metric in ("LBR6-wide-T A6, 3,000 deals", "LBR6 fcpa6 A6, 20,000 deals"):
        pts = [(math.log(it), math.log(s)) for m, it, s in rows if m == metric and s and s > 0]
        if len(pts) >= 2:
            mx, my = V.mean([p[0] for p in pts]), V.mean([p[1] for p in pts])
            slope = sum((a - mx) * (b - my) for a, b in pts) / sum((a - mx) ** 2 for a, _ in pts)
            print(f"{metric}: slope of log sigma_T against log iterations {slope:+.2f} over {len(pts)} budgets "
                  f"(budgets with sigma_T 0 left out).")
            OUT.append({"metric": f"E2 slope, {metric}", "slope": round(slope, 3), "points": len(pts)})
    print()


def section_counts(measured):
    """calibrate.py's tables 3 and 4 with the measured sigma_T and evaluation sd."""
    import calibrate as C

    metrics = {}
    for name, r, d in measured:
        if r is None:
            continue
        hi = r["sigma_T_95"][1] if r["sigma_T_95"][1] is not None else r["sigma_T"]
        metrics[name] = dict(se=r["evaluation_sd_per_run"], st=(0.0, r["sigma_T"], hi), d=d)
    if not metrics:
        return
    C.METRICS.clear()
    C.METRICS.update(metrics)
    print("# calibrate.py's tables 3 and 4 with the measured values (sigma_T: 0, point, upper 95%)\n")
    C.table_runs()
    C.table_tiers()


def main():
    print("# E1 and E2, the lab bank: analysis (analyze.py)\n")
    steps = os.path.join(RES, "steps.jsonl")
    if have(steps):
        print("Steps done: " + ", ".join(json.loads(line)["step"] for line in open(steps)) + "\n")
    wt = section_widet()
    section_fcpa6()
    br = section_br6()
    section_arena()
    section_tables()
    print("## Pooling checks\n")
    k = (1301909, "a6", "all")
    if k in wt and (1301909, "a6", "new") in wt and wt[(1301909, "a6", "new")][3]:
        names, y, sig, _ = wt[k]
        pooling_check("LBR6-wide-T A6 (1,301,909)", names, y, sig, wt[(1301909, "a6", "new")][3]["sigma_T"])
    if br.get("new") and br["new"][3]:
        names, y, sig, _ = br["all"]
        pooling_check("BR6", names, y, sig, br["new"][3]["sigma_T"])
    print()
    section_e2()
    by = {r["metric"]: r for r in OUT if "sigma_T" in r}
    measured = []
    for prefix, label, d in (("LBR6-wide-T A6, 3,000 deals, seed 1,301,909 (", "LBR6-wide-T A6, 3,000 deals", (20.0, 33.0)),
                             ("BR6 (I", "BR6", (4.2, 2.0)),
                             ("LBR6 fcpa6 (I", "LBR6 fcpa6, 40,000 deals", (5.0, 3.5)),
                             ("Arena plain (", "Arena among five, 400,000 deals", (1.0, 2.0))):
        hits = [r for m, r in by.items() if m.startswith(prefix) and "no evaluation" not in m]
        measured.append((label, hits[0] if hits else None, d))
    section_counts(measured)
    if br.get("all") and br["all"][3]:
        s = br["all"][3]["sigma_T"]
        print(f"\nE2's BR6 on the 16M files: {'yes' if s > 1 else 'no'} (E1's BR6 sigma_T {s:.2f}; the rule: above 1).")
    json.dump(OUT, open(JSON_OUT, "w"), indent=1)


if __name__ == "__main__":
    main()
