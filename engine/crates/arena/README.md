# arena: the match arena

Plays poker agents against each other at No-Limit Hold'em, from heads-up to six-max, and
reports who won in bb/100 with a standard error (SE). It is the tool behind the rule "a new
version replaces the last one only if it beats it by 2.5 SE", so behind the gates of Phases
6, 7 and 8. The rules come from the `nlhe` crate and the showdowns from `eval`.

Status, 28 Nov 2026: built and tested on simple bots; B0 plays in it from Python
(`tools/b0_arena.py`, through `engine/crates/py`), and so do the blueprint and the search
agent. Every match is also scored with AIVAT ("AIVAT" below), which needs fewer hands for the
same standard error; it is reported next to the main figure, not used to judge anything yet.
Nothing in the app uses the arena.

| Asked for | Result |
| --- | --- |
| Identical agents give 0 within the SE | Pass. tag against tag heads-up over 4 million hands: +0.00 and +0.02 bb/100 on two seeds, SE 0.03. tag against 5 tags over 1.8 million hands: -0.04 and +0.06, SE 0.04. random against random gives the same picture. The largest gap in the eight runs is 1.5 SE. |
| A clearly better bot beats a clearly worse one | Pass. tag beats call by 222 bb/100 heads-up (SE 1.4) and by 659 against five of them (SE 6.2). tag beats random by 73 (SE 1.5). |
| Duplicate plus all-in equity gives a clearly smaller SE than plain play over the same number of hands | Pass for close agents, the case the 2.5 SE rule is about: 2.0 times smaller heads-up and at six-max (tag-loose against tag), as good as 4 times the hands. For agents that differ a lot it is 1.1 to 1.5 times smaller, and in one six-max case duplicate makes it larger. See "Standard errors". |
| The same seed gives the same result | Pass: the same to the last bit, on any number of threads. |
| AIVAT (28 Nov 2026) has no bias and narrows the SE | Pass on the checks pre-registered in `docs/research/experiments.md`: identical agents give 0 within 1.2 SE, and over 1,000,000 deals AIVAT agrees with the main figure deal by deal within 1.4 SE. Its SE is 0.61 to 0.64 of the main figure's on blueprint against blueprint at 20bb, as good as 2.5 to 2.7 times the hands. See "AIVAT". |

## Use

```bash
cd engine
```

```bash
cargo build --release -p arena
```

```bash
./target/release/arena --agents tag,tag-loose --deals 200000 --out match.json
```

```
2 players [tag-loose tag], blinds 50/100, stacks 10000, seed 1
200000 deals x 2 = 400000 hands, duplicate, scored as all-in equity (at most 10000 boards) (695 hands adjusted)
agent          seats     bb/100       SE       z   plain SE   illegal
tag                1     -10.79     0.45   -24.1       0.84         0
  AIVAT                  -10.88     0.40   -26.9   SE x 0.901, minus the above -0.09 +- 0.10
  BTN/SB                  -9.94     0.99
  BB                     -11.64     1.06
tag-loose          1     +10.79     0.45   +24.1       0.84         0
  AIVAT                  +10.88     0.40   +26.9   SE x 0.901, minus the above +0.09 +- 0.10
  BTN/SB                 +11.64     1.06
  BB                      +9.94     0.99
AIVAT (check-down values, bets valued as minimum-defense or by the known answers, 2000 boards before the flop); decisions corrected: tag 0 of 334628, tag-loose 0 of 298327
2.39 s, 167199 hands/s on 4 threads
```

`z` is the win rate in standard errors, the number the 2.5 rule looks at. `plain SE` is what
plain play would have given over the same number of hands. The `AIVAT` lines are the same
hands scored with AIVAT (see "AIVAT"; `--no-aivat` leaves them out, and the match then runs
at about 2,900,000 hands a second here).

| Option | Meaning | Default |
| --- | --- | --- |
| `--agents A,B` | Agents by name: `fold call raise minraise jam random tag tag-loose mixed mixed-loose`. | |
| `--players N` | Table size, 2 to 6. The second agent sits in each seat in turn, the first in all the others. | 2 |
| `--lineup I,J,...` | The agent (0 for the first) at each place of the table, for any other mix. | |
| `--deals N` | Deals. With duplicate play each is played once per rotation of the lineup. | 10000 |
| `--seed N` | The match seed. | 1 |
| `--first-deal K` | Play deals K to K + `--deals` - 1 of the seed's match: a shard of a longer match (see Rows). | 0 |
| `--plain` | No duplicate play: each deal once, the lineup moving one seat a deal. | duplicate |
| `--no-equity` | Score the real chips when players are all in before the river. | equity |
| `--max-runouts N` | Average the all-in equity over at most N boards. | 10000 |
| `--exact-equity` | Average over every board, also before the flop (10 to 15 ms a hand). | |
| `--shared-randomness` | A seat gets the same random numbers in every replay of a deal. | off |
| `--stack-bb N`, `--blinds SB/BB`, `--ante N` | Stacks in big blinds, blinds and ante in chips. | 100, 50/100, 0 |
| `--stacks KIND` | Each seat's stack, in big blinds: `equal` (`--stack-bb`), `seats:A,B,...` (one per seat, the button first), `drawn:A,B,...` (drawn per deal, the same in every replay), `uneven` or `tourney` (the simulator's bot stacks, drawn). See "Rake and per-seat stacks". | `equal` |
| `--rake PCT,CAP[,nfnd]` | The house takes PCT percent of each pot, at most CAP big blinds (`none` for no cap); with `nfnd` only from hands that see a flop. `5,3,nfnd` is the registered K1. | none |
| `--threads N` | Worker threads. | every core |
| `--out FILE` | Save the report as JSON. | |
| `--no-aivat` | Don't score with AIVAT as well. | AIVAT on |
| `--aivat-facing NAME` | How AIVAT values a bet still to be answered: `minimum-defense`, `called` or `taken-back` (see "AIVAT"). | `minimum-defense` |
| `--aivat-boards N` | Boards AIVAT draws for its values before the flop. | 2000 |
| `--rows FILE`, `--rows-agent I` | Also save every hand of agent I (a row each: real chips, main score, AIVAT and AIVAT's corrections by kind) for `tools/variance.py`; see "Rows". | agent 1 |

Exit code 0: played. 1: the match settings are wrong or the file can't be written. 2: the
command line is wrong.

From Rust:

```rust
use arena::{bots, run_match, Agent, MatchConfig};

let agents = [bots::builtin("tag").unwrap(), Agent::of("mine", MyPlayer::new())];

// Heads-up: every deal twice, seats swapped.
let report = run_match(&MatchConfig::heads_up(200_000, 1), &agents)?;

// Six-max, agent 1 against five of agent 0: every deal six times, agent 1 in each seat in turn.
let report = run_match(&MatchConfig::one_against_the_rest(6, 100_000, 1), &agents)?;

// Any mix: the agent at each place of the table.
let report = run_match(&MatchConfig::new(&[0, 1, 0, 1, 0, 1], 100_000, 1), &agents)?;

let mine = report.result("mine").unwrap();
println!("{:+.2} bb/100, SE {:.2}, z {:?}", mine.bb_per_100, mine.se.unwrap(), mine.z());
report.save("match.json".as_ref())?;
```

## Players

An agent implements one method:

```rust
pub trait Player: Send {
    /// The action for the seat `view.seat()`, which is to act.
    fn act(&mut self, view: &View<'_>) -> Action;

    fn begin_hand(&mut self, _view: &View<'_>) {}   // optional
    fn end_hand(&mut self, _view: &View<'_>) {}     // optional

    // Optional, for AIVAT: the chances the last action was drawn with, and the chances
    // this player would play with at any view.
    fn probabilities(&self) -> Option<&[(Action, f64)]> { None }
    fn chances_at(&self, _view: &View<'_>, _out: &mut Vec<(Action, f64)>) -> bool { false }
}
```

`Action` is nlhe's: `Fold`, `Check`, `Call`, `RaiseTo(total bet of the street)`. A closure
`|view: &View<'_>| ...` is a player too.

A `View` is what that seat may see, and nothing else:

| | |
| --- | --- |
| Its cards | `hole()` |
| The board | `board()`, `street()` |
| The action history | `history()`: every action with its street, seat and chips |
| The stacks | `stacks()` (chips behind), `starting_stacks()`, `bets()` (this street), `committed()` (whole hand), `pot()`, `max_bet()`, `to_call()` |
| The table | `seat()`, `num_players()`, `button()`, `small_blind_seat()`, `big_blind_seat()`, `small_blind()`, `big_blind()`, `ante()`, `is_folded(seat)`, `is_all_in(seat)` |
| What it may do | `legal()`: fold, check, the call amount, the raise range |
| Helpers | `check_or_call()`, `check_or_fold()`, `raise_to(amount)` and `raise_pot(fraction)` (moved into the legal range) |
| Randomness | `seed()`, `rng()`, `pick(&weights)` |
| At the end | `is_over()`, `net()` (its result in chips), `shown(seat)` (cards turned up at a showdown) |

The other players' cards cannot be reached before a showdown: the view holds the full state
privately and has no method that returns them.

An action that is not legal is replaced by a check, or by a fold when checking is not
allowed, and counted (`illegal_actions` in the report, `illegal` in the table). A match with
a count above 0 is a match with a bug in an agent.

An `Agent` is a name and a way to make players. The arena makes one player per seat and per
thread, so an agent that holds several seats never shares state between them:

```rust
Agent::of("tag", TightAggressive::default())          // copies of a player
Agent::new("blueprint", move || Box::new(BlueprintPlayer::new(tables.clone())))
```

Random choices should come from the view (`rng()` or `pick`), not from a generator kept in
the player. The arena gives every seat a private random number for each hand, derived from
the match seed, and `rng()` derives one generator per decision from it. That is what makes
a match repeat exactly.

How the coming agents fit:

- The blueprint: a player holding the tables behind an `Arc`. `act` maps the view to its
  bucket and its action menu, then returns `menu[view.pick(&probabilities)]`.
- LBR's `Strategy` trait: a wrapper that holds a strategy and samples from it with
  `view.pick` makes any strategy a player. LBR itself is a player. To follow the opponent's
  range it needs "what would you do here with these cards": `view.imagine(seat, cards)` is
  the same public situation through another seat's eyes with cards of the caller's choosing,
  and `view.config()` with `view.history()` rebuilds the public state in an nlhe `State`.
- B0 through Python: built, in `engine/crates/py` ("Matches in the arena"). A player there
  hands a Python object the view's fields at each decision and turns its answer into an
  `Action`; `tools/b0_arena.py` is B0 as such an object. `begin_hand` and `end_hand` (with
  `net()` and `shown()`) give it the hand boundaries and the showdowns profiles would learn
  from (B0 plays without profiles for now). An agent that learns from one hand to the next
  repeats exactly only with `threads: 1`. `search::agents` has the adapter for a `Strategy`,
  and every agent goes on the one list of names ("Agents by name").

## A match

**Seats.** The button is always seat 0, so a seat number is a position: seat 1 is the small
blind, seat 2 the big blind, then UTG, HJ and CO at six-max. Heads-up, seat 0 is the button
and small blind and seat 1 the big blind. The agents move, not the button. Every seat starts
every hand with the same stack, unless `stacks` says otherwise ("Rake and per-seat stacks").

**Lineup and rotations.** `lineup` names the agent at each place of the table. Rotation `r`
moves every place `r` seats clockwise.

- Plain play: deal `d` is played once, with rotation `d % players`, so every agent visits
  every seat equally often.
- Duplicate play (the default): every deal is played with every rotation. Heads-up that is
  twice, seats swapped. With `[b, a, a, a, a, a]` it is six times, b in each seat in turn
  and a in the five others (`--lineup 0,1,1,1,1,1` is the other way round: one a among
  five b). Any other lineup works the same way: `[a, b, c, a, b, c]` is played three
  times, since after three seats the seating repeats.
- One rotation (`MatchConfig::fixed_rotation(r)`, `rotation` in the config): every deal is
  played once, at rotation `r`, in deal order on one thread (refused with duplicate play,
  more threads or `r` not below the players). Its hands are the duplicate match's hands at
  rotation `r`, row for row: one stream, for an agent that learns from one hand to the next
  (L3's X), where the duplicate match's order across rotations and threads would mix its
  streams. The report says `one stream at rotation r` (`tests/matches.rs`,
  `a_fixed_rotation_plays_the_duplicate_match_s_hands_at_that_rotation`).

**Samples.** One sample per deal and agent: the agent's score averaged over all its seats
in all the replays of the deal. The win rate is the mean of the samples and the SE is their
standard deviation over the square root of the number of deals. Deals are independent of
each other. Hands of the same deal are not, which is the point of duplicate play, and why
the SE is taken per deal and not per hand. An agent that holds five seats has a win rate
per seat: against a lone opponent winning 10 bb/100 it shows -2.

**Seeds.** Every random number comes from the match seed: the cards of deal `d` (shuffled
by nlhe's `Deal::from_seed`), each seat's private number for each hand, and the boards drawn
for the all-in equity. Deals are added up in fixed blocks of 32 (`block` in the config) and
the blocks merged in order, so the result does not depend on the number of threads, to the
last bit. A thread plays one block at a time, so a match keeps at most `deals / block`
threads busy: agents that each play on one thread in a short match want a smaller block
(Phase 9's harvest plays one deal a block). Another block plays the same hands; the sums
differ only in their last bits.

## Luck reduction

Three things, each optional, for the main figure; AIVAT, a fourth, is reported next to it
(its own section below).

**1. Duplicate play**, above. It removes the luck of who was dealt what.

**2. All-in equity.** When the betting ends before the river with players all in, the rest
of the board is pure luck. The hand is then scored as each seat's payout averaged over the
boards that could still come, in place of the board that came.

- The average is taken over the cards really left in the deck: the hole cards of every seat
  are out of it, the folded ones too. Given all the cards dealt and all the actions, every
  remaining board is equally likely, so the score has exactly the expected value of the real
  payout: no agent's expected result changes. (Leaving folded cards in the deck, as a hand
  tracker must, would be slightly off: players fold weak cards more often than strong ones.)
- Side pots, split pots and odd chips are paid as the nlhe engine pays them, board by board.
- On the flop (at most 990 boards) and the turn (at most 44) every board is counted.
- Before the flop there are 1,712,304 boards heads-up, which takes 10 to 15 ms. By default
  the arena draws 10,000 of them at random (seeded by the deal) and averages those. That is
  still an estimate with no bias, the SE of a match is the same to three digits (table
  below), and matches with all-ins run 16 to 27 times faster. `max_runouts: None` or
  `--exact-equity` counts every board.
- The replays of a deal often end all in with the same cards and chips. The answer is
  worked out once per deal.

| 200,000 hands (120,000 at six-max) | Every board | 10,000 boards | 1,000 boards | 100 boards | Real chips |
| --- | --- | --- | --- | --- | --- |
| tag against raise, heads-up: bb/100 | +139.16 | +139.18 | +139.19 | +138.98 | +137.64 |
| SE | 3.38 | 3.38 | 3.39 | 3.40 | 4.37 |
| Hands a second | 28,000 | 657,000 | 1,768,000 | 2,346,000 | 2,400,000 |
| tag against jam, heads-up: bb/100 | -10.28 | -10.26 | -10.25 | -10.52 | -7.52 |
| SE | 1.73 | 1.73 | 1.74 | 1.74 | 2.59 |
| Hands a second | 29,000 | 791,000 | 4,513,000 | 7,817,000 | 8,827,000 |
| tag against 5 random, six-max: bb/100 | +161.51 | +161.48 | +161.59 | +161.19 | +166.99 |
| SE | 4.96 | 4.96 | 4.97 | 4.98 | 6.79 |
| Hands a second | 5,300 | 86,000 | 572,000 | 1,222,000 | 1,797,000 |

**3. Shared randomness** (off by default). With `shared_randomness`, a seat gets the same
private random numbers in every replay of a deal. Two agents that would make the same choice
with the same random number then do make the same choice, and the replays differ only where
the agents differ. Identical agents score exactly 0. On the test bots, which hardly use
random numbers, it changes little (0.42 to 0.41 below). It is there for agents with mixed
strategies, drawn with `view.pick`, and its worth for those is not measured yet.

**Scorers.** A `Scorer` turns a finished hand into each seat's score:

```rust
pub trait Scorer: Send + Sync {
    fn name(&self) -> String;
    /// `scores` arrives holding the real payouts: change only what is adjusted.
    fn score(&self, hand: &HandRecord<'_>, scores: &mut [f64]);
}
```

`HandRecord` has the final nlhe `State` (every hole card, the board, the whole history, the
starting stacks), the agent in each seat, the real payouts, the chances each player reported
for its actions, and a seed. All-in equity is one scorer (`AllInEquity`), real chips another
(`ActualChips`), AIVAT a third (`Aivat`). Pass one to `run_match_scored(&config, &agents,
&scorer)` for the main figure. Duplicate play, the SE and the report work on whatever the
scorer returns. A match runs AIVAT next to its main scorer when `config.aivat` is set (with
the players at hand, so it can ask them for answers; as the main scorer it can't).

## AIVAT

After Burch, Schmid, Moravcik, Morrill and Bowling, "AIVAT: A New Variance Reduction
Technique for Agent Evaluation in Imperfect Information Games" (AAAI 2018). In
`src/aivat.rs`.

On by default in the binary (`--no-aivat` turns it off) and in Python's `run_match`
(`aivat=False`); in Rust, `MatchConfig::heads_up(...).with_aivat()`. Each agent's line in the
summary gets a second line:

```bash
./target/release/arena --agents tag,mixed --deals 100000 --seed 3
```

```
2 players [mixed tag], blinds 50/100, stacks 10000, seed 3
100000 deals x 2 = 200000 hands, duplicate, scored as all-in equity (at most 10000 boards) (1078 hands adjusted)
agent          seats     bb/100       SE       z   plain SE   illegal
tag                1     +60.91     1.87   +32.6       2.25         0
  AIVAT                  +61.12     1.66   +36.9   SE x 0.885, minus the above +0.21 +- 0.58
  BTN/SB                 +33.54     2.52
  BB                     +88.28     3.02
mixed              1     -60.91     1.87   -32.6       2.25         0
  AIVAT                  -61.12     1.66   -36.9   SE x 0.885, minus the above -0.21 +- 0.58
  BTN/SB                 -88.28     3.02
  BB                     -33.54     2.52
AIVAT (check-down values, bets valued as minimum-defense or by the known answers, 2000 boards before the flop); decisions corrected: tag 0 of 251083, mixed 225017 of 225017
```

`SE x` is AIVAT's SE over the main figure's, `minus the above` the paired difference AIVAT
minus the main figure, deal by deal, with its SE: both figures have no bias, so it should be
0 up to its SE. The last line counts the decisions whose random choice was corrected: all of
`mixed`'s, none of `tag`'s, whose chances are unknown.

**What it takes out.** A hand is a sequence of events: the deal of the hole cards, each
board card, each action. At every event whose chances are known exactly, AIVAT subtracts
the luck of its outcome `x`:

```
v(after x) - sum over every outcome y of P(y) v(after y)
```

where `v` is a value estimate for each seat. Known chances:

- The deal and the board cards, always. The arena deals them: every unseen card is equally
  likely, whatever the players did, since nobody sees the cards before they fall. The deal's
  correction compares its value with the exact average over every deal, worked out without
  dealing (every seat that can win a pot is as likely as any other to hold the best hand).
- The actions of an agent that reports the chances it drew its action with
  (`Player::probabilities`): the blueprint (`blueprint:<file>` from Python), the search
  agent (`search:<file>`: the strategy its solve played), any LBR `Strategy` played through
  the py crate, and the test bot `mixed`.
- Not the actions of an agent whose chances are unknown: the rule bots (`tag` and the
  others), B0 and any Python agent. Their actions stay as they are; they still get the
  correction for the cards and the deal, which is all a hand tracker could do for them.

**Why it has no bias, by construction.** Given everything before an event, its correction
averages exactly 0, whatever `v` is: the outcome is drawn with the chances `P`, so the first
term averages to the second. So every hand's corrected score has the same expected value as
its real result, and no agent's expected win rate moves. The argument needs only three
things, each checked or enforced in the code:

1. The chances are the real ones. For the cards this is how the arena deals (the deck is
   every card not in a hand, folded ones too, and not on the board). For an agent, the
   action must have been drawn with the chances it reports, from a random number nothing else
   depends on: `View::pick` does exactly that, and the blueprint and search adapters use it.
   An action that is not among the reported chances, or chances that include an illegal
   action, are not used, and the report counts them (`unexplained_decisions`: above 0 means a
   bug in the agent).
2. `v` after each outcome is a fixed function of the situation (every card, which the arena
   knows, the chips, the betting so far), not of the random number that picked the outcome.
   It can be as rough as it likes: a poor `v` takes out less luck, it never moves the average.
   That is why AIVAT may use every player's cards: it is the arena that computes it, not an
   agent.
3. The answers used to value an action (below) depend only on the situation asked about,
   not on what happened in the hand (`Player::chances_at`'s contract).

The preflop values are averages over 2,000 random boards, drawn from a seed of the deal's own
(the same in every replay), so they are estimates with no bias of the exact average, and the
flop's correction, which compares the exact flop value with that estimate, still averages 0
(a test checks it).

**The value estimate `v`.** The check-down value: each seat's share of the chips in the
middle if nobody bet again and the hand were shown down, averaged over every board still to
come, minus what it put in. Exact on the flop, turn and river, 2,000 boards before the flop
(`--aivat-boards`). Side pots are paid as at the table and ties split exactly. A bet still to
be answered is valued as `--aivat-facing` says:

- `minimum-defense` (the default): each player facing it calls with the chance `P / (P + r)`
  and folds otherwise, each on its own (`r`: what it must add to call, `P`: the chips in the
  middle at its own level). With it a bet that never wins at a showdown is worth exactly as
  much as giving up, as against an opponent that defends just enough.
- `taken-back`: only the chips everyone matched are checked down.
- `called`: everyone facing it calls. Clearly worse: it values every bluff as a loss.

And an action is valued one step further when the next player to act can say what it would
play there (`Player::chances_at`): the value after each of its answers, averaged with its
chances. The blueprint can, and so can `mixed`; the search agent says no (an answer would cost
a search), and so do B0 and the rule bots. Against a known strategy a bet is then worth what
that strategy's folds and calls make it worth, not what the minimum defense frequency guesses.

**What it gains.** SE of AIVAT over the SE of the main figure (duplicate play and all-in
equity already applied), heads-up:

| Match | Chances known | Deals | AIVAT SE over the main SE | Over plain play's SE |
| --- | --- | ---: | ---: | ---: |
| 20bb blueprint (64M iterations) against a copy of itself, two seeds | Both | 1,000,000 each | 0.610, 0.611 | 0.318 |
| 64M against the same run's 16M file | Both | 1,000,000 | 0.618 | 0.331 |
| 64M against the 4M file | Both | 1,000,000 | 0.635 | 0.349 |
| Search on 64M against 64M (the search groundwork's setup) | Both (the search agent doesn't answer) | 500 | 0.610 | 0.295 |
| 64M against `tag` | The blueprint's | 200,000 | 0.790 | 0.641 |
| `tag` against `tag`, 20bb | Neither: cards only | 1,000,000 | 0.807 | 0.142 |
| `mixed` against `mixed`, 100bb | Both | 100,000 | 0.695 | 0.516 |
| `tag` against `mixed-loose`, 100bb | `mixed-loose`'s | 100,000 | 0.890 | 0.749 |
| `tag-loose` against `tag`, 100bb | Neither: cards only | 100,000 | 0.884 | 0.443 |

The blueprint rows are the pre-registered checks of `docs/research/experiments.md` ("Phase 7:
AIVAT in the arena"); the bot rows at 100bb are pilots (seed 3).

The hands needed for a given SE shrink by the square of the ratio. Where only the cards can
be corrected the ratio is 0.81 to 0.88, and with one side's choices corrected but no answers
0.79 to 0.89: it is correcting both agents' random choices, with bets valued by real answers,
that brings it to about 0.6.

**What it costs.** Measured on this machine (Intel Xeon at 2.1 GHz), idle:

| Match | Hands a second without AIVAT | With AIVAT | AIVAT a hand, one thread |
| --- | ---: | ---: | ---: |
| `tag` against `tag-loose`, 1 thread | 653,000 | 40,000 | 23 µs |
| 20bb blueprint against blueprint, 4 threads | 245,000 | 58,000 | about 50 µs |
| `mixed` against `mixed-loose`, 4 threads | 444,000 | 81,000 | about 40 µs |
| `tag-loose` against 5 `tag`, six-max, 1 thread | 317,000 | 5,900 | 165 µs |
| `mixed-loose` against 5 `mixed`, six-max, 1 thread | 43,000 | 2,900 | 325 µs |

Most of it is the showdowns of every board still to come, worked out once per deal and
street and shared by the replays; the answers of known strategies cost the rest. Next to the
search agent (about 1.4 s a hand on 4 threads) it is nothing; for the test bots it is most of
the time.

Since 18 Dec 2026 (Kevin approved, PR #296) the showdowns cost less and every figure is the
same to the bit: the boards still to come, and every seat's rank on each, are worked out once a
deal and street for every set of players still in, and a group of seats' shares only when a pot
asks for it (`docs/research/runs/speed/README.md`, section 5). The table above was measured
before it, on another machine. Measured again in a cloud session's container, one thread,
before and after: `tag-loose` against 5 `tag`, six-max, 7,400 hands a second with AIVAT before,
38,000 after (AIVAT 133 µs a hand before, 24 µs after; 422,000 without AIVAT); `mixed-loose`
against 5 `mixed`, 3,460 before, 4,840 after (269 µs, 187 µs; 50,500 without). On the six-max
lab blueprints (4 threads) an AIVAT match is 1.75 and 1.61 times faster.

**Choices made on pilots, then frozen.** Valuing bets as called, taken back or by the minimum
defense frequency, and the answers: `docs/research/experiments.md`, "Phase 7: AIVAT in the
arena", with the checks that show it unbiased (pre-registered there before they ran).

## Rake and per-seat stacks

Phase 10 (`docs/research/runs/phase10/README.md`, sections 2.6 and 3). Both are off by
default, and then a match gives the same figures as before to the last bit
(`tests/unchanged.rs` holds hashes printed on the commit before them) and its JSON has
neither field.

**Rake** (`--rake`, `MatchConfig::rake`, a `format::Rake`). The house takes its chips from
every hand as nlhe's raked payouts do (`nlhe::rake`: the called pot, rounded down, capped,
side pots in proportion with the odd chips from the main pot, no flop no drop if set). Every
figure is then net of the rake: the real chips, the all-in equity (each board raked; the rake
itself is the same on every board) and AIVAT (its values raked as nlhe rakes: from the called
pot, an uncalled bet going back to its owner first; a hand left to one seat pays the rake of
its called pot, and a check-down pays it from every pot in proportion). AIVAT's corrections still average 0, so it stays unbiased; its scores add
up to minus the rake, up to the luck of the rake itself. The players see the rake
(`View::rake()`). The report adds `rake` (the setting, the house's take in big blinds per 100
hands, the hands raked, the share of hands that saw a flop) and, per agent,
`rake_paid_bb_per_100`: what it paid, in real chips, per seat held (a seat pays the rake of the
pots it wins). Head to head in a raked game the two sides don't add up to 0: with the rake
paid back they do (`tests/rake.rs`).

```bash
./target/release/arena --agents tag,mixed-loose --deals 2000 --rake 5,3,nfnd --stacks uneven
```

```
2 players [mixed-loose tag], blinds 50/100, stacks drawn from [1500, 2500, 4000, 6000, 10000, 15000, 25000], seed 1
rake 5,3,nfnd: 13.01 bb per 100 hands, 1236 hands raked, 30.9% of hands saw a flop
2000 deals x 2 = 4000 hands, duplicate, scored as all-in equity (at most 10000 boards) (62 hands adjusted)
agent          seats     bb/100       SE       z   plain SE   illegal
tag                1     +52.85    11.67    +4.5      13.56         0
  rake paid                8.51
  AIVAT                  +52.47    11.32    +4.6   SE x 0.970, minus the above -0.38 +- 2.94
...
```

**Per-seat stacks** (`--stacks`, `MatchConfig::stacks`, D1 of the plan). `Seats` fixes a
stack per seat; `Drawn` draws each seat's stack for every deal from a list, each equally
likely, from the deal's seed, so every replay of a deal has the same stacks. The stacks
belong to the seats: in duplicate play every agent plays every seat's stack. `uneven` and
`tourney` draw from the bots' stacks of `tools/simulate.py --stacks` (15 to 250 and 8 to 70
big blinds).

The `format` crate's tournament mode is not in the arena yet (Phase 10's tournament runner is
a later build).

## The report

`report.save(path)` writes JSON (`MatchReport::load` reads it back):

| Field | What |
| --- | --- |
| `format` | `"pokerscribe-arena/1"` |
| `config` | The settings: `lineup`, `stack`, `small_blind`, `big_blind`, `ante`, `deals`, `seed`, `duplicate`, `all_in_equity`, `max_runouts`, `shared_randomness`, `threads`, `aivat` (`null`, or its `boards` and `facing`); with a rake `rake` (`percent`, `cap_bb`, `no_flop_no_drop`), with per-seat stacks `stacks` (`{"seats": [...]}` or `{"drawn": [...]}`, in chips); `block` when it isn't 32 |
| `scoring` | The scorer's name, such as `"all-in equity (at most 10000 boards)"` |
| `aivat_scoring` | AIVAT's settings in words, or `null` without AIVAT |
| `agents` | The agents' names; the lineup holds indexes into this list |
| `players`, `deals`, `replays_per_deal`, `hands` | Table size, deals, replays of each deal, hands played |
| `adjusted_hands` | Hands whose score differs from the real chips |
| `rake` | Only with a rake: `structure` (`5,3,nfnd`), `bb_per_100_hands` (the house's take from the table), `raked_hands`, `flop_share` |
| `results` | One entry per agent, below |
| `timing` | `seconds`, `hands_per_second`, `threads`. The only part that changes between two runs of the same match |

Each entry of `results`:

| Field | What |
| --- | --- |
| `index`, `agent`, `seats`, `hands` | Which agent, how many seats it holds, hands it played counting each seat |
| `bb_per_100`, `se` | The win rate per seat held and its SE, after the luck reduction of the match. `se` is `null` with fewer than 2 deals |
| `actual_bb_per_100`, `actual_se` | The same match in real chips, before the scorer's adjustment |
| `plain_se` | The SE plain play would give over the same number of hands: real chips, every hand its own sample |
| `illegal_actions` | Illegal actions it returned |
| `rake_paid_bb_per_100` | Only with a rake: what it paid, per seat held, in real chips |
| `aivat` | `null` without AIVAT, otherwise: `bb_per_100` and `se` (AIVAT's figure), `minus_main` and `minus_main_se` (AIVAT minus `bb_per_100` deal by deal), `minus_actual` and `minus_actual_se` (AIVAT minus the real chips deal by deal; not in reports written before 1 Dec 2026), `se_ratio` (`se` over the main `se`), `corrected_decisions`, `unknown_decisions`, `unexplained_decisions` (its decisions corrected, without known chances, and with chances that can't be right) |
| `by_seat` | For each seat: `seat`, `position` (`BTN`, `SB`, `BB`, `UTG`, `HJ`, `CO`; heads-up `BTN/SB` and `BB`), `hands`, `bb_per_100`, `se` |

## Rows

`run_match_rows(&config, &agents, agent)` plays the match as `run_match` does (the same report)
and also returns one `HandRow` per hand for one agent, in deal and rotation order: `deal`,
`rotation`, `actual` (real chips), `main` (the main scorer), `aivat`, and `parts`, AIVAT's
corrections by kind (`PART_NAMES`: the deal, the flop, the turn, the river, the agent's own
actions before and after the flop, the others' before and after), so that `aivat` is `actual`
minus the sum of `parts`. With several seats the agent's seats are added up. `save_rows` writes
them: one line of JSON (the caller's header plus `fields` and `rows`), then the numbers as
little-endian f64, row by row. `arena --rows`, `blueprint table-match --rows` and the
`six_max_lab` example save them; `tools/variance.py` reads them (every estimator's SE, the
checks; `docs/research/runs/variance/README.md`).

A long match can be played in shards (`MatchConfig::first_deal`, `--first-deal K` in `arena`,
`blueprint table-match` and `search table-match`): deals K to K + N - 1 of the same seed, each
the hand the whole match plays there. The shards' rows put end to end are the whole match's,
row for row (`tests/shards.rs`), and a rows header's config says where its shard starts.
`tools/shards.py arena` checks that the shards hold every deal once and recomputes the report's
figures from their rows (the same block-by-block sums, so they agree to the last bits).

## Latency

The harness that measures decision speed (`docs/research/README.md`, "Decision speed";
`docs/research/ROADMAP.md` 2.12). Decision speed is reported for every major engine version,
never a gate (Kevin, 3 Dec 2026): p50, p95, p99 and worst case, with fallbacks and deadline
violations against the guard time the measurement used. The guard time is a setting, not a
limit the agent must meet; deployment limits come with the roadmap's L5. Built and checked at
$0 (2 Dec 2026); nothing in it has run on the reference machine yet (that needs Kevin's cap).

- `latency::Guarded` puts any `Player` behind a deadline. The agent decides on a thread of its
  own; if it hasn't answered by the guard time (the deadline less a margin, 500 ms by
  default), the fallback (the blueprint, for a search agent) answers. A legal action comes
  back before the deadline even when the agent is late, stuck, panics or answers illegally.
  Each decision's `Source` says which: `agent`, `timeout`, `busy` (still on an earlier late
  decision), `invalid` or `failed`. `stop_flag()` is set when the guard fires, for an anytime
  solve to give its threads back (no agent watches it yet). It is a `Player`, so a match can
  measure strength with the deadline on, fallbacks included; such a match repeats exactly only
  when no decision reaches the guard. The agent is reached through one queue, so it sees every
  call in order: the start and end of a hand (each with an owned copy of the hand) wait behind
  a late decision instead of being dropped, and reach the agent once it is free (L3's
  `DESIGN.md`, section 8: an agent that learns from its hands must not miss the slow ones). The
  caller waits for them up to the drain time (`with_drain`, 10 minutes by default), outside the
  decision clock; until they are through, decisions fall back as `busy`. Checked by
  `every_start_and_end_of_a_hand_reaches_a_slow_agent_once_in_order` and, for stateless
  agents, `a_stateless_agent_s_rows_are_unchanged_behind_the_guard` (`tests/latency.rs`).
- `latency::DecisionSet`: decisions saved as the deal's seed and the actions before them, so
  every agent and condition times exactly the same states. `record` plays hands to make one
  (`sample`; `unseen` from seeds and opponents never used for tuning); `heaviest` takes the
  slowest decisions of a timing run as the `hard` set.
- `latency::run_set` and `summarize`: the clock covers only the decision, from the complete
  state handed over to the action back; loading the agent is timed apart as initialization.
  The report gives, overall and by set, street, pot type (two-player or multiway) and street
  and pot type together (`street:flop/pot:multiway`, a search agent's budgets being set so): sample
  size, median, p95, p99 and maximum (nearest rank), deadline violations, fallbacks by cause,
  CPU utilization (process CPU time over wall time times `--threads`), page faults; resident
  memory after initialization and at the end, peak resident memory; and under a cgroup its
  memory events (`oom`, `oom_kill`, `max`, `high`) and reclaim counters (`pgscan`, `pgsteal`,
  `pgmajfault`, `workingset_refault*`) between the start and the end, v2 or v1. `--ms-out`
  saves every decision's time, source, action (`f`, `x`, `c`, `r<total>`, the fallback's
  when it answered; two runs on one set compare decision by decision), CPU seconds, street
  and players in the hand.

```bash
cargo build --release -p arena --bin latency
```

```bash
./target/release/latency record --agents tag,tag-loose --deals 500 --seed 1 --set sample --out sample.json
```

```bash
./target/release/latency run --agent tag --fallback call --sets sample.json --deadline-ms 10000 --threads 1 --condition D --out report.json --ms-out ms.json
```

```bash
./target/release/latency hardest --sets sample.json --ms ms.json --top 100 --out hard.json
```

The search agent and the blueprint use the same commands through `search latency record|run|hardest
--strategy FILE` (agents `search` and `blueprint`; `--threads` sets the search's threads, 16 by
default; the search settings as for `search match`). Six-max: table strategy files through
`blueprint latency` (`blueprint:FILE[?read=R]`), and Mark 4's searcher through `search
table-latency` (`search6:FILE?OPTIONS` as well, `--clock-ms` its clock guard in `run`), whose
`run` report adds the searcher's counts (solves, fallbacks by cause) under `seats`
(`latency::cli::main_with`). The load conditions D, C50, C100, CA,
M125, M105 and C50+M105 are set by `tools/latency/condition.sh`, which runs a command in a
cgroup with the condition's cores, memory limit and `stress-ng` load (root and cgroup v2, as on
the cloud machine; `--dry-run` prints the plan anywhere).

Test players for the guard only (`latency::testbots`, also accepted by `latency`):
`sleep:<ms>`, `spin:<ms>`, `hang`, `panic`, `illegal`.

## Test bots

In `src/bots.rs`. None is meant to play well.

| Name | Plays |
| --- | --- |
| `fold` | Checks when it is free, folds to any bet |
| `call` | Checks or calls, never raises |
| `raise`, `minraise`, `jam` | Bets or raises whenever it may: by the pot, by the minimum, or all in |
| `random` | Fold, check or call, and raise with equal chances; a raise goes to an amount drawn evenly between the minimum and a pot-sized raise |
| `tag` | Tight-aggressive rules. Before the flop: the Chen score of its two cards against a bar that rises with the players still to act; opens for 2.5 big blinds, re-raises its best hands. After the flop: the share of the other possible hands it beats right now; bets or raises strong hands, calls when the price fits its strength, folds the rest, and bets the flop half the time after raising before it |
| `tag-loose` | `tag` with a bar one point lower before the flop. It stands in for "the next version" |
| `mixed` | A mixed strategy whose chances are known, for testing AIVAT. With `s` the strength of its hand (the Chen score scaled to 0 to 1 before the flop, `tag`'s hand strength after it), it weighs fold `3 (1 - s)^2` (when there is a bet), check or call 1, raises of half the pot, the pot and all in `s^2`, `s^3` and `s^6`, draws one with `view.pick`, and reports the weights |
| `mixed-loose` | `mixed` with half the weight on folding |

Heads-up, tag beats call by 222 bb/100, random by 73 and raise by 136, and tag-loose beats
tag by 11 (400,000 hands each). tag is not strong: jam beats it by 10 bb/100 (SE 1.7 over
200,000 hands), because tag folds too much to an all-in.

## Agents by name

`agents.json` in this folder is the one list of agent names. Every program in both languages reads it:
the arena, the bindings, `tools/compare.py`, `tools/battery.py`, `lbr6`, `search lbr6`, the spot bank and the
exam. It says what a name means, who can seat it, whether it can say its chances, and which command
lets the attackers read it (or why none can). `python tools/agents.py` prints it. `arena::names` reads
it in Rust.

**To add an agent:**

1. One entry in `agents.json`.
2. One arm in `engine/crates/search/src/agents.rs`: `agent` for a `Player`, `strategy` as well when it can say
   its chances. (The search crate, because it depends on all the crates that hold agents.) An agent
   written in Python says `"match": "python"` and is seated as an object.
3. The tests walk the list and fail if a program and the list disagree: `app/tests/test_agents_list.py` and
   `it_opens_every_name_the_list_says_it_reads` in `lbr6`.

`lbr6`'s first short names keep their meaning on its command line, so old commands replay: there
`random` is `lbr-random`, and the arena's bot is `agent:random`.

## The simulator's bots

`sim:STYLE[#N]` is a bot of `tools/simulate.py`, the Nth of its table (`src/simbots.rs`;
`simbots::table("stations")` gives a table's five). The Python is the original. `tests/data/simbots_pinned.txt` holds
17,660 of its decisions, at least 1,000 for each of the 13 styles, with the random numbers it drew
(`tools/pin_simbots.py` writes it). Both copies are asked all of them: `tests/simbots.rs` here and
`app/tests/test_simbots_pinned.py` for the Python. A longer file, 264,348 decisions on another seed,
differed once, by one chip: half a chip rounds up in one copy and down in the other.

**The audit's one odd decision.** Its copy agreed with the Python on 10,582 of 10,583 fixed decisions. The
last one is rounding dust in the Python: a bot left with 200.00000000000003 chips "raises" a bet of 200
by the dust. Here it calls. The Python stays as it is, so that old runs replay to the same numbers.

The held-out styles are in the port because they are in the Python file. What they may be played for
hasn't changed: judging promotions, never tuning.

## Sessions

`play_sessions` keeps the same players together, for agents that remember players and for many
different weak tables (`src/session.rs`):

- A session is 300 hands (by default) of one arm against five others. The next session has a new table.
- Every arm plays every session with the same cards, the same five others and the same private numbers.
- `View::player_id(seat)` says who sits where: 0 is the arm. In a match it is `None`.
- `Player::begin_session` tells an agent to forget everyone; `Player::end_hand` is where it learns.
- The session is the unit for the standard error, and the result is the same on any number of threads.

## Tests

```bash
cargo test -p arena              # 50 tests, about 70 seconds (most of it the AIVAT tests)
cargo test --release -p arena    # the same in 5 seconds
cargo clippy -p arena --all-targets
```

`tests/latency.rs` (12 tests): actions and decision sets survive a file and rebuild every
state; the same seeds record the same set; a bad point is refused; a fast agent decides itself
and plays exactly as unguarded; a late agent is replaced by the fallback before the deadline,
the next decision falls back at once (`busy`), and a new hand waits off the clock; a stuck
agent never holds up the caller; a panicking agent falls back for good; an illegal answer
falls back; nearest-rank percentiles; the report's fallback and violation counts; the hard set
is the slowest. The search agent behind the guard: `search/tests/latency.rs`.

`tests/matches.rs`:

| Test | Checks |
| --- | --- |
| `identical_agents_give_zero_within_the_standard_error` | Two copies of the same bot (random, tag), heads-up and six-max, plain and duplicate, three seeds: the win rate is within 3 SE of 0 in all 24 matches |
| `identical_agents_without_randomness_give_exactly_zero_in_duplicate` | call, raise and fold against themselves: exactly 0 with SE 0. With shared randomness the same holds for random and tag |
| `a_better_bot_beats_a_worse_one` | call beats fold; tag beats call and random heads-up, and fold and call at six-max: by more than 4 SE each. No rake: the two sides add up to 0 |
| `duplicate_and_all_in_equity_cut_the_standard_error` | tag-loose against tag over the same number of hands: the SE is at least 1.6 times smaller heads-up (measured 2.08) and 1.3 times at six-max (1.90), the report's own `plain_se` agrees with the plain run, and both runs measure the same win rate |
| `all_in_equity_alone_cuts_the_standard_error_and_keeps_the_mean` | raise against random in plain play: 15% of hands adjusted, SE 32.4 to 23.6, same win rate |
| `the_same_seed_gives_the_same_result` | Twice the same; 1, 2 and 3 threads the same to the last bit; another seed differs; a longer match starts with the same deals |
| `the_block_size_changes_no_hand_and_the_sums_only_in_the_last_bits` | Blocks of 1, 5, 32 and 100 deals: every hand's row the same to the bit, the figures (AIVAT too) within 1e-9; for each block 1 and 3 threads the same to the bit; the default left out of the JSON, another read back; a block of 0 refused |
| `heads_up_duplicate_plays_each_deal_twice_with_the_seats_swapped`, `six_max_duplicate_seats_b_in_every_seat_in_turn`, `any_mix_of_agents_visits_every_seat`, `plain_play_moves_the_lineup_one_seat_a_deal` | Who sat where with which cards, hand by hand |
| `the_report_adds_up`, `the_report_saves_to_json_and_loads_back`, `bad_settings_are_refused` | Counts, seat names, seats averaging to the overall result, the JSON fields, refused settings |
| `an_illegal_action_becomes_a_check_or_a_fold_and_is_counted`, `the_test_bots_only_make_legal_actions` | An always-illegal player scores exactly as `fold` does; the eight bots never return an illegal action, at 3 and 100 big blinds |
| `a_player_sees_its_own_cards_and_only_public_things`, `players_can_be_structs_or_closures`, `pick_follows_the_weights` | The view from inside a match |
| `a_custom_scorer_is_the_hook_for_aivat` | The report is built from what a custom scorer returns |

`tests/aivat.rs`:

| Test | Checks |
| --- | --- |
| `a_card_correction_averages_zero_over_every_card_that_can_come` | 300 random hands (2 to 6 players, uneven stacks, antes) stopped when the flop's or the turn's betting ends: the check-down value averaged over every next card is the value before it, exactly, and the values add up to 0 |
| `the_flop_correction_averages_zero_and_the_sample_before_it_has_no_bias` | The flop's check-down value over all 17,296 flops averages to the exact value before the flop; 40 estimates from 2,000 boards each average to it within their spread |
| `the_check_down_value_on_the_river_pays_like_the_engine` | Over 1,000 random showdowns (side pots, folded players, ties) the river's check-down value is what nlhe pays, to within the odd chips the engine hands out whole |
| `a_bet_still_to_be_answered_is_valued_as_the_rule_says` | The big blind before the small blind acts, a bluff and a value bet, worked out by hand under each rule; a bluff that never wins is worth as much as giving up under the minimum defense frequency |
| `the_deal_correction_averages_zero` | The value at the start of 6,000 random deals averages, within its SE, to the even shares the deal correction subtracts, at 2, 3 and 6 players |
| `identical_agents_give_zero_with_aivat` | `mixed` against itself, heads-up and three-handed, duplicate and plain, three seeds: AIVAT and AIVAT minus the main figure within 3 SE of 0; exactly 0 with shared randomness |
| `aivat_agrees_with_the_main_figure_and_narrows_it` | Five pairs of bots, heads-up and six-max, with and without known chances: AIVAT minus the main figure within 3.5 SE, the results add up to 0, only agents with known chances get their decisions corrected, and the SE is smaller for `mixed` |
| `answers_narrow_aivat_and_wrong_answers_do_no_harm` | With `mixed`'s answers the SE is smaller than without; a player that gives wrong answers still gets an AIVAT figure that agrees with the main one, and two of them give about 0 |
| `chances_that_cannot_be_right_are_not_used_and_are_counted` | A player that reports chances it did not play with is never corrected and is counted as unexplained |
| `aivat_repeats_on_any_number_of_threads_and_saves_to_json` | 1, 2 and 3 threads the same to the last bit; the JSON fields; a report from before AIVAT still loads |
| `aivat_is_a_scorer_too_and_its_scores_add_up_to_zero` | As the main scorer it gives the figure it gives next to it; one hand's scores add up to 0 |

`tests/rake.rs` and `tests/unchanged.rs` (Phase 10):

| Test | Checks |
| --- | --- |
| `raked_pots_pay_every_showdown_like_the_engine` | 20,000 random hands, five rakes (capped, uncapped, every hand, tiny), exact and banded ranks: the raked pots pay what nlhe's raked payouts pay (over 500 hands each with side pots and with a live hand that won nothing are required) |
| `raked_all_in_equity_equals_replaying_every_board` | 72 random all-ins: the raked equity equals the betting replayed on every board with nlhe's raked payouts, and adds up to minus the rake; no rake is the plain equity to the bit |
| `aivat_values_pay_the_rake` | Raked check-down values add up to minus the rake of the called pot and are never above the unraked ones; no rake is the plain value; a fold before the flop pays nothing with no flop no drop |
| `aivat_never_rakes_an_uncalled_bet` | With an uncapped 5%: a flop bet of 200 into 200 folded to wins 90, as nlhe pays (not 80); an all-in called for less checks down to nlhe's raked payouts on 40 boards, to the chip |
| `a_raked_match_is_net_of_the_rake_and_adds_up` | Heads-up and six-max under K1: the agents' results plus the house's take add up to 0 (real chips and all-in equity), the rake they paid is the house's take, AIVAT agrees with the main figure within 3 SE, the summary and the JSON |
| `identical_agents_tie_under_rake_and_each_pays_half` | `mixed` against itself with shared randomness under K1: the same result for both, each minus half the house's take, AIVAT too |
| `no_rake_and_equal_stacks_leave_the_match_and_its_json_as_they_were` | The defaults and the same settings written out give the same results; the JSON has no `rake` or `stacks` |
| `seats_keep_their_own_stacks`, `drawn_stacks_change_by_deal_and_repeat_in_its_replays`, `drawn_stacks_are_the_same_in_every_rotation_of_a_deal`, `stack_and_rake_settings_are_checked` | Per-seat stacks as set; drawn stacks the same in both replays of a deal, from the list, different between deals, and the same on 1 or 3 threads; at 3 and 6 seats, a different agent in each, every rotation of a deal starts from the deal's stacks seat by seat; refused settings; the view's rake |
| `default_matches_are_unchanged_to_the_bit` | Four matches (heads-up and six-max, AIVAT, all-in equity, antes, plain play) hash to the figures printed on the commit before Phase 10 |

`tests/equity.rs`:

| Test | Checks |
| --- | --- |
| `pots_pay_every_showdown_like_the_engine` | 20,000 random hands, 2 to 6 players, uneven stacks, antes: the arena's pots pay every seat what nlhe pays (over 1,000 hands with side pots and over 100 with odd chips are required) |
| `all_in_equity_equals_replaying_every_board` | 72 random all-ins on the flop and turn with side pots and folded players: the equity equals the same betting replayed in the nlhe engine on every possible board, paid by nlhe's slow ranker |
| `folded_cards_are_out_of_the_deck` | Kings all in against aces with the other two kings folded: no equity at all |
| `preflop_equity_over_every_board` | Mirror-image hands are worth exactly 0; aces against kings equals a count written as five plain loops over all 1,712,304 boards |
| `sampled_equity_is_close_repeatable_and_seeded` | Same seed, same boards; the mean of 400 samples closes in on the exact value; the flop is exact whatever the cap |
| `no_adjustment_without_cards_to_come`, `blinds_that_put_everyone_all_in_count_as_a_runout`, `the_scorer_leaves_other_hands_alone_and_reuses_a_deal`, `the_eval_ranker_orders_hands_like_the_brute_force_one` | The edges: all in on the river, a fold, blinds larger than the stacks, the answer kept for a deal, the adapter from `eval` to nlhe's `HandRanker` |

## Standard errors

```bash
cargo run --release -p arena --example variance
```

26 Nov 2026, seed 2026, 100 big blinds deep. Every column of a row is over the same number
of hands, and all are standard errors in bb/100 except the first and the last. "Plain" is
real chips with one seating a deal. The equity uses the default 10,000 boards.

Heads-up, 400,000 hands a cell (200,000 deals when duplicate):

| Match | bb/100 | Plain | Plain + equity | Duplicate | Duplicate + equity | + shared randomness | Plain over duplicate + equity | All-in hands |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tag-loose against tag | +11.4 | 0.84 | 0.71 | 0.49 | 0.42 | 0.41 | 1.99 | 0.2% |
| tag against tag | -0.1 | 0.73 | 0.61 | 0.09 | 0.09 | 0.00 | 8.55 | 0.2% |
| random against random | +0.2 | 3.09 | 2.96 | 3.04 | 2.92 | 0.00 | 1.06 | 0.6% |
| tag against random | +72.9 | 1.73 | 1.57 | 1.70 | 1.54 | 1.54 | 1.12 | 0.5% |
| tag against call | +221.9 | 1.61 | 1.61 | 1.44 | 1.44 | 1.43 | 1.12 | 0.0% |
| tag against raise | +135.5 | 3.14 | 2.42 | 3.07 | 2.38 | 2.38 | 1.32 | 3.5% |
| raise against random | +1092.8 | 7.24 | 5.32 | 6.74 | 5.11 | 5.12 | 1.42 | 15.0% |

Six-max, one agent against five of the other, 600,000 hands a cell (100,000 deals when
duplicate). The win rate and the SE are the lone agent's:

| Match | bb/100 | Plain | Plain + equity | Duplicate | Duplicate + equity | + shared randomness | Plain over duplicate + equity | All-in hands |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tag-loose against 5 tag | +2.2 | 1.00 | 0.84 | 0.59 | 0.51 | 0.50 | 1.96 | 1.0% |
| tag against 5 tag | +0.0 | 0.88 | 0.73 | 0.07 | 0.07 | 0.00 | 12.81 | 1.0% |
| random against 5 random | -4.7 | 10.03 | 6.83 | 9.68 | 6.74 | 0.00 | 1.49 | 32.7% |
| tag against 5 random | +157.7 | 3.05 | 2.25 | 2.99 | 2.18 | 2.20 | 1.40 | 22.1% |
| tag against 5 call | +659.2 | 6.92 | 6.64 | 6.47 | 6.22 | 6.22 | 1.11 | 0.5% |
| raise against 5 tag | -724.1 | 4.96 | 3.72 | 7.73 | 6.86 | 6.86 | 0.72 | 13.4% |

What the tables say:

- For two versions of the same agent (the first row of each table), duplicate plus all-in
  equity halves the SE. Half the SE is worth four times the hands: a gap that plain play
  shows at 2.5 SE after 4 million hands shows after 1 million.
- The closer the agents, the more duplicate play does: 12.8 times for identical agents at
  six-max, 2 times for tag-loose against tag, 1.1 times for agents as different as tag and
  call. Duplicate removes the luck of the cards only as far as both agents do similar
  things with the same cards.
- All-in equity does more the more hands end all in before the river: nothing when 0% do
  (tag against call), a quarter off the SE at 3.5% (tag against raise), a third off at
  six-max with random bots.
- Duplicate play does nothing for random against random heads-up (3.09 to 3.04): what
  random does has nothing to do with its cards.
- One case where duplicate play hurts: raise against 5 tag, 0.72. The raiser's result
  hangs on whether one of the tags holds a big hand, not on its own cards. The six replays
  of a deal keep the same cards in the same seats, so a deal that is bad for the raiser is
  bad five or six times over, and six replays tell less than six fresh deals. The SE the
  report gives is still right, only larger. Every report carries `plain_se` next to `se`:
  when `se` is not well below it, run that match with `--plain`.

## Speed

```bash
cargo run --release -p arena --example speed
```

26 Nov 2026, in a cloud container (Intel Xeon @ 2.10 GHz, 4 cores), Rust 1.97, release
build. Duplicate play and all-in equity over at most 10,000 boards unless the row says
otherwise.

| Match | Hands | Hands/s, 1 thread | Hands/s, 4 threads | All-in hands |
| --- | --- | --- | --- | --- |
| Heads-up, call against call, plain | 2,000,000 | 1,161,000 | 4,271,000 | 0.0% |
| Heads-up, tag against call | 1,000,000 | 88,000 | 333,000 | 0.0% |
| Heads-up, tag-loose against tag | 1,000,000 | 549,000 | 2,106,000 | 0.2% |
| Heads-up, tag against random | 500,000 | 239,000 | 864,000 | 0.5% |
| Heads-up, tag against raise | 500,000 | 177,000 | 685,000 | 3.5% |
| Heads-up, tag against raise, every board | 40,000 | 8,200 | 31,000 | 3.5% |
| Six-max, tag-loose against 5 tag | 600,000 | 266,000 | 1,033,000 | 0.9% |
| Six-max, tag against 5 random | 600,000 | 22,600 | 89,000 | 22.3% |
| Six-max, tag against 5 random, every board | 30,000 | 1,370 | 5,500 | 22.2% |

The arena itself costs under a microsecond a hand (the first row: the deal, the betting, the
showdown and the sums). The rest is the bots: tag works out its hand strength at every
decision after the flop, and against call every hand reaches the river. Four threads give
3.6 to 4 times one thread.

| All-in equity, one hand | Time |
| --- | --- |
| Heads-up before the flop, all 1,712,304 boards | 13.9 ms |
| Heads-up before the flop, 10,000 boards | 0.29 ms |
| Heads-up before the flop, 1,000 boards | 0.03 ms |
| Heads-up on the flop, all 990 boards | 4.5 µs |
| Heads-up on the turn, all 44 boards | 0.3 µs |
| Six players before the flop, all 658,008 boards | 12.6 ms |
| Six players before the flop, 10,000 boards | 0.45 ms |
| Six players on the flop, all 666 boards | 13.0 µs |

## Things to know

1. Before the flop the all-in equity is an average over 10,000 random boards by default,
   not over all of them. The SE of a match is the same to three digits either way (see
   "Luck reduction"). `--exact-equity` counts every board at 10 to 15 ms a hand.
2. Duplicate play is not always a gain at six-max, one against five: see the last row of
   "Standard errors". Compare `se` with `plain_se`.
3. Stacks are the same in every seat and are reset every hand. There is no rake. The button
   never moves; the agents do.
4. Results repeat exactly only if the players decide from the view alone. A player that
   learns between hands (B0 with profiles) needs `threads: 1` to repeat, and its duplicate
   replays are no longer the same match played twice.
5. An agent with several seats gets a win rate per seat. In a two-agent match the z value
   has the same size on both sides, with the sign turned.
6. The SE treats the win rate as normal, as every bb/100 figure does. With few deals and
   rare huge pots the true spread is wider than the SE says. The 24 identical-agent matches
   of the tests, a few thousand hands each, stay within 1.9 SE.
7. AIVAT is reported, not used to judge: the gates read the main figure until the checks in
   `docs/research/experiments.md` ("Phase 7: AIVAT in the arena") show it unbiased. Its
   corrections for an agent's own choices are only as honest as the chances the agent
   reports; `unexplained_decisions` above 0 means they can't be right.
8. Not built yet: uneven stacks, and a hand history file. A `Scorer` sees every finished hand
   and could write one. The bridge to Python for B0 is built (`engine/crates/py`).

## Layout

| File | What |
| --- | --- |
| `src/player.rs` | `Player`, `View`, `Agent` |
| `src/hand.rs` | `play_hand`: one hand between players, illegal actions replaced and counted; `play_hand_recorded` keeps the chances each player reported (`Decisions`) |
| `src/runner.rs` | `MatchConfig`, `run_match`: rotations, seeds, threads, the sums and the SE |
| `src/equity.rs` | `Pots` (showdown pots as nlhe pays them) and `all_in_equity` |
| `src/luck.rs` | `Scorer`, `HandRecord`, `ActualChips`, `AllInEquity` |
| `src/aivat.rs` | `Aivat`: the AIVAT scorer, its check-down values and `Facing` |
| `src/report.rs` | `MatchReport`, its JSON and its text table |
| `src/bots.rs` | The test bots, the Chen score, hand strength |
| `agents.json`, `src/names.rs` | The one list of agent names |
| `src/simbots.rs` | The Python simulator's bots and tables |
| `src/session.rs` | `play_sessions`: the same players for 300 hands, then a new table |
| `src/ranker.rs` | `EvalRanker` (nlhe's own, the `eval` crate behind its `HandRanker`, re-exported) and `to_eval`, an nlhe card as an `eval` card |
| `src/bin/arena.rs` | The command line |
| `examples/variance.rs`, `examples/speed.rs` | The tables above |
| `tests/` | `matches.rs`, `equity.rs` and `aivat.rs` |
