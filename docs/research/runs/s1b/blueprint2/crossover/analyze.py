"""The crossover ladder's reading, as PREREG.md fixes it ("The reading (fixed)").

    python docs/research/runs/s1b/blueprint2/crossover/analyze.py [--results DIR] [--top N]
    python docs/research/runs/s1b/blueprint2/crossover/analyze.py --selftest

Reads every run's results under results/RUN/ (the reduced table files T-RUNG-TABLE.json, the
LBR6-wide-T reports E-RUNG.json and the trainer's lines train.jsonl), and writes
results/reading.json with a text summary on stdout. A rung is read only when all nine runs have
every reading of it. --top names the top rung (1,024M unless the extension to 2,048M was decided;
PREREG.md, "The rungs"); with the extension both are read, the 1,024M reading standing.

Statistics (PREREG.md, "The statistics"): run scores; the pooled two-sample t between a variant's
three runs and the control's three (Welch, Satterthwaite df, when one arm's run sd is over 1.5
times the other's); per-run changes and slopes paired by deck; sigma_T by the method of moments
with the runs' evaluation covariance from their per-deck sums. Only the standard library.
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import os
import random
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TABLES = ["mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247"]
STREETS = ["preflop", "flop", "turn", "river"]
ARMS = {"C": ["C_a", "C_b", "C_c"], "Vre": ["Vre_a", "Vre_b", "Vre_c"], "Vlm": ["Vlm_a", "Vlm_b", "Vlm_c"]}
VARIANTS = ["Vre", "Vlm"]
RUNGS = [64_000_000, 256_000_000, 512_000_000, 1_024_000_000, 2_048_000_000]
M = 1_000_000
EDGE = 2.0      # the safeguards' 2 bb/100 line ("within 2")
NU = 20.0       # LBR6-wide-T's margin
GUARD = 1.5     # Welch when the variant's run sd is over 1.5 times the control's


# ---- Student's t, without scipy --------------------------------------------------------------

def _betacf(a, b, x):
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1.0 + aa / c if abs(c) > 1e-300 else 1e300
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1.0 + aa / c if abs(c) > 1e-300 else 1e300
        de = d * c
        h *= de
        if abs(de - 1.0) < 1e-14:
            break
    return h


def _ibeta(a, b, x):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lb = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lb) * _betacf(a, b, x) / a
    return 1.0 - math.exp(lb) * _betacf(b, a, 1 - x) / b


def t_cdf(t, df):
    x = df / (df + t * t)
    p = 0.5 * _ibeta(df / 2.0, 0.5, x)
    return 1.0 - p if t > 0 else p


def t_quantile(q, df):
    lo, hi = -1e3, 1e3
    for _ in range(200):
        mid = (lo + hi) / 2
        if t_cdf(mid, df) < q:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# ---- run scores --------------------------------------------------------------------------------

def cluster(deck_sums, hands):
    """compare.py's figure from per-deck sums (big blinds): bb/100 and its SE, decks the units."""
    g = len(deck_sums)
    m = sum(deck_sums) / hands
    per = hands / g
    ss = sum((s - per * m) ** 2 for s in deck_sums)
    return 100 * m, 100 * math.sqrt(ss * g / (g - 1)) / hands


def load_t(res, run, rung):
    """{table: (deck_sums, hands)} of one run at one rung, or None if any table is missing."""
    out = {}
    for t in TABLES:
        p = os.path.join(res, run, f"T-{rung}-{t}.json")
        if not os.path.exists(p):
            return None
        tt = json.load(open(p))["tables"][t]
        out[t] = (tt["deck_sums"], tt["hands"])
    return out


def load_e(res, run, rung):
    p = os.path.join(res, run, f"E-{rung}.json")
    return json.load(open(p)) if os.path.exists(p) else None


def deck_vector(t_data):
    """All seven tables' deck sums end to end (each deck of each table one unit), and the hands."""
    v, n = [], 0
    for t in TABLES:
        s, h = t_data[t]
        v += s
        n += h
    return v, n


def combine(vectors, weights):
    """sum_k w_k v_k, deck by deck (the same decks in every run and rung)."""
    n = len(vectors[0])
    if any(len(v) != n for v in vectors):
        raise SystemExit("runs or rungs with different decks")
    return [sum(w * v[i] for w, v in zip(weights, vectors)) for i in range(n)]


def eval_cov(vectors, hands):
    """The covariance of the runs' evaluation errors (bb/100), from their per-deck sums."""
    g = len(vectors[0])
    per = hands / g
    means = [sum(v) / hands for v in vectors]
    k = len(vectors)
    cov = [[0.0] * k for _ in range(k)]
    for a in range(k):
        for b in range(k):
            cov[a][b] = (sum((vectors[a][i] - per * means[a]) * (vectors[b][i] - per * means[b])
                             for i in range(g)) * g / (g - 1)) * 1e4 / hands ** 2
    return cov


def e_rows(path):
    """Per-deal A6 a hand from LBR6's deal rows (csv.gz)."""
    out = []
    with gzip.open(path, "rt") as f:
        head = f.readline().strip().split(",")
        ia, ih = head.index("a6"), head.index("hands")
        for line in f:
            c = line.strip().split(",")
            out.append(float(c[ia]) / max(float(c[ih]), 1.0))
    return out


def e_cov(res, xs, rung, erep):
    """The runs' LBR6 evaluation covariance: the reports' SEs with the deal rows' correlations
    (the runs share their deals); independent errors where a run's rows are missing."""
    ses = [erep[x, rung]["a6"]["se"] for x in xs]
    rows = []
    for x in xs:
        p = os.path.join(res, x, f"E-{rung}.csv.gz")
        rows.append(e_rows(p) if os.path.exists(p) else None)
    k = len(xs)
    cov = [[ses[i] ** 2 if i == j else 0.0 for j in range(k)] for i in range(k)]
    for i in range(k):
        for j in range(k):
            a, b = rows[i], rows[j]
            if i != j and a and b and len(a) == len(b) and len(a) > 2:
                ma, mb = sum(a) / len(a), sum(b) / len(b)
                sab = sum((u - ma) * (v - mb) for u, v in zip(a, b))
                saa = sum((u - ma) ** 2 for u in a)
                sbb = sum((v - mb) ** 2 for v in b)
                if saa > 0 and sbb > 0:
                    cov[i][j] = sab / math.sqrt(saa * sbb) * ses[i] * ses[j]
    return cov


def sigma_t(scores, cov):
    """sigma_T by the method of moments, truncated at 0 (EVALUATION.md, section 3)."""
    k = len(scores)
    mean = sum(scores) / k
    ss = sum((s - mean) ** 2 for s in scores)
    tr = sum(cov[i][i] for i in range(k))
    tot = sum(cov[i][j] for i in range(k) for j in range(k))
    v = (ss - tr + tot / k) / (k - 1)
    return math.sqrt(max(v, 0.0))


# ---- the comparison of two arms' run scores ----------------------------------------------------

def two_arm(x, y, level=0.95):
    """Mean(x) - mean(y) with the pooled two-sample t, or Welch when the guard trips."""
    m, n = len(x), len(y)
    mx, my = sum(x) / m, sum(y) / n
    vx = sum((a - mx) ** 2 for a in x) / (m - 1)
    vy = sum((a - my) ** 2 for a in y) / (n - 1)
    sx, sy = math.sqrt(vx), math.sqrt(vy)
    d = mx - my
    sp2 = ((m - 1) * vx + (n - 1) * vy) / (m + n - 2)
    pooled = {"se": math.sqrt(sp2 * (1 / m + 1 / n)), "df": m + n - 2}
    se_w = math.sqrt(vx / m + vy / n)
    if se_w > 0:
        df_w = se_w ** 4 / ((vx / m) ** 2 / (m - 1) + (vy / n) ** 2 / (n - 1))
    else:
        df_w = m + n - 2
    welch = {"se": se_w, "df": df_w}
    tripped = sx > GUARD * sy  # EVALUATION.md 5.3's guard: the variant's runs noisier than the control's
    use = welch if tripped else pooled
    q = t_quantile(0.5 + level / 2, use["df"])
    out = {"diff": d, "se": use["se"], "df": use["df"], "lo": d - q * use["se"], "hi": d + q * use["se"],
           "method": "welch" if tripped else "pooled", "sd_variant": sx, "sd_control": sy,
           "pooled": pooled, "welch": welch, "t": q}
    out["z"] = d / use["se"] if use["se"] > 0 else float("inf") * (1 if d > 0 else -1 if d < 0 else 0)
    return out


def verdict_gap(g):
    v = "ahead" if g["lo"] > 0 else "behind" if g["hi"] < 0 else "no clear difference"
    return {"reads": v, "within_2": g["lo"] > -EDGE and g["hi"] < EDGE}


def verdict_trend(c):
    return "closing" if c["lo"] > 0 else "opening" if c["hi"] < 0 else "no clear change"


def crossover(gap_top, trend, slope, top):
    g, vg = gap_top, verdict_gap(gap_top)
    out = {}
    if vg["reads"] == "ahead":
        out["reads"] = "crosses within the ladder"
    elif vg["within_2"]:
        out["reads"] = "level at the top"
    elif vg["reads"] == "behind" and verdict_trend(trend) == "closing":
        out["reads"] = "behind and closing"
    elif vg["reads"] == "behind":
        out["reads"] = "behind, not closing"
    else:
        out["reads"] = "can't tell"
    b, se = slope["diff"], slope["se"]
    if g["diff"] < 0 and b > 0:
        out["projected_N"] = top * 2 ** (-g["diff"] / b)
        out["projected_N_range"] = [top * 2 ** (-g["diff"] / (b + se)),
                                    top * 2 ** (-g["diff"] / (b - se)) if b - se > 0 else None]
    else:
        out["projected_N"] = None
    return out


def lsq_weights(xs):
    mx = sum(xs) / len(xs)
    sxx = sum((x - mx) ** 2 for x in xs)
    return [(x - mx) / sxx for x in xs]


# ---- training speed and memory -----------------------------------------------------------------

def parse_time(s):
    from datetime import datetime
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").timestamp()


def windows(path):
    """[(start, end)] of R's training sessions recorded in a train.jsonl, if any."""
    if not os.path.exists(path):
        return []
    out, start = [], None
    for line in open(path):
        d = json.loads(line)
        if "start" in d and "at" in d:
            start = parse_time(d["at"])
        if "done" in d and start is not None:
            out.append((start, parse_time(d["at"])))
            start = None
    return out


def stages(res, run):
    """Each completed stage of a run: its iterations, seconds, speed, peak memory, and whether it
    ran alone (no R training overlapping it, no note of other work in it)."""
    p = os.path.join(res, run, "train.jsonl")
    if not os.path.exists(p):
        return []
    lines = [json.loads(l) for l in open(p)]
    busy = windows(os.path.join(res, run, "R-train.jsonl"))  # R's one thread, if it ran beside
    out, start, sessions, noted = [], None, [], False
    for d in lines:
        if "start" in d:
            if start is None:
                start = parse_time(d["at"])
        elif "note" in d:
            noted = True
        elif "session" in d:
            sessions.append(d)
        elif "done" in d:
            end = parse_time(d["at"])
            alone = not noted and not any(a < end and b > start for a, b in busy)
            secs = sum(s["session"]["seconds"] for s in sessions)
            its = sum(s["session"]["to"] - s["session"]["from"] for s in sessions)
            out.append({"to": d["done"], "iterations": its, "seconds": secs,
                        "iterations_per_second": its / secs if secs else None,
                        "peak_resident_bytes": max(s.get("peak_resident_bytes", 0) for s in sessions),
                        "strategy_bytes": sessions[-1].get("strategy_bytes"),
                        "alone": alone, "sessions": len(sessions)})
            start, sessions, noted = None, [], False
    return out


# ---- the reading -------------------------------------------------------------------------------

def read(res, top_list):
    runs = [r for arm in ARMS.values() for r in arm]
    rungs_ok = [r for r in RUNGS if all(load_t(res, x, r) is not None and load_e(res, x, r) is not None
                                         for x in runs)]
    out = {"rungs_read": rungs_ok, "runs": {}, "per_rung": {}, "tops": {}, "cost": {}, "control_curve": {}}
    vec, hands, escore, erep = {}, {}, {}, {}
    for r in rungs_ok:
        for x in runs:
            t = load_t(res, x, r)
            vec[x, r], hands[x, r] = deck_vector(t)
            e = load_e(res, x, r)
            erep[x, r] = e
            escore[x, r] = e["a6"]["bb_per_100"]
            out["runs"].setdefault(x, {})[str(r)] = {
                "T": dict(zip(("bb100", "se"), cluster(vec[x, r], hands[x, r]))),
                "T_by_table": {tb: dict(zip(("bb100", "se"), cluster(*t[tb]))) for tb in TABLES},
                "E_a6": e["a6"], "E_all_in_equity": e["all_in_equity"], "E_actual": e["actual"],
                "E_seconds": e["seconds"], "T_seconds": sum(json.load(open(os.path.join(res, x, f"T-{r}-{tb}.json")))["tables"][tb]["seconds"] for tb in TABLES),
            }
    tscore = {(x, r): out["runs"][x][str(r)]["T"]["bb100"] for x in runs for r in rungs_ok}

    # Per rung: the gaps, sigma_T, per-table gaps, E.
    for r in rungs_ok:
        pr = {"sigma_T": {}, "sigma_T_E": {}}
        for arm, xs in ARMS.items():
            n = hands[xs[0], r]
            pr["sigma_T"][arm] = sigma_t([tscore[x, r] for x in xs], eval_cov([vec[x, r] for x in xs], n))
            pr["sigma_T_E"][arm] = sigma_t([escore[x, r] for x in xs], e_cov(res, xs, r, erep))
        for v in VARIANTS:
            g = two_arm([tscore[x, r] for x in ARMS[v]], [tscore[x, r] for x in ARMS["C"]])
            ge = two_arm([escore[x, r] for x in ARMS[v]], [escore[x, r] for x in ARMS["C"]])
            by_table = {}
            for tb in TABLES:
                sv = [out["runs"][x][str(r)]["T_by_table"][tb]["bb100"] for x in ARMS[v]]
                sc = [out["runs"][x][str(r)]["T_by_table"][tb]["bb100"] for x in ARMS["C"]]
                tt = two_arm(sv, sc)
                by_table[tb] = {"diff": tt["diff"], "se": tt["se"]}
            fc = {}
            for arm in (v, "C"):
                fc[arm] = {s: sum(over_fcpa(erep[x, r])[s] for x in ARMS[arm]) / 3 for s in STREETS}
            pr[v] = {"T": g, "T_reads": verdict_gap(g), "T_by_table": by_table, "E": ge,
                     "E_flag": ge["lo"] > NU, "E_note_less": ge["hi"] < -NU, "E_over_fcpa": fc}
        out["per_rung"][str(r)] = pr

    # The control's own curve.
    for r in rungs_ok:
        cs = [tscore[x, r] for x in ARMS["C"]]
        m = sum(cs) / 3
        sd = math.sqrt(sum((c - m) ** 2 for c in cs) / 2)
        out["control_curve"][str(r)] = {"mean": m, "se": sd / math.sqrt(3), "runs": cs}
    rr = rungs_ok
    for a, b in zip(rr, rr[1:]):
        steps = math.log2(b / a)
        out["control_curve"][f"{a}->{b}"] = {"gain_per_doubling":
                                             (out["control_curve"][str(b)]["mean"] - out["control_curve"][str(a)]["mean"]) / steps}

    # Speed, memory and equal compute.
    speed = {}
    for arm, xs in ARMS.items():
        its, secs, peak, sbytes, per_run = 0, 0.0, 0, None, {}
        for x in xs:
            st = stages(res, x)
            per_run[x] = st
            for s in st:
                if s["to"] >= 128 * M and s["alone"]:
                    its += s["iterations"]
                    secs += s["seconds"]
                if s["peak_resident_bytes"]:
                    peak = max(peak, s["peak_resident_bytes"])
                sbytes = s["strategy_bytes"] or sbytes
        speed[arm] = its / secs if secs else None
        out["cost"][arm] = {"iterations_per_second_alone_from_128M": speed[arm], "peak_resident_bytes": peak,
                            "strategy_bytes": sbytes, "stages": per_run}
    for v in VARIANTS:
        if speed[v] and speed["C"]:
            out["cost"][v]["rho"] = speed["C"] / speed[v]

    def control_at(n):
        """The control's mean curve, log-linear between rungs, the last slope past the top."""
        xs = [math.log2(r) for r in rr]
        ys = [out["control_curve"][str(r)]["mean"] for r in rr]
        x = math.log2(n)
        if len(xs) == 1:
            return ys[0]
        for i in range(len(xs) - 1):
            if x <= xs[i + 1]:
                return ys[i] + (ys[i + 1] - ys[i]) * (x - xs[i]) / (xs[i + 1] - xs[i])
        return ys[-1] + (ys[-1] - ys[-2]) * (x - xs[-1]) / (xs[-1] - xs[-2])

    for r in rungs_ok:
        for v in VARIANTS:
            rho = out["cost"][v].get("rho")
            if rho:
                mv = sum(tscore[x, r] for x in ARMS[v]) / 3
                out["per_rung"][str(r)][v]["T_equal_seconds"] = mv - control_at(rho * r)

    # The top rung(s): the trend, the slope, the crossover.
    for top in top_list:
        if top not in rungs_ok or 256 * M not in rungs_ok:
            out["tops"][str(top)] = "not read: some run lacks a reading at this rung or at 256M"
            continue
        span = [r for r in rungs_ok if 256 * M <= r <= top]
        w = lsq_weights([math.log2(r) for r in span])
        res_top = {"span": span}
        for v in VARIANTS:
            ch = {x: cluster(combine([vec[x, 256 * M], vec[x, top]], [-1, 1]), hands[x, top])[0]
                  for x in ARMS[v] + ARMS["C"]}
            trend = two_arm([ch[x] for x in ARMS[v]], [ch[x] for x in ARMS["C"]])
            sl = {x: cluster(combine([vec[x, r] for r in span], w), hands[x, top])[0]
                  for x in ARMS[v] + ARMS["C"]}
            slope = two_arm([sl[x] for x in ARMS[v]], [sl[x] for x in ARMS["C"]])
            gap = out["per_rung"][str(top)][v]["T"]
            steps = {}
            for a, b in zip(rungs_ok, rungs_ok[1:]):
                if b > top:
                    break
                c = {x: cluster(combine([vec[x, a], vec[x, b]], [-1, 1]), hands[x, b])[0]
                     for x in ARMS[v] + ARMS["C"]}
                cc = two_arm([c[x] for x in ARMS[v]], [c[x] for x in ARMS["C"]])
                steps[f"{a}->{b}"] = {"diff": cc["diff"], "se": cc["se"], "lo": cc["lo"], "hi": cc["hi"],
                                      "reads": verdict_trend(cc)}
            res_top[v] = {"gap": gap, "gap_reads": verdict_gap(gap), "trend_256_to_top": trend,
                          "trend_reads": verdict_trend(trend), "slope_per_doubling": slope,
                          "steps": steps, "crossover": crossover(gap, trend, slope, top)}
        out["tops"][str(top)] = res_top
    return out


def over_fcpa(report):
    hands = report["hands"]
    o = {s: 0.0 for s in STREETS}
    for label, g in report["stats"]["by_size"].items():
        o[label.split()[0]] += g["over_fcpa"]
    return {s: v / 100.0 / hands * 100 for s, v in o.items()}


def fmt(g):
    return f"{g['diff']:+.2f} ± {g['se']:.2f} (95% {g['lo']:+.2f} to {g['hi']:+.2f}, {g['method']}, df {g['df']:.1f})"


def summary(out):
    lines = ["The crossover ladder (PREREG.md), read by analyze.py",
             f"rungs read: {[r // M for r in out['rungs_read']]} (M)"]
    for r in out["rungs_read"]:
        pr = out["per_rung"][str(r)]
        lines.append(f"\n{r // M}M: sigma_T at T " + ", ".join(f"{a} {s:.2f}" for a, s in pr["sigma_T"].items())
                     + "; at E " + ", ".join(f"{a} {s:.1f}" for a, s in pr["sigma_T_E"].items()))
        c = out["control_curve"][str(r)]
        lines.append(f"  control against R: {c['mean']:+.2f} ± {c['se']:.2f} (runs "
                     + ", ".join(f"{x:+.2f}" for x in c["runs"]) + ")")
        for v in VARIANTS:
            g = pr[v]
            rd = g["T_reads"]
            lines.append(f"  {v} minus C at the tables: {fmt(g['T'])}: {rd['reads']}"
                         + (", within 2" if rd["within_2"] else ""))
            if "T_equal_seconds" in g:
                lines.append(f"    at equal seconds (beside): {g['T_equal_seconds']:+.2f}")
            lines.append(f"    LBR6-wide-T A6, {v} minus C: {fmt(g['E'])}"
                         + ("  FLAG: over +20" if g["E_flag"] else "")
                         + ("  (less exploitable by more than 20)" if g["E_note_less"] else ""))
            lines.append("    by table: " + ", ".join(f"{t} {d['diff']:+.1f}" for t, d in g["T_by_table"].items()))
    for top, t in out["tops"].items():
        lines.append(f"\nTop {int(top) // M}M:")
        if isinstance(t, str):
            lines.append("  " + t)
            continue
        for v in VARIANTS:
            x = t[v]
            lines.append(f"  {v}: gap {fmt(x['gap'])} ({x['gap_reads']['reads']}"
                         + (", within 2" if x["gap_reads"]["within_2"] else "") + ")")
            lines.append(f"    change 256M to top {fmt(x['trend_256_to_top'])}: {x['trend_reads']}")
            lines.append(f"    slope a doubling {fmt(x['slope_per_doubling'])}")
            for k, s in x["steps"].items():
                a, b = (int(z) // M for z in k.split("->"))
                lines.append(f"    step {a}M to {b}M: {s['diff']:+.2f} ± {s['se']:.2f}: {s['reads']}")
            cr = x["crossover"]
            proj = ""
            if cr.get("projected_N"):
                lo, hi = cr["projected_N_range"]
                proj = (f"; projected crossing {cr['projected_N'] / M:,.0f}M (range {lo / M:,.0f}M to "
                        + (f"{hi / M:,.0f}M)" if hi else "none)"))
            lines.append(f"    CROSSOVER: {cr['reads']}{proj}")
    for arm, c in out["cost"].items():
        sp = c["iterations_per_second_alone_from_128M"]
        lines.append(f"\ncost {arm}: " + (f"{sp:,.0f} iterations a second" if sp else "speed n/a")
                     + f", peak {c['peak_resident_bytes'] / 1e9:.2f} GB"
                     + (f", rho {c['rho']:.2f}" if c.get("rho") else ""))
    return "\n".join(lines)


# ---- a self-test on made-up results (no reading of real files) ---------------------------------

def selftest():
    rnd = random.Random(5)
    tmp = tempfile.mkdtemp()
    try:
        decks = 50
        truth = {"C": lambda r: 2.0 * math.log2(r / (64 * M)), "Vre": lambda r: -6 + 3.5 * math.log2(r / (64 * M)),
                 "Vlm": lambda r: 2.0 * math.log2(r / (64 * M)) + 0.1}
        for arm, xs in ARMS.items():
            for x in xs:
                os.makedirs(os.path.join(tmp, x))
                te = rnd.gauss(0, 0.5)
                base = [rnd.gauss(0, 30) for _ in range(decks * len(TABLES))]
                for r in RUNGS[:4]:
                    mu = truth[arm](r) + te
                    for i, t in enumerate(TABLES):
                        sums = [6 * mu / 100 + base[i * decks + j] / 100 + rnd.gauss(0, 0.05) for j in range(decks)]
                        json.dump({"args": {}, "tables": {t: {"hands": 6 * decks, "hands_per_deck": [6],
                                                              "replayed": {}, "seconds": 1.0, "deck_sums": sums}}},
                                  open(os.path.join(tmp, x, f"T-{r}-{t}.json"), "w"))
                    e = {"a6": {"bb_per_100": 300 + rnd.gauss(0, 5), "se": 5.0},
                         "all_in_equity": {"bb_per_100": 300.0, "se": 6.0}, "actual": {"bb_per_100": 300.0, "se": 9.0},
                         "seconds": 1.0, "hands": 36000,
                         "stats": {"by_size": {"preflop raise 2": {"over_fcpa": 100.0}, "flop bet 1": {"over_fcpa": 10.0}}}}
                    json.dump(e, open(os.path.join(tmp, x, f"E-{r}.json"), "w"))
        out = read(tmp, [1024 * M])
        print(summary(out))
        top = out["tops"][str(1024 * M)]
        assert top["Vre"]["trend_reads"] == "closing", top["Vre"]["trend_reads"]
        assert top["Vlm"]["gap_reads"]["within_2"] or top["Vlm"]["gap_reads"]["reads"] == "no clear difference"
        assert out["rungs_read"] == RUNGS[:4]
        assert abs(t_quantile(0.975, 4) - 2.776) < 1e-3 and abs(t_quantile(0.975, 30) - 2.042) < 1e-3
        print("\nselftest ok")
    finally:
        shutil.rmtree(tmp)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=os.path.join(HERE, "results"))
    ap.add_argument("--top", type=int, nargs="*", default=[1024 * M])
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    out = read(a.results, a.top)
    json.dump(out, open(os.path.join(a.results, "reading.json"), "w"), indent=1)
    print(summary(out))


if __name__ == "__main__":
    main()
