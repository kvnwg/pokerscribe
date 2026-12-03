"""E1b, the no-pruning lab bank: the analysis, written before any of its runs (experiments.md,
"S0: E1b, the no-pruning lab bank, pre-registered (3 Dec 2026)"). Usage, from this directory:

    python3 analyze.py > analysis.txt        # also writes analysis.json

E1's method (`../bank/analyze.py`, `../variance.py`: sigma_T by the method of moments, its 95%
interval by test inversion) on N0 to N5, K = 6, with what E1 learned written in before the data:

- LBR6-wide-T A6 on 1,301,909 and on 1,300,911 (3,000 deals each), on both together (6,000 deals:
  the mean of the two readings, Sigma_E = (Sigma_1 + Sigma_2) / 4), and all-in equity on
  1,301,909. Sigma_E from the per-deal rows. The two deal sets' correlation over the six runs.
- LBR6 fcpa6 A6, 40,000 deals (1,301,905 and 1,301,906 averaged), Sigma_E from the rows.
- BR6: evaluation errors independent (each reading's own SE), with the other extreme (no
  evaluation error, all of the spread counted as training) beside it.
- The arena (each of N1 to N5 at one seat among five N0): the five contrasts, errors
  independent, plain and AIVAT (AIVAT beside the plain figure, never alone).
- The training tables (`compare.py` of each of N1 to N5 against N0): the five contrasts with
  Sigma_E from the per-hand rows, decks as clusters (E1's post hoc method, `../bank/posthoc.py`,
  here fixed before the data), per table and for the mean of the seven; and N0's common offset
  on each table (the mean of the five contrasts against 0).
- The counts of `calibrate.py`'s tables 3 and 4 with these values, at E1's margins.

Secondary, deciding nothing (reported for Kevin and S1b.0): pruning at -3M against none, as a
case-B comparison with six runs an arm at equal iterations. E1's R and B1 to B5 (pruning) against
N0 to N5 (none), read on the same deals: Delta = mean(none) - mean(pruning) on LBR6-wide-T (each
deal set and both), LBR6 fcpa6 (40,000 deals) and BR6. Its variance is w' Sigma_E w (Sigma_E over
the twelve readings: from the rows, which share the deals; for BR6 independent) plus
sigma_T^2 (1/6 + 1/6), sigma_T^2 the mean of the two banks' method-of-moments estimates. Read as
Delta ± SE, z, and a 95% interval with t on 10 degrees of freedom (2.228). And the trainers'
speed: iterations a second and container-hours to 64M, each bank's mean.
"""

import gzip
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "bank"))
import analyze as A  # noqa: E402  (E1's: from_rows, readers, grids, the counts)
import variance as V  # noqa: E402

RES = os.environ.get("BANK_RES", os.path.join(HERE, "results"))
JSON_OUT = os.environ.get("BANK_JSON", os.path.join(HERE, "analysis.json"))
E1 = os.path.join(HERE, "..", "bank", "results")
NP = ["N0", "N1", "N2", "N3", "N4", "N5"]
NS = NP[1:]
PR = ["R", "B1", "B2", "B3", "B4", "B5"]
TABLES = A.TABLES
OUT = []


def p(res, name):
    return os.path.join(res, name)


def est(name, y, sig, grid, note=""):
    r = V.estimate(name, y, sig, grid, note)
    OUT.append(r)
    return r


def rows(res, kind, names, seed, column="a6"):
    """Scores and Sigma_E (bb/100) of runs read on the same deals."""
    return A.from_rows([p(res, f"lbr6-{kind}-{k}-{seed}.csv") for k in names], column)[:2]


def two_sets(res, kind, names, seeds, column="a6"):
    y1, s1 = rows(res, kind, names, seeds[0], column)
    y2, s2 = rows(res, kind, names, seeds[1], column)
    k = len(names)
    return [(a + b) / 2 for a, b in zip(y1, y2)], [[(s1[i][j] + s2[i][j]) / 4 for j in range(k)] for i in range(k)]


def section_lbr6():
    print("## LBR6 (N0 to N5)\n")
    got = {}
    for seed in (1301909, 1300911):
        y, s = rows(RES, "widet", NP, seed)
        got[("widet", seed)] = est(f"LBR6-wide-T A6, 3,000 deals, seed {seed:,} (N0 to N5)", y, s, A.GRID_WIDE,
                                   "Sigma_E from the per-deal rows.")
    y, s = two_sets(RES, "widet", NP, (1301909, 1300911))
    got[("widet", "both")] = est("LBR6-wide-T A6, 6,000 deals, both deal sets (N0 to N5)", y, s, A.GRID_WIDE,
                                 "The mean of the two readings; the deal sets independent.")
    y, s = rows(RES, "widet", NP, 1301909, "all_in_equity")
    est("LBR6-wide-T all-in equity, 3,000 deals, seed 1,301,909 (N0 to N5)", y, s, A.GRID_WIDE, "Rows.")
    ya, _ = rows(RES, "widet", NP, 1301909)
    yb, _ = rows(RES, "widet", NP, 1300911)
    ma, mb = V.mean(ya), V.mean(yb)
    c = sum((u - ma) * (v - mb) for u, v in zip(ya, yb)) / math.sqrt(
        sum((u - ma) ** 2 for u in ya) * sum((v - mb) ** 2 for v in yb))
    print(f"The two wide-T deal sets over N0 to N5: correlation {c:+.3f}")
    OUT.append({"metric": "LBR6-wide-T two deal sets (N0 to N5)", "corr": round(c, 3)})
    y, s = two_sets(RES, "fcpa6", NP, (1301905, 1301906))
    print(f"LBR6 fcpa6: mean correlation of the evaluation errors {A.corr_of(s):+.3f}")
    got[("fcpa6", "both")] = est("LBR6 fcpa6 A6, 40,000 deals (N0 to N5)", y, s, A.GRID_FC, "Rows kept.")
    print()
    return got


def br6_scores(res, names):
    return [A.br6_value(p(res, f"br6-{k}.json")) for k in names]


def section_br6():
    print("## BR6 (256M iterations, 1M valuation hands; N0 to N5)\n")
    v = br6_scores(RES, NP)
    y = [a for a, _ in v]
    r = est("BR6 (N0 to N5)", y, [[v[i][1] ** 2 if i == j else 0.0 for j in range(6)] for i in range(6)], A.GRID_BR,
            "Evaluation errors independent.")
    est("BR6 (N0 to N5), no evaluation error", y, [[0.0] * 6 for _ in range(6)], A.GRID_BR,
        "All of the spread counted as training.")
    print()
    return r


def section_arena():
    print("## Arena, each of N1 to N5 at one seat among five N0, 400,000 deals (seed 1,301,903)\n")
    xs = {k: A.arena_value(p(RES, f"arena-{k}.json")) for k in NS}
    for k in NS:
        a = xs[k]
        print(f"{k}: plain {a['x']:+.3f} ± {a['se']:.3f}, AIVAT {a['aivat']:+.3f} ± {a['aivat_se']:.3f} bb/100")
    got = {}
    for key, sekey, label in (("x", "se", "plain"), ("aivat", "aivat_se", "AIVAT")):
        y = [xs[k][key] for k in NS]
        se = [xs[k][sekey] for k in NS]
        got[label] = est(f"Arena {label} (N1 to N5)", y, [[se[i] ** 2 if i == j else 0.0 for j in range(5)] for i in range(5)],
                         A.GRID_AR, "Contrasts with N0; evaluation errors independent.")
        est(f"Arena {label} (N1 to N5), no evaluation error", y, [[0.0] * 5 for _ in range(5)], A.GRID_AR,
            "All of the spread counted as training.")
    print()
    return got


def load_rows(k, t):
    f = p(RES, f"tables-{k}-{t}.json")
    d = json.load(open(f) if os.path.exists(f) else gzip.open(f + ".gz", "rt"))["tables"][t]
    return d["resampled"], d["decks"]


def table_cov(t):
    """Scores (bb/100) and the cluster-robust covariance over decks of N1 to N5's contrasts."""
    rws, decks = {}, None
    for k in NS:
        r, u = load_rows(k, t)
        assert decks is None or u == decks, f"{k} {t}: different decks"
        decks, rws[k] = u, r
    n = len(decks)
    ids = sorted(set(decks))
    g = len(ids)
    sums = {k: {u: 0.0 for u in ids} for k in NS}
    size = {u: 0 for u in ids}
    for i, u in enumerate(decks):
        size[u] += 1
        for k in NS:
            sums[k][u] += rws[k][i]
    mean = {k: sum(rws[k]) / n for k in NS}
    y = [100 * mean[k] for k in NS]
    dev = {k: {u: sums[k][u] - size[u] * mean[k] for u in ids} for k in NS}
    sig = [[1e4 * g / (g - 1) * sum(dev[a][u] * dev[b][u] for u in ids) / n**2 for b in NS] for a in NS]
    for i, k in enumerate(NS):
        v = A.table_value(p(RES, f"tables-{k}-{t}.out"))
        assert abs(v[0] - y[i]) < 0.051 and abs(v[1] - math.sqrt(sig[i][i])) < 0.051, (k, t, v, y[i], sig[i][i])
    return y, sig


def offset(name, y, sig):
    k = len(y)
    m = sum(y) / k
    se = math.sqrt(sum(sig[i][j] for i in range(k) for j in range(k)) / k**2)
    print(f"{name}: N0's common offset (the mean contrast) {m:+.2f} ± {se:.2f}, z {m / se:+.2f}")
    OUT.append({"metric": f"common offset, {name}", "offset": round(m, 3), "se": round(se, 3), "z": round(m / se, 3)})


def section_tables():
    print("## Training tables, compare.py of each of N1 to N5 against N0, 6,000 hands, replayed 6 times\n")
    all_y, all_sig = [0.0] * 5, [[0.0] * 5 for _ in range(5)]
    for t in TABLES:
        y, sig = table_cov(t)
        print(f"Table {t}: mean correlation of the evaluation errors {A.corr_of(sig):+.3f}")
        est(f"Table {t} (N1 to N5)", y, sig, A.GRID_TB, "Contrasts with N0; Sigma_E from the per-hand rows.")
        offset(f"table {t}", y, sig)
        for i in range(5):
            all_y[i] += y[i] / len(TABLES)
            for j in range(5):
                all_sig[i][j] += sig[i][j] / len(TABLES) ** 2
    r = est("Mean of the seven tables (N1 to N5)", all_y, all_sig, A.GRID_TB,
            "Tables independent of each other (separate seeds); Sigma_E from the rows.")
    offset("mean of the seven tables", all_y, all_sig)
    print()
    return r


def delta(name, y, sig):
    """Delta = mean(N0..N5) - mean(R, B1..B5); y and sig over the twelve readings, E1's first."""
    k = 6
    w = [-1 / k] * k + [1 / k] * k
    d = sum(a * b for a, b in zip(w, y))
    ev = sum(w[i] * w[j] * sig[i][j] for i in range(2 * k) for j in range(2 * k))
    s2 = []
    for part in (slice(0, k), slice(k, 2 * k)):
        yy = y[part]
        ss = [row[part] for row in sig[part]]
        s2.append(max(0.0, (V.q_stat(yy) - V.trace_c(ss)) / (k - 1)))
    st2 = sum(s2) / 2
    se = math.sqrt(ev + st2 * (2 / k))
    lo, hi = d - 2.228 * se, d + 2.228 * se
    print(f"{name}: none minus pruning {d:+.2f} ± {se:.2f} bb/100, z {d / se:+.2f}, 95% {lo:+.2f} to {hi:+.2f} "
          f"(evaluation ± {math.sqrt(ev):.2f}; sigma_T pruning {math.sqrt(s2[0]):.2f}, none {math.sqrt(s2[1]):.2f})")
    OUT.append({"metric": f"none minus pruning, {name}", "delta": round(d, 3), "se": round(se, 3), "z": round(d / se, 3),
                "ci95": [round(lo, 3), round(hi, 3)], "se_evaluation": round(math.sqrt(ev), 3),
                "sigma_T_pruning": round(math.sqrt(s2[0]), 3), "sigma_T_none": round(math.sqrt(s2[1]), 3)})


def mixed_rows(kind, seed, column="a6"):
    paths = [p(E1, f"lbr6-{kind}-{k}-{seed}.csv") for k in PR] + [p(RES, f"lbr6-{kind}-{k}-{seed}.csv") for k in NP]
    return A.from_rows(paths, column)[:2]


def section_pruning():
    print("## Secondary (decides nothing): pruning at -3M (E1's R, B1 to B5) against none (N0 to N5)\n")
    for seed in (1301909, 1300911):
        y, s = mixed_rows("widet", seed)
        delta(f"LBR6-wide-T A6, 3,000 deals, seed {seed:,}", y, s)
    y1, s1 = mixed_rows("widet", 1301909)
    y2, s2 = mixed_rows("widet", 1300911)
    delta("LBR6-wide-T A6, 6,000 deals", [(a + b) / 2 for a, b in zip(y1, y2)],
          [[(s1[i][j] + s2[i][j]) / 4 for j in range(12)] for i in range(12)])
    y1, s1 = mixed_rows("fcpa6", 1301905)
    y2, s2 = mixed_rows("fcpa6", 1301906)
    delta("LBR6 fcpa6 A6, 40,000 deals", [(a + b) / 2 for a, b in zip(y1, y2)],
          [[(s1[i][j] + s2[i][j]) / 4 for j in range(12)] for i in range(12)])
    v = br6_scores(E1, PR) + br6_scores(RES, NP)
    delta("BR6", [a for a, _ in v], [[v[i][1] ** 2 if i == j else 0.0 for j in range(12)] for i in range(12)])
    print()


def train_speed(res, names):
    """Iterations a second over a run's training sessions (their iterations over their seconds),
    and the hours of training to 64M."""
    out = []
    for k in names:
        f = p(res, f"train-{k}.jsonl")
        its, secs = 0, 0.0
        for line in (open(f) if os.path.exists(f) else gzip.open(f + ".gz", "rt")):
            line = line.strip()
            if not line.startswith("{"):
                continue
            d = json.loads(line)
            s = d.get("session") or {}
            if "iterations_per_second" in s and "seconds" in s:
                its += s["iterations_per_second"] * s["seconds"]
                secs += s["seconds"]
        if its:
            out.append((k, its / secs, secs / 3600))
    return out


def section_speed():
    print("## Training speed (iterations a second, hours to 64M)\n")
    for label, res, names in (("pruning (E1)", E1, PR), ("none (E1b)", RES, NP)):
        sp = train_speed(res, names)
        if sp:
            print(f"{label}: " + "; ".join(f"{k} {r:,.0f} it/s, {h:.2f} h" for k, r, h in sp)
                  + f". Mean {V.mean([r for _, r, _ in sp]):,.0f} it/s, {V.mean([h for _, _, h in sp]):.2f} h")
            OUT.append({"metric": f"training speed, {label}", "runs": [[k, round(r, 1), round(h, 3)] for k, r, h in sp]})
    print()


def main():
    print("# E1b, the no-pruning lab bank: analysis (analyze.py)\n")
    steps = p(RES, "steps.jsonl")
    if A.have(steps):
        print("Steps done: " + ", ".join(json.loads(line)["step"] for line in A.opn(steps)) + "\n")
    lb = section_lbr6()
    br = section_br6()
    ar = section_arena()
    tb = section_tables()
    measured = [("LBR6-wide-T A6, 3,000 deals", lb[("widet", 1301909)], (20.0, 33.0)),
                ("LBR6-wide-T A6, 6,000 deals", lb[("widet", "both")], (20.0, 33.0)),
                ("BR6", br, (4.2, 2.0)),
                ("LBR6 fcpa6, 40,000 deals", lb[("fcpa6", "both")], (5.0, 3.5)),
                ("Arena among five, 400,000 deals", ar["plain"], (1.0, 2.0)),
                ("Training tables, mean of seven", tb, (5.0, 3.0))]
    A.section_counts(measured)
    print()
    section_pruning()
    section_speed()
    json.dump(OUT, open(JSON_OUT, "w"), indent=1)


if __name__ == "__main__":
    main()
