# lbr6: local best response at a six-max table (S0.2)

LBR6 measures how far a No-Limit Hold'em table strategy can be beaten. It sits at a table of 2
to 6 players against the strategy, reads it, and takes what a simple greedy rule can take: at
each of its decisions it picks the action of highest value one step ahead, each opponent
answering as its own strategy does with every hand of its range. LBR6 is a legal way to play
that sees no hidden card, so what it wins is a lower bound on what a best response wins. The
method is Lisy and Bowling's local best response (arXiv 1612.07547; heads-up in `lbr`),
extended to a table as Phase 8b planned it (`docs/research/runs/phase8b/README.md`, 3.2, step
S6) and ROADMAP S0.2 asks (PR #118's `docs/research/ROADMAP.md`).

Status, 2 Dec 2026: built and tested, run on lab files only. The design, every test and the
speeds, with the projection for a reading of Mark 3, are in `docs/research/runs/s0/lbr6.md`.

## How it decides

- **Ranges.** One per opponent, over the 1,326 hands, starting uniform (less LBR6's cards).
  After each opponent action every hand's weight is multiplied by the chance the opponent's
  strategy plays that action with that hand (Bayes' rule, as `lbr`); the board removes hands.
- **Options.** Fold (0), check or call, then each bet of the street's grid, turned into a legal
  amount (moved up to the minimum raise or down to all in; equal amounts weighed once).
- **Answers.** After a bet the players still to act answer in turn: each folds with its
  strategy's fold chance averaged over its range, otherwise calls (a raise counts as a call,
  as in `lbr`), and a caller's range is narrowed to the hands that call. Every pattern of
  folds and calls is a branch (up to `2^k` with `k` players to answer). A branch ends when the
  round would close, when the next player may check (the hand is then checked down) or when
  everyone else has folded.
- **Values.** A branch is worth LBR6's expected chips from the pots (side pots and the rake as
  the rules engine forms them) against the ranges still in, less what it put in since the
  decision. Showdowns are exact on the turn and river and with one opponent on the flop; with
  more opponents on the flop every turn and river pair is counted (or a sample,
  `--flop-boards`); before the flop 300 boards are drawn.
- **Choice.** The best option if worth more than 0, else fold (check when free). Ties go to
  check or call, then the smaller bet.

**The approximation**, stated in every report: in a pot of three or more players, LBR6 takes the
opponents' answers to a bet, and their hands at a showdown, as independent given the public
actions; the cards their hands share are ignored (a folded hand's cards stay in the deck
too). Heads-up it is `lbr`'s rule exactly. The approximation touches only LBR6's choices, so
the bound stays a bound, possibly a looser one. Its size, measured against players who call
everything: LBR6's values come out 1 to 4.5% above what it gets with 3 to 6 players
(`tests/arena.rs`).

## Settings

| Name | Before the flop | Flop, turn, river |
| --- | --- | --- |
| `fcpa6` (default) | plays the strategy given with `--play` (Phase 8b: Mark 3) | fold, check or call, pot, all in |
| `wide-t` (LBR6-wide-T; also `wide`) | local: limps (its call), opens to 2, 3.5 and 5 bb, min-raise, 0.2, 0.5, 1, 1.1 and 2 pots, all in | min-raise, 0.2, 0.5, 1, 1.1 and 2 pots, all in |
| `wide-h` (LBR6-wide-H) | local: opens to 2.2, 4 and 6 bb, 0.35, 0.8, 1, 1.4 and 3 pots, all in | 0.35, 0.8, 1, 1.4 and 3 pots, all in |
| `fcpa-all`, `fcpa-flop`, `fcpa-river` | fcpa local, or check or call until the flop or the river | fcpa local |
| `fc-all` | fold, check or call | fold, check or call |

The two wide grids share only pot and all in (ROADMAP 2.6: wide-T is for training and screens,
wide-H is held back for gates). **Never run `wide-h` before a gate**: nothing in this crate runs
it, its test only checks the grid, and the command line warns.

## A6: all-hands averaging

With `--a6 on` (the default) each LBR6 showdown is also scored the paper's way (IDEAS.md A6): for
each opponent still in, LBR6's result is averaged over every hand that opponent could have held,
each weighted by its strategy's chance of playing the hand's actions with it, every other card
as it was dealt; the figure is the mean over those opponents. There is no approximation here and
no bias (the weights are the exact chance of the opponent's hand given everything else), so the
report prints A6 beside the arena's all-in equity figure and their paired difference, which
should be 0 within its SE. On lab files A6 cut the SE by 20 to 28% with fcpa6 and by 34% with
wide-t: 36 to 57% fewer hands for the same SE. A6 needs the strategy the opponent really
plays by, which is the one LBR6 is given.

## Any agent

LBR6 reads anything that implements `lbr::Strategy`:

- **Table blueprints**: `blueprint:FILE`, Phase 8's real files with their bucket tables (Mark 3:
  `--load map` memory-maps it, A4), or a lab file with its `lab.json` (`lab.rs`).
  `blueprint:FILE?read=never-all-in` (or `last-node`, or both joined by `+`) plays it with
  those play-time rules (`blueprint::ReadRules`, ROADMAP 4.1 items 2a and 2b), as
  `tools/battery.py` passes them on. The arena's own name for a file works too
  (`blueprint:FILE?tables=DIR&read=RULES&map=1`): then two files with different card groups can
  meet, one as `--against` and one as `--play`.
- **Only the play before the flop**, for `--play` with settings like fcpa6: a file made by
  `blueprint post-process --how before-the-flop` gives the same result to the last bit, without the 5.9 GB and
  without the card tables. It is refused everywhere else, and it stops if something asks it after the flop
  (`tests/play_before_the_flop.rs`).
- **Any arena agent** through its agent interface alone (`AgentStrategy`): the public state is
  rebuilt with each hand of the range in the agent's seat and the agent is asked for its chances
  (`chances_at`) or, failing that, its action (`act`, taken as a pure strategy). `agent:tag`,
  `agent:mixed` and the arena's other bots run this way. **B0** is an arena agent in Python
  (`tools/b0_arena.py`): the same adapter reads it once the bindings hand it over, but every
  question costs up to 1,326 calls of 22 to 70 ms, 30 to 90 s, so a full reading needs a cache
  or B0 in Rust first (not built).
- **Search agents** through their own `Strategy` implementation, as `search`'s heads-up agent
  has one. Mark 4's six-max searcher (Phase 8b) is read this way by `search lbr6`, the same
  command in the search crate (`src/cli.rs`, `cli::main_with` with an `OpponentHook`, since
  this crate can't depend on the search crate): `--against search6:FILE[?OPTIONS]` and
  `--play search6:...` (the options in `engine/crates/search/README.md`, "Mark 4 by name").
  Each of its decisions in a pot of two is a solve, so a reading of it costs what its
  decisions cost. `search lbr6` also reads the table blueprint with the preflop search of
  pots of two on (`search::table_preflop`): `--against pfsearch:FILE[?OPTIONS]`, the
  options as the Python bindings read them (`tables=`, `read=`, `map=`), its counts added
  as `pfsearch`. The hook is asked with an `Ask` (the spec, the tables, the load, the
  lineup, the settings, the rotation): once a place when every place has its own spec (an
  agent that depends on where it sits, as L3's X does, which takes its opponents' ids from
  the place), and once with no place when one spec plays every place. An `Opponent` may bring
  its own arena seat (`Opponent::seat`, a `SeatMaker`): the match then seats that agent at
  its place instead of seating the strategy (X learns at the end of each hand there; the
  local readings still read its `Strategy`). `Opponent::new` is one without.
- The chumps and the overfolder: `fold`, `call`, `jam`, `min-raise`, `call-or-raise`, `random`,
  `overfold:FOLD[:THRESHOLD]`.

## Use

```bash
cd engine
cargo test --release -p lbr6
cargo run --release -p lbr6 --bin lbr6 -- --against blueprint:DIR/strategy-16000000.bps \
    --settings fcpa6 --deals 8000 --seed 2 --out report.json
cargo run --release -p lbr6 --example speed -- --file DIR/strategy-16000000.bps \
    --settings fcpa6,wide-t --cost real --deals 2000
```

The standard battery (`tools/battery.py`) runs this program as its LBR6 slot: fcpa6 by default,
`--lbr6 wide-t` as an option, and wide-H only with `--gate` naming a gate registered beforehand
in the seed registry (`docs/research/seeds.json`); it refuses wide-H otherwise.

The tests take about 30 s with the build. A match is the arena's duplicate play: every deal
once from every seat with the lineup rotated, all-in equity, bb/100 with the SE over deals
(`--deals`, `--seed`, `--threads`, `--rake`, `--stack-bb`). The same run gives the same result
on any number of threads. `--rotation R` plays only rotation R of that match, every deal in
order on one thread (`arena::MatchConfig::fixed_rotation`; refused with `--threads` above 1 or
R not below the players): one stream, for an opponent that learns from hand to hand. The
report then has `rotation`. Opponents are given by place clockwise from LBR6, one for every
place or one each. The report (JSON with `--out`) has the real chips, all-in equity (the main
figure), A6, LBR6 by seat and by players who saw the flop, illegal actions (LBR6's are always
0), local decisions by street and by opponents in, and hands a second per thread. Its
`stats.by_size` counts the local decisions by street and the bet taken, each with the sum of
its value and of what it added over the best of fcpa's options there (fold, check or call, pot,
all in), in chips: where LBR6-wide's extra sizes find what fcpa doesn't (ROADMAP S0.3's menu
error, `bank::menu`).
`--deal-rows` saves every deal's figures as CSV.

`--by-line on` (off by default; the report is unchanged without it) adds `by_line`: LBR6's
winnings split by the preflop line of the hand it played (`src/lines.rs`): no flop, sb-limped
(only the small blind completed and the big blind checked), limped (someone other than the
small blind called the big blind and nobody raised), limp-raised (a limp, then a raise) and
raised (raised with no limp before it). Each line's contribution is in bb/100 over all hands,
with its SE over deals, so the lines add up to the total; the same by players at the flop and
by LBR6's seat. `--line-rows FILE` (implies `--by-line on`) saves one CSV row a hand LBR6
played (deal, replay, position, line, players at the flop, all-in equity, A6). Added for the
Route L limped-pot diagnosis (`docs/research/runs/s1b/blueprint2/route_l/diagnosis/`).
`--decision-rows FILE` (off by default; every other output is unchanged with it on) saves one CSV
row a local decision of LBR6's: its street, opponents in, the hand's line and players at the
flop, the values of the action taken, of check or call and of the best option, the chips LBR6 had
in at the decision, and what the decision realized (the final net plus those chips, in real chips
and in all-in equity). The mean of realized minus expected shows where the one-step model (the
checkdown, a raise taken as a call, independent ranges) is off (`src/decisions.rs`; added for the
limp review, `docs/research/runs/s1b/limp_review/lbr6_power/`).
`examples/preflop_lines.rs` plays a blueprint against itself (no LBR6) and counts how often each
seat limps or raises first in or behind limpers, and how often each line reaches a flop of 2 to
6 players: the strategy's own preflop lines, for the same diagnosis.

A long run can be played in shards: `--first-deal K --deals N` plays deals K to K + N - 1 of the
seed's run, each the deal the whole run plays there, and its deal rows carry the deals' own
numbers, so the shards' rows put end to end are the whole run's (`tests/arena.rs`). The report
says where a shard starts (`first_deal`, left out at 0). `tools/shards.py lbr6` checks the
shards hold every deal once and recomputes the report's figures from their rows (with
`--minus`, another arm's on the same deals, deal by deal).

## Tests

| Test | What it checks |
| --- | --- |
| `tests/exact.rs` (6) | Every option's value equals brute force through the rules engine to 1e-9 of the stacks, where LBR6's local choice is the true best response (opponents who only fold or call, ranges that share no card): heads-up, 3 players with side pots and ties, 4 facing a bet, 5 first to act, turns checked down |
| `tests/heads_up.rs` (2) | Heads-up LBR6 equals `lbr` to 1e-9 (values, actions, ranges), 300 hands each, deep stacks and short stacks with a rake |
| `tests/hidden.rs` | Other hidden cards and other future boards change no decision, value or range, bit for bit. LBR6 as an arena agent is also in S0-min 1's shared test, `search/tests/hidden_info.rs` |
| `tests/arena.rs` (10) | Always fold: exactly +125 (6 players), +100 (3), +75 (2), wide-T too. Always call heads-up: A6 pays what LBR6's values promised to 0.01 bb/100; 3 to 6 players: within 6% plus 3 SE (the approximation). Checking down against always call: exactly 0, never folding a free check. An overfolder: exactly +500; a 60% overfolder: what the values promised within 3 SE. Threads 1 against 4: identical deal by deal. A6 against all-in equity: no bias. Arena agents through their interface: always fold +125 exactly; `tag` and `mixed` legal, A6 agrees. LBR6-wide-H only described |
| `src/lines.rs` (7) | The preflop line of a hand: every kind, the small blind completing, a limp then a raise, the big blind's check not a limp, cells adding up by line, by players and by seat |
| `tests/by_line.rs` (2) | `--by-line` off by default: the report and deal rows the same as before, no `by_line` key. On: the lines, players and seats add up to the total (all-in equity and A6), seats match `by_seat`, one row a hand, no flop exactly when no players at the flop |
| `tests/decision_rows.rs` (3) | `--decision-rows` off by default; on, the report, deal rows and line rows the same; one row a local decision, by street, in order, a fold realizing exactly 0; heads-up on the river against always-call (where the model is exact) realized minus expected within 4 SE of 0 over 20,000 deals |
| `src/showdown.rs` (2) | Multiway showdown sums against a direct comparison |
| `search/tests/seat6.rs` (with built tables) | `search lbr6` plays LBR6 against `search6:` on a small table file, its name in the report; against L3's X, frozen (one instance a place, S's deal rows) and learning (`--rotation`, its report under `l3`) |

## To do

- **Add `stats.by_size`'s sums in a fixed order.** Each local decision adds its `value` and
  `over_fcpa` to its bet size's sums under one lock (`src/agent.rs`), in the order the threads get
  the lock. With more than one thread, the same run gives these two float sums a few units in the
  last place apart from one run to the next (at most 5.7e-15 relative in S1b's dry run,
  `docs/research/runs/s1b/b_lab/cloud/CLOUD.md`, "Dry run"). Every other figure, the counts and
  the deal rows are the same bit for bit. The cloud job's digest leaves the two sums out for this
  reason (`ORDER` in `tools/s1b_b/job.py`; the manager's decision, 4 Dec 2026). The fix: keep each
  deal's by-size sums with the deal and add them in deal order when the report is made, as the
  figures are, then test that 1 and 4 threads give the same report bit for bit (as
  `tests/arena.rs` does for the deal rows). Once it lands, the digest can cover the two sums
  again.
