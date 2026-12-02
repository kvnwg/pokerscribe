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
   XX% of the pot under its bound.
2. **Planted mistakes**: on the first 20 keys that aren't trivial, the quarter of the hands with
   the most at stake play their worst action. The loss measured against the bank's reference is
   within 10% of the exact loss (against a solve 25 times closer to equilibrium) on all 20, the
   largest relative miss XX (rXX), and within twice the reference's value drift; the arithmetic
   matches a walk of the whole tree to 1e-9 of the pot.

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

XX

## What the bank holds

XX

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

## On Mark 3 (written, not run)

Mark 3's 1,024M file is not in this container; the pilot that needs it waits for Kevin (download
or cloud). With it:

1. `bank harvest --agent MARK3/strategy.bps --tables K200 --load map --hands 200000 --seed S
   --bots LINEUP --out L.jsonl` for the five lineups above (seeds from S0's block of the seed
   registry, allocated first: `tools/seeds.py`). On the lab file a lineup took 6 to 242
   seconds; Mark 3's bucket lookups are slower (about 12% in LBR6) and its mapped rows may be
   cold: minutes a lineup, on Kevin's Mac or here.
2. `python docs/research/runs/s0/spot_bank/mix.py cand.jsonl 16 L1.jsonl ... L5.jsonl`, then
   `bank build --candidates cand.jsonl --quotas ... --tries 40 --threads 4 --out NEW` with the
   quotas above, about XX hours of this container. NEW replaces `data/spot_bank/` (its README
   apart) and `cargo test --release -p bank` runs on it.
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
