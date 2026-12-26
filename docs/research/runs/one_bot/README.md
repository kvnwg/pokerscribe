# One bot with both: the council and full search (26 December 2026, $0)

**Status: the plan, written before the first counted hand. Rows are packed unread and opened once, after 09:00 UTC. Nothing here adopts a bot.**

## In plain words

We have two good helpers for our player. One, the **council**, watches the others and spots who plays badly. The other, **search**, thinks each hand through before it moves. So far they never sat in the same chair at full strength. Here they do: the council is asked first. If it wants another move than our file, that move is played. If it has nothing to say, search thinks.

The question: **does the pair do at least as well against weak players as the council does alone?** It must not fall behind, or the exam would refuse it.

## Who plays

| | |
| --- | --- |
| The file | `big-tree` (sha256 starts with 05a2ae68), its bets read by `never-all-in+near-all-in`, 200 card groups |
| `council` | Today's best bot: `council:FILE&salt=1&home=seat&pays=0.06&credit=7.5` |
| `both` | The same council. Where its chances are the file's, `full` of `../search_road/PLAN.md` plays, setting for setting |
| The table | One of the two among five weak players of one kind: `formula`, `amateur` or `learned`. The exam's **tuning** players only (seed 1,316,700), never the judging ones. A new table every 300 hands, and the council's notes start empty at each |

Both bots play the same tables with the same cards.

## How it is counted

By the forks (`../exam/thinker/README.md`): wherever a bot's chances differ from the plain file's, both ways are played on 300 times with the file in the seat, and the differences are added up. On average that is exactly what the bot wins more than its file.

| Choice | Which way these rows use | Why |
| --- | --- | --- |
| The bot's own hand | **Averaged over all it could hold, and so are the others'**, by `exam::minds` of `claude/exam-thinker-1` | Within one hand the notes stand still, so the council is a fixed strategy there. What it says for all hands at once is never at odds with what it said at the table (`odd` counts that, and has to be 0). Their 12 quick tests pass here, on the merged code. The 15-minute one (forks against chips for a council with notes) runs here when the rows have ended, before they are opened |
| Small pots | **Every hand is looked at.** None is skipped | The way in that code for a bot with a memory isn't exact: in a skipped hand search rests, so other cards get shown and the notes differ a little. "Small pots" below has an exact way, which isn't used here |
| The code | One implementation, `engine/crates/search/src/both.rs`, in this program, the arena and the exam | Tests there: with a searcher that changes nothing it is the council to the last digit, with a council that changes nothing it is the searcher |

## Sizes

By the clock, not by the result: 4 cores a kind, sessions begun in the order of their numbers until 08:30 UTC, those that have begun played to their end. Nobody looks before 09:00. Only the numbers 0 to N without a gap are read.

| Kind | Seed | Machine |
| --- | --- | --- |
| `formula` | 1,319,481 | this session's |
| `amateur` | 1,319,482 | one that the manager starts |
| `learned` | 1,319,483 | one that the manager starts |
| practice, read at once, never counted | 1,319,484 | this session's |

The practice on 26 December, 02:48 (320 hands at `formula`, sessions of 40): `odd` 0 in both arms, 1.64 core seconds of thinking a hand, 2.2 with everything, 5 GB of memory. So a kind should get **about 36,000 hands, 120 sessions**, fewer if its machine starts later.

## The rule, written before the first counted hand

First the checks, for each kind. If one fails, the row says nothing until the cause is found:

1. `odd` is 0 in both arms, and no session ended with an error.
2. Forks and chips are apart by less than 3 errors, for each arm.
3. At least 40 sessions without a gap.

Then x is `both` minus `council` in bb/100, counted by the forks, and e its error over the sessions:

| At each kind | The answer |
| --- | --- |
| x - 2.5 e above -2 | **Not behind.** The exam's bar for a weak kind is likely to hold there |
| x + 2.5 e below 0 | **It loses something.** Below -2: it would fall behind |
| neither | **Open.** The page then says how many hands it would take |

If x - 2.5 e is above 0 as well, `both` is **ahead** there. Said beside it, deciding nothing: the mean of the three kinds, each street's share, the noise of a hand, the core seconds a hand, and what looking less often at small pots would save.

**How likely an answer is.** The noise of a hand decides, and 320 hands don't tell it: rare big pots make most of it. The exam trial's rows with search at weak tables had 1.0 to 1.8 bb a hand. The chance that a kind comes out as "not behind", with 36,000 hands:

| If the truth is (bb/100) | Noise 1.0 (e 0.53) | 1.5 (e 0.79) | 1.8 (e 0.95) |
| --- | --- | --- | --- |
| +0 | 90% | 51% | 35% |
| +1 | 100% | 90% | 74% |
| +2 | 100% | 99% | 96% |

So "open" at one of the three kinds is no bad sign. It means that the night was too short.

What this can't say: how it does among strangers (`../search_road/PLAN.md` asks that tonight for search alone), at the exam's own judging players, or against somebody who plans to fool it.

## How to start a row

The bot's file has to stand at `~/bots/big-tree/strategy.bps`. Then, from the repository's root on this branch:

```text
KIND=amateur bash docs/research/runs/one_bot/rows.sh
KIND=learned bash docs/research/runs/one_bot/rows.sh
```

A machine with 4 cores, 15 GB of memory (it uses about 5) and 8 GB of disk. The same command goes on after a stop and plays no session twice. It packs the rows unread into `rows/KIND/`: that folder gets committed.

## Small pots, looked at less often: how to do it right for a bot with a memory

**In plain words.** Most of the thinking goes into small pots, and most of the noise comes from big ones. So one would like to skip many small pots and count the others more. A bot without a memory may do that. Ours takes notes, and if it dozes in the small pots of its own session, its notes are somebody else's. **So let it play its session wide awake, and deal a few more hands beside each one, which nobody writes down.** There it may skip as much as it likes.

| Way | Exact? | What it costs |
| --- | --- | --- |
| Rest in small pots of the session itself (`--whole-from 20`) | No. On Leduc the count is off by up to 0.006 antes in two hands: small, but nobody knows how small for our bot | The least |
| Two sessions side by side, one resting and one not, and the difference added | Yes, but my estimate is that the sessions played twice eat up what the skipping saves | About the same as no skipping (E, not tried) |
| **Hands beside the session (`--side 4 --whole-from 20`)** | **Yes.** Within a hand the notes stand still, so the bot is a fixed strategy there (`Remembers::this_hand`). A hand beside the session reads the notes and never makes one | Each hand of the session thinks in full, the 4 beside it at the cheaper rate |

What is proven, in `engine/crates/exam/tests/forks.rs`:

- **In exact arithmetic on Leduc**, over two hands, for ten made-up bots whose second hand depends on a note about the first: the whole session and the hands beside it give the bot's gain to 1e-11. Resting doesn't, so the test can tell the two apart (`a_bot_that_remembers_may_rest_only_where_nobody_writes_it_down`).
- **With the program's own code**, for a bot whose note changes all it does, 400 tables in both seatings: the same mean within the errors, and no noisier (`hands_beside_the_session_have_the_same_mean`).

**What it saves.** In the practice (320 hands, so a rough figure) skipping with the best chances got the same error for 46% of the thinking. With K hands beside each one that becomes (1 + 0.46 K) / (1 + K): 64% for K = 2, 57% for K = 4, 52% for K = 8. The one limit: hands beside a session share its table and its notes, so many of them say little new about other tables. K from 2 to 4 is the sensible range. The rows of tonight will give the real figure (`read.py`, last line).
