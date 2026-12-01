# Phase 10, F2: the opponent model and its store, checks M1, N1 and M2(a)

Built and run on 1 Dec 2026 by a worker session for Manager Fred, on this 4-thread cloud
session, $0. The plan is `../README.md` (sections 1.2, 1.3, 1.5 and 1.8); the code is
`engine/crates/oppmodel` (its README says how it works). Rule 4: every hand here is our
blueprint against our own bots in our own arena; no real-player data.

**M1 and N1 are provisional** (Manager Fred, 1 Dec 2026): they ran on stand-in bots (a Rust
port of the simulator's, not F1's) and with the 20bb blueprint as σ* and as B. Open: run both
again, locally at $0, on F1's bots once F1 is built, and with B (S's 200bb blueprint) as σ*
and as the player the bots face. M2(a) is not provisional in the same way (it times the store,
whatever the bots), but its update times will be measured again with B's larger tree.

## In short

| Check | Bar | Result |
| --- | --- | --- |
| M1, held-out bots (provisional) | log-loss at least 5% below σ* and below the B0-like counts, z ≥ 2.5 | **Pass.** 39.9% below σ* (z 61.5), 7.6% below the counts (z 9.2). |
| M1, beside it (provisional) | the same against counts that also bin raise sizes | 9.5% worse (z -34.9): one size number can't follow pre-flop raise sizes. |
| N1 (provisional) | confident notes agree in direction with the oracle's, precision ≥ 0.90 pooled | **Pass.** 0.960 pooled (24,564 notes), 0.967 on the held-out bots; 0.919 and 0.930 with the stricter reading. |
| N1, reported | recall; the switcher's change notes; false notes about the tag | Recall 0.10 to 0.22. 106 of 398 switches noted within 40 hands, and every change note (88) within 40 hands of a switch. Tag: 13 of 1,989 confident notes disagree with the oracle in sign. |
| M2(a), read | p99 ≤ 1 µs | **Pass.** p99 at most 198 ns a call over two runs (the clock's own cost included); 53 to 87 ns batched. |
| M2(a), range adjustment | p99 ≤ 100 µs | **Pass.** p99 at most 53 µs (46 and 53 in the two runs). |
| M2(a), update after a hand | p99 ≤ 5 ms | **Pass, narrowly.** p99 2.2 to 4.4 ms (at most 4.44 and 4.01 in the two runs), median 0.5 to 0.8 ms. |
| M2(a), memory a player | ≤ 3.8 MB heads-up, ≤ 7.4 MB six-max | **Pass.** At most 0.74 MB heads-up and 1.59 MB six-max (an estimate), the spare copy included. |

## The setting (for all three)

- **σ\*** is the 20bb heads-up blueprint (`standard-k200`, Phase 5's spec, seed 1, 64M
  iterations, trained again here with Phase 9's dry-run recipe, about 25 minutes on 4 threads;
  `/root/p10f2/bp/strategy-64000000.bps`, not kept in the repository) with
  its 200-bucket tables (`/root/abstraction/k200`). The plan's σ* is S's blueprint at 200bb;
  this is the 20bb dry-run setting the plan's O9 names.
- **B**, the player the bots face, is the same blueprint (seat 0). Each bot sits in seat 1;
  20 big blinds a seat every hand (blinds 50 and 100), the button alternating. A new store
  for every session.
- **The bots** are a Rust port of `bot_decide` in `tools/simulate.py` (the six tuning styles,
  the seven held-out bots), `engine/crates/oppmodel/src/bin/oppmodel/simbots.rs`, until F1 puts
  the simulator's own bots in the arena. The constants were set on synthetic players
  (`tests/recover.rs`) and looked at on the tuning bots; none changed after a held-out result
  (one 4-session smoke run included a held-out bot, to check the reporting of M1).
- **The observer** sees what B sees: its own cards, the board, the betting, the bot's cards
  when a showdown turns them up. A bot's action is read on the blueprint's menu as the
  blueprint itself reads it (`Blueprint::read_action_edge`, new in this PR). Decisions the
  abstract game can't follow, and decisions with one action, are left out.
- **Constants**: `ModelConfig::default()` (in `m1.json` as `config`): τ 1, 0.6, 0.6, 0.45,
  0.35, 0.3; τ for the image 0.15; half-life 1,000 hands; n0 20; floor 0.02; three Newton
  steps; change hazard 1/1,000, window 15, threshold 0.5, relax 0.3.

## M1: the model predicts (provisional)

```bash
cd engine
cargo run --release -p oppmodel --bin oppmodel -- m1 --bp /root/p10f2/bp/strategy-64000000.bps --tables /root/abstraction/k200 --out ../docs/research/runs/phase10/f2/m1.json
```

50 sessions of 500 hands per bot, 650 in all, about 85 s on 4 threads (run twice, the same figures;
and a third time after F0 merged into main, on the merged code: every session's losses
identical). Seeds: session s of bot i
plays deals from mix(mix(10461, i), s) for the tuning bots and 10462 for the held-out ones.
Each hand in 401 to 500 is scored before the model learns from it: minus the log-probability
of the bot's actions, summed over every hand the bot could hold (as in play: cards shown later
are not used), in nats. Predictors:

- **model**: the tilt at the class's θ̂, mixed with σ* by nothing (θ̂ is already shrunk).
- **σ\***: the floored blueprint strategy.
- **counts**: the plan's "count model like B0's profiles (frequencies by street and what is
  faced, the same prior strength)". B0's profiles (`app/poker/profiles.py`) count VPIP, PFR,
  bets and raises after the flop, and folds to bets; no sizes. So: fold, check or call, bet or
  raise, by street and what is faced (16 contexts), with σ*'s average over the bot's possible
  hands as the prior mean at 20 pseudo-decisions (the model's n0); within "bet or raise" the
  sizes split as σ* splits them.
- **counts with sizes**: the same with bets and raises in three bins by the size's place on
  the menu (the smaller third, the middle, the larger third).

The gate is computed as the plan writes it: z of the paired per-session differences
0.95 × baseline - model, which must be at least 2.5 against both σ* and the counts, on the
held-out bots.

Losses in nats over the scored hands (lower is better); gain is 1 - model / baseline (pooled), z as above.

| group | sessions | decisions | model | σ* | counts | counts with sizes | vs σ*: gain, z | vs counts: gain, z | vs counts with sizes: gain, z |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| held-out | 350 | 71451 | 56749 | 94495 | 61421 | 51828 | +39.9%, 61.5 | +7.6%, 9.2 | -9.5%, -34.9 |
| tuning | 300 | 62349 | 41460 | 76530 | 46508 | 37937 | +45.8%, 74.3 | +10.9%, 13.2 | -9.3%, -23.5 |
| station | 50 | 13283 | 6800 | 11597 | 6943 | 6473 | +41.4%, 58.2 | +2.1%, -5.7 | -5.0%, -14.1 |
| nit | 50 | 9089 | 3401 | 11133 | 4104 | 3293 | +69.4%, 114.5 | +17.1%, 17.3 | -3.3%, -9.3 |
| tag | 50 | 9046 | 5180 | 12014 | 6086 | 4726 | +56.9%, 119.8 | +14.9%, 16.0 | -9.6%, -18.5 |
| lag | 50 | 9798 | 8595 | 14045 | 9756 | 7682 | +38.8%, 65.5 | +11.9%, 13.3 | -11.9%, -26.2 |
| maniac | 50 | 9141 | 11744 | 16749 | 13736 | 10233 | +29.9%, 49.9 | +14.5%, 21.2 | -14.8%, -36.3 |
| fish247 | 50 | 11992 | 5740 | 10993 | 5883 | 5530 | +47.8%, 75.9 | +2.4%, -5.3 | -3.8%, -12.7 |
| overbettor | 50 | 10021 | 7597 | 13526 | 8848 | 6849 | +43.8%, 91.1 | +14.1%, 19.0 | -10.9%, -21.6 |
| minbettor | 50 | 10611 | 7685 | 12714 | 8288 | 7152 | +39.6%, 76.1 | +7.3%, 6.1 | -7.5%, -21.1 |
| trapper | 50 | 10412 | 5422 | 11603 | 5983 | 5189 | +53.3%, 78.3 | +9.4%, 8.0 | -4.5%, -13.3 |
| mimic | 50 | 8815 | 7392 | 14824 | 7708 | 6893 | +50.1%, 84.8 | +4.1%, -1.6 | -7.2%, -18.1 |
| switcher | 50 | 11241 | 11263 | 14288 | 11824 | 9806 | +21.2%, 23.4 | +4.7%, -0.4 | -14.9%, -21.3 |
| regular | 50 | 9461 | 8780 | 14343 | 9425 | 8080 | +38.8%, 60.7 | +6.8%, 4.3 | -8.7%, -24.7 |
| wildcard | 50 | 10890 | 8610 | 13197 | 9345 | 7860 | +34.8%, 25.2 | +7.9%, 3.5 | -9.5%, -16.9 |

By street and what the bot faces (all 650 sessions; each decision scored given the hand's
earlier decisions; "pre-flop, a bet" is the small blind's first decision, facing the big blind):

| street, facing | decisions | model | σ* | counts | counts with sizes |
| --- | ---: | ---: | ---: | ---: | ---: |
| pre-flop, checked to | 20201 | 13881 | 16671 | 13550 | 10780 |
| pre-flop, a bet | 32500 | 34374 | 83379 | 43729 | 29223 |
| pre-flop, a raise | 13554 | 9414 | 16406 | 9982 | 9811 |
| flop, first | 19372 | 10875 | 14621 | 10723 | 10240 |
| flop, checked to | 4014 | 2411 | 4654 | 2814 | 2792 |
| flop, a bet | 10696 | 6454 | 8642 | 6299 | 6299 |
| flop, a raise | 531 | 503 | 500 | 424 | 424 |
| turn, first | 11290 | 6671 | 8331 | 6750 | 6604 |
| turn, checked to | 2660 | 1376 | 2333 | 1584 | 1582 |
| turn, a bet | 5503 | 3478 | 4469 | 3470 | 3468 |
| turn, a raise | 276 | 231 | 264 | 231 | 231 |
| river, first | 7422 | 5004 | 6057 | 4795 | 4752 |
| river, checked to | 1839 | 1142 | 1640 | 1186 | 1170 |
| river, a bet | 3698 | 2185 | 2873 | 2212 | 2210 |
| river, a raise | 244 | 210 | 186 | 180 | 180 |

**Reading.**

1. The pass is wide against σ* (the bots are far from solid play: the tag folds about 78% of its
   small blinds, where σ* folds 7% and limps 62%) and clear against the B0-like counts. Four bots don't beat
   the counts by the 5% margin on their own: station (+2.1%), fish247 (+2.4%), mimic (+4.1%) and
   switcher (+4.7%). Station and fish247 mostly call: B0's three categories already say most of
   it. The switcher changes style every 30 hands, faster than either predictor follows.
2. The counts with sizes beat the model everywhere, by 9.5% on the held-out bots. The whole
   gap is in the small blind's first decision (29,223 nats against 34,374): every bot opens to 3
   or 4 big blinds, which the menu (2, 2.5 and 3 big blinds, all in) reads as its third size,
   and the tilt has one size number, which moves all sizes in one direction. It can say "bigger" or "smaller", not "the third of four". With
   all raise sizes in one bin (the B0-like counts) the model wins there (34,374 against 43,729).
   After the flop the predictors are within a few percent of each other, the model ahead on
   "checked to" and behind on "facing a raise" (few decisions).
3. This is the plan's risk 4 ("the tilt family is too narrow"), seen where the plan said M1
   would show it. A fix is a later build: a per-size number at L1 and L2 (the opening sizes),
   which would cost 3 more numbers a node; the plan's six features and 128-byte node are kept
   here.

## N1: the notes are right (provisional)

```bash
cd engine
cargo run --release -p oppmodel --bin oppmodel -- n1 --bp /root/p10f2/bp/strategy-64000000.bps --tables /root/abstraction/k200 --out ../docs/research/runs/phase10/f2/n1.json
```

13 minutes on 4 threads.

- **The oracle** for each of the 13 bots: one store fed 200,000 hands of the bot (seed
  mix(mix(10471, bot), 999999), bot number 0) with no forgetting and no change detection
  (`oracle_config`), and its notes. The switcher's oracle is its average over its two styles;
  the wildcard's is its first style, as in every session.
- **The sessions**: 40 a bot of 300 hands (seed mix(mix(10471, bot), s), bot number s, the
  wildcard 0), each a new store with the default constants; the notes at the session's end.
- **Precision**: of the sessions' confident notes (class and image notes; change notes are
  counted apart), the share that agree with the oracle in direction. "Sign", the plan's
  reading: the oracle's posterior mean at that node and feature has the note's sign.
  "Strict": the oracle has a note of its own there (at least "some evidence") in that
  direction.
- **Recall**: the mean share of the oracle's confident notes that a session also has,
  confident and in the same direction.

| bot | sessions | oracle notes (confident) | confident | agree (sign) | agree (strict) | some evidence | recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| station | 40 | 314 (224) | 2040 | 0.912 | 0.832 | 4075 | 0.19 |
| nit | 40 | 286 (211) | 1897 | 0.999 | 0.989 | 1991 | 0.22 |
| tag | 40 | 315 (252) | 1989 | 0.993 | 0.971 | 2273 | 0.19 |
| lag | 40 | 360 (301) | 1947 | 0.961 | 0.921 | 2631 | 0.15 |
| maniac | 40 | 375 (328) | 1601 | 0.918 | 0.910 | 2490 | 0.10 |
| fish247 | 40 | 337 (255) | 2182 | 0.934 | 0.835 | 3661 | 0.17 |
| overbettor | 40 | 359 (321) | 2312 | 0.996 | 0.964 | 2024 | 0.17 |
| minbettor | 40 | 421 (379) | 2078 | 0.955 | 0.894 | 2486 | 0.12 |
| trapper | 40 | 314 (257) | 2101 | 0.990 | 0.974 | 2575 | 0.20 |
| mimic | 40 | 322 (259) | 1268 | 0.975 | 0.934 | 1850 | 0.11 |
| switcher | 40 | 374 (319) | 1428 | 0.917 | 0.866 | 2820 | 0.10 |
| regular | 40 | 318 (283) | 1638 | 0.976 | 0.943 | 2313 | 0.14 |
| wildcard | 40 | 372 (313) | 2083 | 0.947 | 0.913 | 3260 | 0.15 |

Pooled: 24,564 confident notes, precision 0.960 (sign) and 0.919 (strict); held-out bots
12,908 notes, 0.967 and 0.930; tuning bots 11,656 notes, 0.953 and 0.908.

**Reading.**

1. The bar passes with room, pooled and on the held-out bots alone, and every bot is at 0.91 or
   more by sign. By the stricter reading station (0.832), fish247 (0.835), switcher (0.866) and
   minbettor (0.894) are under 0.90: their sessions make notes in the oracle's direction where
   the oracle's own evidence is too thin for a note of its own.
2. Recall is 0.10 to 0.22: 300 hands reach few of the 200 to 380 situations the oracle is
   confident about after 200,000 (most are narrow L3 and L4 classes). A session has 32 to 58
   confident notes; the page puts broad ones first and leaves out a note that repeats an
   ancestor's.
3. False notes about the tag: of 1,989 confident notes in its 40 sessions, 13 (0.7%) disagree
   with the oracle in sign and 57 (2.9%) have no oracle note in that direction. The tag's notes
   read as a person would write them: "Folds too much before the flop: folds 80% where solid
   play folds 13% (163 times; confident)".
4. The switcher (a new style every 30 hands): 106 of its 398 switches (27%) are followed by a
   change note within 40 hands, and all 88 change notes come within 40 hands after a switch.
   On the 12 steady bots, 32 change notes in 144,000 hands (one per 4,500). The detector is
   cautious by design (hazard 1/1,000, four weak signals); catching more of a 30-hand switcher
   would cost false changes on steady players, which pull the numbers back toward the prior.
5. **A fix found here.** The first N1 run (precision 0.959 and 0.936) showed bluffing and
   trapping notes quoting shown hands that read the other way ("Bluffs more than solid play
   overall: of 8858 bets shown, 382 were weak hands, where solid play would show about 1607",
   the tag's oracle). The bluffing number is relative to the player's own aggression and to the
   hand's place in the range solid play would have on that line, while the counts are raw
   showdowns, which showdowns also select; the two can disagree. Fold and aggression notes were
   already written only when their quoted frequency agreed with θ; bluffing and trapping notes
   now follow the same rule (a regression test in `notes.rs`). It removed 24% of the oracles'
   notes (5,850 to 4,467) and moved the sessions' precision to the figures above. The first
   run's log is `n1_before_notes_fix.log` (its `n1.json` was overwritten).

## M2(a): quick and small

```bash
cd engine
RAYON_NUM_THREADS=1 cargo run --release -p oppmodel --bin oppmodel -- bench --bp /root/p10f2/bp/strategy-64000000.bps --tables /root/abstraction/k200 --out ../docs/research/runs/phase10/f2/m2a.json
```

One thread, nothing else running (4 Xeon threads at 2.1 GHz), 18 minutes; run twice (the
second with the bounds check, below). For each tuning bot,
100,000 hands from seed mix(10473, bot) into one store, measured when the store has seen 500,
10,000 and 100,000 hands:

- **read**: `PlayerModel::read` for 200,000 class paths met in the hands (each timed alone, so
  each includes about 20 ns of the clock's own cost), and the mean of 200,000 timed together;
- **adjust**: `adjust_range` at the last decision of 256 recent hands, over the full range of
  hands the bot could hold (up to 1,326, by 200 buckets), 50,000 times;
- **update**: `Store::update` after every hand with a decision of the bot's since the last
  mark (the copy into the spare buffer, the swap, the change detector and the counts
  included);
- **memory**: the model's arrays at their capacity, times 2 for the spare copy the double
  buffer keeps. Six-max: a second store fed the same hands with the position spread over the
  four six-max positions and every third hand marked multiway (an estimate until six-max σ*
  exists).

`bench` checks the bounds and exits with code 1 when one is exceeded (`m2a.json`: `bounds`,
`pass`, `exceeded`). The table is the second run (`m2a.json`, `m2a.log`); the first run's is
`m2a_first_run.log`, within a few percent of it, its worst update p99 4.44 ms (fish247 at 500
hands).

| bot | hands | read p50 / p99 (ns) | read, batched mean (ns) | adjust p50 / p99 (µs) | update p50 / p99 (ms) | heads-up MB a player | six-max MB a player (estimate) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| station | 500 | 111 / 131 | 62 | 13.4 / 35.3 | 0.55 / 4.01 | 0.59 | 1.06 |
| station | 10000 | 111 / 143 | 65 | 13.4 / 34.6 | 0.56 / 3.97 | 0.74 | 1.28 |
| station | 100000 | 111 / 137 | 62 | 13.5 / 33.7 | 0.56 / 3.89 | 0.74 | 1.59 |
| nit | 500 | 94 / 137 | 59 | 13.5 / 37.2 | 0.54 / 2.23 | 0.51 | 0.96 |
| nit | 10000 | 95 / 132 | 55 | 13.6 / 39.3 | 0.56 / 2.36 | 0.66 | 1.28 |
| nit | 100000 | 95 / 138 | 65 | 13.5 / 38.2 | 0.57 / 2.38 | 0.74 | 1.28 |
| tag | 500 | 99 / 198 | 65 | 13.5 / 38.9 | 0.55 / 2.40 | 0.53 | 0.96 |
| tag | 10000 | 96 / 133 | 56 | 13.4 / 37.8 | 0.56 / 2.34 | 0.66 | 1.28 |
| tag | 100000 | 96 / 143 | 55 | 14.1 / 53.2 | 0.57 / 2.41 | 0.74 | 1.59 |
| lag | 500 | 105 / 162 | 62 | 13.2 / 32.6 | 0.53 / 3.13 | 0.53 | 0.96 |
| lag | 10000 | 90 / 132 | 56 | 13.4 / 36.9 | 0.56 / 3.27 | 0.74 | 1.28 |
| lag | 100000 | 96 / 131 | 56 | 15.2 / 39.7 | 0.57 / 3.28 | 0.74 | 1.59 |
| maniac | 500 | 97 / 145 | 59 | 13.6 / 40.0 | 0.56 / 2.24 | 0.53 | 0.96 |
| maniac | 10000 | 97 / 162 | 59 | 13.2 / 31.9 | 0.59 / 2.84 | 0.74 | 1.28 |
| maniac | 100000 | 94 / 138 | 58 | 13.2 / 32.9 | 0.58 / 2.42 | 0.74 | 1.59 |
| fish247 | 500 | 111 / 138 | 66 | 13.6 / 38.2 | 0.54 / 3.23 | 0.54 | 0.97 |
| fish247 | 10000 | 99 / 136 | 59 | 13.5 / 36.2 | 0.57 / 3.43 | 0.74 | 1.28 |
| fish247 | 100000 | 108 / 138 | 60 | 13.6 / 35.3 | 0.57 / 3.37 | 0.74 | 1.59 |

**Reading.**

1. Reads and range adjustments are far inside their bounds (the plan estimated 0.1 µs and 10
   to 30 µs).
2. The update's p99 is 2.2 to 4.4 ms over the two runs, against the plan's estimate of under 2 ms and its bound
   of 5 ms. The median is 0.5 to 0.8 ms; the tail is hidden hands that reach the river, where
   the Hessian's hidden-hand term is an outer product over all the hand's class numbers for
   each of the 1,200 or so hands the bot could hold, in each of three Newton steps. Hands with
   the same bucket on every street have the same gradient, so grouping them first would cut
   that work several times; a later build, if F5 or the six-max case needs the room (six-max,
   up to five opponents a hand: about 22 ms at p99 one after another, inside the plan's 25 ms).
   With B's tree the menu has more sizes, which should add little: the cost is in the hands,
   not the actions.
3. The slowest single update in each bot's 87,000 from 10,000 to 100,000 hands was 12 to 25 ms,
   and 98 ms once in the first run (nit); the second run's slowest was 24 ms on the same hands,
   so that one was most likely the machine.
   The bound is on p99; an update runs between hands and never holds up a decision (the
   decision reads the previous snapshot).
4. Memory is a fifth of the heads-up bound; L5 holds 319 to 487 classes after 100,000 hands
   heads-up and 996 to 1,633 in the six-max estimate (the plan assumed 2,000 for its 0.5 MB).

## How the update was settled (development, tuning and synthetic players only)

**The tree.** The plan's layout (section 1.5) has each node keep its own six means and 6 by 6
precision, the hand's Newton step giving each node its block. Built that way first, a hand's
evidence reached every node on its path in full, so the class's θ (the sum down the path) moved
by the evidence once a level. On the synthetic recovery test (`tests/recover.rs`'s player: two
spots, 3,000 hands, 30% shown, detector off; 8 seeds), the RMS error over the six numbers of
the flop spot was:

| Update | aggression | folding | bluffing | trapping | size | size tell | all six |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Each node its own block (the plan's layout) | 0.111 | 0.235 | 0.230 | 0.432 | 0.150 | 0.197 | 0.248 |
| The Gaussian tree (built) | 0.075 | 0.141 | 0.101 | 0.242 | 0.075 | 0.100 | 0.136 |
| One node only, exact, no forgetting (the reference) | 0.089 | 0.079 | 0.101 | 0.245 | 0.022 | 0.150 | 0.134 |

The tree is exact Gaussian belief propagation for the hands' Gaussian evidence terms: each node
keeps A = (I + τ² J)⁻¹ and b = τ² A h for the information (J, h) of the hands in its subtree
(21 + 6 numbers, the same 128 bytes), a read is one 6 by 6 product a level, and its error
matches the one-node reference. Trapping is weakly identified in either (only the strength
profile of the raises tells it from aggression).

**Forgetting.** Exponential (the information beyond the prior decays by 2^(-1/1000) a hand),
not the plan's random walk (q added to each variance a hand). The same effect on a node's
weight; it keeps every node's A and b exact under the tree, and costs nothing at reads.

**The change detector.** With the plan's four signals taken as they come (a pre-flop raise
also counts as playing; a fold also as not betting), one streak counts twice and the detector
fires on noise: at hazard 1/250, 13 to 22 changes in 3,000 hands of a stable synthetic player,
each pulling the numbers back toward the prior (the folding number came out at -0.08 instead of
-1.2 on one seed). Built: the signals chained (plays; raises given it plays; bets or raises
first after the flop; folds given it faced a bet and did not raise), so they are independent
given the rates; hazard 1/1,000; one declaration per change (a new run must start more than half
a window after the last declared one); after a declaration only runs shorter than the window
are kept. On 12 seeds of a stable synthetic player: 0 to 3 changes in 3,000 hands (8 of 12 seeds
none).
A switch between two clearly different styles is caught within 25 hands (the unit test). The
cost is the switcher of 30 hands a style: N1 has the figures.

## Open

1. M1 and N1 again on F1's bots (the stand-ins in `src/bin/oppmodel/simbots.rs` are then
   deleted; `play_session` takes an `arena::Player` by bot name and number).
2. M1, N1 and M2(a) again with B (S's 200bb blueprint) as σ* and as the player the bots face.
3. The 9.5% gap to the counts with sizes (all in the small blind's opening size): a number per
   menu size at L1 and L2 is the fix, a later build. M1 is not judged against those counts
   (Manager Fred, as the plan says).

## Decisions taken here (confirmed by Manager Fred, 1 Dec 2026)

Written into the plan as "F2 notes" (`../README.md`).

Manager Fred approved, before the runs: the check binary takes a bot by name through
`arena::Player`, nothing in the library depends on the bots; the stand-in bots live in the
check binary only; σ* for the local runs is the 20bb blueprint, not B.

1. The tree instead of per-node blocks (above): the plan's node layout changes in content, not
   in size.
2. Exponential forgetting instead of a random walk (above).
3. The detector's settings, chained signals, one declaration per change, the collapse after a
   declaration (above).
4. M1's count model is B0's categories (no sizes), as the plan says; the size-aware one is
   reported beside it, not judged, and the model loses to it.
5. N1's oracle is the model with no forgetting and no change detection after 200,000 hands of
   the bot (the switcher's oracle is its average over both styles); the wildcard is its first
   style (number 0) in the oracle and in every session.
6. N1's precision is reported two ways: "sign" (the oracle's posterior mean has the note's
   sign) and "strict" (the oracle has a note of its own there in that direction, at "some
   evidence" or better). The plan's "agree in direction" is the first; the second is stricter.
7. Six-max memory is an estimate (the heads-up hands mapped onto the four six-max positions
   and both player counts) until six-max σ* exists.
8. `Blueprint::read_action_edge` was added to `blueprint` (the observer reads a bot's action on
   the menu with it); its test is in `blueprint/tests/play.rs`.
9. The update's speed-up (grouping hands that share every bucket) waits until needed; the bench
   checks M2(a)'s bounds and fails when one is exceeded, so F5 sees it at once.

## Files

- `m1.json`, `m1.log`: M1 (each session's losses; summaries; the context table).
- `n1.json`, `n1.log`: N1 (per bot; every oracle's notes). `n1_before_notes_fix.log`: the
  first N1 run, before the notes fix.
- `m2a.json`, `m2a.log`: M2(a), the second run. `m2a_first_run.log`: the first.
