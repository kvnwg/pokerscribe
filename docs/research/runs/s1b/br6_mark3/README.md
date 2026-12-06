# BR6 on R0's purification: Mark 3 and Mark 3 purified (plan, approved)

3 Dec 2026. Option 2 of the amendment's "BR6 on P" (`../AMENDMENT.md`, section 4), as a paid run
under Kevin's small-run rule (3 Dec 2026: a run capped at $5 or less and expected within 3 hours
is pre-authorized within the $100, with a short plan; a dry run when the pipeline is new; every
scientific standard and safeguard 2 still hold). Launch brief for Kevin's Mac: `LAUNCH.md`.
Approved by the manager under that rule on 3 Dec 2026, cap $4.80.

## Objective

Kevin's condition 3 on P: test against all available exploiters. BR6 has never read P. This
measures whether purification makes Mark 3 more exploitable by BR6, at R0's scale: to BR6, R0
(Mark 3 + N + P, `../../roadmap/r0.json`) is Mark 3 purified, and R0 without P is Mark 3 (N is a
read rule, which BR6 never meets). BR6 is a best response inside the file's own abstract game,
so the two files are comparable: purification is a post-process and leaves the game as it is.

## Method

The job `tools/s1b_br6/job.py` (its docstring has every step) on a tools/cloud machine
(`cloud-s1b-br6.env.example`): c4a-highcpu-64, Spot, 64 threads, the machine part 1's BR6 ran
on (Phase 8 gate).

| | |
| --- | --- |
| Mark 3 | `strategy-1024000000.bps`, 5,881,958,696 bytes, sha256 `0b20bc0b...75817445`, from the `six-lean-1` run's artifacts |
| Mark 3 purified | written on the machine by `blueprint post-process --how purify`; its sha256 must be R0's, `a78da712...6296b3f3` (`r0.json`), or the job refuses |
| BR6 at seat K | `blueprint respond --seat K --iterations I_K --seed T`, then `respond-value --seat K --hands 1,000,000 --seed V + K` |
| I_K | half of part 1's training at that seat, rounded to a million: 1,380M, 596M, 761M, 1,446M, 1,411M, 1,378M (6,972M a file a run). Part 1: 600 s a seat, BR6 +6.09 ± 0.49 against Mark 3, training seed 1 |
| Runs | `run` and `repeat` on fresh seeds, each the same budget and seeds for both files |
| Seeds | `s1b-br6-mark3`, 1,302,651 to 1,302,680 (`docs/research/seeds.json`). Run: T 1,302,651, V 1,302,652 + K. Repeat: T 1,302,661, V 1,302,662 + K |
| Order | the purified file, then the run (seat 0 Mark 3, seat 0 purified, seat 1 Mark 3, ...), then the repeat in the same order: a stop by the cap leaves paired seats |

Two seeds at half the budget rather than one at the full budget: the same compute, and the
second seed shows the responses' training noise, which the valuations' standard errors leave
out.

## Reading, fixed before the run

- In each run, x = the six seats' mean of BR6 against the purified file minus BR6 against Mark 3
  (bb/100), with its SE from the valuations (each seat's SE; both files share seeds, so this SE
  is conservative). Pooled: the mean of the complete runs.
- The pooled reading's SE is the valuations' SE, or half the gap between the run and the repeat
  when that is larger (the training noise). The job computes both (`se`, `se_valuations`).
- **BR6 rises with P**: x ≥ 2.5 SE (the lab P check's F1, `../p_lab/README.md`).
- **Credibly more exploitable with P**: x - 1.96 SE > 0. This is the amendment's K5 rule
  (section 6: REFER if R_e + 1.96 SE < 0, with R_e = -x), read at R0's scale, not at C's. K5
  itself reads at S1b; BR6 on C and C-P (option 3) runs only if Kevin asks.
- Reported only: BR6 against each file in each run, the run against the repeat (z), and BR6
  against Mark 3 beside part 1's +6.09 (expected a little lower here, with half the training).
- It decides nothing by itself and changes nothing in R0 (frozen). If P comes out credibly more
  exploitable, the manager and Kevin hear at once, and it goes before Kevin with K5.
- **Fixed once the run starts**: nothing is measured again with more training, hands or seeds. A
  run with all six seats paired counts; seats of an incomplete run are reported, not pooled.

## Cost and cap

| Part | Time |
| --- | --- |
| Boot, the Rust build of `blueprint`, the bucket tables, Mark 3 from the bucket (15 to 25 minutes on earlier runs of this machine) | about 0.33 h |
| The purified file (post-process and two sha256 reads of 5.9 GB) | a minute or two |
| 24 BR6 steps at part 1's speed, each about 318 s: 300 s of training (half of part 1's 600 s), about 13 s loading, 5 s valuing | about 2.1 h |
| **Central** | **about 2.45 h, $3.71** at $1.5133 an hour (machine $1.4459, IP $0.0025, disk $0.0649) |
| A slower machine (3.87 rather than 4.6M iterations a second, the range part 1 and part 2 saw) | about 2.85 h, $4.31 |

**Cap: $4.80** (`BUDGET_USD`), which buys about 3.2 h (GCE stops the machine after 3h10m of
running). It stays $0.20 under Kevin's $5 so the bill can differ a little from the supervisor's
estimate. A Spot preemption costs a new boot and build (about 20 minutes) and the step it was
in; in the slower case one preemption could let the cap stop the repeat, which the summary then
reports as incomplete. This is the whole of option 2, not part of a larger experiment: option 3
(BR6 at S1b, $20 to $45) is another measurement on other files.

## Safeguards (CLAUDE.md, 1 Dec 2026)

1. **Trade-offs.** (a) Half of part 1's training a seat in each of two seeds: weaker responses,
   so both files' BR6 comes out lower than at the full budget, by the same budget and seeds;
   the difference between the files is the quantity read. Reported beside part 1. (b) No BR6 on
   S1b's files (option 3), Kevin's call. Neither costs play: no agent is trained or changed.
2. **Free check.** At $0 in this container: 18 tests on stand-ins
   (`tools/s1b_br6/tests/test_s1b_br6.py`: order, refusals, a failed command, SIGTERM and the
   restart, a new machine, the settings); the job on the real engine against the lab's 16M file
   (200,000 iterations a seat, 2,000 hands; exit 0, 25 steps, 4 min 52 s; the purified file's
   sha256 matched the config's; at that toy budget, purified minus base +254.7 ± 19.9, a
   pipeline check only); `tools.cloud launch --dry-run` with placeholder names (price $1.5133 an
   hour, cap $4.80 buys about 3.2 h). BR6 on B and B+P at lab scale is in the lab P check
   (`../p_lab/`), whose readings end on 4 Dec, about 05:00 UTC. The brief repeats the launcher's
   dry run on the Mac.
3. **Coverage.** One exploiter: BR6, at all six seats, inside the files' own abstract game (it
   never bets off Mark 3's menu). Off-menu play is LBR6-wide-T's, read on P in the screen and the
   lab P check.
4. **Independent review.** Not needed: under $10.

## Files

- `br6.json`: the config (the job refuses another on a running run).
- `cloud-s1b-br6.env.example`: the tools/cloud settings.
- `LAUNCH.md`: the brief for a Claude Code session on Kevin's Mac.
- `tools/s1b_br6/job.py`, `tools/s1b_br6/tests/test_s1b_br6.py`: the job and its tests.
- Results, once run: `results/`, the `s1b-br6-*` artifacts and the Mac session's report.
