"""Phase 7's gate run read look by look, as the proposed sequential rule would have read it.

Illustration only: Phase 7's gate was fixed-N and stays as it was. The gate and its repeat
played 15 chunks of 2,000 deals each (`docs/research/runs/phase7/results/match-NN.json`,
`repeat-NN.json`), sized at 30,000 deals. Under the proposal the largest N would have been
1.02 times that, rounded up to whole chunks: 32,000 deals, 16 chunks, with looks after
chunks 4, 8, 12 and 16. The chunks are pooled as `gate.py` pools them (weighted by deals),
and the bars come from Lan-DeMets O'Brien-Fleming spending at the actual fractions.

    python docs/research/runs/sequential/phase7_replay.py > docs/research/runs/sequential/phase7_replay.md
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools"))

import numpy as np  # noqa: E402

import sequential as s  # noqa: E402

RESULTS = ROOT / "docs" / "research" / "runs" / "phase7" / "results"
CHUNK = 2_000
FIXED_N = 30_000
CHUNKS_MAX = math.ceil(1.02 * FIXED_N / CHUNK)
LOOK_AFTER = [CHUNKS_MAX * k // 4 for k in (1, 2, 3, 4)]
FUTILITY = np.array([-np.inf, 0.0, 0.0, -np.inf])


def search(report: dict) -> dict:
    return next(r for r in report["results"] if r["agent"] == "search")


def pooled(reports: list[dict]) -> tuple[float, float]:
    total = sum(r["deals"] for r in reports)
    mean = sum(search(r)["aivat"]["bb_per_100"] * r["deals"] for r in reports) / total
    se = math.sqrt(sum((search(r)["aivat"]["se"] * r["deals"]) ** 2 for r in reports)) / total
    return mean, se


def main() -> None:
    t = [k / CHUNKS_MAX for k in LOOK_AFTER]
    bars = s.spending_bars(t)
    print("# Phase 7's gate run, read look by look (illustration)\n")
    print("Written by `phase7_replay.py`. Phase 7 was a fixed-N gate and its result stands; this")
    print("only shows what the proposed rule would have done with the same chunks. Measure: AIVAT,")
    print(f"as the gate read it. Largest N {CHUNKS_MAX * CHUNK:,} deals ({CHUNKS_MAX} chunks of "
          f"{CHUNK:,}); looks after chunks {', '.join(map(str, LOOK_AFTER))}; bars "
          f"{', '.join(f'{b:.2f}' for b in bars)}.\n")
    for name in ("match", "repeat"):
        files = sorted(RESULTS.glob(f"{name}-[0-9][0-9].json"))
        reports = [json.loads(f.read_text()) for f in files]
        print(f"## {name} ({len(reports)} chunks played)\n")
        print("| Look | After chunk | Deals | bb/100 | SE | z | Bar | Decision |")
        print("| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |")
        stopped = None
        for k, (after, bar) in enumerate(zip(LOOK_AFTER, bars), 1):
            if after > len(reports):
                print(f"| {k} | {after} | {after * CHUNK:,} | | | | {bar:.2f} | not played |")
                continue
            mean, se = pooled(reports[:after])
            z = mean / se
            if stopped is None and z >= bar:
                adj = s.median_unbiased(t, bars, k - 1, z, FUTILITY) * se * math.sqrt(t[k - 1])
                stopped = (k, after, mean, adj)
                decision = "passes; stop"
            elif stopped is None:
                decision = "go on"
            else:
                decision = "(after the stop)"
            print(f"| {k} | {after} | {after * CHUNK:,} | {mean:+.1f} | {se:.1f} | {z:+.2f} | "
                  f"{bar:.2f} | {decision} |")
        mean, se = pooled(reports)
        print(f"\nAs played (fixed N, {len(reports) * CHUNK:,} deals): {mean:+.1f} ± {se:.1f}, "
              f"z {mean / se:+.2f}.")
        if stopped:
            print(f"The proposed rule would have stopped after {stopped[1] * CHUNK:,} deals, "
                  f"{stopped[1] / len(reports):.0%} of the deals played, and reported "
                  f"{stopped[2]:+.1f} bb/100 (bias-adjusted, median-unbiased: {stopped[3]:+.1f}).\n")
        else:
            print("The proposed rule would not have stopped before the chunks played ran out.\n")


if __name__ == "__main__":
    main()
