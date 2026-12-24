# One bot with both, on the outside bot's file

**Not started, because search on the river alone failed on B** (24 December, 16:45 UTC; `../../../outside_bot/river/RESULTS.md`, on `claude/outside-river-1` until that is in main).
With nothing won by the river there is nothing to add to the council. The script and the reading are tested and stay for a better searcher.

24 December 2026, $0, two free machines. **Written and pushed before the first hand.** Passing here adopts nothing: the exam does.

B is the outside bot's file of 28 GB, played by our own reader. The question is the one of `../PLAN.md`, asked on B: is the council plus search on the river at least as good as the
better of the two alone at every table, and how much of the two gains adds up? If it is, the version for the exam is B with both.

## The players

One seat of six, the same cards, the same five others, 300 hands a session.

| Name | What it is |
| --- | --- |
| `file` | `plcp:B` |
| `council` | The safer council on it: `council:plcp:B&map=1&kinds=GTDR&notes=on&gate=on&pays=0.06&credit=7.5&hedge=0.3&salt=1&asked=12&set=0&home=seat` |
| `river` | Search on the river: `over:streets=river&blind=0.2@plcp:B` |
| `both` | The council's name with `&river=0.2` at its end |

All four draw their moves with the bot's own numbers, so they play the same hand up to the first move that differs. A test holds that
(`engine/crates/search/tests/council_name.rs`): without anybody to ask, `both` plays the same hands as `river`, to the last chip.

**The tables are those of B's river match** (`../../../outside_bot/river/PLAN.md`): `ours`, five of the same lab file; `copies`, five of plain B; and the exam's three weak
kinds, `formula`, `amateur`, `learned`.

## Fewer hands for the same answer

What the river alone adds at each table is being measured by B's river match, with 1,600 to 3,200 sessions a table. I use that to take the luck of the cards out:

- Here the river alone wins so much over the file, and in its own long match so much. The difference between the two is luck, and `both` minus `council` had the same luck on the
  same cards. So a share of that difference is taken off again.
- The share is the one that leaves the smallest error, calculated from this match's sessions. In `../PLAN.md`, on our lab files, it is always the whole. **On B that would make the error larger**
  at `formula`, where the pilot's two swings hardly go together.
- Tried on 600 invented matches with a known answer: right on average, and the error it states is the true one.

## The rule, read once, when both machines are finished

It is code (`read.py`, tests in `app/tests/test_search_next.py`). **"Both together it is" if all of these hold:**

1. At every weak kind: `both` minus `council`, and `both` minus `river`, each above -1 bb/100 with two errors counted.
2. Over the two strong tables, each counting the same: `both` minus `council` above 0 by 2.5 errors.
3. At `ours` alone it is above zero. `copies` are B itself, and a win among copies is never called strength by itself.
4. No illegal move, in either match.

Otherwise the word is "not shown", with the table's name.

- **Points 2 and 3 lean on B's river match.** If search on the river fails there at the strong tables, it will most likely fail here too, and that isn't a second, independent proof.
- `both` against `river` is read from this match alone. It needs no help: the council wins a lot at weak tables.

## Sizes, and what they can see

From a pilot of 12 sessions a table (seed 1,316,660, with a lab file of mine at `ours`). Read for time and spread only.

| Table | Sessions | A session swings by: both minus council | Error to expect, corrected | both minus river, error |
| --- | --- | --- | --- | --- |
| `ours` | 200 | 29 | 0.4 | 0.2 |
| `copies` | 200 | 28 | 0.6 | 0.0 |
| `formula` | 600 | 17 | 0.6 | 0.6 |
| `amateur` | 600 | 17 | 0.6 | 0.9 |
| `learned` | 600 | 23 | 0.5 | 1.4 |

- **No illegal move** in 60 sessions. Among copies of B the council never acted: `both` played just like `river`. At `ours` it hardly ever did.
- **Point 1:** if the river adds 1 bb/100 at every weak kind and nothing is lost, all three pass 82 times in 100. At 1.5 it is 97. If it adds nothing, about 1 in 12.
- **Point 2:** the error over the two tables is about 0.4. A true lead of 1 passes about 55 times in 100, one of 1.3 about 8 in 10, one of 1.5 over 9 in 10. More hands here wouldn't help much,
  the river match's own error is most of it.
- **Time:** about 55 core seconds a session, so **about 4 hours for each of two machines**. On a machine with 16 GB of memory the file doesn't fit in, and the first quarter of an hour goes
  slowly, until the parts in use are in.
- Seed 1,316,668, a tuning seed of the exam, unused before. The streams are the river match's.

## The commands

On the branch `claude/council-river-1`, on a machine that has B, after its river match. The script builds the program, plays, and pushes its lines to
`claude/both-outside-$M`. The same command goes on after a stop.

**The machine that has the river match's lab file.** `LAB` has to be the very same name as there:

```
M=1 B="FILE.plcp?tables=DIR" LAB="blueprint:LAB.bps?tables=DIR&read=never-all-in+near-all-in&map=1" TABLES="ours copies learned" \
  bash docs/research/runs/search_next/both/outside/run.sh
```

**The other one:**

```
M=2 B="FILE.plcp?tables=DIR" TABLES="formula amateur" bash docs/research/runs/search_next/both/outside/run.sh
```

A third machine can take a part of a table: `STRONG=` and `WEAK=` say how many sessions, and every machine has its own `M`.

The reading, once, when both say "finished". It refuses to read before all sessions are there, of this match and of the river match:

```
python3 -I docs/research/runs/search_next/both/outside/read.py lines-1.jsonl lines-2.jsonl --river strong.jsonl weak.jsonl
```

## What it can't show

- `ours` is a lab file, much weaker than R4. Search may win more from it than from full-size files. `copies` are B itself.
- The exam's own strong files, other seatings and the attackers. The exam asks those by itself.
- The weak kinds are of the exam's own making, on a tuning seed.
