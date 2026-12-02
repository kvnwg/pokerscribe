"""Are a match's deals as independent as its SE assumes? The batch check, by permutation.

For each match's rows: AIVAT minus main deal by deal, cut into 10 and 20 batches in deal
order; the variance of the batches' z (about 1 if the deals are independent and the SEs are
right), and how often 1,000 random orders of the same deals give one as large (the
permutation p, exact whatever the tails). Fisher's combination of the 10-batch p at the end,
over the matches whose name doesn't say "shared" (a shared-randomness match plays the same
deals as its pair). Not pre-registered: written after the first match looked spread.

    python docs/research/runs/variance/order_check.py ROWS... > explore/order_check.md
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools"))

import variance as v  # noqa: E402


def batch_variance(x: np.ndarray, batches: int) -> float:
    n = len(x) // batches
    y = x[: n * batches].reshape(batches, n)
    z = y.mean(axis=1) / (y.std(axis=1, ddof=1) / math.sqrt(n))
    return float(z.var(ddof=1))


def chi2_sf_even(x: float, k: int) -> float:
    """P(chi-squared with an even k degrees of freedom > x)."""
    term = total = 1.0
    for i in range(1, k // 2):
        term *= (x / 2) / i
        total += term
    return math.exp(-x / 2) * total


def main() -> None:
    rng = np.random.default_rng(1)
    print("| Match | Deals | 10 batches | p | 20 batches | p |")
    print("| --- | ---: | ---: | ---: | ---: | ---: |")
    ps = []
    for path in sys.argv[1:]:
        header, rows = v.load_rows(path)
        m = v.Match(header, rows)
        d = m.per_100(m.deal_mean(m.aivat)) - m.per_100(m.deal_mean(m.main))
        cells = []
        for b in (10, 20):
            seen = batch_variance(d, b)
            shuffled = [batch_variance(d[rng.permutation(len(d))], b) for _ in range(1000)]
            p = float(np.mean(np.array(shuffled) >= seen))
            cells += [f"{seen:.2f}", f"{p:.3f}"]
            if b == 10 and "shared" not in Path(path).stem:
                ps.append(max(p, 0.001))
        print(f"| {Path(path).stem} | {m.deals:,} | " + " | ".join(cells) + " |")
    stat = -2 * sum(math.log(p) for p in ps)
    print(f"\nFisher's combination of the 10-batch p over the {len(ps)} independent matches: "
          f"{stat:.1f} on {2 * len(ps)} degrees of freedom, p = {chi2_sf_even(stat, 2 * len(ps)):.3f}.")


if __name__ == "__main__":
    main()
