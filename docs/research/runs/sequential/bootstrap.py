"""The proposed sequential design on our own deals: false passes and expected deals when the
SE at each look comes from the deals played so far, with our heavy tails.

`design.py` is exact for a normal z with a known SE. A real gate estimates the SE from its
deals, and our per-deal results have heavy tails (excess kurtosis up to 40 in the lab), so an
early look, on a quarter of the deals, is where the normal theory could be off. Here each
simulated gate draws its deals with replacement from a real match's deals (identical agents,
so the true edge is known: the mean is taken off to make it exactly 0, then an edge is
added), reads z = mean / (sd / sqrt(n)) at each look as a gate would, and applies today's
rule (z >= 2.5 at today's N) and the proposed one (4 looks, Lan-DeMets O'Brien-Fleming
bars, largest N 1.02 times today's, futility at z < 0 at looks 2 and 3) to the same deals.

    python docs/research/runs/sequential/bootstrap.py ROWS... > docs/research/runs/sequential/bootstrap.md

ROWS are rows files of identical-agent matches (`tools/variance.py`'s format), read as the
gate would: AIVAT and main, one sample per deal.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools"))

import sequential as s  # noqa: E402
import variance as v  # noqa: E402

LOOKS = np.array([0.25, 0.5, 0.75, 1.0])
GROWTH = 1.02
FUTILITY = np.array([-np.inf, 0.0, 0.0, -np.inf])
SIZES = (4_000, 10_000, 40_000)  # today's N in deals: Phase 7's least, a middle, its most
NULL_GATES = {4_000: 200_000, 10_000: 100_000, 40_000: 40_000}
EDGE_GATES = 20_000
BLOCK = 100


def simulate(x: np.ndarray, n_fixed: int, gates: int, shift: float, bars: np.ndarray, rng):
    """Today's and the proposed rule on the same drawn deals. Returns counts."""
    n_max = math.ceil(GROWTH * n_fixed)
    cuts = sorted(set([int(round(f * n_max)) for f in LOOKS] + [n_fixed]))
    out = {"fixed_pass": 0, "seq_pass": 0, "seq_pass_nofut": 0, "seq_deals": 0.0,
           "seq_deals_nofut": 0.0, "early": np.zeros(4), "gates": 0}
    looks_at = [int(round(f * n_max)) for f in LOOKS]
    done = 0
    while done < gates:
        b = min(BLOCK, gates - done)
        idx = rng.integers(0, len(x), size=(b, n_max))
        d = x[idx] + shift
        starts = np.r_[0, cuts[:-1]]
        seg_sum = np.add.reduceat(d, starts, axis=1)
        seg_sq = np.add.reduceat(d * d, starts, axis=1)
        cum_sum = np.cumsum(seg_sum, axis=1)
        cum_sq = np.cumsum(seg_sq, axis=1)
        n = np.array(cuts, dtype=float)
        mean = cum_sum / n
        var = (cum_sq - n * mean * mean) / (n - 1)
        z = mean / np.sqrt(var / n)
        col = {c: i for i, c in enumerate(cuts)}
        out["fixed_pass"] += int((z[:, col[n_fixed]] >= 2.5).sum())
        for fut, key in ((FUTILITY, ""), (None, "_nofut")):
            alive = np.ones(b, bool)
            passed = np.zeros(b, bool)
            deals = np.zeros(b)
            for k, at in enumerate(looks_at):
                zk = z[:, col[at]]
                up = alive & (zk >= bars[k])
                passed |= up
                if key == "":
                    out["early"][k] += up.sum()
                stop = up.copy()
                if fut is not None and np.isfinite(fut[k]):
                    stop |= alive & (zk < fut[k])
                if k == len(looks_at) - 1:
                    stop = alive.copy()
                deals[alive & stop] = at
                alive &= ~stop
            out["seq_pass" + key] += int(passed.sum())
            out["seq_deals" + key] += float(deals.sum())
        done += b
    out["gates"] = gates
    return out


def main() -> None:
    rng = np.random.default_rng(20261201)
    bars = s.spending_bars(LOOKS)
    print("# The sequential design on our own deals (bootstrap)\n")
    print("Written by `bootstrap.py`. Bars " + ", ".join(f"{b:.3f}" for b in bars)
          + f"; largest N {GROWTH} times today's; futility z < 0 at looks 2 and 3. Today's rule:")
    print(f"z >= 2.5 at today's N. One-sided false-pass chance in theory: {s.ALPHA:.4%}.\n")
    for path in sys.argv[1:]:
        header, rows = v.load_rows(path)
        m = v.Match(header, rows, Path(path).stem)
        for label, grid in (("AIVAT", m.aivat), ("main", m.main)):
            x = m.per_100(m.deal_mean(grid))
            x = x - x.mean()
            sd = x.std()
            kurt = v.excess_kurtosis(x)
            skew = float(np.mean((x / sd) ** 3))
            print(f"## {m.name}, {label}: {m.deals:,} deals, {m.players} players; "
                  f"skewness {skew:+.2f}, excess kurtosis {kurt:.1f}\n")
            print("| Today's N | True edge | Gates | Today: passes | Proposed: passes | "
                  "Proposed, no futility | Deals, share of today's N | No futility |")
            print("| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |")
            for n_fixed in SIZES:
                for mult in (0.0, 1.0, 2.0):
                    gates = NULL_GATES[n_fixed] if mult == 0 else EDGE_GATES
                    # The edge a gate of today's N is sized for, at 50%: expected z 2.5.
                    shift = mult * 2.5 * sd / math.sqrt(n_fixed)
                    o = simulate(x, n_fixed, gates, shift, bars, rng)
                    g = o["gates"]

                    def rate(k):
                        p = o[k] / g
                        return f"{p:.3%} ± {math.sqrt(p * (1 - p) / g):.3%}"

                    print(
                        f"| {n_fixed:,} | {'none' if mult == 0 else f'{mult:g} x the sized edge'} | "
                        f"{g:,} | {rate('fixed_pass')} | {rate('seq_pass')} | {rate('seq_pass_nofut')} | "
                        f"{o['seq_deals'] / g / n_fixed:.3f} | {o['seq_deals_nofut'] / g / n_fixed:.3f} |"
                    )
            print()


if __name__ == "__main__":
    main()
