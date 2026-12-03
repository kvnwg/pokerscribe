# Phase 7: the bundled checks

- **Reproduce** (seed 7601, 2000 deals): the same play as Phase 7's match-01.json (bit for bit; rule: same_play)

- **Layout (PR #60, Part A)**: the bench, the pilot and the gate's first chunk play as the gate run's (rule: same_play, as PR #60's layout_check.py's exit 3); to the last digit (its exit 0): yes
  - `bench.json`: the same play, to the last digit
  - `pilot.json`: the same play, to the last digit
  - `match-01.json`: the same play, to the last digit

| Time (reported) | Gate run | Check | Times faster |
| --- | ---: | ---: | ---: |
| flop decision_ms_p50 | 1583.33 | 682.61 | 2.32 |
| flop decision_ms_p95 | 4493.31 | 1925.51 | 2.33 |
| flop decision_ms_max | 5927.05 | 2649.87 | 2.24 |
| turn decision_ms_p50 | 4883.33 | 4738.45 | 1.03 |
| turn decision_ms_p95 | 13507.03 | 13057.88 | 1.03 |
| turn decision_ms_max | 14762.45 | 14212.13 | 1.04 |
| river decision_ms_p50 | 119.72 | 118.44 | 1.01 |
| river decision_ms_p95 | 422.15 | 422.62 | 1.00 |
| river decision_ms_max | 723.77 | 721.37 | 1.00 |
| bench_seconds | 778.12 | 626.04 | 1.24 |
| pilot.json hands_per_second | 3.44 | 3.97 | 1.15 |
| match-01.json hands_per_second | 3.11 | 3.50 | 1.13 |

The bench's peak memory: 24.20 GB (leaf values f32).

- **Preflop**: no harm yes (bit for bit); LBR with minus without -60.8 ± 39.9 (z -1.52): not used against Slumbot

The Slumbot run plays: `--leaf-choice both --play average --flop-iterations 400 --turn-iterations 300 --river-iterations 1000 --prune 0.001`

- **f16 (PR #60, Part B)**: not finished (the run stopped first?)
- Reported: the gate agent's LBR on seeds 7401 to 7410 minus Phase 7's: largest 0.000000 bb/100

# Phase 7: the Slumbot match

Pilot: 2000 hands (of 2000), SE by measure: raw 46.79, equity 43.40, baseline 46.34, baseline_equity 45.36. Chosen: **equity**.

Match: 40000 hands of 40000

| Measure | bb/100 | SE | z |
| --- | --- | --- | --- |
| raw | +9.43 | 9.15 | +1.03 |
| equity (decides) | +12.51 | 8.39 | +1.49 |
| baseline | +3.24 | 9.18 | +0.35 |
| baseline_equity | +6.32 | 8.92 | +0.71 |

On equity: +12.51 ± 8.39 bb/100, z +1.49: **passes** Kevin's bar (not behind Slumbot: z above -2.5). Ahead of Slumbot (z at least 2.5): no. The match could detect +20.97 bb/100 (2.5 SE).

Aborted hands 0, hands cut off by a stop 0, outage notes 0, actions fixed none, showdowns 7603 (result checks {'ok': 32397, 'mismatch': 0, 'unchecked': 7603}).

## Against the job

No differences: every decision of the job follows the rules.
