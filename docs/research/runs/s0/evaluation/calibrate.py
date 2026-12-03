"""Calibrates the case-B decision rules by simulation on the measured variances.

EVALUATION.md, "Choosing the method" and "Tiers". $0, numpy only. Usage:
    python calibrate.py > calibrate.txt

Model: a run's score is mu_arm + T + E, T ~ N(0, sigma_T^2) (training), E ~ N(0, sigma_E^2)
(the run's own evaluation error; the part shared by every file evaluated on the same deals
cancels in a contrast and is left out). sigma_T and sigma_E per metric come from
variance.json (low end, point estimate, a high value), the effects from EVALUATION.md's
proposed margins. Every rule is one-sided: "the candidate's configuration is better".
"""

import math

import numpy as np

REPS = 200_000
RNG = np.random.default_rng(1)


# Student t without scipy: the regularized incomplete beta by its continued fraction.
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
        c = 1.0 + aa / c if abs(c) > 1e-300 else 1e-300
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1.0 + aa / c if abs(c) > 1e-300 else 1e-300
        de = d * c
        h *= de
        if abs(de - 1.0) < 1e-14:
            break
    return h


def _betainc(a, b, x):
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
    p = 0.5 * _betainc(df / 2, 0.5, x)
    return 1 - p if t > 0 else p


def t_ppf(p, df):
    if df == math.inf:
        return z_ppf(p)
    lo, hi = -200.0, 200.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if t_cdf(mid, df) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def z_ppf(p):
    lo, hi = -40.0, 40.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if 0.5 * math.erfc(-mid / math.sqrt(2)) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# The metrics: sigma_E a run at the stated evaluation size, sigma_T (low, point, high), the
# proposed minimum meaningful effect and a second effect, and a run's container-hours.
METRICS = {
    "LBR6-wide-T A6, 3,000 deals": dict(se=7.52, st=(2.5, 13.0, 30.0), d=(20.0, 33.0)),
    "BR6": dict(se=1.19, st=(0.0, 0.81, 2.5), d=(4.2, 2.0)),
    "LBR6 fcpa6, 40,000 deals": dict(se=1.23, st=(0.0, 1.0, 3.0), d=(5.0, 3.5)),
    "Arena among five, 400,000 deals": dict(se=0.29, st=(0.0, 0.21, 1.0), d=(1.0, 2.0)),
}


def scores(mu, st, se, k, reps=REPS):
    return mu + RNG.normal(0, 1, (reps, k)) * math.sqrt(st * st + se * se)


def rule_naive(c, r, se, alpha):
    """Today's reading: one run each, the evaluation SE of the paired contrast only."""
    d = c[:, 0] - r[:, 0]
    return d / (math.sqrt(2) * se) > z_ppf(1 - alpha)


def rule_pooled(c, r, alpha):
    """Pooled two-sample t on run scores: candidate runs against the bank's runs."""
    m, n = c.shape[1], r.shape[1]
    d = c.mean(1) - r.mean(1)
    ssq = ((c - c.mean(1, keepdims=True)) ** 2).sum(1) + ((r - r.mean(1, keepdims=True)) ** 2).sum(1)
    df = m + n - 2
    s = np.sqrt(ssq / df)
    return d / (s * math.sqrt(1 / m + 1 / n)) > t_ppf(1 - alpha, df)


def rule_welch(c, r, alpha):
    m, n = c.shape[1], r.shape[1]
    if m < 2:
        return np.zeros(c.shape[0], bool)
    vc, vr = c.var(1, ddof=1) / m, r.var(1, ddof=1) / n
    t = (c.mean(1) - r.mean(1)) / np.sqrt(vc + vr)
    df = (vc + vr) ** 2 / (vc**2 / (m - 1) + vr**2 / (n - 1))
    # df varies by draw: compare through the t distribution's cdf per draw (vectorized by a
    # table of critical values).
    crit = np.interp(df, DF_GRID, [t_ppf(1 - alpha, g) for g in DF_GRID])
    return t > crit


def rule_paired(c, r, alpha):
    """Differences seed by seed (m = n), t with m - 1 degrees of freedom."""
    m = c.shape[1]
    if m < 2:
        return np.zeros(c.shape[0], bool)
    d = c - r[:, :m]
    t = d.mean(1) / (d.std(1, ddof=1) / math.sqrt(m))
    return t > t_ppf(1 - alpha, m - 1)


DF_GRID = [1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10, 15, 20, 30, 60, 1000]


def table_false_pass():
    print("## 1. False PASS (true difference 0), one-sided alpha 0.025 and 0.0062\n")
    print("Bank of n = 5 reference runs; m candidate runs. naive: one run each, today's SE.")
    print("| Metric | sigma_T | alpha | naive m=1 | pooled m=1 | pooled m=3 | Welch m=3 | paired m=3 | pooled m=5 |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for name, p in METRICS.items():
        for st in p["st"]:
            for alpha in (0.025, 0.0062):
                row = []
                r5 = scores(0, st, p["se"], 5)
                c1, c3, c5 = (scores(0, st, p["se"], k) for k in (1, 3, 5))
                row.append(rule_naive(c1, r5, p["se"], alpha).mean())
                row.append(rule_pooled(c1, r5, alpha).mean())
                row.append(rule_pooled(c3, r5, alpha).mean())
                row.append(rule_welch(c3, r5, alpha).mean())
                row.append(rule_paired(c3, r5, alpha).mean())
                row.append(rule_pooled(c5, r5, alpha).mean())
                print(f"| {name} | {st:g} | {alpha:g} | " + " | ".join(f"{x:.4f}" for x in row) + " |")
    print()


def table_power():
    print("## 2. Power at the proposed effect (pooled t; bank n = 5 unless m = n)\n")
    print("| Metric | sigma_T | effect | alpha | m=1 | m=3 | m=5 | m=n=8 | m=n=12 | naive m=1 (its nominal SE) |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for name, p in METRICS.items():
        for st in p["st"]:
            for d in p["d"]:
                for alpha in (0.025, 0.0062):
                    row = []
                    r5 = scores(0, st, p["se"], 5)
                    for m in (1, 3, 5):
                        row.append(rule_pooled(scores(d, st, p["se"], m), r5, alpha).mean())
                    for k in (8, 12):
                        row.append(rule_pooled(scores(d, st, p["se"], k, 50_000), scores(0, st, p["se"], k, 50_000), alpha).mean())
                    row.append(rule_naive(scores(d, st, p["se"], 1), r5, p["se"], alpha).mean())
                    print(f"| {name} | {st:g} | {d:g} | {alpha:g} | " + " | ".join(f"{x:.3f}" for x in row) + " |")
    print()


def runs_needed(st, se, d, alpha, power=0.8, bank=None):
    """Smallest m (with n = m, or n = bank) whose pooled t has the power, by the noncentral
    approximation (normal for the numerator, t critical value)."""
    tau = math.sqrt(st * st + se * se)
    for m in range(1, 200):
        n = bank if bank else m
        df = m + n - 2
        if df < 1:
            continue
        ncp = d / (tau * math.sqrt(1 / m + 1 / n))
        crit = t_ppf(1 - alpha, df)
        # P(t > crit) for a noncentral t: approximation of Jennett and Welch.
        z = (ncp - crit * (1 - 1 / (4 * df))) / math.sqrt(1 + crit * crit / (2 * df))
        if 0.5 * math.erfc(-z / math.sqrt(2)) >= power:
            return m
    return None


def table_runs():
    print("## 3. Runs per arm for 80% power (pooled t; m = n)\n")
    print("| Metric | sigma_T | per-run sd (sqrt(sigma_T^2 + sigma_E^2)) | effect | alpha 0.05 | alpha 0.025 | alpha 0.0062 |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for name, p in METRICS.items():
        for st in p["st"]:
            for d in p["d"]:
                tau = math.sqrt(st * st + p["se"] ** 2)
                row = [runs_needed(st, p["se"], d, a) for a in (0.05, 0.025, 0.0062)]
                print(f"| {name} | {st:g} | {tau:.2f} | {d:g} | " + " | ".join(str(x) for x in row) + " |")
    print()


def _pooled_t(cm, r):
    m, n = cm.shape[1], r.shape[1]
    dd = cm.mean(1) - r.mean(1)
    ssq = ((cm - cm.mean(1, keepdims=True)) ** 2).sum(1) + ((r - r.mean(1, keepdims=True)) ** 2).sum(1)
    df = m + n - 2
    s = np.sqrt(ssq / df) * math.sqrt(1 / m + 1 / n)
    return dd, s, df


def tiers(c, r, delta, a_look, beta_looks, looks):
    """The three-outcome procedure on simulated scores: candidate runs `c` added in looks,
    the bank `r` fixed. At look j: PASS if the pooled t clears its quantile 1 - a_look;
    FAIL if the upper (1 - beta_looks[j]) bound of the difference is under the margin
    `delta` (a meaningful gain is ruled out); else the next look; INCONCLUSIVE after the
    last. Returns the shares and the mean number of candidate runs."""
    reps = c.shape[0]
    decided = np.zeros(reps, int)
    used = np.zeros(reps)
    for j, m in enumerate(looks):
        dd, s, df = _pooled_t(c[:, :m], r)
        t = dd / s
        live = decided == 0
        used[live] = m
        passed = (t > t_ppf(1 - a_look, df)) & live
        upper = dd + t_ppf(1 - beta_looks[j], df) * s
        failed = (upper < delta) & live & ~passed
        decided[passed] = 1
        decided[failed] = 2
    return (decided == 1).mean(), (decided == 2).mean(), (decided == 0).mean(), used.mean()


def calibrate_look_level(alpha, looks, bank, reps=400_000):
    """The per-look level a_look whose overall false PASS (true difference 0) is alpha. Under
    the null the pooled t does not depend on the variances, so one calibration serves every
    metric."""
    r = RNG.normal(0, 1, (reps, bank))
    c = RNG.normal(0, 1, (reps, max(looks)))
    stats = []
    for m in looks:
        dd, s, df = _pooled_t(c[:, :m], r)
        stats.append((dd / s, df))
    lo, hi = alpha / len(looks) / 2, alpha
    for _ in range(40):
        mid = (lo + hi) / 2
        hit = np.zeros(reps, bool)
        for t, df in stats:
            hit |= t > t_ppf(1 - mid, df)
        if hit.mean() > alpha:
            hi = mid
        else:
            lo = mid
    return lo


LOOKS = (1, 3, 5)
BETAS = (0.05, 0.05, 0.2)


def table_tiers():
    alpha, bank = 0.025, 5
    a_look = calibrate_look_level(alpha, LOOKS, bank)
    print("## 4. Three outcomes, looks at 1, 3 and 5 candidate runs, a bank of 5\n")
    print(f"PASS: the pooled t over its {1 - a_look:.4f} quantile at each look (one-sided; the level")
    print(f"{a_look:.4f} a look is calibrated so that the overall false PASS is {alpha}). FAIL: the upper")
    print("one-sided bound under the margin, 95% at looks 1 and 3, 80% at look 5. Else the next look;")
    print("INCONCLUSIVE after the last. sigma_T at its point estimate, and at the high value.\n")
    print("| Metric | sigma_T | margin | true difference | PASS | FAIL | INCONCLUSIVE | mean runs |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    for name, p in METRICS.items():
        delta = p["d"][0]
        for st in p["st"][1:]:
            for d in (-delta / 2, 0.0, delta / 2, delta, 1.5 * delta, 2 * delta):
                r = scores(0, st, p["se"], bank, 100_000)
                c = scores(d, st, p["se"], max(LOOKS), 100_000)
                ps, fl, inc, mr = tiers(c, r, delta, a_look, BETAS, LOOKS)
                print(f"| {name} | {st:g} | {delta:g} | {d:+g} | {ps:.3f} | {fl:.3f} | {inc:.3f} | {mr:.2f} |")
    print()


def table_robustness():
    print("## 5. Robustness of the pooled t (m = 3 candidate runs, bank of 5, alpha 0.025, true difference 0)\n")
    print("| Case | pooled t | Welch t |")
    print("|---|---:|---:|")
    se, st = 7.52, 13.0
    cases = [
        ("equal sigma_T (13)", st, st, "normal"),
        ("candidate sigma_T twice the bank's", 2 * st, st, "normal"),
        ("candidate sigma_T half the bank's", st / 2, st, "normal"),
        ("training effects t with 3 df, same sd", st, st, "t3"),
    ]
    for label, sc, sr, dist in cases:
        def draw(stv, k):
            if dist == "t3":
                tt = RNG.standard_t(3, (REPS, k)) / math.sqrt(3.0)
            else:
                tt = RNG.normal(0, 1, (REPS, k))
            return tt * stv + RNG.normal(0, 1, (REPS, k)) * se
        c, r = draw(sc, 3), draw(sr, 5)
        print(f"| {label} | {rule_pooled(c, r, 0.025).mean():.4f} | {rule_welch(c, r, 0.025).mean():.4f} |")
    print()


if __name__ == "__main__" and "guard" not in __import__("sys").argv:
    table_false_pass()
    table_power()
    table_runs()
    table_tiers()
    table_robustness()


def tiers_guarded(c, r, delta, a_look, beta_looks, looks, ratio=1.5):
    """As tiers(), with the guard: from the look with 3 candidate runs on, if the candidate
    runs' sd is over `ratio` times the bank's, the Welch t and its interval decide that look;
    at the look with one run, the candidate's variance is allowed up to ratio^2 times the
    bank's (its SE is s_bank * sqrt(ratio^2 + 1/n))."""
    reps = c.shape[0]
    decided = np.zeros(reps, int)
    used = np.zeros(reps)
    n = r.shape[1]
    sr = r.std(1, ddof=1)
    for j, m in enumerate(looks):
        cm = c[:, :m]
        live = decided == 0
        used[live] = m
        dd = cm.mean(1) - r.mean(1)
        if m == 1:
            s = sr * math.sqrt(ratio**2 + 1 / n)
            df = np.full(reps, n - 1.0)
        else:
            d0, s0, df0 = _pooled_t(cm, r)
            vc, vr = cm.var(1, ddof=1) / m, r.var(1, ddof=1) / n
            sw = np.sqrt(vc + vr)
            dfw = (vc + vr) ** 2 / (vc**2 / (m - 1) + vr**2 / (n - 1))
            welch = cm.std(1, ddof=1) > ratio * sr
            s = np.where(welch, sw, s0)
            df = np.where(welch, dfw, float(df0))
        crit = np.interp(df, DF_GRID, [t_ppf(1 - a_look, g) for g in DF_GRID])
        qb = np.interp(df, DF_GRID, [t_ppf(1 - beta_looks[j], g) for g in DF_GRID])
        passed = (dd / s > crit) & live
        failed = (dd + qb * s < delta) & live & ~passed
        decided[passed] = 1
        decided[failed] = 2
    return (decided == 1).mean(), (decided == 2).mean(), (decided == 0).mean(), used.mean()


def table_guard():
    alpha, bank = 0.025, 5
    print("## 6. The guard against a candidate noisier than the bank (LBR6-wide-T, sigma_T 13 for the bank)\n")
    print("Per-look level calibrated for the guarded rule with equal variances (overall false PASS 0.025).\n")
    se, st, delta = 7.52, 13.0, 20.0
    reps = 200_000
    r0 = RNG.normal(0, 1, (reps, bank))
    c0 = RNG.normal(0, 1, (reps, max(LOOKS)))
    lo, hi = 0.001, alpha
    for _ in range(30):
        mid = (lo + hi) / 2
        ps = tiers_guarded(c0 * 15.02, r0 * 15.02, -1e9, mid, BETAS, LOOKS)[0]
        if ps > alpha:
            hi = mid
        else:
            lo = mid
    a_g = lo
    a_p = calibrate_look_level(alpha, LOOKS, bank)
    print(f"Per-look level: pooled rule {a_p:.4f}, guarded rule {a_g:.4f}.\n")
    print("| Candidate sigma_T | true difference | pooled: PASS | FAIL | guarded: PASS | FAIL |")
    print("|---:|---:|---:|---:|---:|---:|")
    for sc in (st, 2 * st):
        for d in (0.0, delta, 2 * delta):
            r = RNG.normal(0, 1, (100_000, bank)) * math.sqrt(st**2 + se**2)
            c = d + RNG.normal(0, 1, (100_000, max(LOOKS))) * math.sqrt(sc**2 + se**2)
            p1 = tiers(c, r, delta, a_p, BETAS, LOOKS)
            p2 = tiers_guarded(c, r, delta, a_g, BETAS, LOOKS)
            print(f"| {sc:g} | {d:+g} | {p1[0]:.3f} | {p1[1]:.3f} | {p2[0]:.3f} | {p2[1]:.3f} |")
    print()


if __name__ == "__main__" and "guard" in __import__("sys").argv:
    table_guard()
