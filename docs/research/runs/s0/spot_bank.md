# S0.3: the spot bank, built on a lab stand-in (2 Dec 2026)

Written by worker session S0 - 2 for Manager Fred. ROADMAP S0-min item 4 (PR #118's
`docs/research/ROADMAP.md`, sections 3 and 4.0, S0.3). Everything here ran at $0 in this container
(4 cores): no cloud, no launch, no download. No agent, rule or gate changed. The code is
`engine/crates/bank` (its README has the design and the commands), the bank is
`data/spot_bank/` (its README has the format), and the scripts and logs of the runs below are in
`spot_bank/` next to this file.

## What was built

- **Spots**: a decision where an agent goes wrong, kept with the whole hand up to it (table,
  actions, board, the seat to act), the exact range of every seat still in (the chance each
  seat's strategy took its actions with each hand), the class of mistake, the agent's play
  there for every hand, and a reference.
- **The reference** gives every action's value for every hand of the seat to act, with a rich
  menu at the decision (raises of 0.33 to 2 pots and all in besides the street's menu):
  two-player turns and rivers by `subgame` (exact CFR from the start of the street, the street's
  earlier actions frozen), three-player rivers by the multiway solver (`search::multi`, exact
  hands, exact NashConv). Its teacher error is the NashConv over the pot, its tolerance the
  larger of 0.5% of the pot and twice the teacher error (ROADMAP S0.3).
- **EV loss** of any play: each hand's best value less the value of the play, weighted by the
  hand's chance at the decision, in big blinds and over the pot. The play is the recorded one or
  any agent's (`lbr::Strategy`, asked hand by hand on the real board): `bank check --agent SPEC`
  scores an agent version on the whole bank and fails when a spot is over its tolerance.
- **Value drift**, an error bar the bank adds (below): how much the values still move between
  the last two stages of the solve.
- **The harvest**: a table blueprint plays the training set's bots and every turn or river
  decision of G4's mistake kinds becomes a candidate; `bank build` solves candidates stratum by
  stratum and keeps those where the recorded play loses more than the tolerance plus twice the
  drift.

## The EV-loss tool's own checks (ROADMAP S0.3's correctness row)

`tests/keys.rs`, on the 30 river answer keys (TexasSolver's answers, `data/answer_keys`):

1. **TexasSolver's answer** at each key's first decision loses, against our reference, less
   than the reference's NashConv plus 0.2% of the pot: all 30 pass; the closest is r19 at
   0.026% of the pot under its bound.
2. **Planted mistakes**: on the first 20 keys that aren't trivial, the quarter of the hands with
   the most at stake play their worst action. The loss measured against the bank's reference is
   within 10% of the exact loss (against a solve 25 times closer to equilibrium) on all 20, the
   largest relative miss 0.73% (r08), and within twice the reference's value drift (the closest,
   r19, off by 0.050% of the pot against twice its drift, 0.060%); the arithmetic matches a walk
   of the whole tree to 1e-9 of the pot.

## Value drift: the error bar NashConv doesn't give

NashConv bounds what a best response gains against the reference. It does not bound the value
of an action the range never plays, and a mistake is mostly such an action: the regrets of a
dominated action stop mattering to the solver long before its value settles. Two findings:

- **River key r21**: at the bank's first river target (exploitability 5e-4 of the pot) the
  planted mistake was measured 30% off its exact loss (0.85% of the pot), with a NashConv of a
  few hundredths of a percent. At 5e-5 it is off by 0.08%. The river target is 5e-5.
- **A three-way river** (an off-tree call): the recorded call lost 1.96% of the pot against the
  reference at 8M iterations and 1.40% at 128M, both with a NashConv far under 0.5%.

So each solve runs in stages and reports its **value drift**: the chance-weighted mean, over
the hero's hands, of the largest change in one of the hand's action values between the last two
stages, over the pot. Any play's EV loss moves by at most twice it between the two stages.
Two-player solves stop at the first stage past their target (twice the target, the target, then
halved up to four times) where twice the drift is under 0.1% of the pot; three-player solves run
4M, 8M, 16M, 32M, 64M and 128M iterations and stop the same way past a NashConv of 0.4%. A spot
is kept only when its recorded loss is over the tolerance by more than twice the drift; one
within twice the drift of the tolerance is "marginal" and left out. On the 20 planted mistakes
the measured loss was always within twice the drift of the exact one (test 2 above).

## A bug found on the way: a lone decider's average strategy stays uniform

The multiway solver (`search::multi` on `cfr`'s batched external-sampling MCCFR,
`engine/crates/cfr/src/batched.rs`, its module doc) accumulates a player's average strategy
while another player traverses ("simple" averaging, as OpenSpiel and Pluribus). Where only one
player is left to decide (the others all in), nobody else ever traverses, so that player's
average strategy is never accumulated and stays uniform. A three-way river spot with two
players all in showed it: the reference called and folded half and half with every hand, with
a NashConv of 12.3% of the pot. The bank reads the current strategy (regret matching) in that
case (`reference.rs`); `tests/values.rs`'s three-way test covers it (it fails without the fix:
the reference's own loss 0.202 of the pot). Until the fix below, any other user of
`search::multi` where one seat decides alone got the uniform average; no agent plays from
`search::multi` yet (its users are its tests, Phase 8b's measurements and now the bank), but
the six-max searcher built on it (ROADMAP S1b.0, candidate (b)) will meet such rounds (a river
with the others all in).

**Fixed in `cfr`** (PR #133, approved by the manager as a plain bug fix): in a game of one
player its own traversal accumulates its average strategy, weighted by its own reach; games of
two or more players are unchanged to the bit. Its regression test is this spot rebuilt in
`search` (NashConv 0.199 of the pot before, 5.3e-5 after). The bank keeps reading the current
strategy where the hero decides alone: its references were made that way, and after the fix
the average and the current strategy are both within 0.1% of the pot of equilibrium there.

## The harvest

The lab's 16M file (`lbr6`'s lab files: `six-lean` at 100 big blinds, lab buckets, 16M
iterations; `runs/s0/lbr6.md`, "The lab files") stood in for Mark 3, which is not in this
container. It played five lineups of the training set's bots (ROADMAP 2.6: the arena's
`random`, `minraise`, `raise`, `mixed` and `tag`; no development or sealed opponent),
200,000 hands each, taking every seat in turn (seeds 101 to 105). Candidates: every turn or
river decision of the blueprint of the three classes:

- `all-in-read`: it faces a bet or raise its table blueprint read as all in (the pseudo-harmonic
  mapping put an off-menu size on all in);
- `off-tree`: it faces a bet off its tree, where it calls whatever it holds;
- `limp-read`: it is on its tree in a hand where a limp was read as the smallest open.

| Lineup | Seconds | Turn and river decisions | all-in-read | off-tree | limp-read | No reference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| tag, mixed, tag, mixed, random | 42 | 22,343 | 589 | 2,072 | 2,777 | 1,675 |
| mixed x 5 | 242 | 42,869 | 693 | 1,071 | 14,816 | 10,778 |
| tag, mixed, raise, tag, mixed | 19 | 11,153 | 96 | 4,032 | 186 | 953 |
| tag, mixed, minraise, tag, mixed | 39 | 20,453 | 957 | 6,888 | 453 | 893 |
| tag x 5 | 6 | 20,798 | 140 | 281 | 0 | 18 |

"No reference": candidates no reference here can solve (more than two players at the start of
the turn, more than three on the river). With `raise` or `minraise` in most seats nearly every
pot is all in before the flop, so those lineups have one each. The build's candidates are the
first 16 of each stratum (class, street, players) of each lineup in hand order, interleaved
lineup by lineup (`spot_bank/mix.py`): 588 in all; it solves at most 40 a stratum.

## The build

`bank build` takes each stratum's candidates in the file's order and solves them one at a time
(4 threads a solve) until the stratum has kept its quota or solved 40. The quotas asked for 50
spots, ROADMAP's "about 50": on two-player rivers 8 `all-in-read`, 8 `off-tree` and 4
`limp-read`; on two-player turns and on three-way rivers 6 `all-in-read`, 6 `off-tree` and 3
`limp-read`. Three runs (commands and logs in `spot_bank/builds.md`):

1. All nine strata: stopped in `limp-read` on the turn, its second candidate 90 minutes in
   (Coverage, below), after 39 solves.
2. Without `limp-read` on the turn: stopped in `limp-read` on three-way rivers, after its first
   candidate (763 seconds, marginal; Coverage), at 6,920 seconds.
3. Without either: 55 solves in 6,081 seconds, with one of the 4 cores busy with the menu
   analysis meanwhile. This is the bank: 44 spots, every quota met.

The runs are deterministic: run 2 gave run 1's 38 shared solves to the printed digit (teacher
error, drift, loss and verdict), run 3 gave run 2's 55, and the tests' re-solves come back with
values moved 0.0000% of the pot.

| Stratum | Quota | Candidates | Solved | Under the tolerance | Marginal | Kept | Seconds (all solves, longest) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `all-in-read`, river, 2 players | 8 | 80 | 8 | 0 | 0 | 8 | 290, 177 |
| `off-tree`, river, 2 players | 8 | 80 | 10 | 2 | 0 | 8 | 83, 38 |
| `limp-read`, river, 2 players | 4 | 64 | 4 | 0 | 0 | 4 | 200, 160 |
| `all-in-read`, turn, 2 players | 6 | 80 | 6 | 0 | 0 | 6 | 394, 237 |
| `off-tree`, turn, 2 players | 6 | 80 | 10 | 2 | 2 | 6 | 2,041, 1,084 |
| `all-in-read`, river, 3 players | 6 | 42 | 9 | 0 | 3 | 6 | 2,610, 432 |
| `off-tree`, river, 3 players | 6 | 65 | 8 | 2 | 0 | 6 | 462, 259 |

A river spot with two players is solved by the three-way solver when a third player was in at
the start of the river and folded on it (3 of the 20).

## What the bank holds

44 spots (`data/spot_bank/`, 6.7 MB): 20 `all-in-read`, 20 `off-tree`, 4 `limp-read`; 20 on
two-player rivers, 12 on two-player turns, 12 on three-way rivers. The recorded play loses from
0.75% to 56.3% of the pot (median 10.4%; 0.11 to 73.4 big blinds, median 6.3):

| Class, street, players | Spots | Pot, bb | Recorded loss, % of the pot (median) | In bb (median) | Largest teacher error | Largest drift |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `all-in-read`, river, 2 | 8 | 26 to 148 | 5.3 to 35.8 (14.9) | 4.6 to 23.2 (10.1) | 0.25% | 1.49% |
| `off-tree`, river, 2 | 8 | 21 to 275 | 0.8 to 19.0 (5.1) | 0.2 to 27.9 (3.5) | 0.006% | 0.32% |
| `limp-read`, river, 2 | 4 | 7 to 173 | 1.5 to 33.9 (12.5) | 0.1 to 58.7 (1.5) | 0.008% | 0.26% |
| `all-in-read`, turn, 2 | 6 | 41 to 144 | 3.4 to 51.1 (20.5) | 2.7 to 73.4 (15.7) | 0.020% | 0.11% |
| `off-tree`, turn, 2 | 6 | 30 to 182 | 0.8 to 29.1 (3.0) | 0.2 to 23.3 (2.7) | 0.039% | 0.15% |
| `all-in-read`, river, 3 | 6 | 11 to 186 | 13.3 to 56.3 (21.9) | 2.0 to 28.2 (6.9) | 0.29% | 7.86% |
| `off-tree`, river, 3 | 6 | 97 to 287 | 0.8 to 12.4 (2.7) | 1.4 to 16.9 (6.8) | 0.052% | 0.32% |

Every tolerance is 0.5% of the pot but two (three-way `all-in-read` rivers whose teacher error
is over 0.25%: 0.54% and 0.59%). A spot's drift can be large and the spot still clear of its
tolerance: the three-way `all-in-read` spot with a drift of 7.9% loses 56.3%. The references
leave out at most 0.5% of the hero's range by weight (hands under 1e-4 of a range's largest
weight are pruned), and their own play at the decision loses at most its NashConv (tests).

**Tests** (`cargo test --release -p bank`, in Rust CI; about 25 seconds of tests on these 4
cores): `bank.rs` checks every spot (replay, ranges, reference, the recorded loss clear of the
tolerance and drift, the index) and solves the quickest two-player river spot of each class
again; `keys.rs` and `values.rs` check the tool (above and the crate README). The slow test
(`--ignored`, nightly) solves again the quickest turn spot of each class and the quickest spot
of each class solved by the three-way solver: 100 seconds. Any other spot: `bank solve --spot`.

## Coverage: what the bank does not test

- **Before the turn**: there is no preflop solver and no flop reference here, so G4's other
  mistake (raises before the flop where B0 folds) and every preflop or flop decision are out.
- **Multiway turns**, and rivers of four or more: no reference good enough (ROADMAP S0.3,
  "where references are good").
- **`limp-read` on the turn and on three-way rivers**: left out of this build. Their
  candidates are limped pots with nearly full ranges on every side (on the turn 56 of the 64
  have both ranges over 1,000 hands; on three-way rivers nearly all have three), many of them
  small against the stacks. The reference's targets are shares of the pot, so such a solve
  has to settle values to a few thousandths of a big blind on a tree whose bets are
  stack-sized:
  - on the turn, the second candidate (a pot of 2.5 big blinds with 99 behind) ran 90 minutes
    on the 4 cores without ending, and the stratum (3 to keep, up to 40 tries) could have
    taken days. The first build was stopped there.
  - on three-way rivers, the first candidate (a pot of 17.2 big blinds, three ranges of 837
    to 1,081 hands) took 763 seconds to its last stage, 128M iterations, and its value drift
    was still 5.8% of the pot, so its recorded loss (6.8%) was marginal; the stratum's median
    pot is 7.4 big blinds with 99 behind. The second build was stopped there.
  The third build, without either, is the bank (below). The class is in the bank on the
  river with two players.
- **The lab file is not Mark 3**: its buckets are coarse, so its mistakes are partly the
  buckets'. The classes are the same mechanisms (the table blueprint's reading of off-menu
  sizes), so the bank's code and its tests carry over; its spots must come from Mark 3.
- **Opponents**: only the training set's bots. Spots from the development set would make the
  bank a tuning target; they stay out (ROADMAP 2.6).

## On Mark 3 (run 3 Dec 2026)

Run on Kevin's Mac on 3 Dec 2026 (`runs/s0/mac_mark3/RESULT.md`, section 3): 44 spots, every
stratum filled, 3,962 s for the build; Mark 3 is over its tolerance at 44 of 44 on its own bank
and on the lab bank. Step 2's replacement is done: `data/spot_bank/` holds Mark 3's 44 spots,
and the lab bank described above is at commit b69963b. The steps as written:

1. `bank harvest --agent MARK3/strategy.bps --tables K200 --load map --hands 200000 --seed S
   --bots LINEUP --out L.jsonl` for the five lineups above (seeds from S0's block of the seed
   registry, allocated first: `tools/seeds.py`). On the lab file a lineup took 6 to 242
   seconds; Mark 3's bucket lookups are slower (about 12% in LBR6) and its mapped rows may be
   cold: minutes a lineup, on Kevin's Mac or here.
2. `python docs/research/runs/s0/spot_bank/mix.py cand.jsonl 16 L1.jsonl ... L5.jsonl`, then
   `bank build --candidates cand.jsonl --quotas ... --tries 40 --threads 4 --out NEW` with the
   quotas of run 3, about 2 hours of this container at the lab file's solve times (run 3: 6,081
   seconds for 55 solves); Mark 3's ranges, and how many of its candidates come out marginal,
   can make it longer. The limped turn and three-way river strata stay out until there is a
   quicker reference for small limped pots (Coverage). NEW replaces `data/spot_bank/` (its
   README apart) and `cargo test --release -p bank` runs on it.
3. `bank check --agent blueprint:MARK3/strategy.bps --tables K200 --load map`: every spot over
   its tolerance (they were found with it); S1a's repaired R0 is then checked on the same bank,
   and its rows say which of G4's mistakes the repair fixed.

## Reproduce

```bash
cd engine
cargo test --release -p bank                      # the tests above (CI)
cargo test --release -p bank -- --ignored          # the slow re-solves (nightly)
# The lab's 16M file (runs/s0/lbr6.md, Reproduce)
cargo run --release -p blueprint --example six_max_lab -- train --out LAB16 --stages 16000000 --threads 3
cargo build --release -p bank --bin bank
# The harvest: five lineups, seeds 101 to 105 (spot_bank/harvest.log)
i=0
for bots in tag,mixed,tag,mixed,random mixed,mixed,mixed,mixed,mixed tag,mixed,raise,tag,mixed \
            tag,mixed,minraise,tag,mixed tag,tag,tag,tag,tag; do
  i=$((i+1))
  target/release/bank harvest --agent LAB16/strategy-16000000.bps --hands 200000 \
      --seed $((100+i)) --bots $bots --out L$i.jsonl
done
python3 ../docs/research/runs/s0/spot_bank/mix.py mixed.jsonl 16 L1.jsonl L2.jsonl L3.jsonl L4.jsonl L5.jsonl
# The build (run 3 above; the runs are deterministic)
target/release/bank build --candidates mixed.jsonl \
    --quotas all-in-read:r2=8,off-tree:r2=8,limp-read:r2=4,all-in-read:t2=6,off-tree:t2=6,all-in-read:r3=6,off-tree:r3=6 \
    --tries 40 --threads 4 --out NEW
# NEW's files replace data/spot_bank's (its README apart)
target/release/bank solve --spot ../data/spot_bank/SPOT.json   # any one spot's reference again
```
