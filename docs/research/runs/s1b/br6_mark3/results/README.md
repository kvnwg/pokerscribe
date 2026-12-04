# BR6 on R0's purification: results (4 Dec 2026)

The run planned in `../README.md` (approved under Kevin's small-run rule, cap $4.80), launched
from main on Kevin's Mac with `../LAUNCH.md`. Relayed by Manager Fred, 4 Dec 2026, 01:40 UTC.
Reported, never a gate.

## The run

- The trainer finished at 01:09 UTC on 4 Dec. The machine and disk were deleted, and nothing is
  left but the shared bucket.
- **Cost about $3.32** (machine $3.16, IP $0.01, disk $0.14), under the $4.80 cap.
- 30 artifacts were downloaded to Kevin's Mac, with a `sha256.txt` of 30 lines. They aren't in
  the repository.
- The files, from `plan.json` and `post.json`:
  - Mark 3: `0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445`;
  - Mark 3 purified: `a78da7122c6facc0ebec2ffe7f93e418c0b4383a64947c189c3cfb4e6296b3f3`, which
    is R0's (`../../../roadmap/r0.json`), as the job requires.

## Result

The job's summary, `s1b-br6-summary.md`, as relayed (bb/100, each run the six seats' mean):

| Run | BR6 against Mark 3 | BR6 against Mark 3 purified | Purified minus Mark 3 | Seats paired |
| --- | ---: | ---: | ---: | --- |
| run | +4.67 ± 0.48 | +259.94 ± 0.89 | +255.28 ± 1.01 | 6 of 6 |
| repeat | +5.29 ± 0.48 | +258.10 ± 0.89 | +252.81 ± 1.01 | 6 of 6 |

- **Pooled over the two runs: purified minus Mark 3 +254.04 ± 1.23 bb/100, z +206.15.** The SE
  is half the runs' gap, which is larger than the valuations' 0.72.
- **BR6 rises with P** (x ≥ 2.5 SE): yes.
- **Credibly more exploitable with P** (x - 1.96 SE > 0, the amendment's K5 rule read at R0's
  scale): yes.
- Run against repeat: z +1.72, the responses' training noise beyond the valuations' SE.
- BR6 against Mark 3 at part 1's training (twice this a seat), reported only: +6.09 ± 0.49. Here,
  at half that, 4.67 and 5.29.
- `summary.json`: complete true, bb_per_100 254.0448, se 1.2324, se_valuations 0.7170,
  z 206.15, rises_with_p true, credibly_more_exploitable true, runs 2.

**What it means.** Inside Mark 3's own abstract game, a best response wins about 5 bb/100
against Mark 3 and about 259 against Mark 3 purified. Purifying plays each information set's
most likely action every time. A response that knows the file can then find every spot where
the pure action is exploitable, which the mixed strategy hid. IDEAS.md A5 named this concern.

**By the amendment's rule** (`../../AMENDMENT.md`, section 6): K5 is "no exploiter credibly worse
with P", and BR6 is one of its R_e, with R_e = -x = -254.0 ± 1.2. K5 fails. P is therefore
**REFER**: it is not permanent, and its place goes to Kevin. The rule reads K5 at S1b on C and
C-P. This run reads it at R0's scale, which is where R0 itself carries P. The manager took it to
Kevin on 4 Dec, recommending that S1b's default drop P and keep N, with P kept as a measured
option only. Until he answers, nothing paid that matters only if P stays is spent.

## Beside it: the lab P check (reported, read at its end)

The lab P check (`../../p_lab/README.md`, $0) reads P at lab scale on a 64M `six-lean` k10 file
(B), with N, P and NP. Its exploiter steps have finished. Its tables and arena are still running,
and it is read by its own rule when they end. The raw figures so far (bb/100, all-in equity):

| Exploiter | B | P | N | NP |
| --- | ---: | ---: | ---: | ---: |
| BR6 (256M iterations, valued on 1M hands) | +3.8 ± 1.2 | +352.1 ± 2.2 | (a read rule: BR6 never meets it) | |
| LBR6 fcpa6 (100,000 deals) | +37.0 ± 1.2 | +67.3 ± 1.0 | +33.3 ± 1.2 | +67.0 ± 1.0 |
| LBR6-wide-T (12,000 deals) | +342.9 ± 7.3 | +347.4 ± 6.8 | +310.3 ± 6.9 | +336.6 ± 6.6 |

At lab scale P raises BR6 too, and LBR6 fcpa6 by about 30 bb/100. On wide-T it is about level
on its own and up about 26 in N's context. The paired SEs and the F1 to F4 flags come from
`summarize.py` at the end.

## What dropping P would change in S1b (for Kevin's decision)

- **R0 and the anchor.** R0 is frozen as Mark 3 + N + P (`r0.json`). Without P, the baseline
  and the exploiter condition's anchor (question 32, Kevin's: anchor R0) would be Mark 3 + N:
  the Mark 3 file above, read with `never-all-in`. It would be recorded beside R0, not by
  changing R0's file. The anchor has to match the candidate on P. An anchor with P against a
  candidate without it is easier to exploit by about 254 on BR6, and by about 30 on fcpa6 at
  lab scale. Δe would then pass almost anything, the weak anchor 2.2 warns of.
- **Te.** The values stay: 10 for fcpa6, 20 for wide-T and wide-H. The pilot sized them from the
  readings' noise and from Mark 3's convergence (`../../pilot/README.md`), not from P. Only the
  anchor they're read against changes.
- **S1b's candidate and the amendment.** C becomes the new blueprint with N only. P's
  leave-one-out (section 6's first stage: C against C-P, two runs on the tables, LBR6-wide-T and
  the arena) and its second stage (K5 to K7) are no longer run, which saves their matches. N's
  leave-one-out stays.
- **The lab R0 and S1b.0's yardsticks.** The lab R0 is the lab file purified, with N. Without P
  it is the unpurified 64M lab file with N. Candidate (b)'s judged runs were on the purified file,
  so they are held: only the speed run and E against R had finished, and those stay recorded. If P
  goes, (b) is pre-registered again on the unpurified file, with its own leaf tables and new seeds.
- **The lab P check.** It finishes at $0 as planned (its tables and arena, about an hour more).
  Its record of P's cost at the tables still informs Kevin's choice, and nothing in it changes.
- **Spend.** Nothing paid is affected yet. The manager's tally is $5.52 of the $100 since 2 Dec,
  this run's $3.32 included.
