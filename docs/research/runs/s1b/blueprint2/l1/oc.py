"""L1's operating characteristics, before any run (PREREG.md, "What the rules can see"): how
often each condition, and L1 as a whole, fails when sharing costs nothing, and how often it
fails at a given cost, under the case-B model of docs/research/EVALUATION.md 5.2.

    python oc.py > oc.txt          (numpy; seed fixed, 200,000 draws a row)

Model: a file's reading = the arm's mean + T (its training effect, sd sigma_T, the same file
on both deal sets; correlation RHO between a run's 64M and 256M files) + its own evaluation
error on that deal set (independent between files once the deals' shared part cancels, sd
SE / sqrt(2), so a paired difference of two files has SE). Three runs: E1, E2 (exact) and S
(shared); S's mean is worse by DELTA. The rules (PREREG.md):

- T-plan, the tables as INTERFACES.md section 8 writes them (reported): x = S - E1 on 60,000
  hands a table; passes when x - 2.5 SE > -2.0. Higher is better.
- T, the tables as judged here: x_i = S - E_i (i = 1, 2) on 150,000 hands a table; passes when
  max_i (x_i - 2.5 SE) > -2.0: S is no worse than the weaker exact run, by the no-worse bar.
- F and W (LBR6 fcpa6, LBR6-wide-T): H is the exact run LBR6 wins more against on that deal
  set; fails when y_S - y_H >= 2.5 SE. Higher is worse.

L1 passes when all 12 judged readings pass (T, F, W; main and fresh deals; 64M and 256M).
Evaluation SEs at the sizes PREREG.md fixes, from earlier lab readings of two files on the
same deals: the tables 0.70 bb/100 at 60,000 hands a table, pooled (the free check 0.76, E1b
0.57, the P check 0.68 and 0.74), so 0.443 at 150,000; LBR6 fcpa6, all-in equity, 1.35 at
100,000 deals (the P check 1.32); LBR6-wide-T, all-in equity, 8.5 at 6,000 deals (the P check
5.58 at 12,000, so 7.9; E1b 9.33 a run at 3,000, so 9.3). sigma_T from E1b, the no-pruning
bank (experiments.md, 6 Dec 2026): tables 1.0 (95% 0 to 5.5), fcpa6 0 (0 to 0.7, A6),
wide-T 6.5 (0 to 26, all-in equity, 3,000 deals).
"""
import numpy as np

N = 200_000
RHO = 0.5
rng = np.random.default_rng(20261215)
SE_T60, SE_T150, SE_F, SE_W = 0.70, 0.70 * (60 / 150) ** 0.5, 1.35, 8.5


def draws(sigma_t, se, delta, higher_is_worse):
    """Readings[r, d, arm, n] for reads r (64M, 256M), deal sets d (main, fresh) and arms
    (E1, E2, S). S is worse by delta (higher for LBR6, lower for the tables)."""
    t0 = rng.standard_normal((3, N))
    t1 = RHO * t0 + np.sqrt(1 - RHO**2) * rng.standard_normal((3, N))
    t = sigma_t * np.stack([t0, t1])                      # [r, arm, n]
    e = (se / np.sqrt(2)) * rng.standard_normal((2, 2, 3, N))
    y = t[:, None, :, :] + e
    y[:, :, 2, :] += delta if higher_is_worse else -delta
    return y


def tables_plan(sigma_t, delta):
    y = draws(sigma_t, SE_T60, delta, False)
    return (y[:, :, 2] - y[:, :, 0]) - 2.5 * SE_T60 > -2.0


def tables_pair(sigma_t, delta):
    y = draws(sigma_t, SE_T150, delta, False)
    best = np.maximum(y[:, :, 2] - y[:, :, 0], y[:, :, 2] - y[:, :, 1])
    return best - 2.5 * SE_T150 > -2.0


def lbr_pair(se):
    def rule(sigma_t, delta):
        y = draws(sigma_t, se, delta, True)
        return y[:, :, 2] - np.maximum(y[:, :, 0], y[:, :, 1]) < 2.5 * se
    return rule


def fails(ok):
    return 1 - ok[0, 0].mean(), 1 - ok.reshape(4, N).all(axis=0).mean()


def main():
    print("# L1's operating characteristics (oc.py; normal model, 200,000 draws a row, RHO 0.5)")
    print()
    print("FAIL probability of one reading (64M, main deals) and of the condition over its four")
    print("readings (two deal sets, two reads).")
    print()
    print("| Condition | sigma_T | Cost of sharing (bb/100) | One reading | Four readings |")
    print("| --- | ---: | ---: | ---: | ---: |")
    keep = {}
    cases = [
        ("T-plan", f"tables, S - E1, 60,000 hands (SE {SE_T60:.2f}); reported", tables_plan,
         [0.0, 1.0, 5.5], [0.0, 1.0, 2.0]),
        ("T", f"tables, against the pair, 150,000 hands (SE {SE_T150:.3f})", tables_pair,
         [0.0, 1.0, 5.5], [0.0, 1.0, 2.0]),
        ("F", f"LBR6 fcpa6, against the pair (SE {SE_F})", lbr_pair(SE_F),
         [0.0, 0.7, 1.0], [0.0, 3.0, 5.0]),
        ("W", f"LBR6-wide-T, against the pair (SE {SE_W})", lbr_pair(SE_W),
         [0.0, 6.5, 14.0, 26.0], [0.0, 20.0, 33.0]),
    ]
    for key, label, rule, sigmas, deltas in cases:
        for s in sigmas:
            for d in deltas:
                ok = rule(s, d)
                one, four = fails(ok)
                print(f"| {key}: {label} | {s} | {d} | {one:.3f} | {four:.3f} |")
                keep[(key, s, d)] = ok
    print()
    print("L1 as a whole (all 12 judged readings must pass; T, F and W independent of each")
    print("other), when sharing costs nothing, and the same with the plan's tables rule in T's")
    print("place:")
    print()
    print("| sigma_T: tables, fcpa6, wide-T | L1 FAIL, as judged here | with T-plan instead |")
    print("| --- | ---: | ---: |")
    for st, sf, sw in [(0.0, 0.0, 0.0), (1.0, 0.0, 6.5), (1.0, 0.7, 14.0), (5.5, 1.0, 26.0)]:
        rest = (keep[("F", sf, 0.0)].reshape(4, N).all(axis=0)
                & keep[("W", sw, 0.0)].reshape(4, N).all(axis=0))
        judged = keep[("T", st, 0.0)].reshape(4, N).all(axis=0) & rest
        plan = keep[("T-plan", st, 0.0)].reshape(4, N).all(axis=0) & rest
        print(f"| {st}, {sf}, {sw} | {1 - judged.mean():.3f} | {1 - plan.mean():.3f} |")


if __name__ == "__main__":
    main()
