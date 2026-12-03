"""A2's looks over deals (case A) beside EVALUATION.md's looks over training runs (case B).

The check Kevin asked for when he adopted A2 (3 Dec 2026). Two parts:

1. The case-B levels stay as calibrated. `runs/s0/evaluation/calibrate.py` calibrates one level
   a look (looks at 1, 3 and 5 candidate runs, a bank of 5, overall one-sided 2.5%) under its
   model: a run's score is mu + T + E, with E of a fixed sd, that is every run read on a fixed
   number of deals. The level then depends only on alpha, the looks and the bank's size (the
   pooled t is pivotal), so A2 changes none of its inputs. Recomputed here with calibrate.py's
   own functions, pooled and guarded, against the values it recorded.
2. Stacked uncorrected, the two would not hold that level. Simulated: EVALUATION.md's
   three-look procedure (calibrate.py's `tiers`, the level from part 1) on the blueprint arena
   (EVALUATION.md's sigma_E 0.29 a run at 400,000 deals, sigma_T at its point estimate 0.21
   and its high value 1.0, margin 1 bb/100), once with every run read on a fixed number of
   deals, once with each candidate run's arena reading using A2's four looks (equal looks,
   largest N 1.02 times the fixed N, OBF bars from tools/sequential.py) and stopping at the
   first look whose bar it reaches. The bank's runs are read on the fixed deals both times,
   as EVALUATION.md builds the bank.

Normal theory, known evaluation sd (the z a run's A2 reading would use). A run's arena figure
is its file's paired edge over the reference file I, so it carries I's own training effect,
common to every run; rho is the share of the per-deal variance shared by every run (the same
deals), which cancels between runs read on the same deals and not between a prefix and the
whole. numpy only, about 20 seconds. Usage: python compat.py > compat.md
"""

from __future__ import annotations

import importlib.util
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))

from tools.sequential import spending_bars  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "calibrate", ROOT / "docs/research/runs/s0/evaluation/calibrate.py")
cal = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cal)

ALPHA = 0.025
BANK = 5
REPS = 200_000
RNG = np.random.default_rng(20261203)

# calibrate.txt's recorded levels: table 4 (pooled, 0.0105) and table 6 (pooled 0.0107, guarded
# 0.0153), each a Monte Carlo estimate on 400,000 and 200,000 draws.
RECORDED = {"pooled": (0.0105, 0.0107), "guarded": (0.0153,)}

# A2's design (runs/sequential/README.md, section 1): four equal looks of a largest N that is
# 1.02 times the fixed N.
GROWTH = 1.02
LOOK_T = np.array([0.25, 0.5, 0.75, 1.0])


def guarded_level(reps: int = 200_000) -> float:
    """calibrate.py's table 6 calibration of the guarded rule, as it is written there."""
    r0 = cal.RNG.normal(0, 1, (reps, BANK))
    c0 = cal.RNG.normal(0, 1, (reps, max(cal.LOOKS)))
    lo, hi = 0.001, ALPHA
    for _ in range(30):
        mid = (lo + hi) / 2
        ps = cal.tiers_guarded(c0 * 15.02, r0 * 15.02, -1e9, mid, cal.BETAS, cal.LOOKS)[0]
        if ps > ALPHA:
            hi = mid
        else:
            lo = mid
    return lo


def readings(s_t: float, s_e: float, rho: float, delta: float, bars: np.ndarray):
    """Scores of 5 candidate runs and 5 bank runs per draw: (fixed, stacked) candidate scores,
    the bank's (fixed) scores and the candidate runs' deals as a share of the fixed N."""
    k = max(cal.LOOKS)
    n_runs = k + BANK
    # Times in units of the largest N: the four looks and the fixed N (1 / 1.02).
    grid = np.sort(np.append(LOOK_T, 1 / GROWTH))
    steps = np.diff(np.append(0.0, grid))
    sigma1 = s_e / math.sqrt(GROWTH)  # sd of a run's mean over all of the largest N
    # Brownian increments of the summed evaluation error: shared by every run, and each run's own.
    shared = RNG.normal(0, 1, (REPS, 1, grid.size)) * np.sqrt(steps) * math.sqrt(rho)
    own = RNG.normal(0, 1, (REPS, n_runs, grid.size)) * np.sqrt(steps) * math.sqrt(1 - rho)
    w = np.cumsum(shared + own, axis=2) * sigma1  # (reps, runs, grid)
    t_ref = RNG.normal(0, s_t, (REPS, 1))  # the reference file I's own training effect
    t_run = RNG.normal(0, s_t, (REPS, n_runs))
    theta = t_run - t_ref
    theta[:, :k] += delta
    mean = theta[:, :, None] + w / grid  # each run's estimate at each time on the grid
    fixed_at = int(np.argmin(np.abs(grid - 1 / GROWTH)))
    look_at = [int(np.argmin(np.abs(grid - t))) for t in LOOK_T]
    fixed = mean[:, :, fixed_at]
    # A2 on the candidate runs: z at each look with its known SE, stop at the first bar reached;
    # a run that reaches none reads the whole largest N.
    cand = mean[:, :k, :]
    stacked = cand[:, :, look_at[-1]].copy()
    deals = np.full((REPS, k), 1.0)
    stopped = np.zeros((REPS, k), bool)
    for j, (g, bar) in enumerate(zip(look_at, bars)):
        z = cand[:, :, g] / (sigma1 / math.sqrt(grid[g]))
        hit = (z >= bar) & ~stopped
        stacked[hit] = cand[:, :, g][hit]
        deals[hit] = grid[g]
        stopped |= hit
    return fixed[:, :k], stacked, fixed[:, k:], deals * GROWTH


def main() -> None:
    print("# A2 (looks over deals) beside EVALUATION.md (looks over runs): the check\n")
    print("Output of `compat.py` (seed 20261203). Part 1 recomputes the case-B per-look levels")
    print("with calibrate.py's own functions; part 2 simulates the two stacked uncorrected.\n")

    pooled = cal.calibrate_look_level(ALPHA, cal.LOOKS, BANK)
    guarded = guarded_level()
    print("## 1. The case-B levels\n")
    print("Looks at 1, 3 and 5 candidate runs, a bank of 5, overall one-sided 2.5%, every run read")
    print("on a fixed number of deals (calibrate.py's model).\n")
    print("| Rule | Level a look, recomputed | Recorded in calibrate.txt | Monte Carlo sd of the overall rate |")
    print("| --- | ---: | --- | ---: |")
    mc = math.sqrt(ALPHA * (1 - ALPHA) / 400_000)
    print(f"| Pooled t | {pooled:.4f} | {', '.join(f'{x:.4f}' for x in RECORDED['pooled'])} | {mc:.5f} |")
    mc = math.sqrt(ALPHA * (1 - ALPHA) / 200_000)
    print(f"| Pooled t with the guard | {guarded:.4f} | {RECORDED['guarded'][0]:.4f} | {mc:.5f} |")
    print()

    bars = spending_bars(LOOK_T)
    print("## 2. Stacked uncorrected: case-B runs read with A2's looks\n")
    print(f"EVALUATION.md's three-look procedure at the pooled level above ({pooled:.4f} a look), on")
    print("the blueprint arena (sigma_E 0.29 a run at the fixed N, margin 1 bb/100). Fixed: every run")
    print("on the fixed N. Stacked: each candidate run's arena edge read with A2's looks (bars "
          + ", ".join(f"{b:.2f}" for b in bars) + ")")
    print(f"and its score taken where it stops; the bank on the fixed N. {REPS:,} draws a row.\n")
    s_e, delta_m = 0.29, 1.0
    rows = {}
    for s_t in (0.21, 1.0):
        for rho in (0.0, 0.5):
            for d in (0.0, delta_m):
                c_fix, c_seq, r, deals = readings(s_t, s_e, rho, d, bars)
                rows[s_t, rho, d] = (
                    cal.tiers(c_fix, r, -1e9, pooled, cal.BETAS, cal.LOOKS),
                    cal.tiers(c_seq, r, -1e9, pooled, cal.BETAS, cal.LOOKS),
                    cal.tiers(c_fix, r, delta_m, pooled, cal.BETAS, cal.LOOKS),
                    cal.tiers(c_seq, r, delta_m, pooled, cal.BETAS, cal.LOOKS),
                    deals.mean())
    print("**No difference between the configurations.** The PASS rule alone (no FAIL stop) is")
    print("the quantity the level is calibrated for (2.5%); the full procedure, with its FAIL")
    print("stops, passes less often (EVALUATION.md, section 7.2: 1.6% on the arena).\n")
    print("| sigma_T | rho | PASS rule alone, fixed | stacked | Full procedure: PASS, fixed | stacked | Deals a candidate run, stacked (share of the fixed N) |")
    print("| ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for (s_t, rho, d), (pf, ps, ff, fs, dl) in rows.items():
        if d == 0.0:
            print(f"| {s_t:g} | {rho:g} | {pf[0]:.4f} | {ps[0]:.4f} | {ff[0]:.4f} | {fs[0]:.4f} | {dl:.3f} |")
    print("\n**A difference equal to the margin (+1 bb/100).** The full procedure.\n")
    print("| sigma_T | rho | PASS, fixed | stacked | FAIL, fixed | stacked | Deals a candidate run, stacked |")
    print("| ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for (s_t, rho, d), (pf, ps, ff, fs, dl) in rows.items():
        if d != 0.0:
            print(f"| {s_t:g} | {rho:g} | {ff[0]:.4f} | {fs[0]:.4f} | {ff[1]:.4f} | {fs[1]:.4f} | {dl:.3f} |")
    se = math.sqrt(ALPHA * (1 - ALPHA) / REPS)
    print(f"\nMonte Carlo sd of a PASS rate near 2.5%: {se:.4f}.")


if __name__ == "__main__":
    main()
