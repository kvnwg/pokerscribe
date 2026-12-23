# exam: the exam every new version sits

Approved on 23 December 2026 (decision 1 of the engineering audit). This crate holds the weak
tables. The job that plays them, and the scorecard, come next.

## The weak tables

A table is five weak players for a session of 300 hands. Then a new table comes. There are three
kinds, and a table has one kind:

| Kind | What it is | Where its numbers come from |
| --- | --- | --- |
| `formula` | The simulator's bot formula, every player with numbers of their own | How often to play, raise and raise again: how widely real people differ. After the flop: near the tuning bots |
| `amateur` | Hand-written habits: likes suited cards, limps, a favourite bet size, calls with a pair, chases, sometimes calls "to see" | Written by hand, checked against real people's shares |
| `learned` | Players learned from recorded hands | Its own files, `data/README.md` |

Nothing comes from the held-out bots. The audit's own random formula players used the held-out
wildcard's ranges, so they were not taken over.

**Three ranges of seeds** (`docs/research/seeds.json`):

| Range | Seeds | For |
| --- | --- | --- |
| tuning | 1,316,601 to 1,316,700 | Anyone who builds or chooses |
| judging | 1,316,701 to 1,316,800 | Deciding about a version, nothing else |
| sealed | 1,316,801 to 1,316,900 | The final validation. Refused without `--open-sealed WHY` |

A seed belongs to one range, and each range has learned players from files the others never saw.

## Use

```bash
cd engine
```

How often each table folds, calls and raises, beside real people:

```bash
cargo run --release -p exam -- tables --seed 1316603
```

In code: `exam::table(Kind::Learned, seed, number)` gives the five players of a table, ready for
`arena::play_sessions`.

## Tuning seeds used

| Seed | Use |
| --- | --- |
| 1,316,601 | The pinned bot decisions (`tools/pin_simbots.py`) |
| 1,316,602 | A longer check of the same |
| 1,316,603 | `exam tables`, while the ranges were chosen, and a test |
| 1,316,604, 1,316,605 | Tests |

## How they compare with real people

Percent of decisions, 12 tables a kind, 2,000 hands each (seed 1,316,603):

| Players | Before the flop: raise | call | fold | Bet when nobody has | Facing a bet: fold | call | raise |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `formula` | 10 | 14 | 72 | 25 | 66 | 33 | 1 |
| `amateur` | 10 | 19 | 66 | 40 | 54 | 40 | 6 |
| `learned` | 15 | 10 | 74 | 35 | 56 | 35 | 9 |
| Real people, six players (the tuning files) | 14 | 11 | 73 | 35 | 55 | 35 | 10 |
| Real people, tables of 2 to 10 (the audit) | 14 | 14 | 69 | 36 | 53 | 37 | 10 |

- The formula hardly ever raises a bet. That is the formula, not the numbers: it only raises with
  hands near the top of its scale.
- Matching these shares doesn't make a player human. The audit found players who matched them and
  still foretold real hands worst of all. So the learned players are scored on hands too, below.

## The learned players

Bits needed to foretell a player's hand, lower is better. The test: 40,410 player-hands from
people of another site, in none of these fits.

| Players | Bits |
| --- | --- |
| Tuning, judging, sealed | 1.405, 1.407, 1.410 |
| 12 types learned from that other site itself, stacks known | 1.406 |
| The same, stacks ignored | 1.399 |
| One type for everybody (tuning files) | 1.472 |

- The three sets are about as good as one learned from the site being tested, so they describe
  people in general and not one site.
- Ignoring the stacks does no harm here, which matters because the exam's site doesn't record them.
- These readings have no error bars. They check for a mistake and don't rank close sets.

**What to know before using them**

- The learned tables look alike: two or three types hold most seats, as they did in 2009. The
  amateurs and the formula players differ more from table to table.
- They play every hand as if stacks were 100 big blinds, and they don't adapt to anybody.
- They are people of 2009 at stakes of $1 and up, so not the weakest players there are.
