# Is the outside bot's file better with search on the river? The plan

24 December 2026, $0, two free cloud machines. **Written and pushed before the first hand of the match.** The answer: `RESULTS.md`.

B is the outside bot's file of 28 GB, played by our own reader (`../READER.md`). Tonight's exam could get it with our search on top: on the river, in pots of two, the
hand is worked out on the spot in place of read from the file. If that version wins here, it goes into the exam as `b-river`, in place of plain B. Passing here adopts nothing.

## What is played

One seat of six changes hands between two versions, on the same cards:

| Version | Name |
| --- | --- |
| `file` | `plcp:FILE?tables=DIR` |
| `river` | `over:streets=river&blind=0.2@plcp:FILE?tables=DIR` |

| Table: the five others | Sessions of 300 hands | Stream | Played by |
| --- | --- | --- | --- |
| `ours`: our lab file, 452.8 million rounds, 10 card groups | 2,200 | 1 | this session |
| `copies`: plain B | 2,200 | 2 | this session |
| `formula`, `amateur`: two of the exam's three weak kinds | 1,600 each | 3, 4 | the second machine |
| `learned`: the third | 3,200 | 5 | this session, after the strong tables |

Seed 1,316,681 (the exam's tuning range, unused before). `river` draws its moves with the same numbers as `file`, so the two play the same hand until the first
river decision that is searched.

**Changed at 14:25 UTC, before the first hand at a weak table:** the weak tables had 800 sessions each. With the pilot's spreads a version that truly gains 1 bb/100 would have
passed all three only 27 times in 100. The strong tables had started and nobody had looked at their figures. The rule is unchanged.

**Changed at 15:46 UTC, before anything was read:** sessions 1,000 to 1,599 of `formula` and `amateur` are played by this session (`START=10`), 0 to 999 by the second machine, which is
slower than planned. Same seed, streams and session numbers.

## The rule, read once, when everything is played

**`river` passes if all three hold:**
1. Over the two strong tables together, each counting the same, it is ahead of `file` by at least 2.5 standard errors.
2. At `ours` alone its figure is above zero.
3. At each weak table its figure minus 2 standard errors is above -1 bb/100.

Otherwise it fails. An illegal move stops the reading until it is explained. The figure is the plain one, `river` minus `file` in bb/100, by session (`read.py`,
tests in `tools/outside_bot/tests/test_river.py`).

**The second condition is mine**, added to the proposal I was given. `copies` are B itself, and a win among copies is never called strength by itself (`CLAUDE.md`).

## Before the match: a look and a pilot

Seed 1,316,682. **Their results aren't read, only whether it works, the spread and the time.**

- **No illegal move**, and every river decision in a pot of two was searched: 1,354 of 1,354, 1,198 solves. None was left to the file. Those in bigger pots are the
  file's, as they should be.
- **Where B has nothing stored on the river:** 2 of those decisions. They are searched as well. The others' hands are then guessed with B's own rule for such spots.
- **Time:** 27 to 43 seconds for 32 sessions with 4 threads, about 4 to 5 core seconds a session. That is below the 6 at which the sizes would have been halved, so they stay.
- **Spread of a session's difference:** `ours` 19, `copies` 32, `formula` 18, `amateur` 23, `learned` 30, from 32 sessions each, so these are rough.
- The search session's own match had 23 among strangers and 17 to 22 at weak tables (`../../search_next/river/`).

**What that can show:** an error of about 0.4 to 0.5 at `ours`, 0.4 to 0.7 at `copies` and 0.35 together. A true gain of 1 bb/100 over the two passes condition 1 about 6 times in 10, one
of 1.3 about 9 times in 10. At the weak tables the errors should be about 0.45, 0.57 and 0.53. A version that gains 1 bb/100 at each then passes all three
89 times in 100. **One that is exactly as good as plain B passes only 11 times in 100**, so it needs a real gain there too.

## What it can't show

- `ours` is a lab file, much smaller than R4 and R+, which the exam uses. Search may win more from it than from them.
- Nothing about attackers. The exam asks that by itself.
- One seat of six only, 100 big blinds, no rake.

## The commands

Once, **on this branch**: `cd engine && cargo build --release -p exam`. Only here does `river` draw its moves as `file` does (`agent_beside` in
`engine/crates/outside/src/plcp/reader.rs`). Without that the two play different hands from the start and the errors are larger. The exam needs it too if it seats `b-river`. The same command goes on after a stop. `OUT` is a folder outside the repo.

This session:

```
B="FILE.plcp?tables=DIR" LAB="blueprint:LAB.bps?tables=DIR&read=never-all-in+near-all-in&map=1" OUT=~/river TABLES="ours copies" T=4 \
  bash docs/research/runs/outside_bot/river/run.sh      # and then the same with TABLES="learned"
```

**The second machine**, on the branch `claude/outside-river-1`, with B's file and its card tables (200 groups) where they are there:

```
B="/path/to/B-local-2e10.plcp?tables=/path/to/buckets-200" OUT=~/river TABLES="formula amateur" T=4 \
  bash docs/research/runs/outside_bot/river/run.sh
```

It needs about 65 minutes. It writes `~/river/lines.jsonl`: one line for 100 sessions of one table. Push that file as `docs/research/runs/outside_bot/river/results/weak.jsonl` on
its own branch. Mine is `results/strong.jsonl`, with `learned` in it too. Then: `python3 -I read.py results/strong.jsonl results/weak.jsonl`.
