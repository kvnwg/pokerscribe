"""The sequential design's numbers, exact (normal theory): bars, the larger largest N that
keeps today's chance of passing, and the expected deals, for 2 to 5 looks and with or
without a futility stop. Every figure is a share of today's fixed N, so it holds for any
gate whatever its sd; `bootstrap.py` checks it on our own deals.

    python docs/research/runs/sequential/design.py > docs/research/runs/sequential/design.md

Today's gates size N in two ways: for an expected z of 2.5 at the edge they are sized for
(Phase 7: "the deals that see an edge of 10 bb/100 at 2.5 SE", a 50% chance of passing
there) or of 2.5 + 0.84 = 3.34 (80%). Both are shown.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools"))

import sequential as s  # noqa: E402

DESIGNS = {"50%": 2.5, "80%": 2.5 + s.norm_ppf(0.8)}
EDGES = (0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 5.0)


def looks(k: int) -> np.ndarray:
    return np.arange(1, k + 1) / k


def main() -> None:
    print("# Sequential gates: the design, exact\n")
    print("Written by `design.py` (normal theory; `tools/sequential.py`). One-sided false-pass")
    print(f"chance {s.ALPHA:.5f} (today's z >= 2.5 read once) in every design.\n")

    print("## The bars, by number of looks (equal looks)\n")
    print("| Looks | Spending | Bars at each look |")
    print("| ---: | --- | --- |")
    bars = {}
    for k in (2, 3, 4, 5):
        b = s.spending_bars(looks(k))
        bars[k] = b
        print(f"| {k} | Lan-DeMets O'Brien-Fleming | {', '.join(f'{x:.2f}' for x in b)} |")
    print(f"| 4 | classic O'Brien-Fleming | {', '.join(f'{x:.2f}' for x in s.obrien_fleming_bars(4))} |")
    print(f"| 4 | Lan-DeMets Pocock | "
          f"{', '.join(f'{x:.2f}' for x in s.spending_bars(looks(4), spending=s.pocock_spending))} |")

    print("\n## Largest N and expected deals, no futility stop\n")
    print("Largest N: the sequential run's most deals, as a share of today's fixed N, for the same")
    print("chance of passing at the edge the gate is sized for. Expected deals and the chance of")
    print("passing at a true edge of m times that edge.\n")
    for name, dd in DESIGNS.items():
        print(f"### Sized for {name} at the edge (expected z {dd:.2f} at today's N)\n")
        print("| Looks | Largest N | " + " | ".join(f"m = {m:g}" for m in EDGES) + " |")
        print("| ---: | ---: | " + " | ".join("---:" for _ in EDGES) + " |")
        print(f"| 1 (today) | 1.000 | " + " | ".join(
            f"1.00 ({s.fixed_power(m * dd):.1%})" for m in EDGES) + " |")
        for k in (2, 3, 4, 5):
            r = s.inflation(looks(k), bars[k], dd)
            cells = []
            for m in EDGES:
                o = s.run(looks(k), bars[k], m * dd * math.sqrt(r))
                cells.append(f"{o.expected_t * r:.2f} ({o.passes:.1%})")
            print(f"| {k} | {r:.3f} | " + " | ".join(cells) + " |")
        print()

    print("## Four looks with a futility stop (non-binding)\n")
    print("Stop and fail at look 2 or 3 when z is below the futility bar. The pass bars are")
    print("unchanged (non-binding), so the false-pass chance can only fall. The stop costs some")
    print("chance of passing at the edge; the second row of each pair raises the largest N to")
    print("win it back.\n")
    k = 4
    t = looks(k)
    for name, dd in DESIGNS.items():
        print(f"### Sized for {name} at the edge\n")
        print("| Futility bar | Largest N | " + " | ".join(f"m = {m:g}" for m in EDGES) + " |")
        print("| --- | ---: | " + " | ".join("---:" for _ in EDGES) + " |")
        r0 = s.inflation(t, bars[k], dd)
        for f in (None, 0.0, 0.5):
            fut = None if f is None else np.array([-np.inf, f, f, -np.inf])
            for r in ([r0] if f is None else [r0, s.inflation(t, bars[k], dd, fut)]):
                cells = []
                for m in EDGES:
                    o = s.run(t, bars[k], m * dd * math.sqrt(r), fut)
                    cells.append(f"{o.expected_t * r:.2f} ({o.passes:.1%})")
                label = "none" if f is None else f"z < {f:g} at looks 2, 3"
                print(f"| {label} | {r:.3f} | " + " | ".join(cells) + " |")
        print()

    print("## The proposed design, exact\n")
    print(f"Four equal looks, largest N {GROWTH} times today's fixed N: it covers both sizings,")
    print("with or without the futility stop at z < 0 (they need at most 1.013). Expected deals as")
    print("a share of today's N, and the chance of passing, at a true edge of m times the edge the")
    print("gate is sized for.\n")
    fut0 = np.array([-np.inf, 0.0, 0.0, -np.inf])
    print("| Sized for | Futility | " + " | ".join(f"m = {m:g}" for m in EDGES) + " |")
    print("| --- | --- | " + " | ".join("---:" for _ in EDGES) + " |")
    for name, dd in DESIGNS.items():
        print(f"| {name} | today (fixed N) | " + " | ".join(
            f"1.00 ({s.fixed_power(m * dd):.1%})" for m in EDGES) + " |")
        for fut, label in ((None, "none"), (fut0, "z < 0 at looks 2, 3")):
            cells = []
            for m in EDGES:
                o = s.run(t, bars[k], m * dd * math.sqrt(GROWTH), fut)
                cells.append(f"{o.expected_t * GROWTH:.2f} ({o.passes:.1%})")
            print(f"| {name} | {label} | " + " | ".join(cells) + " |")
    print()

    print("## What a run reports when it stops early\n")
    print("The edge read at the look where a run stops, over the true edge (simulated, 1,000,000")
    print("runs a row, normal theory; four looks, largest N 1.02 times today's, futility z < 0 at")
    print("looks 2 and 3; sized for 50%). A run stops early because its z is high, so the figure at")
    print("an early stop overstates the edge. Runs that go to the last look understate it a little.\n")
    rng = np.random.default_rng(20261201)
    bars4 = bars[4]
    fut = np.array([-np.inf, 0.0, 0.0, -np.inf])
    print("Today's column is the same ratio for today's rule, over the runs that pass: a gate that")
    print("passes overstates its edge already, most when the edge is near the one it is sized for.\n")
    print("| True edge | Today: mean ratio, passes | Stops early | Mean ratio, all passes | "
          "Mean ratio, early passes | Median ratio, early passes |")
    print("| --- | ---: | ---: | ---: | ---: | ---: |")
    for m in (1.0, 1.5, 2.0, 3.0):
        theta = m * 2.5 * math.sqrt(GROWTH)
        n = 1_000_000
        steps = rng.standard_normal((n, k)) * math.sqrt(0.25) + theta * 0.25
        score = np.cumsum(steps, axis=1)
        z = score / np.sqrt(t)
        alive = np.ones(n, bool)
        ratio = np.full(n, np.nan)
        passed = np.zeros(n, bool)
        early = np.zeros(n, bool)
        for j in range(k):
            up = alive & (z[:, j] >= bars4[j])
            down = alive & (z[:, j] < fut[j]) & (j < k - 1)
            end = alive & (j == k - 1)
            stop = up | down | end
            ratio[stop] = score[stop, j] / t[j] / theta
            passed |= up
            if j < k - 1:
                early |= up
            alive &= ~stop
        d = m * 2.5
        today = (d + math.exp(-0.5 * (2.5 - d) ** 2) / math.sqrt(2 * math.pi) / s.fixed_power(d)) / d
        print(f"| {m:g} x the sized edge | {today:.2f} | {early.mean():.1%} | {ratio[passed].mean():.2f} | "
              f"{ratio[early].mean():.2f} | {np.median(ratio[early]):.2f} |")
    print()


GROWTH = 1.02


if __name__ == "__main__":
    main()
