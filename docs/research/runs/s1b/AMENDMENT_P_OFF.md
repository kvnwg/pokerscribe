# Amendment 2 to S1b: P off the default (Kevin, 4 Dec 2026)

S1b - 1 for Manager Fred. This records Kevin's decision on P (purification), relayed by the
manager at 01:50 UTC on 4 Dec 2026 and recorded in `../../MANAGER.md`. It amends `AMENDMENT.md`
and the plans that build on R0. Nothing paid has been spent that matters only if P stays.

**Amended 4 Dec 2026, 02:35 UTC** (`AMENDMENT_NEAR_ALL_IN.md`): C and every agent built from now
read with `never-all-in+near-all-in`, and N's leave-one-out leaves both rules out. R0 and R0-P
keep N alone. L and P are discarded (`../phase8b/s1a/SALVAGE.md`).

## Why

BR6 on R0's purification (`br6_mark3/results/README.md`, 4 Dec): a best response inside Mark 3's
own game wins about 5 bb/100 against Mark 3 and about 259 against Mark 3 purified. Purified minus
Mark 3, pooled over a run and a repeat, is +254.04 ± 1.23 bb/100 (z +206). That is the amendment's
K5 rule ("no exploiter credibly worse with P") failing at R0's scale, so P was referred to Kevin
(`AMENDMENT.md`, section 6). The lab P check's finished exploiter steps agree at lab scale: BR6
and LBR6 fcpa6 both rise with P (`p_lab/`).

## Kevin's decision

- **P is off S1b's default.** S1b's agents don't purify.
- **A separate $0 worker assesses whether anything in L or P is worth salvaging**, for example
  thresholding or purification aimed at noise, and verifies N. Anything salvaged comes back only
  as a new item, through the usual screen and gates.
- **N stays.**

## What changes

| | Before | From 4 Dec 2026 |
| --- | --- | --- |
| The baseline and the exploiter condition's anchor (question 32: Kevin chose R0) | R0 = Mark 3 + N + P (`../roadmap/r0.json`) | **R0-P = Mark 3 + N** (`../roadmap/r0_minus_p.json`): Mark 3's file read with `never-all-in`. `r0.json` stays as it is, frozen, as the record of what R0 was. The anchor must match the candidate on P. An anchor with P is weaker by about 254 bb/100 on BR6, and by about 30 on fcpa6 at lab scale, so against a candidate without P its Δe would pass almost anything |
| Te | 10 for LBR6 fcpa6, 20 for LBR6-wide-T and wide-H | **unchanged**. The pilot sized it from the readings' noise and Mark 3's convergence, not from P (`pilot/README.md`). Only the anchor it's read against changes |
| S1b's candidate C (`AMENDMENT.md`, section 2) | the new blueprint + N + P | **the new blueprint + N** |
| P's leave-one-out (section 6's first stage, K1 to K4, C against C-P in two runs) and its second stage (K5 to K7) | planned | **not run**. Their matches are saved. P's figures stay recorded for whatever the salvage worker brings back |
| N's leave-one-out (C against C-N, ROADMAP 2.9) | planned | **unchanged** |
| The lab R0 (S1b.0's lab yardsticks) | the 64M lab file purified, with N | **the unpurified 64M lab file with N** |
| Candidate (b)'s yardstick | `b_lab/PREREG.md`, on the purified file | **closed**. Pre-registered again on the unpurified file in `b_lab/PREREG_N.md`, with new leaf tables and new seeds |
| The lab P check (`p_lab/`, $0) | running | **finishes as planned**. Its record of P at lab scale informs the salvage work, and nothing in it changes |

## What doesn't change

- R0's file and `r0.json`: frozen, never edited.
- Every other part of `AMENDMENT.md`, including:
  - the per-table reporting;
  - the exploiter family and its one false-fail rate;
  - the development tables' rules;
  - the gate's other conditions.
  Where `AMENDMENT.md` says "R0" as the anchor, read R0-P.
- B0 stays the frozen floor.
- The $100 and its tally: $5.52 spent since 2 Dec, BR6 on Mark 3 included.

## Open, not decided here

- The salvage worker's findings on L and P, and its check of N, go to Kevin when they come. Any
  salvaged variant is a new item, screened and gated as usual.
- S1b's plan documents that name R0 as the anchor (`AMENDMENT.md`, `pilot/README.md`, ROADMAP
  4.2, 4.3 and question 32) get a dated pointer to this file. Their text is otherwise kept as
  written when it was decided.
