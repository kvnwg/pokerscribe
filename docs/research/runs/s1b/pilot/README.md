# The exploiter pilot's numbers, from readings already taken (3 Dec 2026)

Worker session S1b - 1, for Manager Fred. ROADMAP 2.2 asks a pilot for every exploiter of the
set D before Te is fixed: the per-deal sd, paired and unpaired, SE(Δe) at a few sizes, the
speed and the cost, then a proposed Te with its false-fail rate. **No new run**: this reads what
exists, $0. `pilot.py` makes `pilot.txt`; inputs below. Te and the anchor are Kevin's
(question 32); what follows is a proposal.

## What exists

| Exploiter | On Mark 3 | On the lab (E1's bank, six trainings of one configuration, k10, 64M) |
| --- | --- | --- |
| LBR6 fcpa6 | +42.0 ± 2.9 bb/100 at 20,000 deals on Kevin's Mac: **sd 410 a deal** (A6 349), 774 hands a second a thread | sd 370 to 391 a deal (A6 310 to 326); two different trainings read on one deal set correlate 0.31 to 0.37 |
| LBR6-wide-T | +344.1 ± 3.5 at 50,000 deals in the S1a screen: **sd 783 a deal** (from its SE; the deal rows stay in the bucket). The screen's arms against Mark 3, paired by deal: SE 2.4 to 3.9, so sd of the difference about 540 to 870. **About 30 hands a second a thread** on the cloud machine (the screen's write-up; 7.9 in a cloud session's container) | sd 754 to 822 (A6 570 to 632); two trainings on one deal set correlate 0.52 to 0.62 |
| LBR6-wide-H | never run (by design); wide-T stands in, as 2.2 says | |

Mark 3's per-deal sds are close to the lab's for both exploiters: the lab's "twice the sd"
worry (`runs/s0/lbr6.md`) did not happen on wide-T.

**The A/A reading.** E1 read each of its six files on two deal sets. The six z's (one file, two
seeds) are not independent: every file meets the same two deal sets, so their common shift is
one draw of the deal sets' difference (mean z -0.95 for wide-T, -1.34 for fcpa6), and their
spread around it (0.97 and 0.38) is about what the SE predicts. Deals are dealt from independent
per-deal seeds, so the per-deal SE is the right one; an independent A/A (one file, many seeds) is
cheap on the lab if Fred wants it checked directly (fcpa6: about 40 s a reading here).

## Sizes and cost at the S1b gate

D = {fcpa6, wide-H, wide-T} (the amendment, `../AMENDMENT.md` section 4): six conditions with
their repeats under one 20% false-fail rate, each 3.65%, so **Te ≥ 3.753 SE(Δe)** (eight with
ABR6: 3.879). Deals a side for SE(Δe) = Te / 3.753; cost of one exploiter's four readings
(candidate and anchor, run and repeat), unpaired, at $0.024 a core-hour, on the cloud machine.

| Te, bb/100 | fcpa6: deals a side | fcpa6: core-hours | wide-T or wide-H: deals a side | wide-T or wide-H: core-hours | wide-T or wide-H: dollars |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 189,000 | 1.6 | 690,000 | 153 | $3.68 |
| 10 | 47,000 | 0.4 | 173,000 | 38 | $0.92 |
| 15 | 21,000 | 0.2 | 77,000 | 17 | $0.41 |
| 20 | 12,000 | 0.1 | 43,000 | 10 | $0.23 |
| 30 | 5,300 | 0.0 | 19,000 | 4 | $0.10 |

If S1b's file doubles wide-T's sd, wide-T's rows cost four times as much (`pilot.txt`). Paired
by deal, at the lab's lower-quartile correlation between two trainings (fcpa6 0.34, wide-T
0.57), the deals fall by about a third and by about 57%. S1b's candidate and R0 are different
files, possibly on different menus, so they may pair less well than two trainings of one
configuration: **size unpaired, report the paired figure beside it.** Cost is small at any Te
here; it does not decide Te.

## What the condition passes at the gate's own size

A condition passes when Δe + 1.96 SE(Δe) < Te. At the gate's size, SE(Δe) = Te / 3.753, so a
candidate with true rise Δe passes one condition with probability Φ(1.793 - Δe / SE), and the
run and the repeat both with its square:

| Te | SE(Δe) | Δe 0 | Δe 2.5 | Δe 5 | Δe 7.5 | Δe 10 | Δe 15 | Δe 20 | Δe passed half the time |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 1.33 | 0.93 | 0.22 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.7 |
| 10 | 2.66 | 0.93 | 0.65 | 0.22 | 0.02 | 0.00 | 0.00 | 0.00 | 3.3 |
| 15 | 4.00 | 0.93 | 0.77 | 0.50 | 0.22 | 0.06 | 0.00 | 0.00 | 5.0 |
| 20 | 5.33 | 0.93 | 0.82 | 0.65 | 0.42 | 0.22 | 0.02 | 0.00 | 6.6 |
| 30 | 7.99 | 0.93 | 0.87 | 0.77 | 0.65 | 0.50 | 0.22 | 0.06 | 10.0 |

So at the gate's size **the condition fails most candidates whose true rise is over about a
third of Te**. The screen's remark that Te = 20 is loose (L, +14.6 ± 1.4 on wide-T, passes
14.6 + 1.96 x 1.4 = 17.3 < 20) holds at the screen's SE of 1.4, a quarter of the gate's: at the
gate's size Te = 20 fails an L-sized rise in 98 run-and-repeat pairs of 100. Running more deals
than the pre-registration sizes would loosen the condition toward Te, so the deals are fixed in
the pre-registration.

## The convergence risk (for Kevin)

E2 (`EVALUATION.md` on PR #162's branch, post hoc): LBR6-wide-T wins more as a file trains,
+14.6 ± 4.9 bb/100 from 16M to 64M on the lab, in all six runs (about 7 a doubling), as Phase 5
found heads-up and Johanson et al. (2011) in limit hold'em; fcpa6 shows no trend (+0.9 ± 1.2).
E2's write-up concludes that LBR6-wide-T compares files at equal budgets only. **S1b's gate
compares S1b's file against R0, Mark 3 at 1,024M**, and S1b trains by doublings until its stop
rule (ROADMAP 2.10). If it trains past Mark 3's budget and wide-T rises at the lab's rate, the
exploiter condition on wide-T and wide-H can fail S1b for training depth alone: one doubling
(about +7) passes run and repeat 42% of the time at Te = 20, two doublings (about +15) 2%.
The lab rate is at k10 and 16M to 64M; at Mark 3's scale it is not measured.

Nothing here loosens the condition. What can be done within the rules:

1. **A diagnosis, already paid for.** S1b's scaling curve reads LBR6-wide-T on each doubling's
   file against the one before (ROADMAP 2.10). If the exploiter condition fails, that series
   shows how much of Δe came with the doublings past 1,024M; the failure goes to Kevin with that
   split (a failed gate goes to Kevin anyway).
2. **An equal-budget reading, reported** (adds work, Kevin's choice): the condition also read on
   S1b's stage file nearest 1,024M against R0, at the same size. About $0.25 to $1 an exploiter
   at Te = 20. It never decides; it separates a robustness change from training depth.
3. **Te set knowing this** (Kevin's): a larger Te passes more training-depth rises and more real
   ones alike.

## Proposed Te (for Kevin; opinion, with its reasons)

- **fcpa6: Te = 10 bb/100.** At the gate's size it fails a true rise over about 3.3 more often
  than not (8% of the 42 it wins against Mark 3). E2 shows no trend with training on fcpa6, so
  the convergence risk is small here. Te = 5 would fail a true rise of 2.5 in 78% of pairs, inside
  the spread between different configurations, which is not measured (E1 measured one
  configuration: sd 1.3 to 1.6 between trainings). Cost under a core-hour.
- **wide-T and wide-H: Te = 20 bb/100**, Kevin's example. At the gate's size it fails an
  L-sized rise (+14.6) in 98% of pairs and passes a true rise of about 6.6 half the time (2% of
  the 344 it wins against Mark 3). Te = 10 would pass a single doubling's lab-rate rise in 2% of
  pairs, so with the convergence risk above it could fail S1b for training depth; Te = 30
  would pass an L-sized rise in 22% of pairs. About $0.25 an exploiter.
- **The equal-budget reading (option 2 above), reported**, so a failure can be read.
- **Anchor R0** (Mark 3 + N + P; from 4 Dec 2026 R0-P, Mark 3 + N, with Te unchanged: `../AMENDMENT_P_OFF.md`): shares the candidate's play-time fixes, so Δe measures what the
  new blueprint changes. Mark 3 is the weak anchor 2.2 warns of.
- **False-fail rate**: 20% family-wise (ROADMAP 2.2's proposal), so a candidate exactly as robust
  as R0 passes all six conditions 80% of the time.

## When the screen's files land

The screen's LBR6 deal rows stay in the bucket (its write-up, "Changed after the run"); its
`screen-lbr6-*.json` come to `results/` with Kevin's files. Their SEs give the arms' paired sd
already used above; the measured speed is in its write-up. If Fred wants the pairing between
arms read from rows, `pilot.py --screen DIR` reads `screen-lbr6-<agent>.csv` fetched from the
bucket (a few MB of egress, Kevin's).

## Inputs

- E1's deal rows and reports: `runs/s0/evaluation/bank/results/` on PR #162's branch
  (`lbr6-widet-*-1301909`, `-1300911`; `lbr6-fcpa6-*-1301905`, `-1301906`; the 16M and 32M
  files left out). Every file's rows give its report's figure (checked by `pilot.py`).
- `runs/s0/mac_mark3/results/lbr6/fcpa6.json` (no deal rows: its sd from its SE).
- The screen's figures in `runs/phase8b/s1a/screen/README.md`, "Result" (main, #166).
