# Phase 10, F2: the opponent model and its store, checks M1, N1 and M2(a)

Built and run on 1 Dec 2026 by a worker session for Manager Fred, on this 4-thread cloud
session, $0.

**M1 and N1 are provisional** (Manager Fred, 1 Dec 2026): they ran on stand-in bots (a Rust
port of the simulator's, not F1's) and with the 20bb blueprint as σ* and as B. Open: run both
again, locally at $0, on F1's bots once F1 is built, and with B (S's 200bb blueprint) as σ*
and as the player the bots face. M2(a) is not provisional in the same way (it times the store,
whatever the bots), but its update times will be measured again with B's larger tree. The plan is `../README.md` (sections 1.2, 1.3, 1.5 and 1.8); the code is
`engine/crates/oppmodel` (its README says how it works). Rule 4: every hand here is our
blueprint against our own bots in our own arena; no real-player data.

## In short

| Check | Bar | Result |
| --- | --- | --- |
| M1, held-out bots (provisional) | log-loss at least 5% below σ* and below the B0-like counts, z ≥ 2.5 | **Pass.** 39.9% below σ* (z 61.5), 7.6% below the counts (z 9.2). |
| M1, beside it (provisional) | the same against counts that also bin raise sizes | 9.5% worse (z -34.9): one size number can't follow pre-flop raise sizes. |
{N1_ROWS}
{M2_ROWS}

## The setting (for all three)

- **σ\*** is the 20bb heads-up blueprint (`standard-k200`, Phase 5's spec, seed 1, 64M
  iterations, the one Phase 9's dry run trained; `/root/p10f2/bp/strategy-64000000.bps`) with
  its 200-bucket tables (`/root/abstraction/k200`). The plan's σ* is S's blueprint at 200bb;
  this is the 20bb dry-run setting the plan's O9 names.
- **B**, the player the bots face, is the same blueprint (seat 0). Each bot sits in seat 1;
  20 big blinds a seat every hand (blinds 50 and 100), the button alternating. A new store
  for every session.
- **The bots** are a Rust port of `bot_decide` in `tools/simulate.py` (the six tuning styles,
  the seven held-out bots), `engine/crates/oppmodel/src/bin/oppmodel/simbots.rs`, until F1 puts
  the simulator's own bots in the arena. The constants were set on the tuning bots only, and
  on synthetic players (`tests/recover.rs`); nothing was set after a held-out result.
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

50 sessions of 500 hands per bot, 650 in all, 86 s on 4 threads. Seeds: session s of bot i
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

{M1_TABLE}

By street and what the bot faces (all 650 sessions; each decision scored given the hand's
earlier decisions; "pre-flop, a bet" is the small blind's first decision, facing the big blind):

{M1_CONTEXT}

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

{N1_SECTION}

## M2(a): quick and small

{M2_SECTION}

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
| One node only, exact (the reference) | 0.089 | 0.079 | 0.101 | 0.245 | 0.022 | 0.150 | 0.134 |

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
3. Whether M1 should also be read against the counts with sizes (it fails them); if so, a size
   number per menu size at L1 and L2 is the fix to build.

## Decisions taken here (for Manager Fred)

Manager Fred approved, before the runs: the check binary takes a bot by name through
`arena::Player`, nothing in the library depends on the bots; the stand-in bots live in the
check binary only; σ* for the local runs is the 20bb blueprint, not B.

1. The tree instead of per-node blocks (above): the plan's node layout changes in content, not
   in size.
2. Exponential forgetting instead of a random walk (above).
3. The detector's settings, chained signals, one declaration per change, the collapse after a
   declaration (above).
4. M1's count model is B0's categories (no sizes); the size-aware one is reported beside it,
   and the model loses to it. Whether M1 should be read against it is the decision this PR
   asks for (it would fail).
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

## Files

- `m1.json`, `m1.log`: M1 (each session's losses; summaries; the context table).
- `n1.json`, `n1.log`: N1 (per bot; the oracle's notes, as a page).
- `m2a.json`, `m2a.log`: M2(a).
