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

The practice on 26 December, 02:48 (320 hands at `formula`, sessions of 40): `odd` 0 in both arms, 1.64 core seconds of thinking a hand, 2.2 with everything, 5 GB of memory. So a kind should get **about 36,000 hands, 120 sessions**, fewer if its machine starts later. (03:25: the first real sessions, with other work beside them, are slower. 25,000 hands are more likely here. That makes each error below 1.2 times larger.)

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

A machine with 4 cores, 15 GB of memory (it uses about 5, and less than 2 (E) on code from 04:20 UTC on, where all players in the program share one copy of the file) and 8 GB of disk. The same command goes on after a stop and plays no session twice. It packs the rows unread into `rows/KIND/`: that folder gets committed.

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

## Safety: what search under the council changes for an attacker

**Since 26 December, 10:28 UTC, this test is played for the bot that sits the exam, `C`: [`FOOLED.md`](FOOLED.md).** `C` passed, and so did `D` (every street). The one below, for `full`, stopped at 24 of 32 replayed sets and stays unread.

**In plain words.** The council believes its notes. Somebody could act like a beginner for a few hands, wait until the council trusts them, and then use what they know. Today's council is safe enough against that, because whoever wants to fool it has to pay first. Now search sits under it. Does that make fooling it worth more? And does the council take a good thinker for a beginner? Both get measured. The first look at the code is good news.

### What the code says

| Question | Answer | Where |
| --- | --- | --- |
| What is the bot for somebody it has no notes about? | **The searcher, exactly.** With `pays=`, as in our bot's name, somebody without an account has paid nothing, and the council plays as the file before it asks any model (`Council::everybody_paid`). So the searcher plays every hand. (Without `pays=` that wouldn't hold: such a council can open within one hand.) After a stranger's first hand there are notes, and the credit covers some open hands: that is the strike below. Tonight's `attackers` part of `../search_road/` therefore already speaks for this bot, as long as nobody has fooled the notes | `search::both::Read`, test `read_without_notes_it_is_the_searcher`: the same chances for every hand, to the last digit |
| Can search get into the notes, or into the account? | **No.** Both are the council's own, made from public moves and shown cards and priced with the file | `council::agent::Adviser` never sees the searcher; test `its_notes_are_the_councils_own` |
| How often can the council open? | As often as today: the account and the credit are the same | the same |
| What does an open hand cost? | **Not known.** Two things are new. What the attacker loses by facing search is gone in the hands in which the council speaks. And after a move of the council's, search still believes that our hands are the file's, so its picture of the rest of the hand is a little wrong | measured below |
| Is a player who thinks "like our file" for the council? | **Not known.** The gate asks whether somebody plays as our file does, and a bot that thinks doesn't quite | measured below |

### The strike, measured (`safety.sh`), its rule written before the first counted hand

- **Who strikes:** `trap6`, the strongest strike known, and `fcpa6`. They know our file, the search, the council, its notes and which bots are open. They don't see cards.
- **At whom:** five bots with both, whose notes stay as they were after somebody checked and called up to one blind for 5 to 40 hands at five councils on `big-tree`. 16 such sets of notes, each the first in its session with at least three of five councils open, 100 hands each for each attacker.
- **S, a strike:** what the attacker wins more a hand from the open bots than from five bare searchers on the same cards, by the forks. Beside it the same for today's council, open against closed.
- **Over a session:** in a planned session of 300 hands at most 8% of the hands are open (`../council/planner/README.md`: 7% to 8%). So the trick is worth at most 8 x S bb/100.

| Reading, once, for each attacker, `odd` has to be 0 | The answer |
| --- | --- |
| 8 x (S + 1.645 errors) is below 5, and S isn't above 0.30 by two errors | **It holds** its bar on `big-tree` at today's price |
| S is above 0.30 by two errors | **The price is too low.** An open hand costs a faker 0.30, so paying again and again may pay, and then 8% is no upper limit. The page names the price that would cover it |
| neither | **Open** |

- **Among thinkers:** the council among five that think at full strength and have no council, 8 sessions of 150 hands. How often would it make another move than the file, and what do those moves win or lose? Said, not judged. It isn't exact: in the play-outs the five play on as the file, because letting them think there too takes hours for a few hands (tried at 04:07, stopped after 7 minutes without a result). For this reason the plan was changed here, before any counted hand: before, the bot with both and the searcher sat there too. 1,200 hands show a leak of some bb/100, not one of 1.
- **What stays open whatever comes out:** a live attacker who plans the whole session against the bot with both; whether acting weak costs less against search than against the file; other ways of acting weak.
- Practice (8 hands for each attacker, 20 among thinkers, never counted): `odd` 0 in all three parts, 5 to 8 core seconds a hand, 1.2 GB of memory.

#### The 26 odd ones: found and mended before any figure was read (26 December, 08:25 UTC)

**In plain words.** The bot at the table plays the right move. But when somebody asked it "what would you do here with every hand you could hold?", it forgot a few hands, and a few times it answered for a table with the button in another chair. The check that both answers agree rang 26 times in 12,295 decisions, and that is what the check is for.

| | Point 1: hands left out | Point 2: the turned table |
| --- | --- | --- |
| What | The council, read by itself, doesn't judge hands that its own earlier moves would hardly have brought here, and says the file's chances for them. Under the bot with both some of those moves were the searcher's, so the bot does hold such hands. It was read as playing the file where it plays its council | The council's reader sets the button into the first chair before it asks the file, and the file rounds a bet it doesn't know by the chairs' numbers. Held against the file at the real table, a silent council then looks as if it spoke, and **the searcher wasn't asked** |
| Who found it | The manager, the session that played the rows (`safety/ODD.md` on `claude/exam-four-1`) and I, each alone; I replayed two table numbers with three odd ones each, and all six are this | The session that played the rows |
| Does `odd` show it? | Yes, all 26 | No: both ways of asking do the same |

- **The mend:** one reader for every bot whose notes lie open, `council::seated::AsSeated`: it asks about the table as it is and judges every hand it is asked about. It is what the weak tables used all along (`ThisHand`), moved into the council's crate. Tests `all_its_hands_at_once_and_the_one_it_holds` and `a_silent_council_leaves_every_spot_to_the_searcher`: each finds its fault in the old way and nothing in the new one. The play-outs for the bot with both take a third of the time as well.

| Rows | Touched? |
| --- | --- |
| Safety, the bot with both, notes open | **Yes, by both points.** Played again |
| Safety, the council alone, notes open | Not by point 1. By point 2 only so far that it rounds with other dice: noise, no lean. Played again all the same |
| Safety, the searcher alone | No |
| The three weak kinds of tonight, and the council among five that think | **No.** There the bot keeps notes of its own and is read by the right reader. Counted before 09:00, and nothing else: `odd` 0 in 75,006 decisions of 88 formula sessions |
| The exam's kit | **No odd one can come up there, with the mend or without.** Its attackers know nobody's notes, so for them the bot is the searcher and the council isn't asked; its weak tables use the right reader. One harmless thing: today's best bot with the council, read by the attackers, still goes by the turned table. For them that council is the file with other dice for its rounding: a little noise, no lean |

- **The rows.** On the same cards the old program gives the other machine's row again to the last digit, so nothing else differs between the two machines. The two open bots of all 32 sets are played again here with the mended program (`safety_again.sh`), on the same cards and dice, and take the place of the old ones. This was decided before any average was looked at. How much the faults had changed is told with the result.

**Start:** another machine plays it on 26 December, about 05:15 to 07:15 UTC, and its rows are read at once: they have nothing to do with tonight's deciding test. **Only with the script of commit `0f725787d` or later.** The one before it would sit for hours in its last part.

```text
bash docs/research/runs/one_bot/safety.sh
```
