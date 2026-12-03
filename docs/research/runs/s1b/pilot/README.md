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
| LBR6-wide-T | +344.1 ± 3.5 at 50,000 deals in the S1a screen: **sd about 780 a deal** (from its SE). The screen's arms against Mark 3, paired by deal: SE 2.4 to 3.9 at 50,000 deals, so sd of the difference about 540 to 870. Deal rows and speed come with the screen's write-up | sd 754 to 822 (A6 570 to 632); two trainings on one deal set correlate 0.52 to 0.62 |
| LBR6-wide-H | never run (by design); wide-T stands in, as 2.2 says | |

So Mark 3's per-deal sds are close to the lab's for both exploiters: the lab's "twice the sd"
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
(candidate and anchor, run and repeat), unpaired, at $0.024 a core-hour. fcpa6 at the Mac's
speed; wide-T and wide-H at 7.9 hands a second a thread (the screen's central projection; the
screen itself ran about 3.6 times faster than its projection overall).

| Te, bb/100 | fcpa6: deals a side | fcpa6: core-hours | wide-T or wide-H: deals a side | wide-T or wide-H: core-hours | wide-T or wide-H: dollars |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 189,000 | 1.6 | 693,000 | 585 | $14.04 |
| 10 | 47,000 | 0.4 | 173,000 | 146 | $3.51 |
| 15 | 21,000 | 0.2 | 77,000 | 65 | $1.56 |
| 20 | 12,000 | 0.1 | 43,000 | 37 | $0.88 |
| 30 | 5,300 | 0.0 | 19,000 | 16 | $0.39 |

Paired by deal, at the lab's lower-quartile correlation between two trainings (fcpa6 0.34,
wide-T 0.57), the deals fall by about a third and by about 57%. S1b's candidate and R0 are
different files, possibly on different menus, so they may pair less well than two trainings of
one configuration: **size unpaired, report the paired figure beside it.**

## Proposed Te (for Kevin; opinion, with its reasons)

- **fcpa6: Te = 10 bb/100**, about a quarter of what it wins against Mark 3. Cost: under a
  core-hour. A tighter Te is cheap (Te = 5: 1.6 core-hours) but risks failing a better blueprint
  for converging: on the lab, fcpa6 found more on the better-trained file (58.5 against 47.2,
  16M against 1M; LBR can rise as a strategy nears the abstract game's equilibrium, Johanson et
  al. 2011).
- **wide-T and wide-H: Te = 20 bb/100**, Kevin's example: about 6% of what wide-T wins against
  Mark 3 (344) and R0 (about 320). Cost about $0.90 an exploiter. E2 saw wide-T rise by +14.6 ±
  4.9 between the lab's 16M and 64M files (`EVALUATION.md`, E2, post hoc), so a Te near 10
  could fail a candidate for more training alone. Te = 10 costs about $3.50 an exploiter, if
  Kevin wants the tighter bound.
- **Anchor R0** (Mark 3 + N + P): shares the candidate's play-time fixes, so Δe measures what the
  new blueprint changes. Mark 3 is the weak anchor 2.2 warns of.
- **False-fail rate**: 20% family-wise (ROADMAP 2.2's proposal), so a candidate exactly as
  robust as R0 passes all six conditions 80% of the time.

What a candidate as robust as R0 then risks, and what passes: at Te = 20 and SE 5.33, a
candidate whose true Δe is +10 passes a condition 50% of the time (Δe + 1.96 SE < 20 needs the
estimate under 9.6); one at +20 passes 2.5% of the time.

## When the screen's rows land

`pilot.py --screen DIR` adds the screen's LBR6-wide-T deal rows on Mark 3 and its arms (the
per-deal sd on Mark 3, the correlation between arms and Mark 3) and the table above is redone
at Mark 3's own sd; the measured hands a second from the screen's records replace 7.9.

## Inputs

- E1's deal rows and reports: `runs/s0/evaluation/bank/results/` on PR #162's branch
  (`lbr6-widet-*-1301909`, `-1300911`; `lbr6-fcpa6-*-1301905`, `-1301906`; the 16M and 32M
  files left out). Every file's rows give its report's figure (checked by `pilot.py`).
- `runs/s0/mac_mark3/results/lbr6/fcpa6.json` (no deal rows: its sd from its SE).
- The screen's figures above as Fred relayed them; its rows when the write-up lands.
