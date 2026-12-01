"""Group-sequential gates: boundaries and expected deals, by simulation.

For IDEAS.md, idea A2. Standard library plus numpy. A gate today reads z once, at N deals
sized for 80% power at the edge it is designed for (N = (3.34 sd / edge)^2), and passes at
z >= 2.5 (one-sided error 0.62%). Here: four equally spaced looks with O'Brien-Fleming
boundaries set to the same overall error, the largest N raised 4% to keep 80% power, and an
optional futility stop at looks 2 and 3 when z < 0.5. The z path is Brownian motion, as the
running mean of independent deals is.

    python docs/research/runs/ideas/sequential.py
"""

from math import erf, sqrt

import numpy as np

K = 4
LOOKS = np.arange(1, K + 1) / K
ALPHA = 0.5 * (1 - erf(2.5 / sqrt(2)))
DESIGN = 2.5 + 0.8416  # expected z at the fixed N for 80% power
MAX_N = 1.04  # the sequential design's largest N, as a share of the fixed N
PATHS = 400_000


def z_paths(rng, drift, scale):
    steps = rng.standard_normal((PATHS, K)) * np.sqrt(np.diff(np.r_[0, LOOKS * scale]))
    n = LOOKS * scale
    return (np.cumsum(steps, 1) + drift * n) / np.sqrt(n)


def boundaries(rng):
    z = z_paths(rng, 0.0, 1.0)
    shape = np.sqrt(K / np.arange(1, K + 1))
    lo, hi = 2.0, 3.5
    for _ in range(40):
        c = (lo + hi) / 2
        if np.mean((z > c * shape).any(1)) > ALPHA:
            lo = c
        else:
            hi = c
    return (lo + hi) / 2 * shape


def run(rng, bound, edge, futility):
    z = z_paths(rng, DESIGN * edge, MAX_N)
    look = np.full(PATHS, K - 1)
    passed = np.zeros(PATHS, bool)
    done = np.zeros(PATHS, bool)
    for k in range(K):
        up = (z[:, k] > bound[k]) & ~done
        passed |= up
        look[up] = k
        done |= up
        if futility is not None and k in (1, 2):
            stop = (z[:, k] < futility) & ~done
            look[stop] = k
            done |= stop
    return passed.mean(), (LOOKS[look] * MAX_N).mean()


def main():
    rng = np.random.default_rng(20261201)
    bound = boundaries(rng)
    print(f"one-sided error {ALPHA:.5f}; boundaries at 25/50/75/100% of N: "
          + ", ".join(f"{b:.2f}" for b in bound))
    print("true edge / design edge | futility | passes | expected deals / fixed N")
    for futility in (None, 0.5):
        for edge in (0.0, 0.5, 1.0, 2.0, 3.0, 5.0):
            p, n = run(rng, bound, edge, futility)
            f = "none" if futility is None else f"z<{futility}"
            print(f"{edge:>4.1f} | {f:>6} | {p:.3f} | {n:.2f}")


if __name__ == "__main__":
    main()
