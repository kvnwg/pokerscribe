# L3's free check: a stop (15 Dec 2026), Amendment 1, and a stop at FC-A (23 Dec 2026)

The free check of `PREREG_FC.md`, at $0 in the worker's container (4 cores, 15 GB), on the build
of main at `3f1da828` (its sha256s in `PREREG_FC.md`). Scripts: `fc/run_fc.py` (the runner),
`fc/read_fc.py` (the readings), `fc/dev_compare.py` (compare.py with X's rounds recorded hand by
hand), `fc/diag/` (the materiality diagnostics). Results: `fc/results/`.

**In short.** The pilot passed and the sizes stay as registered. The development round ran as
registered (its reading below). It showed what the diagnostics then measured: with `l3.json`'s
constants, X's book almost never finds a material class within a stream of 300 hands (2 of X's
2,201 commits in the round, both at stations), so X plays S's action on nearly every decision;
in the round's 10,800 hands its play differed from S's in none. Every condition's stream is 300
hands or shorter, so every condition would measure X equal to S (about 140 CPU-hours for that).
That is
a systematic problem in `PREREG_FC.md`'s sense, so the check stopped there, before `l3.json` was
frozen and before any condition. The remedies change a registered constant, the design or the
sizes: they are Kevin's (below, with a recommendation).

**Under Amendment 1 (16 Dec on; next section).** Kevin chose option 1 below: count
materiality's n_eff through the class hierarchy. The check started again from the pilot on a
new build (`claude/l3-free-check` at `6c8a2a5e`). The pilot passed, the development round
changed nothing (X's play now differs from S's: in 50 of its 10,800 hands, against none before),
`l3.json` is frozen, and FC-T read no stop: X - S **+0.92 ± 0.33 bb/100** pooled over the seven
training tables (z +2.68 under t(41)). FC-E1 and FC-E2 read no stop and FC-B is reported.

**Stopped again at FC-A (23 Dec).** Among five seats playing σ* itself X's book should find
nothing; it restricted 24.9% of X's commits, against a bar of 5%. X lost nothing by it (X - S
+1.09 ± 1.42 bb/100). The cause is noise passing materiality's sign bar, which Amendment 1 made
reachable; a smaller, slower bias from the model's floor adds to it in long streams. FC-A2,
FC-M, FC-S and FC-K did not run. The options and a recommendation are below, for Kevin.

## Under Amendment 1 (16 Dec 2026 on)

Amendment 1 (`PREREG_FC.md`) changes one function: n_eff, the count materiality compares with
`n_eff_min` (kept at 10), now adds each ancestor class's evidence from outside the class,
discounted by the model's prior strength between levels (at most n0 = 20 decisions a level).
Nothing else changed: the sizes, seeds, rules, conditions and `l3.json`. Results:
`fc/results/a1/`.

| Part | Status |
| --- | --- |
| The amendment, the code (`oppmodel` `PlayerModel::evidence`) and its tests | completed |
| The build (`6c8a2a5e`; its sha256s in `PREREG_FC.md`) | completed |
| The pilot | completed: passed |
| The development round | completed: no change; `l3.json` frozen (sha256 `77f4b45d...`) |
| FC-T | completed: no stop (below) |
| FC-B | completed: reported (below) |
| FC-E1 | completed: no stop (below) |
| FC-E2 | completed: no stop (below); (b) needed a fix in the runner first (`PREREG_FC.md`, "FC-E2's (b) arm couldn't start") |
| FC-A | completed: **stop**, the materiality rule (below) |
| FC-A2 (with its training), FC-M, FC-S, FC-K | not run: stopped at FC-A, waiting for Kevin's decision |

**The pilot** (16 Dec, 02:34 to 03:29 UTC): passed. S_pf's old rows played again equal the
archived ones byte for byte, X frozen and empty equals S on all three hosts, and nothing fell
back or failed. CPU as on 15 Dec; the sizes are kept.

**The development round** (16 Dec, 03:30 to 09:50 UTC; `fc/results/a1/dev1/`): no change.
X against S at stations, nits and maniacs, 3,600 hands a table. With the hierarchy's count the
book restricted 490 of X's 2,203 commits (2 on 15 Dec), X mixed in 48.4% of the stations
streams' second halves (0.5% before) and X's play differed from S's in 50 hands (none before).
X - S: stations +1.1 ± 3.1, nits +0.03 ± 0.05, maniacs -1.0 ± 0.8 bb/100. No rule fired, so
`l3.json` was frozen as it stood. Details: `PREREG_FC.md`, "The development round on this build".

**FC-T** (16 Dec 09:54 to 17 Dec 16:08 UTC; `fc/results/a1/t/`): no stop. X against S at the
seven training tables, 10,800 hands a table in six sessions of 300 decks (36 streams of 300
hands a table); 62.9 CPU-hours. Two interruptions changed nothing played: the container's
memory limit killed a fish247 session (the runner had planned 4.5 GB for it; it needs about
6), and the infrastructure restarted the container once; the sessions they stopped played again
from their first hand on the same seeds (`PREREG_FC.md`, "FC-T's restart").

| | stations | fish247 | nits | tags | lags | maniacs | mixed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X - S, bb/100 (session SE) | +1.95 (1.73) | +0.34 (0.45) | +0.00 (0.02) | -0.10 (0.06) | +0.28 (0.16) | +1.66 (1.15) | +2.32 (0.60) |
| hands where X's play differs, of 10,800 | 122 | 169 | 5 | 11 | 25 | 46 | 101 |
| commits the book restricted, of X's | 1,215 of 2,585 | 1,635 of 3,224 | 15 of 2,189 | 61 of 2,590 | 166 of 2,557 | 143 of 1,432 | 957 of 2,746 |
| the streams' second halves: rounds that mix | 40.0% | 50.4% | 1.3% | 3.8% | 11.3% | 18.6% | 31.8% |
| streams where the budget fell, of 36 | 8 | 4 | 0 | 1 | 1 | 1 | 1 |
| changes the detector declared | 1 | 1 | 6 | 7 | 13 | 14 | 3 |

**The reading.** Pooled over the 42 sessions X - S is +0.92 ± 0.33 bb/100 (z +2.68 under t
with 41 degrees of freedom); the stop needs z < -2, and no table's deck-unit z is below -2.5
(the lowest, tags, -0.80). The learning curve rises with hands into the stream: X - S is 0.0
in the first 50 hands, +0.16 to +1.15 from 50 to 199, -0.57 ± 0.56 from 200 to 249 and +4.51 ±
1.63 from 250 to 299 (all tables, bb/100). X gains where the bots' leaks are postflop and
material within 300 hands (mixed +2.32 ± 0.60, z +3.9 on the session SE; stations, maniacs
and lags positive but within two SEs), and stays with S against nits and tags, whose leaks
version 1 doesn't play (nits: 15 restricted commits in 2,189). The tags' -0.10 ± 0.06 (61
restricted commits) is the one negative table, z -1.6 on the session SE. This is a stop
condition on the training tables, not a claim of strength: gains are G1's to read (`DESIGN.md`
12: the development tables with the held-out ones, on the incumbent), after this check.

**Found: the change detector fires on bots that keep one style.** 45 declared changes in 1,260
bot-streams of 300 hands (3.6%, one per 8,400 bot-hands), most at lags and maniacs (13 and 14 in
180 each); the development round had about the same rate. `PREREG_FC.md` lists "a detector that
fires on stable bots" among the systematic problems that stop the check. The run reads this as
reported, not as a stop: the rate is an eighth of the detector's own prior (a change every
1,000 hands), and a declared change only cuts what X risks (each node keeps 30% of its
information, so w and p fall, while the ledger is kept), so a false change costs exploitation
for a while, not safety. The likely cause is that the detector's four signals are not
independent from hand to hand for a fixed bot (they depend on position and on the others'
actions), which its Beta-Bernoulli runs assume. This judgment is written in `PREREG_FC.md`
before the next condition is read; Kevin may read it otherwise. **Kevin's decision, 17 Dec
2026: a finding, not a stop**: the rate is about eight times below the detector's own design
rate, and a false alarm only makes X adjust less for a while. If the detector is to change, its
settings (hazard, window, threshold) are F2's, outside this check.

**FC-B** (17 Dec 16:08 to 19 Dec 01:59 UTC; `fc/results/a1/b/`): reported. X against B0 and S
against B0 at the seven training tables, 3,600 hands a table in each arm (two sessions of 300
decks), the two arms on the same deals; 72.6 CPU-hours. Reported, never judged.

| | stations | fish247 | nits | tags | lags | maniacs | mixed | pooled |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| X - B0, bb/100 (session SE) | -69.93 (2.87) | -26.93 (12.68) | +10.49 (3.86) | +10.49 (0.29) | -6.29 (3.73) | +5.44 (7.04) | -3.41 (1.91) | -11.45 (7.60) |
| S - B0 | -69.31 (3.83) | -25.36 (10.77) | +10.49 (3.86) | +10.50 (0.30) | -5.88 (3.39) | +5.88 (6.42) | -5.68 (4.97) | -11.34 (7.48) |
| X - S on these deals (descriptive) | -0.62 (0.96) | -1.57 (1.91) | 0.00 (0) | -0.01 (0.01) | -0.41 (0.34) | -0.44 (0.62) | +2.27 (3.06) | -0.11 (0.50) |

X - B0 equals S - B0 to within X - S, which on these deals is -0.11 ± 0.50 bb/100 (within 1.7
SE of FC-T's +0.92 ± 0.33): in streams of 300 hands X's adaptation moves its result against B0
by less than the noise. B0 beats the lab bot by about 70 bb/100 at stations and 26 at fish247
and loses to it by about 10.5 at nits and tags, B0's exploitation of the calling stations seen
before at full scale (S1b.0: Mark 3's S - B0 at stations -51.25 ± 7.13). The descriptive X - S
row is `b_difference.py`'s, written after the reading: `read_fc.py b`'s docstring names the
difference but its code prints only the two arms. The only problems counted are S's preflop
all-ins 100bb deep, 161 in each arm (FC-T's rate), from S_pf's preflop play.

FC-B cost 72.6 CPU-hours against the pilot's 16: compare.py's registered six plays replay each
hand where the two agents part ways, and X or S and B0 part ways in 23.3% of hands (X and S in
FC-T, 0.6%); the pilot timed X against S. The infrastructure restarted the container twice (18
Dec at about 00:33 and 22:54 UTC); the stopped sessions played again from their first hand on
the same seeds, so nothing played changed (`PREREG_FC.md`, "FC-B's reading").

**FC-E1** (19 Dec 01:59 to 11:29 UTC; `fc/results/a1/e1/`): no stop. LBR6-wide-T against a
learning X minus against S_pf, 2,400 deals paired with S_pf's old rows, X learning in each
shard's six rotations (streams of 120 deals); 28.2 CPU-hours. LBR6-wide-T wins +50.67 ± 17.17
bb/100 against X and +49.98 ± 16.67 against S_pf: **Δ +0.69 ± 6.69** (all-in equity, judged;
actual +5.05 ± 7.70, A6 -6.19 ± 6.24 beside). The stop needs Δ + 1.96 SE ≥ 20; it is +13.8.
X adapted to the exploiter (47.8% of its commits met a material node of LBR6's and were solved
by X; 23.1% of its decisions in pots of two mixed) and the exploiter gained nothing from it
within the noise. No fallback, unsolved round or clock skip.

**FC-E2** (19 Dec 11:29 to 23 Dec 05:52 UTC, with two gaps; `fc/results/a1/e2/`): no stop. LBR6-wide-T
against X frozen with a bait book minus against S_pf, 1,200 deals an arm; 81.4 CPU-hours. (a),
judged: stations **-13.34 ± 7.62**, nits 0.00, maniacs **+0.75 ± 7.48** bb/100; the largest Δ +
1.96 SE is +15.4 (maniacs) against a stop at 20. (b), safety off, reported: -4.26 ± 8.20, 0.00
and -12.35 ± 13.41. The nits book restricted nothing, so its arms are S against S and test
nothing. The gaps (the weekly usage limit, 20 to 22 Dec, and a container restart on 23 Dec)
changed nothing played (`PREREG_FC.md`, "FC-E2's reading").

**FC-A** (23 Dec 05:52 to 06:59 UTC; `fc/results/a1/a/`): **stop**. X at one seat among five R
(σ* itself) minus S_pf there, 1,215 deals; 3.0 CPU-hours. X - S is +1.09 ± 1.42 bb/100 (AIVAT
beside: +0.83 ± 1.19), within the noise. The book restricted 540 of X's 2,165 commits, 24.9%; the
rule stops above 5%. The ledgers also credit R +14.2 ± 1.8 bb of gifts a stream, positive in all
18: gifts that grow against R are on `PREREG_FC.md`'s list of systematic problems too.

## Why X finds classes in R's play (23 Dec 2026)

A diagnostic after the stop, $0, seeds 7 and 8, not a condition. `fc/diag/equilibrium_field.py`
seats five bots that play σ* exactly and lets X's model watch from a sixth seat;
`fc/diag/material_classes.rs` reads the saved books: the share of a bot's postflop decisions in
pots of two that fall in classes `l3.json` calls material. It is a share of the bots' decisions,
where FC-A's is of X's commits. Results: `fc/results/diag/a1/`. The 30 short models are five bots
in each of six streams, the long ones five bots in one stream without forgetting, so the shares
are indications, not estimates with an SE.

| The model watching σ* play | 405 hands: material | 10,000 hands: material | 10,000 hands: aggression, size at the root (should be 0) | 10,000 hands: "confident" notes a bot (should be about 0) |
| --- | --- | --- | --- | --- |
| as registered (floor 0.02) | 24.1% | 65.8% | -0.34 ± 0.04, -0.56 ± 0.05 | 41 |
| floor 0.002 | 25.1% | 43.9% | -0.09 ± 0.04, -0.16 ± 0.05 | 6 |
| floor 0.000001 | 26.5% | 43.4% | -0.01 ± 0.04, -0.01 ± 0.06 | 3 |

**1. The stop is noise passing the bar.** At FC-A's stream length the share is the same with the
floor or without it. Materiality starts at P(sign) = 0.80 and takes the largest of six features.
For a player with no leak, P(sign) passes 0.80 up to about 40% of the time per feature by chance, so
only the size bar (0.25) and n_eff hold it back. Before Amendment 1 n_eff kept nearly every class
out, which hid this; the amendment let 76% of these decisions past n_eff at 405 hands. The
amendment did what it was for, and the sign bar behind it is too low.

**2. The floor is a separate bias.** The model expects every player to take each action at least
2% / (number of actions) of the time. σ* never takes some of them, so the model slowly concludes that σ* is too passive and bets too small. The drift disappears when the
floor goes. It hardly matters at 405 hands. In long streams it is most of the false notes,
though `l3.json`'s forgetting (half-life 1,000 hands) limits it in play.

**A higher sign bar separates the two.** The same books, and the development round's (300 hands,
training tables), read with other sign ramps:

| Sign ramp | σ* at 405 hands | σ* at 10,000 (floor 0.02 / none) | stations | nits | maniacs |
| --- | --- | --- | --- | --- | --- |
| 0.80 to 0.95 (now) | 24.1% | 65.8% / 43.4% | 89.3% | 20.9% | 34.3% |
| 0.90 to 0.98 | 3.2% | 25.7% / 7.2% | 89.3% | 20.9% | 20.0% |
| 0.95 to 0.99 | 0.1% | 5.1% / 1.0% | 89.3% | 20.4% | 10.2% |

These bars were compared on the books that exposed the problem, on one seed. They say where to
look; they don't show that a rerun passes.

## The options after FC-A (Kevin's decision)

**Decided, 23 Dec 2026 (the manager, under Kevin's standing rule for $0 work that changes no
gate): option 1, staged**, as `PREREG_FC.md`'s Amendment 2: the bar at 0.95 to 0.99, the model's
floor at 0.01 (not the 0.002 below: a lower floor also fits real opponents worse, measured since),
and FC-A and FC-A2 first. The open item, the gifts credited to R, is answered there: about 30% of
them was an accounting error, now fixed with a test, and the rest is less than R's real mistakes.
**Not run:** the owner paused L3 the same day (`PARKED.md`). The options as they were put:

1. **Raise the sign ramp to 0.95 to 0.99 and lower the floor to 0.002**, as Amendment 2, and
   restart. Both are constants (`l3.json`), so no code changes. The cost: X exploits maniacs less
   (34% to 10% of their decisions material) and starts later on weak leaks; its gain at each
   table has to be measured again. Stations and nits hardly change.
2. **Raise the sign ramp only.** The same for streams of a few hundred hands, but the false notes
   and the drift stay for long-watched opponents.
3. **Keep the constants and accept the rate**, because no loss was measured and the budget caps
   the risk. Then the 5% rule changes after its result was seen, FC-A2's would fire too, and the
   gifts credited to σ* keep funding that risk.

**Recommendation: option 1.** With it, play FC-A and FC-A2 first after the pilot and the
development round: they are the cheapest conditions (FC-A took 3 CPU-hours) and the ones that
test this. FC-T, FC-E1 and FC-E2 read X under the old constants, so they would run again (172
CPU-hours this time); FC-B is only reported and can be left out. The gifts credited to R need
their own check in that rerun: R isn't the search's own solve, so some credit is expected, and
nothing here shows how much of it is real.

## Status before Amendment 1 (15 Dec 2026)

| Part | Status |
| --- | --- |
| The build (main at `3f1da828`, the binaries' and bindings' sha256s) | completed |
| The pilot | completed: no problem, the sizes kept (`PREREG_FC.md`, "The pilot's reading") |
| The development round, first round | completed (reading below) |
| The development round's second round; `l3.json` frozen | not run: stopped |
| FC-T, FC-E1, FC-E2, FC-A, FC-A2, FC-B, FC-M, FC-S, FC-K | not run: stopped for the systematic problem below, waiting for Kevin's decision |
| FC-A2's other abstraction (k20 tables, lab_n's spec trained 64M) | partly done: the k20 tables built and 16M iterations trained, in this container only; the memory guard stopped the 32M stage during the round. Independent of the decision; a later session builds it again (about 2 minutes for the tables, under an hour for the training on 4 cores) |
| The readers of every condition (`read_fc.py`) | completed, tested on the runner's smokes |

## The pilot

Run 05:25 to 06:25 UTC. S_pf's old rows played again equal the archived ones byte for byte
(`es-000.csv`, `a-00.rows`), so FC-E1, FC-E2 and FC-A can pair with them. X frozen with an empty
book equals S on lab_n (LBR6-wide-T 20 deals, the arena 50 deals, the latency set's first 50
decisions). Every host ran end to end. The projected cost at the registered sizes, 141
CPU-hours, is under the 365 to 445 estimated, so nothing shrank. In its streams of 10 hands no
class became material, which was expected so early; the development round was to read mixing.
Details in `PREREG_FC.md` and `fc/results/pilot.json`.

## The development round (first round)

Run 07:17 to 10:40 UTC on the provisional `l3.json` (sha256 `77f4b45d...`: p_max 0.8, eps0_bb
0.05), X against S in compare.py's session mode, two sessions of 300 decks at stations, nits and
maniacs (3,600 hands a table, twelve streams of 300 hands), seeds 1,311,101 + the table's place,
the sessions at `--first-hand` 0 and 1,800. A first try from 06:26 was stopped at 07:12 for memory
before any session finished (below) and played again from its start. One stations session was
killed once by memory (exit -9) while the diagnostics ran beside it; its retry from the start
passed. Results: `fc/results/dev1/` (`dev1.json` the reading, `also.json` the rounds by street,
the sessions' saves and hand records in `sessions.tar.xz`).

| | stations | nits | maniacs |
| --- | --- | --- | --- |
| X - S, bb/100 (session SE) | 0.0 (0.0) | 0.0 (0.0) | 0.0 (0.0) |
| hands where X's play differs from S's | 0 of 3,600 | 0 of 3,600 | 0 of 3,600 |
| X's commits in its rounds | 852 | 856 | 493 |
| restricted by the book | 2 (a turn, a river) | 0 | 0 |
| mixed (λ > 0) | 2, both λ = 1 | 0 | 0 |
| the streams' second halves: rounds that mix | 2 of 380 (0.5%) | | |
| budgets at the streams' ends, summed over bots and streams | +108.4 bb (gifts +89.9, risk 0.9) | +72.0 (gifts +52.1) | +377.1 (gifts +365.3) |
| streams where the budget fell | 0 of 12 | 0 of 12 | 0 of 12 |
| M1-6 in each stream's last 100 hands, the model against σ* (two sessions) | +43.7%, +39.1% | +24.4%, +21.5% | +18.0%, +12.8% |
| the same against the B0-like counts | +13.1%, +10.6% | +3.0%, +4.1% | -1.4%, -0.2% |

**The reading, by the registered rules.** (1) X mixed in 0.5% of the stations streams' second
halves, under 5%: eps0_bb goes up one step, 0.05 to 0.10. (2) No table's budget fell in more than
half its streams (none fell): p_max stays. (3) X - S is 0 at each table, not below 0 by two
session SEs: p_max stays. So the round's change is eps0_bb 0.10 (`dev1.json`). It was not
applied: the check stopped before a second round (next section). No result of a condition was
read; the round's tables are development and never pooled.

## The finding: X almost never restricts within a registered stream

**What the round showed.** X's book restricted 2 of its 852 commits at stations and none of its 856 at nits or 493 at
maniacs; X's play differed from S's in none of the 10,800 hands. The budget is not what holds X
back: it grew in every stream on the measured gifts, and both restricted commits had their D
(0.13 and 0.79 bb) covered in full (λ = 1). The model learns (M1-6 above: 13 to 44% better
than σ* at stations and nits in each stream's last 100 hands). So the round's own change, a
larger eps0_bb, cannot change X's play, and a second round would read the same. What holds X
back is materiality: the book rarely finds a node of X's trees material.

**Materiality by hands** (`fc/diag/`; diagnostics on seeds 7 and 8, outside the allocation, not
recorded runs). A book watched a table's bots for N hands from a blueprint seat with X's own
constants (`tools/l3_notes.py oracle`, l3.json: forgetting at a half-life of 1,000 hands), then
X played 60 hands frozen on that book against S (compare.py's session mode, 10 decks a stream):
the share of X's commits where the book restricted the opponent (a material node in the
commit's tree). A frozen book has no budget, so λ is 0 and X still plays S's action; the count
is whether X would have had anything to exploit.

| Book | stations | nits |
| --- | --- | --- |
| 300 hands, `n_eff_min` 10 (l3.json) | 0 of 12 | 0 of 11 |
| 500 hands, 10 | 5 of 12 | |
| 700 hands, 10 | 7 of 12 | |
| 1,000 hands, 10 | 7 of 12 | 0 of 11 |
| 3,000 hands, 10 | 7 of 12 | |
| 300 hands, `n_eff_min` 5 (a copy of l3.json) | 5 of 12 | 0 of 11 |
| 300 hands, `n_eff_min` 3 (a copy) | 7 of 12 | |

Twelve commits are a small sample: the counts show where materiality switches on, not its rate.
At stations it switches on between 300 and 500 hands. At nits it doesn't by 1,000: their
deviation is folding too much before the flop and when bet into, and version 1 plays every
preflop decision as S.

**Why.** `DESIGN.md` 5.3 sets materiality m = ramp(P; 0.80, 0.95) · ramp(|μ|; 0.25, 0.50) ·
[n_eff ≥ 10] at the class of each of j's nodes in the commit's tree, "the notes' some evidence
bar". The code reads the posterior through the whole hierarchy (`Model::evidence`: the class's
mean and spread borrow from its ancestors), but n_eff is the deepest class's own decayed count
of j's decisions (`n_now` of `path.dense[DENSE_LEVELS - 1]`), as the notes count it. The books
learn fast: at the end of a 300-hand nits stream each bot has 40 to 75 notes over the bar (for
example "folds too much overall", n_eff 309, P 1.0, θ +3.0). But the deepest dense class
(`oppmodel::class`, L4: street, what is faced, pot type and players, position and depth band) of
a postflop node in a searched pot of two gets fewer than 10 of one opponent's decisions in 300
hands, so no node in X's trees passes, X's solve never runs, and X plays the reference solve,
which is S's own.

**What each condition would have measured.** FC-T: X - S exactly 0 at every table (the same
actions). FC-B: X - B0 equal to S - B0. FC-E1 (streams of 120 deals) and FC-E2 (bait books from
300-hand streams): X equal to S_pf, Δ 0. FC-A and FC-A2 (streams of 405 hands): X almost equal to
S. FC-S: L-W equal to L-0. FC-K: no measured commit. Only FC-M's M1-6 and N1-6 read something,
and they read the model, which learns as designed. So the conditions would spend about 140
CPU-hours (35 to 40 hours of the container) to show X equal to S: the check stopped instead,
as `PREREG_FC.md` says for any systematic problem, and reports it before anything is paid.

## The options (Kevin's decision)

Each changes something registered: the development round may change only `p_max` and
`eps0_bb`, and neither gates materiality. This is `DESIGN.md`'s trade-off T9 (the materiality
bar), whose cost was unknown and is now measured on one table: under the registered streams it
costs all of X's exploitation.

1. **Count n_eff through the hierarchy** (a code change in `oppmodel`, `Model::evidence`, with
   tests). A class's effective sample would include its ancestors' decisions, discounted by the
   shrinkage between levels, so a sparse postflop class under a well-observed parent (a station
   that calls too much everywhere) passes, while a few hands in one class still can't flip X:
   moving the parent takes many hands. The posterior P and |μ| are already the hierarchy's.
2. **Lower `n_eff_min` to 3 or 5** (one constant in `l3.json`). At 300 hands of stations it
   restricts 7 or 5 of 12 commits, as many as 700 hands do at 10. The cost is the protection
   `DESIGN.md` 5.3 gives the bar ("keeps a few hands from flipping X's play in a class"): fewer
   hands of one class move X. FC-A's and FC-A2's materiality stop (more than 5% of X's commits
   restricted against an equilibrium field) measures the false positives this would add.
3. **Longer streams** (the sizes, and a new pre-registration). Stations need 500 to 700 hands
   before X restricts about half its commits, so streams of 2,000 hands or more would leave X
   most of each stream; at the same CPU the sessions (the unit) fall to a sixth or fewer. FC-E1's
   120-deal streams can't reach it at all.

**Recommendation: option 1**, then a new development round on the amended `PREREG_FC.md`.
It is the design's own intent (the evidence at the class, with the hierarchy the model already
has), it keeps 5.3's protection against a cheap flip, and it makes X usable at the session
lengths a real table gives (a few hundred hands against one opponent). Option 2 is the quickest
(no code) and is measured above; it trades away part of that protection. Option 3 alone leaves
X too slow to matter at a real table. Whatever Kevin chooses, nits stay out of X's reach in
version 1 (their exploitable play is preflop), which `DESIGN.md` already expects ("the one it
should exploit least").

## Also found while running

- **Memory**: a compare.py session holds two searchers whose multiway caches keep 1,024 rounds
  by default (about 7 MB a round at k10); a stations session passed 9 GB in 650 hands of the
  first try of the round, which was stopped before any session finished and played again from
  its start. The sessions now cap the multiway cache at 128 rounds (`mcache=128`: the same play
  bit for bit, checked on lab_n). Even so a stations session holds about 5.3 GB by 1,000 hands
  (the search's other caches, 1,024 entries each): with two stations sessions and one other the
  container is near its memory, and one stations session was killed once (exit -9) while the
  diagnostics ran beside it; its retry passed. Any later run here plays one stations session at
  a time beside the others, or bounds those caches too.
- **FC-A2's training** (k20, lab_n's spec, 64M): the k20 tables built in 128 s (peak 2.9 GB);
  16M iterations took 1,236 s (peak 4.6 GB, beside the round's sessions); the memory guard
  stopped the 32M stage at 07:11 to keep the round's memory.

## A dependency for L3's next version

`DESIGN.md` (section 3, "what it uses") assumes the next blueprint keeps Mark 3's game, file
format and leaf tables. The blueprint 2 plan (`runs/s1b/blueprint2/PLAN.md` on
`claude/s1b-blueprint2-plan`, PR #237, sections 4, 8 and 10) now recommends Route L (six-lean
with merged limps, k200; Kevin still decides). With merged limps the tree is a graph: X's range
updates through limp lines and its leaf tables on a graph tree are untested. That plan's free
check item (v) runs search and the leaf build on a lab Vlm file; L3's next version needs the same
on X (its range replay, the restricted solves and the best-response passes on that tree) before
it plays on Route L's file.
