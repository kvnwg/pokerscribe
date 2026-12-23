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

