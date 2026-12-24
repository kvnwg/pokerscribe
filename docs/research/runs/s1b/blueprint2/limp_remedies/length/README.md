# Limped pots: does longer training change the picture? (item 1 of the limp review)

**No, L2 was not judged unfairly because it was undertrained.** Trained eight times longer, its lead over
today's tree stays at about +1.1 bb/100 while the lead of full limps (M) grows to +2.59, so L2 falls 1.50
behind M. Longer training does not close the hole the exploiter finds in either tree.

**Read at 512M on 24 Dec 2026, $0.** Pre-registered in `../PREREG_LENGTH.md`; three trees (in S
only the small blind may limp, today's rule; in M every seat may; in L2 only the cutoff, button and small
blind, two a pot), each trained to 64M, 128M, 256M and 512M iterations at lab scale. Seeds 1, 3 and 4 at 512M,
seeds 1 to 4 below it. PR #297. It decides nothing: no gate, rule, agent or B0 changes.

## The answer

- **No sign that L2 matures later.** Its lead over S at the tables of bots is about +1.1 bb/100 at every
  length: +1.25, +1.05 and +1.09 at 64M, 256M and 512M (change -0.04 ± 0.78).
- **M's lead grows**, from +0.47 ± 0.36 at 64M to +2.59 ± 0.31 at 512M (+2.15 ± 0.37). The crossover's
  finding repeats on fresh seeds. From 256M on L2 is behind M.
- **Training does not remove what the exploiter wins.** LBR6-fcpa6 wins 7.63 ± 0.14 bb/100 more from M
  than from S at 512M (8.17 at 64M), and 3.08 ± 0.58 more from L2 (3.37 at 64M). No clear change for
  either between 64M and 512M.
- **L2 does not keep M's strength.** The remedy study could not tell, because at its 64M M had no lead
  to keep. Where M has one, L2 has about half of it (256M) or 0.4 (512M).
- **So reading L2 at 64M did not undersell it.** L2 is a smaller version of the same trade: at 512M
  it has 0.4 of M's lead for 0.4 of M's extra loss to the exploiter.
- **Full size agrees.** The first real exam (`../../../../exam/first/RESULTS.md`) read L4096, M's limp rule
  at 200 buckets, which this lab's size rule puts near 256M: +3.33 ± 0.15 over R4 against weak players,
  -0.25 ± 0.12 among strong files, and refused because fcpa6 won 8.04 ± 1.51 more from it than from R+
  (about 10.6 more than from R4). Here at 256M: M +2.03 ± 0.25 over S at the tables of bots, fcpa6 +6.84 ±
  0.58.

**What this lab cannot say:** both strength figures are against tables of bots. Whether a limp tree
gains among strong files was only measured at full size, and there it did not.

## The registered reading (section 9)

bb/100, mean ± SE with training noise [95% interval]. "Ahead", "grows" and so on are the registered
labels: the interval excludes 0.

### Strength against the fixed reference R (rules 1 to 4)

Pooled with the crossover's runs (check 7.3 passed): 7 runs each of S and M and 4 of L2 at 64M and 256M;
6, 6 and 3 at 512M.

| Gap | 64M | 256M | 512M | 64M to 512M |
|---|---|---|---|---|
| M less S | +0.47 ± 0.36 | +2.03 ± 0.25, ahead | +2.59 ± 0.31, ahead | +2.15 ± 0.37 [+1.23, +3.06], grows |
| L2 less S | +1.25 ± 0.43, ahead | +1.05 ± 0.34, ahead | +1.09 ± 0.37, ahead | -0.04 ± 0.78 [-3.28, +3.20], no clear change |
| L2 less M | +0.78 ± 0.45 | -0.98 ± 0.21, behind | -1.50 ± 0.34, behind | -2.18 ± 0.85 [-4.95, +0.58], no clear change |

- **Rule 3, L2's growth against M's: "no clear difference" to 512M, and it should not be read as "the
  same".** L2 has three runs there and one of them (seed 3) grew 2 bb/100 less than the others, so the
  interval is wide. Up to 256M, with four runs, L2 grew less than M (-1.76 ± 0.55 [-3.26, -0.26]).
- **Section 9's note on this outcome does not fit.** It says that "no clear difference" with a smaller
  excess would mean the 64M reading undersold L2. That assumed L2's lead grows as M's does, and its
  estimate is zero.
- **Rule 4, still rising at the top:** not shown for any gap. 256M to 512M: M less S +0.42 ± 0.21 [-0.10,
  +0.93], L2 less S -0.20 ± 0.17 [-0.79, +0.39]. M is not read as having levelled off: the crossover's
  three runs an arm go on to +2.76 ± 0.46 at 1,024M and +3.48 ± 0.74 at 2,048M.
- **Rule 7, replication:** M less S on this study's runs alone is +0.62, +1.99 and +2.89 at the three
  lengths, on the crossover's +0.28, +2.08 and +2.29. L2 less S on this study's runs alone is +1.18 ± 0.47 at 512M
  [-0.12, +2.48]: the "ahead" there leans on the crossover's S runs.
- These SEs are over new trainings on the same decks. With the shared decks' noise put back
  (`r_deck_se.py`, after the fact) they are 0.47 (M less S), 0.36 (L2 less S) and 0.47 (L2 less M) at 512M,
  so L2 is behind M there by about 3 SE.

### Strength against S at the seven tuning tables (Tab)

In brackets, the SE from the evaluation alone (section 8.1).

| Arm | 64M | 128M | 256M | 512M | 64M to 512M |
|---|---|---|---|---|---|
| M | -0.37 ± 0.77 (1.01) | +0.83 ± 0.86 (0.93) | +2.14 ± 1.19 (0.93) | +3.30 ± 0.81 (0.86) | +3.67 ± 1.15 (1.21) |
| L2 | +1.69 ± 0.64 (0.89) | +1.14 ± 0.42 (0.77) | +1.42 ± 0.31 (0.74), ahead | +0.96 ± 1.08 (0.82) | -1.14 ± 0.69 (1.15) |
| L2 less M | +2.06 ± 0.80 (1.13) | +0.31 ± 0.78 (0.98) | -0.72 ± 1.05 (0.95) | -2.34 ± 1.29 (0.95) | -4.81 ± 1.47 (1.34) |

Every label is "no clear difference" or "no clear change" but one, L2 ahead at 256M, and that one
**should not be leaned on**: its four seeds lie closer together than the noise of the hands allows. The
points move as they do against R: M up at every step, L2 flat.

### The exploiter's excess over S in flops of three or more players (rule 5)

| Arm | 64M | 128M | 256M | 512M | 64M to 512M |
|---|---|---|---|---|---|
| M | +7.59 ± 0.41 (0.43) | +6.73 ± 0.51 (0.43) | +6.42 ± 0.66 (0.44) | +7.47 ± 0.12 (0.42) | -0.07 ± 0.63 (0.58), no clear change |
| L2 | +3.28 ± 0.23 (0.40) | +1.94 ± 0.17 (0.37) | +2.01 ± 0.24 (0.37) | +2.60 ± 0.35 (0.37) | -0.82 ± 0.47 (0.54), no clear change |
| L2 less M | -4.32 ± 0.38 (0.44) | -4.79 ± 0.51 (0.44) | -4.41 ± 0.50 (0.44) | -4.87 ± 0.29 (0.43) | -0.75 ± 0.23 (0.60), no clear change |

- M and L2 are above S, and L2 below M, at every length. L2 gives up about a third of what M does.
- The preliminary version of this page said both excesses fall with training. They do to 256M (M -1.17
  ± 0.32, L2 -1.26 ± 0.27, four seeds), but by 512M almost all of M's fall
  and part of L2's is undone.
- Over all hands the excess at 64M, 256M and 512M is +8.17, +6.84 and +7.63 for M and +3.37, +3.02 and
  +3.08 for L2.

**Multiway flops in self-play (rule 6)**, share of all hands, 64M to 512M on the same seeds: S 3.9% to
3.7%, M 15.6% to 16.9%, L2 9.5% to 8.7%.

**At 64M against the remedy study (rule 7):** M's Tab and both arms' exploiter excess repeat. L2's Tab
is +1.69 ± 0.64 here and -1.30 ± 1.21 there, about 2 SE apart. If L2 looked weak there, it was that
study's two trainings, not their length.

### Two limits of the statistics

- **The script's own rules block stops at 256M**, the longest length that all four seeds have. The
  registered text says the top is 512M, on seeds 1, 3 and 4. `rules_512.py` applies the same rules to
  `analyze.py`'s figures there; it was written after the reading, when the block was seen to stop. The
  one place it matters is rule 5: "falls" to 256M on four seeds, "no clear change" to 512M on three.
- **The shared-deck term is missing from the Tab and exploiter figures at 512M**: it is measured from
  seeds 1 and 2, and seed 2 was not read there. With the 256M value put in, no label changes
  (`results/rules-512M.txt`). Below 512M it is small, and the evaluation SE itself is checked
  (`se_check.py`).

**Seed 2 at 512M was not run.** It was the registered extra ("and 2 if time allows"). The manager called
it off on 24 Dec, after the reading above, because no new limp work is planned. Its training had run for
six minutes past 256M; it was stopped at 14:53 UTC and nothing of it was read.

## What it changes in the synthesis draft (#299)

Sentences of `../../../limp_review/design/SYNTHESIS.md` as of b218416c. That draft has since been overtaken:
the next file's tree is chosen (`../../../../tree_choice/RESULTS.md`), and it is not L2's.

| Where | What it says | After 512M |
|---|---|---|
| Section 1's table | "More training won't close the hole": unsupported | **Changes: supported at lab scale**, to 512M, for M and L2 |
| Finding 13; section 4, "Lab scale" | Limps' strength appears only from 256M | **Confirmed for M** on fresh seeds. Not for L2, which is ahead of S at 64M already |
| End of section 2; section 4 | Open: whether the leak shrinks with training | **Answered: no clear change** per 100 hands, 64M to 512M. The loss per such pot was not read here |
| Finding 5; section 3 | What is left may be undertraining, buckets or both | **Weakened:** eight times the training did not shrink it in M or L2. The trees with the added raise were not trained here |
| Section 5, row 3 | L2's lead over S is about 0.6 of M's | **Changes:** 0.5 at 256M on four seeds, 0.4 at 512M |
| Section 7.1, the gap and the preliminary look | "It points to b" (L2 grows less than M) | **Still points to b, but the label is not b.** Rule 3 reads "no clear difference" at 512M, so by the table it is row f, no change. Rows c, d and e do not happen |
| Section 9.1, "item 1 says a" | L2W could then replace the first choice | **Not met:** nothing here shows L2 growing as M does |
| Section 9.1, "item 1 doesn't find L2 growing less than M" | One condition for L2W as a last resort | True by the label only. It should not be used as evidence for L2W |

## Transfer to full size (section 10)

If a run matures by iterations per information set, these lengths match:

| Lab length (10 buckets) | S and L2 at 200 buckets | M at 200 buckets |
|---|---|---|
| 64M | 1,174M | 1,002M |
| 256M | 4,698M | 4,006M |
| 512M | 9,395M | 8,013M |

- So 256M is about the length of the full-size files so far (4,096M), and 512M is about twice that.
  Longer runs were not tested here for L2.
- The rule itself is untested. The check at a second bucket count (5 buckets, optional) was not run:
  its deadline passed. Two things speak to it. L4096's exam agrees with M at 256M on both signs,
  with larger sizes. The look by table below does not: the full-size loss at maniacs shows here only
  after 512M.
- M has 2.8 times S's information sets here and 2.4 times at full size, so the lab makes M relatively
  harder to train than full size does.

## Gaps in the run (seed 1 and 2 container)

No reading was opened twice or chosen after the fact. Each restart continues from the last
checkpoint on disk, and a reading that was cut off is run again with the same registered seed.

| Gap (UTC) | Cause | Lost |
|---|---|---|
| 20 Dec 07:27 to 22 Dec 18:05 | The weekly Claude usage limit stopped every session, and the container went with it | L2_1's training after its 07:27:37 checkpoint (at most 15 minutes) |
| 22 Dec 18:05 to 23 Dec 00:01 | My mistake: the ladder was restarted, but the turn ended with only a scheduled wake and no open background wait, so the container was suspended within about 15 minutes | About 6 hours of wall time; one table of S_1 against R at 256M was started and cut off, unread |
| 23 Dec 01:19 to 01:21 | The wait ended early (the restarted ladder logs finished rungs as done again and the wait took that for the new rung), so the container was suspended | About 1 minute of L2_1's training |
| 23 Dec, about 02:06 to 02:16 | The container was restarted with both waits open; the cause is not known | About 10 minutes of L2_1's training |
| 23 Dec, about 03:17 to 03:29 | The same: a container restart with both waits open | About 12 minutes of L2_1's training |

From 23 Dec 01:21 two overlapping background waits stay open for as long as the ladder runs. No gap
since 23 Dec 03:29.

## A look after the fact: which tables does longer training gain at?

Asked for by the manager on 23 Dec 2026, after the full-size 4,096M file's gain over the 1,024M file
proved to sit at the stations table with a loss at maniacs (PR #311). It is not in
`PREREG_LENGTH.md`, no rule reads it and it decides nothing. `by_table.py` takes each run's bb/100
against R at each table. Every run and length meets the same decks, so the change between two lengths is
what training did to that run.

Mean change over the runs ± SE with training noise (* = 95% t interval excludes 0, one table at a time,
no correction for seven tables). 18 runs: this study's S, M and L2 and the crossover's S and M. After
512M only the crossover's six.

| Table | 64M to 256M (18 runs) | 256M to 512M (15) | 512M to 2,048M (6) | 64M to 2,048M (6) |
|---|---|---|---|---|
| stations | +18.38 ± 1.46* | +4.43 ± 0.85* | +8.66 ± 1.80* | +31.44 ± 3.63* |
| maniacs | +6.36 ± 0.87* | +1.10 ± 0.54 | -2.26 ± 0.98 | +5.50 ± 1.49* |
| fish247 | +7.46 ± 0.62* | +2.18 ± 0.27* | +3.67 ± 0.58* | +13.37 ± 1.32* |
| lags | +4.76 ± 0.55* | +1.17 ± 0.35* | +0.44 ± 0.68 | +5.97 ± 1.29* |
| mixed | +3.86 ± 0.68* | +0.16 ± 0.45 | -0.41 ± 0.75 | +4.53 ± 1.02* |
| tags | +2.43 ± 0.37* | +0.86 ± 0.25* | +0.36 ± 0.26 | +3.14 ± 0.63* |
| nits | +1.53 ± 0.28* | +0.67 ± 0.15* | +0.61 ± 0.35 | +2.41 ± 0.53* |

Stations and maniacs by arm:

| Arm | Stations, 64M to 256M | 256M to 512M | Maniacs, 64M to 256M | 256M to 512M |
|---|---|---|---|---|
| S | +17.13 ± 1.53* | +5.45 ± 1.14* | +5.68 ± 0.94* | +0.25 ± 0.65 |
| M | +21.57 ± 1.82* | +3.88 ± 1.48* | +7.55 ± 1.26* | +2.30 ± 0.61* |
| L2 | +14.97 ± 2.09* | +3.50 ± 1.08 | +5.48 ± 1.08* | +0.39 ± 1.14 |

- **Toward callers: yes, at every length.** Stations gains most at every step.
- **Losing to maniacs: only after 512M, and not proven.** All eighteen runs gain there to 256M, S and L2
  stop gaining by 512M (M still gains), and from 512M to 2,048M five of the six runs lose (-2.26 ± 0.98,
  95% -4.8 to +0.3). Over the whole range maniacs is still a net gain.
- **Not at the matching length.** 1,024M to 4,096M at 200 buckets is about 56M to 223M here, where every
  run gained at maniacs. Full size behaves like a later stage of the lab than the size rule says.

Every table by arm, and each run and seed apart: `results/by_table.txt`; the crossover's runs alone:
`results/by_table-crossover.txt`.

## Files

`run.py` (the ladder), `analyze.py` (the registered analysis, unchanged since registration),
`rules_512.py`, `r_deck_se.py`, `se_check.py`, `by_table.py` (after the fact, each says so).
`results/analysis.txt` and `.json` are the reading; `results/rules-512M.txt` the rules at the top. Seeds 3
and 4 were trained and read in the helpers' containers (#300 at afd429cc, #298 at 738a20c4) and copied
here. The preliminary four-seed page is in 30a41df.
