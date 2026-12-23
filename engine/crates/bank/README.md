# bank: the spot bank (ROADMAP S0.3, S0-min item 4)

The spot bank holds decisions where our agents are known to go wrong. Each spot has a
reference solve (every action's value for every hand of the player to act) and an EV-loss
tolerance. Any agent can be scored on every spot, and a version passes when no spot's EV loss
is over its tolerance: a tolerance on EV loss, never exact actions (ROADMAP S0.3). The bank is
in `data/spot_bank/`, one JSON file a spot. `docs/research/runs/s0/spot_bank.md` has how it
was built, what it holds and every measurement below.

Status, 3 Dec 2026: built on a lab stand-in for Mark 3 (the lab's 16M file, `lbr6`'s lab
files), against the training set's bots; `data/spot_bank/` now holds Mark 3's own bank, harvested
and built the same way on Kevin's Mac (`spot_bank.md`, "On Mark 3";
`runs/s0/mac_mark3/RESULT.md`, section 3).

## What a spot is

- **The hand up to the decision**: the table (stacks, blinds, button), every action, the
  board, the seat to act (the hero), and where it was found (agent, bots, seed, hand).
- **The ranges** of every seat still in the hand at the decision, over the 1,326 hands: the
  chance each seat's strategy (the agent's or a bot's) took every action it took with that
  hand (Bayes' rule from a uniform start), scaled to a top of 1. The bots' strategies are
  known exactly, so the ranges are exact.
- **The class**, one of G4's mistakes (Phase 8's diagnosis):
  - `all-in-read`: the agent faces a bet or raise its table blueprint read as all in (the
    pseudo-harmonic mapping put an off-menu size on all in);
  - `off-tree`: the agent faces a bet off its tree, where the blueprint checks or calls;
  - `limp-read`: a limp before the flop was read as the smallest open.
  G4's other mistake (raises before the flop where B0 folds) has no reference yet: there is
  no preflop solver.
- **The recorded play**: what the agent played with every hand there.
- **The reference** (below), with its teacher error, tolerance and value drift.

## The reference solve

- **Two players on the turn or river** (both in the hand when the street began): `subgame`,
  exact CFR on the street tree of `search::street`, from the start of the street, with the
  street's actions before the decision frozen as played and the decision-time ranges.
  Menus: river `0.25,0.33,0.5,0.66,0.75,1,1.5,2,a/0.5,0.75,1,a/0.75,a/a`; turn
  `0.33,0.66,1,1.5,a/0.75,a/a`, then the river `0.33,0.66,1,a/0.75,a/a`.
- **Three players on the river** (or two after a third folded on the river): the multiway
  solver (`search::multi`, Linear MCCFR, exact hands), from the decision, R1's river menu
  `0.33,0.66,1,a/0.75,a/a`, with the exact NashConv of `multi::exact`.
- **At the decision** the hero may also raise 0.33, 0.5, 0.75, 1, 1.5 and 2 times the pot
  after calling, and go all in, so that most sizes an agent plays are close to one the reference
  values. A raise further from every size than `search::street`'s tolerance is valued at the
  nearest and counted as `mapped`.
- **Teacher error** = the NashConv over the pot at the decision. **Tolerance** =
  max(0.5% of the pot, 2 x teacher error) (ROADMAP S0.3).
- **Value drift.** The NashConv bounds what a best response gains. It does not bound the
  value of an action the range never plays, and a mistake is mostly such an action, so
  the bank measures its own error bar. Each solve runs in stages, and the value drift is
  the chance-weighted mean, over the hero's hands, of the largest change in one of the hand's
  action values between the last two stages, as a share of the pot. Any play's EV loss
  differs by at most twice the drift between the two. A solve stops at the first stage past
  its NashConv target where twice the drift is under 0.1% of the pot, or at its last stage:
  - two players: exploitability twice the target, the target, then halved up to 4 times
    (targets 5e-5 of the pot on the river, 1e-3 on the turn; at most 20,000 iterations);
  - three players: 4M, 8M, 16M, 32M, 64M, 128M iterations (NashConv target 0.4% of the
    pot).
  On the answer keys a solve's distance from one 25 times closer to equilibrium was always
  under twice its drift (`tests/keys.rs`).

## EV loss

For each of the reference's hands, the best action's value less the value of the play,
weighted by the hand's chance at the decision: in big blinds and as a share of the pot. The
play is either the recorded one or any agent's (`lbr::Strategy`), asked hand by hand on a
state with the hand dealt to the hero and the real board. A spot's verdict is "over" when the
loss is over the tolerance, and "marginal" when the loss is within twice the drift of the
tolerance.

## The menu error (S0-min item 5)

`bank::menu` measures what the blueprint's bet menu costs at its own turn and river decisions
(ROADMAP S0.3, "bet menu"). The harvest's `--sample N` keeps one in N of the blueprint's other
decisions on its tree (class `on-tree`, not a mistake) with the real actions of its menu there;
the reference values those actions as themselves besides the rich decision sizes above. For each
hand, the menu error is its best value less its best value on the menu, weighted by its chance:
what the hero would gain at that decision, against the reference's play everywhere else, if its
menu had the reference's sizes. Heads-up it is at most the equilibrium loss of dropping those
sizes there, and more than training would deliver with them (ROADMAP section 9, (c)(i)); its
error bar is twice the value drift. Each hand's gap is credited to the size it would take
instead. With `--sample` the harvest also tallies every bot action before the turn against
the blueprint's menu (`--tally`): the share off it (further than the reading's tolerance from
every menu size) and how far, by kind and size. `docs/research/runs/s0/menu_error.md` has the
lab stand-in's results and the steps for Mark 3.

**Shards** (`bank::sample`). `--shard K/N` runs shard K of N of the same sample: in each
stratum it takes the places `i < per` with `i % N == K` of the seed's order, and doesn't replace
a spot whose solve fails. The merge: the shards' `--out` files in one file (and their `--solved`
files in another), then the same command without `--shard` on them. It counts what the shards
solved and solves only what takes a failed spot's place, so the result is the unsharded run's,
to the bit but for the solves' seconds (`tests/sample.rs`). Strata are independent, so a stratum
can also run on its own (`--per t2=100`). `--list FILE` writes the sample's spots in order (each
with its stratum, place and the hands of each range) and solves nothing: with `N` equal to a
stratum's `per`, shard `K` is the spot at place `K`, so a driver can start the largest first.

## The card-bucket error (candidate (d)(i))

`bank::bucket` reads the same solved spots for what the blueprint's card abstraction costs at
the decision: the hero's hands grouped by their bucket on the decision's board (the
blueprint's own tables), each bucket held to one action of the menu, against each hand free:

    bucket error = sum_h p_h max_menu q_h  -  sum_buckets max_menu (sum_{h in bucket} p_h q_h)

The menu error's reading (against the reference's play everywhere else; heads-up at most the
equilibrium loss of tying the hands at this decision alone; the error bar twice the value
drift), over the menu's actions only, so the two don't overlap. One decision of one player: the
abstraction's whole cost is more. It comes with a check: on its tree the blueprint plays all
hands of a bucket alike, so the recorded play must agree inside every bucket of the tables
given, or they aren't the blueprint's (`bank buckets` then exits with 1). On the lab file's
dry-run spots with its k10 tables: 28 buckets checked, none unlike.

## The three abstraction errors (S0.3, S0-later)

`bank::errors` measures each of the blueprint's abstractions as an EV loss at a spot, as
ROADMAP S0.3 defines them, holding everything else fixed: a **student** solve that changes one
abstraction from the reference (same start, ranges, solver, settings and iteration count `N`),
its play at the decision scored against the reference's values at `N / 2` and `N`
(`docs/research/runs/s0/s0_3/PREREG.md`, section 7):

- `bucket`: each player's hands tied by their bucket in the current round (k200's tables) at
  every decision of the street; two players through `subgame::Ties` (tied hands share regrets
  and predictions, a range-weighted mean), three on the river through the multiway solver's
  bucket keys. Later rounds exact.
- `menu`: the street (and the river after a turn) solved with the blueprint's menu
  (`six-lean`) at every decision, exact hands.
- `translation`, facing a bet off the menu: the hand solved again with the bet replaced by each
  menu size the blueprint reads it as, the answer moved to the real bet (all in as all in,
  a raise by its share of the pot after calling), mixed by each rule's reading: Mark 3's
  (`mark3`) and Route L's (`route-l`, `never-all-in+near-all-in`).

The reference is the bank's with the menu's sizes added at the decision
(`reference::solve_with`). Each spot also gets its stratum (street, players, pot type, on or
off the menu: `errors::Attributes`), its floor (the larger of the teacher error and twice the
value drift: a loss under it is not resolved) and the decision-local bounds. `harvest
--uniform N --strata FILE` draws the candidates (one in N of all late decisions) and counts every
decision by stratum; `errors --summary` gives each error by stratum, in bb/100 with the counts,
and the paired differences between them.

## The command line

```bash
cargo build --release -p bank --bin bank
# Candidates: the agent plays the bots, every turn or river decision of the three classes
target/release/bank harvest --agent LAB16/strategy-16000000.bps --hands 20000 --seed 1 \
    --bots tag,mixed,tag,mixed,random --out cand.jsonl
# The bank: solve candidates stratum by stratum, keep those where the recorded play is a
# mistake clear of the tolerance
target/release/bank build --candidates cand.jsonl \
    --quotas all-in-read:r2=8,all-in-read:t2=6,all-in-read:r3=6 --threads 4 \
    --out ../data/spot_bank
target/release/bank solve --spot ../data/spot_bank/SPOT.json   # one reference, printed
# Score an agent on every spot (lbr6's names: blueprint:FILE, agent:tag, call, ...)
target/release/bank check --agent blueprint:LAB16/strategy-16000000.bps
# The menu error: sample on-tree decisions, solve some of each kind, summarize
target/release/bank harvest --agent LAB16/strategy-16000000.bps --hands 200000 --seed 11 \
    --sample 20 --classes on-tree --tally tally.json --out ontree.jsonl
target/release/bank menu --candidates ontree.jsonl --per t2=40,r2=40,r3=40 --threads 4 \
    --out menu.jsonl
target/release/bank menu --summary menu.jsonl
# The same sample in three shards (any number of processes or machines), then merged
for k in 0 1 2; do target/release/bank menu --candidates ontree.jsonl --per t2=40,r2=40,r3=40 \
    --shard $k/3 --out m$k.jsonl --solved s$k.jsonl & done; wait
cat m0.jsonl m1.jsonl m2.jsonl > menu.jsonl && cat s0.jsonl s1.jsonl s2.jsonl > solved.jsonl
target/release/bank menu --candidates ontree.jsonl --per t2=40,r2=40,r3=40 --out menu.jsonl \
    --solved solved.jsonl
# The card-bucket error at the same spots (menu's --solved file), the blueprint's tables
target/release/bank buckets --solved solved.jsonl --tables K200 --out buckets.jsonl
# The three abstraction errors (S0.3): a uniform harvest with its strata, a stratified sample
target/release/bank harvest --agent LAB16/strategy-16000000.bps --hands 200000 --seed 1 \
    --uniform 10 --strata L1.strata.json --out L1.jsonl
target/release/bank errors --candidates L1.jsonl --per r2-raised-on=20,r2-raised-off=20 \
    --tables K200 --threads 4 --out errors.jsonl --solved solved.jsonl
target/release/bank errors --summary errors.jsonl --strata L1.strata.json --json summary.json
```

`harvest` takes a lab file (with its `lab.json`) or a real blueprint (with `--tables`). Its
bots must be the training set's (ROADMAP 2.6: `random`, `minraise`, `raise`, `mixed`, `tag`).
`check` exits with 1 when a spot is over its tolerance.

## Tests

`cargo test --release -p bank`:

- `tests/values.rs`: the values against brute force on small spots (two players facing an
  all in on the river and on the turn, three on the river), an agent scored hand by hand,
  raises read onto the reference.
- `tests/keys.rs`: the EV-loss tool's checks on the 30 river answer keys (ROADMAP S0.3):
  TexasSolver's answers lose under the reference's NashConv plus 0.2% of the pot; on 20
  planted mistakes the loss measured with the bank's solve is within 10% of the exact loss
  (and within twice the drift); the arithmetic matches a walk of the whole tree to 1e-9.
- `tests/menu.rs`: the menu error on a river spot: a menu size no decision size is near is
  valued as itself, the error and its credit match the values worked out by hand, and a menu
  with every action of the reference costs nothing.
- `tests/sample.rs`: the sample's shards: with a stand-in solve (failures in every stratum,
  a stratum short of candidates, 1 to 60 shards) the shards are disjoint, take only spots the
  sample takes, solve nothing more when started again, and merged by the run without a shard
  are the unsharded sample, the merge solving nothing when no spot failed; through the `bank`
  command on solved river spots with one that fails, three shards merged give the unsharded
  run's results and solved spots to the bit (the seconds apart), the merge solving one spot in
  the failed one's place; `--list` writes the sample's first places, the failing spot among
  them, and is refused with `--shard`.
- `tests/bucket.rs`: the card-bucket error on a river spot: each hand in a bucket of its own
  costs nothing, one bucket and seven buckets cost what the values say (worked out by hand),
  only the menu's actions count, and the check on the recorded play finds coarser tables than
  the play was made with (not finer ones, nor a difference under its tolerance).
- `tests/errors.rs`: the abstraction errors on small river spots: a bet read between the menu
  sizes around it with the pseudo-harmonic chances, on and off the menu by the tolerance, the
  two rules apart on a large bet and a committing one, an answer moved to the real bet by its
  share of the pot; a student that ties nothing is the reference (same iterations, same loss);
  facing an all-in, two-player and three-way, the tied student's loss is the decision-local
  bound and the menu student is the reference; an off-menu bet's translation mixes its two
  sizes' losses by each rule's reading. `subgame`'s `tests/ties.rs` checks the ties themselves.
- `tests/bank.rs`: every stored spot replays with consistent ranges and reference, the
  recorded play is over the tolerance plus twice the drift, an agent that calls is scored as
  the recorded play on off-tree spots, and the quickest two-player river spot of each class
  solves again to its values (within twice the stored drift); the slow test (`--ignored`) solves
  the quickest turn and three-way spot of each class again. Any other spot: `bank solve`.
