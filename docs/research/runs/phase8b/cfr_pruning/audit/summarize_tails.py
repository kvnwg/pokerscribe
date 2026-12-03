"""Summaries of the audit's Leduc tail runs (declared.md, items 5 and 6).

    python3 summarize_tails.py LOGDIR FIRST LAST ARM [ARM ...]

Reads LOGDIR/tails_<ARM>.jsonl, or tails_<ARM>.jsonl.gz as committed in logs/leduc/ (one line
per seed, from `audit tail`), and prints Markdown tables for seeds FIRST to LAST: exploitability
at 1M, 2M and 4M, failures above 2.5e-2 with an exact (Clopper-Pearson) 95% interval, time,
freeze episodes of in-support pairs, and paired differences between the arms. Also
`summarize_tails.py confirm LOGDIR FIRST LAST PLAIN IW` (the fresh-seed test) and
`summarize_tails.py screen LOGDIR FIRST LAST REF ARM [ARM ...]` (the screen's drop rule).
Standard library only.
"""

import gzip
import json
import math
import os
import sys

BOUND = 2.5e-2
CHECKS = {"1M": 1, "2M": 2, "4M": 4}  # indexes into "expl" (0.5M, 1M, 2M, 3M, 4M)


def load(path, first, last):
    runs = {}
    opener = open
    if not os.path.exists(path) and os.path.exists(path + ".gz"):
        path, opener = path + ".gz", gzip.open
    with opener(path, "rt") as f:
        for line in f:
            d = json.loads(line)
            if first <= d["seed"] <= last:
                runs[d["seed"]] = d
    return runs


def pct(v, q):
    """Linear interpolation between order statistics (numpy's default)."""
    s = sorted(v)
    if not s:
        return float("nan")
    h = (len(s) - 1) * q
    lo = math.floor(h)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (h - lo) * (s[hi] - s[lo])


def mean_sd(v):
    n = len(v)
    m = sum(v) / n
    var = sum((x - m) ** 2 for x in v) / (n - 1) if n > 1 else 0.0
    return m, math.sqrt(var)


def binom_cdf(k, n, p):
    """P(X <= k) for X ~ Binomial(n, p)."""
    if k < 0:
        return 0.0
    if k >= n:
        return 1.0
    total = 0.0
    for i in range(k + 1):
        total += math.exp(
            math.lgamma(n + 1)
            - math.lgamma(i + 1)
            - math.lgamma(n - i + 1)
            + (i * math.log(p) if p > 0 else (0.0 if i == 0 else -math.inf))
            + ((n - i) * math.log1p(-p) if p < 1 else (0.0 if i == n else -math.inf))
        )
    return min(1.0, total)


def clopper_pearson(k, n, alpha=0.05):
    """Exact 95% interval for a rate of k in n, by bisection on the binomial tails."""
    lower = 0.0
    if k > 0:
        lo, hi = 0.0, 1.0
        for _ in range(100):
            mid = (lo + hi) / 2
            # P(X >= k) grows with p; the lower bound is where it reaches alpha / 2.
            if 1 - binom_cdf(k - 1, n, mid) < alpha / 2:
                lo = mid
            else:
                hi = mid
        lower = (lo + hi) / 2
    upper = 1.0
    if k < n:
        lo, hi = 0.0, 1.0
        for _ in range(100):
            mid = (lo + hi) / 2
            # P(X <= k) falls with p; the upper bound is where it reaches alpha / 2.
            if binom_cdf(k, n, mid) > alpha / 2:
                lo = mid
            else:
                hi = mid
        upper = (lo + hi) / 2
    return lower, upper


def fisher_greater(a, n1, c, n2):
    """One-sided Fisher exact p: the first group's rate a/n1 exceeds the second's c/n2."""
    k, n = a + c, n1 + n2

    def logc(x, y):
        return math.lgamma(x + 1) - math.lgamma(y + 1) - math.lgamma(x - y + 1)

    p = 0.0
    for x in range(a, min(k, n1) + 1):
        if k - x > n2:
            continue
        p += math.exp(logc(n1, x) + logc(n2, k - x) - logc(n, k))
    return min(1.0, p)


def episodes(runs):
    lengths, rec, cens, per_run = [], 0, 0, []
    for d in runs.values():
        eps = d["insup_episodes"]
        per_run.append(len(eps))
        for e in eps:
            lengths.append(e[2] - e[1])
            if e[3]:
                rec += 1
            else:
                cens += 1
    return lengths, rec, cens, per_run


def main():
    logdir, first, last = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    arms = sys.argv[4:]
    data = {a: load(f"{logdir}/tails_{a}.jsonl", first, last) for a in arms}
    print(f"Seeds {first} to {last}.\n")
    for label, idx in CHECKS.items():
        print(f"**Exploitability at {label}**\n")
        print("| Arm | Runs | Mean | Median | sd | p90 | p95 | p99 | Max | Above 2.5e-2 | 95% interval |")
        print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
        for a in arms:
            v = [d["expl"][idx] for d in data[a].values()]
            if not v:
                continue
            m, sd = mean_sd(v)
            k = sum(1 for x in v if x > BOUND)
            lo, hi = clopper_pearson(k, len(v))
            print(
                f"| {a} | {len(v)} | {m:.4e} | {pct(v, .5):.4e} | {sd:.2e} | {pct(v, .9):.4e} | "
                f"{pct(v, .95):.4e} | {pct(v, .99):.4e} | {max(v):.4e} | {k} | "
                f"{100 * lo:.2f}% to {100 * hi:.2f}% |"
            )
        print()
    print("**Paired by seed, at 4M** (mean difference ± standard error)\n")
    for i, a in enumerate(arms):
        for b in arms[i + 1:]:
            common = sorted(set(data[a]) & set(data[b]))
            if len(common) < 2:
                continue
            diff = [data[a][s]["expl"][4] - data[b][s]["expl"][4] for s in common]
            m, sd = mean_sd(diff)
            print(f"- {a} - {b}: {m:+.3e} ± {sd / math.sqrt(len(diff)):.2e} ({len(diff)} seeds)")
    print()
    print("**Time and pruning**\n")
    print("| Arm | CPU s a run | Wall s a run | Pruned actions a run | Pruned traversals a run | Prunable pairs below the line (mean share of reads) | Reads at the uniform fallback |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for a in arms:
        r = list(data[a].values())
        if not r:
            continue
        f = lambda k: sum(d[k] for d in r) / len(r)
        print(
            f"| {a} | {f('cpu_s'):.2f} | {f('wall_s'):.2f} | {f('pruned_actions'):,.0f} | "
            f"{f('pruned_traversals'):,.0f} | {100 * f('below_share'):.2f}% | "
            f"{sum(d['fallback_snapshots'] for d in r)} |"
        )
    print()
    print("**Freezes of in-support pairs** (reads every 10,000 iterations from 100,000)\n")
    print("| Arm | Pairs ever below (all) | In-support pairs ever below | Episodes a run | Length median | p90 | Max | Recovered | Censored at 4M | Back in play (5%+) a run |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for a in arms:
        r = list(data[a].values())
        if not r:
            continue
        lengths, rec, cens, per_run = episodes(data[a])
        n = len(r)
        tot = rec + cens
        print(
            f"| {a} | {sum(d['pairs_below_ever'] for d in r) / n:.2f} | "
            f"{sum(d['insup_below_ever'] for d in r) / n:.2f} | {sum(per_run) / n:.2f} | "
            f"{pct(lengths, .5):,.0f} | {pct(lengths, .9):,.0f} | "
            f"{max(lengths) if lengths else 0:,} | "
            f"{100 * rec / tot if tot else 0:.1f}% | {100 * cens / tot if tot else 0:.1f}% | "
            f"{sum(d['insup_returned'] for d in r) / n:.2f} |"
        )
    print()


def confirm(logdir, first, last, plain, iw):
    """The fresh-seed confirmation of declared.md."""
    b = load(f"{logdir}/tails_{plain}.jsonl", first, last)
    c = load(f"{logdir}/tails_{iw}.jsonl", first, last)
    fb = sum(1 for d in b.values() if d["expl"][4] > BOUND)
    fc = sum(1 for d in c.values() if d["expl"][4] > BOUND)
    p = fisher_greater(fb, len(b), fc, len(c))
    pb = pct([d["expl"][4] for d in b.values()], 0.99)
    pc = pct([d["expl"][4] for d in c.values()], 0.99)
    print(
        f"Fresh seeds {first} to {last}: {plain} fails {fb} of {len(b)}, {iw} {fc} of {len(c)}; "
        f"one-sided Fisher p {p:.2e}; p99 {plain} {pb:.4e}, {iw} {pc:.4e}; "
        f"confirmed: {p < 0.05 and pc < pb}"
    )


def screen(logdir, first, last, ref, arms):
    """The screen's drop rule of declared.md, on seeds FIRST to LAST."""
    c = load(f"{logdir}/tails_{ref}.jsonl", first, last)
    for a in arms:
        d = load(f"{logdir}/tails_{a}.jsonl", first, last)
        fails = sum(1 for x in d.values() if x["expl"][4] > BOUND)
        common = sorted(set(c) & set(d))
        diff = [d[s]["expl"][4] - c[s]["expl"][4] for s in common]
        m, sd = mean_sd(diff)
        se = sd / math.sqrt(len(diff))
        drop = fails >= 3 or m > 3 * se
        print(
            f"{a}: failures {fails} of {len(d)}; mean minus {ref} {m:+.3e} ± {se:.2e} "
            f"({m / se:+.2f} SE); {'dropped' if drop else 'continues'}"
        )


if __name__ == "__main__":
    if sys.argv[1] == "confirm":
        confirm(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6])
    elif sys.argv[1] == "screen":
        screen(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6:])
    else:
        main()
