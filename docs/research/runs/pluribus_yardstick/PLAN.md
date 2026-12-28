# The matches: our thinking bot and the yardstick

**Written 26 December 2026, 03:03 UTC, before the first counted hand.** $0, free machines with 4 cores. It adopts nothing, changes no gate and starts nothing paid. ± is one standard error, bb/100.

**In one sentence:** two bots with the same book think in two ways, ours and the way Pluribus's makers described; which way wins more, by how much, and what is only the clock?

## Who plays

| | |
| --- | --- |
| **The file** | `big-tree` in its small form (sha256 05a2ae68...). It lies beneath both bots and is the zero that both are counted from |
| **`full`** | Our thinking bot, exactly as in `../search_road/PLAN.md`: pots of two on the flop, turn and river, leaf values `98/16/s60` and `48/400/s200`, stop at 0.4% of the pot, 20% blind guess, plays the average |
| **`yard`** | The yardstick (`README.md`, section 2) |
| **`yard, small pots`** | The same, but the file plays pots of three and more. It explains what the thinking in big pots brings |
| **`yard x10`** | The yardstick with about ten times the time: 490 drawn cards with 32 partners and 200 classes on the flop, the turn to the end of the hand, stop at 0.1%, ten times the rounds in big pots (3,000) and before the flop (2,000) |

**What the two share and what not.** In pots of two they use the same solver with the same settings. They differ in five habits:

| Habit | `full` | `yard` |
| --- | --- | --- |
| Plays | the average of the thinking | its last round |
| Guess about the others' hands | the book, plus 20% "could be anything" | the book until the first thinking, then the average of its own thinking. Nothing blind |
| After a strange bet | its own earlier moves of the round stay as played | everything is thought through again |
| Pots of three and more | the book | thinks |
| Before the flop | the book | thinks after a strange raise with four or fewer left |

So a small gap is the likeliest answer. That is said here before anybody has looked.

## The rows

Counted by `../exam/thinker/README.md`: a bot plays its hands, and wherever its mix of moves differs from the file's, both are played out 1,000 times with the file in the seat. The figure is "all hands averaged"; the plain chips stand beside it as a check. A table number is 20 hands and is the unit of the error.

| Row | Who sits where | Seed | Asks | Hands wanted | What it can't see |
| --- | --- | --- | --- | --- | --- |
| `outside` | `full`, `yard`, `yard, small pots` in turn, on the same hands, among five of the outside bot | 1,318,932, table numbers from 0 upwards without gaps | Which way wins more from strong strangers? | 8,000 or more, up to the search match's 40,000 | Only one kind of strong stranger. It gives strange bet sizes, which is where the two differ most |
| `among-yards` | one `full` among five `yard` | 1,319,135 | Who wins when they meet? | 8,000 | Relatives: the same book, so the guess about hands is nearly right. Nothing about strangers |
| `among-ours` | one `yard` among five `full` | 1,319,136 | The same from the other side | 8,000 | The same |
| `formula`, `amateur`, `learned` | `full` and `yard` in turn among five weak players of the open tables (tuning seed 1,316,700) | 1,318,934 to 936, table numbers from 0 upwards without gaps | Which way wins more from weaker players? | up to 10,000 each | Neither learns about them. The council isn't here |
| `ten` | `yard` and `yard x10` in turn, among five of the outside bot | 1,319,137 | How much is only the clock? | 2,000 | 2,000 hands see a gap of 3, not one of 1 |
| `whole`, later | our whole bot (council and thinking) beside `yard` at the weak tables | 1,319,138 to 140 | What does it bring that ours adapts? | set when that bot exists | |

**`outside` and the three weak tables play the hands of the search match** (`../search_road`, with the manager's word; the weak tables since 03:27 UTC, before their first hand; `outside` changed at 03:15 UTC, before the first hand of this row). That match plays `full` on them already, so these rows only play the yardstick and are paired with it number by number. At the weak tables it will have about 500 numbers, 10,000 hands a kind. Before that it was checked that their engine and this one give the same `full` to the last digit, and that a bot's row doesn't depend on who else is counted beside it (among copies, and at each of the three weak tables on 40 practice hands). Three things hold for these rows: the seat is **frozen** at commit d69e2bd17, nothing in it is changed after a figure from these hands has been seen, and nobody here opens `full` or river search before the search match is read by its own rule (09:00 UTC at the latest). They play as many numbers as the machines manage, and the page says how many.

**Where two bots meet** (`among-yards`, `among-ours`) every seat that differs from the file has forks, and all are counted in the chips of the one who sits alone. Six files win nothing from each other, so the sum is what the one wins from the five (`engine/crates/exam/src/forks.rs`, "Two bots against each other"; checked on small games to the last digit).

Never the held-out tables, never the sealed seeds.

**The size:** practice hands (seed 1,319,124, 70 to 80 a row) spread by 0.6 to 0.7 big blinds a hand at the direct rows. 8,000 hands then give ±0.7 to ±0.8, and the two direct rows together ±0.5. At a weak table the difference of the two bots spreads by about 1.2, so 6,000 hands give about ±1.5 a kind and ±0.9 for the three together. That tells a gap of 2.5 there, not one of 1.

**The cost:** a hand takes 3 to 5 core seconds of thinking a bot. `outside` is about 18 core hours, the two direct rows 15, the three weak tables 27 to 37, `ten` 25: about 90, and one machine has 35 until noon. So helpers are asked for. Without them the main machine plays what it can in the order of the table and the errors are as much larger.

**Before the first counted hand of a row:** 80 practice hands (seed 1,319,124; `outside` 1,318,952, the search match's practice seed, where the two engines are compared as well), read by `programs/check.py`, which doesn't print who wins. `odd` must be 0, the plain chips must lie within 3 errors of the forks, and the spread must be under 1.5 big blinds (4 at `amateur` and `formula` since 06:40 UTC, see below). Else the row waits and the reason goes on the page.

**The practice, 04:07 UTC: passed.** Both engines give the same `full` at the outside bot's table too (40 hands of the search match's practice seed). 80 practice hands a row: `odd` 0 everywhere; the plain chips lie 1.4 and 0.8 errors from the forks at `outside`, 3.0 at `among-yards` (just inside the limit) and 1.3 at `among-ours`; a hand spreads by 0.2, 0.4 and 0.8 big blinds. On a quiet machine a practice hand at `outside` took 2.3 s for both yardsticks together. Nobody looked at who won.

**The pace, corrected at 06:12 UTC:** a counted hand at `outside` takes about 5 core seconds, not 2.3. By noon that is about 9,000 to 15,000 hands on the main machine, depending on what else it plays, and not the 25,000 that a commit of 04:08 said. Played so far, unread: `outside` 4,000 hands, `among-yards` 1,800, `among-ours` 1,600.

**The practice at the weak tables, 06:38 UTC: `learned` passed. `amateur` and `formula` failed one limit and stopped, and play on since 06:40 UTC with another.** Nobody looked at who won.

| Table | Practice hands | A hand spreads by | `odd` | Plain chips from the forks |
| --- | --- | --- | --- | --- |
| `learned` | 80 | 0.57 | 0 | 0.4 errors |
| `amateur` | 80, then 400 | 2.98, then **1.98** | 0 | 0.2, then 1.0 errors |
| `formula` | 80, then 400 | 0.84, then **1.73** | 0 | 0.3, then 1.1 errors |

- **What failed:** only the limit on the spread, 1.5 big blinds. `formula` had passed on 80 hands and started (10 numbers, 200 hands, unread). On 400 it fails too, so it was stopped again.
- **Why:** now and then a whole stack goes in at these tables. One practice hand at `amateur` swung by 28.8 big blinds, and the forks and the plain chips agree on it (2,881 and 2,905 chips).
- **The limit was set wrong, not the instrument.** It came from the rows among strong bots. Another page had planned the same count for our own thinking bot with 3.0 at `amateur`, 2.4 at `formula` and 1.0 at `learned` (`../lab_machine/search/README.md`, 03:55 UTC).
- **The limit for these two tables is 4 big blinds since 06:40 UTC, by the manager's word, before any counted row was opened.** Why this is allowed: the limit's job is to catch a fault in the instrument. The two real checks for that hold (`odd` 0, the chips within 3 errors of the forks) and stay as they are. Another page had planned 3.0 and 2.4 for the same tables before this practice. And nobody has looked at who wins. All other rows keep 1.5.
- **What it costs:** a wider error. About 2,500 hands a kind give perhaps ±2 for the three weak kinds together, not the ±1.5 hoped for.

## How it is read (written before any counted hand)

The rows are opened **once for the rough figure, at 12:15 UTC**, with the table numbers they have by then, and **once more when they have their full length**. Nobody looks in between. Because there are two looks, "clearly" is 2.8 errors.

1. **Among strong strangers:** `full` minus `yard` at `outside`.
2. **Face to face:** half of (what `full` wins at `among-yards` minus what `yard` wins at `among-ours`).
3. **At weak tables:** the mean of `full` minus `yard` over the three kinds, each counted alike, and each kind beside it.
4. **The words:** "ahead" or "behind" only from 2.8 errors on. Under that the page says "not told apart" and gives the range of two errors to either side. If (1) and (2) point different ways, both are told, and (1) counts for strangers and (2) for relatives.
5. **The big pots:** `yard` minus `yard, small pots` at `outside`. If it is clearly above zero, that is a thing our bot lacks, and the page says so first.
6. **The clock:** `yard x10` minus `yard`.
7. **`odd`** must be 0 in every row, and the plain chips within 3 errors of the forks. If not, the instrument is looked at first.

**An extra line, written at 11:56 UTC on 26 December, before any row of the yardstick was opened.** Since 10:09 UTC the project has a better thinker than `full`: D, which never makes a move that its book hardly ever makes (`../anchored/full/README.md`, +3.50 ± 0.37 at `outside`, 1.25 ± 0.47 more than `full` on the same hands). It played the same hands too. So `programs/better.py` prints D minus `yard` beside the lines above. It replaces none of them: the question was asked about `full`, and D's own result was known when this was written. `yard` was built with `full`'s searcher and without D's fence, as the recipe has none.

**What comes out of it for the real Pluribus** is an estimate, not a result of these rows: section 5 of `README.md`, with every step and its error named.

## Machines

The main one plays the direct rows until the outside bot's file is made, then `outside` and the direct rows in turn. **Since 06:13 UTC it plays the weak tables too, from number 0,** because no helper is free for them before 07:30, with fewer numbers of `outside` a turn, so that no question stays without rows at 12:15. A turn is 10 numbers of `outside`, 5 of each weak table and 3 of each direct row: the manager's order of worth. Written at 06:12 UTC, nothing opened: the mix of rows follows the errors that the practice hands promised, never a figure. Each helper plays table numbers of its own, so nothing is played twice: `programs/helper.sh 1` the direct rows, `2` the weak tables (numbers 150 to 499: 0 to 149 are the main machine's, and the search match has no pairs from 500 on), `3` `ten`. No new piece starts after 12:00 UTC. `programs/read.py`, written before the first counted hand, opens the rows and prints the lines below in their order.

**At 10:08 UTC, nothing of ours opened.** 8,600 hands at `outside`, 1,600 to 1,800 at each weak table, 2,880 and 2,680 in the direct rows. The search match was read at 09:00 UTC by its own rule, so its rows of `full` are unpacked here for the pairing: 700 table numbers at `outside`, 500 at `formula`, 450 at `amateur` and at `learned`, more than the yardstick will reach by 12:00 at any table. What `full` wins there over the file is known since then (+2.25 ± 0.47 at `outside`); the yardstick's side isn't, and no rule below changed after 09:00. **Nobody plays `ten`:** the machine that was to take it plays something else. Unless one takes it, the rough figure uses the guess written in `README.md`, section 5 (+0.7 ± 0.7 for the clock), and says so.

## The second look (written at 12:21 UTC on 26 December, after the first)

The first look was at 12:15 UTC (`README.md`, "The first rough answer"). The plan always had two looks, and "clearly" stays 2.8 errors. The same rows play on since 12:15 UTC with the same frozen seat, unread, up to these lengths:

| Row | Table numbers at the first look | At the second |
| --- | --- | --- |
| `outside` | 510 | 1,000 (20,000 hands) |
| `among-yards`, `among-ours` | 171 and 161 | 400 each (8,000 hands, as planned) |
| `formula`, `amateur`, `learned` | 140, 125, 135 | 500, 450, 450: all that the search match has |

**Done: every row was whole at 02:25 UTC on 27 December and was read once (`README.md`, "The last look").**

They are read once, with everything from the first look in them, when all are full or at 06:00 UTC on 27 December, whichever comes first. The reading rule doesn't change.

## D face to face (the rule, written at 12:31 UTC on 26 December, before the first counted hand)

**In one sentence:** `full` was behind the yardstick when they met. D is `full` that never makes a move its book hardly ever makes. Is D behind too?

Asked for by the manager at 12:23 UTC, after the first look. $0, three free machines.

| Row | Who sits where | Seed |
| --- | --- | --- |
| `d-among-yards` | one D among five yardsticks | 1,319,141 |
| `yard-among-d` | one yardstick among five D | 1,319,142 |

- **D:** `full` with `known=0.01` (`../anchored/full/README.md`). **The yardstick** is the frozen one.
- **The engine is a new one:** this branch, with `claude/anchored-1` (D) and the faster search of `claude/weak-seats-1` (e607d24be) merged in. Before it counts, table numbers that the frozen engine has played have to come out the same to the last digit, and 80 practice hands a row (seed 1,319,124) have to pass the same three limits as every other row among strong bots: `odd` 0, the plain chips within 3 errors of the forks, a spread under 1.5 big blinds.
- **Who plays what:** both rows run beside each other on every machine, so they grow evenly. Table numbers from 1,000 on the main machine, from 2,000 and from 3,000 on the two helpers (`programs/helper.sh 4` and `5`). No number is begun after 13:34 UTC. All that have begun are played to their end, so the clock can't choose among hands.
- **Read once, at 13:45 UTC,** with what is there, by `programs/d_read.py`.

**The rule:** half of (what D wins among five yardsticks minus what one yardstick wins among five D). From 2.8 errors on it says **ahead** or **behind**, else **not told apart** with the range of two errors to either side: the same words and the same bar as for `full`.

**Shown beside it, without a rule:**

- The first and the second half of the hands (every machine's numbers in their order, cut in the middle), because `full`'s loss sat in the second half alone.
- D's figure beside `full`'s -3.51 ± 1.11. The hands are others, so the difference carries both errors.

**The practice, 12:34 UTC. Nobody looked at who won.**

- **The new engine is the old one:** 100 hands that the frozen engine had played (two table numbers of `among-yards`, one each of `among-ours`, `outside` and `formula`) came out the same to the last digit, forks and all. It thinks about five times faster on them.
- **80 hands a row: `d-among-yards` missed one limit by a hair,** a spread of 1.55 big blinds where 1.5 is allowed. `odd` 0 and the chips 1.3 errors from the forks. `yard-among-d` passed (1.09, `odd` 0, 0.4 errors).
- **400 hands a row, played because of that, as at the weak tables this morning: both pass.** Spread 1.01 and 1.05, `odd` 0, the chips 1.1 and 0.0 errors from the forks. The limit wasn't changed. One larger pot weighs a lot in 80 hands. That a second, longer practice decided is a choice made after seeing the first one miss, so it is written down here.

**What it can't see:** the two are relatives with the same book. It says nothing about strangers, and nothing about the real Pluribus by itself. In the estimate it takes the place of `full`'s figure in the line "face to face" for D, by the same steps as before.

## The row with ten times the time: 400 practice hands (written at 13:47 UTC on 26 December, before a counted hand of `ten` exists)

By the manager's word of 13:46 UTC. The limit stays: a spread of at most 1.5 big blinds, `odd` 0, the plain chips within 3 errors. It is read on **400 practice hands instead of 80**, as at D's rows.

**Why:** at 12:39 UTC the row stopped on 80 practice hands. The usual yardstick spread by 3.08 there, the one with ten times the time by 1.39; `odd` 0, the chips 0.5 and 0.3 errors from the forks. The same usual yardstick at the same table spread by 0.95 over 10,200 counted hands. So one big pot made the 3.08. In 80 hands one pot weighs too much.

Nothing else of the row's rule changes. It plays after D's exam.

### More hands, and an average with the guess (decided at 18:22 UTC on 26 December, by the manager's word; asked at 18:19)

No counted hand of `ten` existed when this was written, and nobody had looked at who won.

**Why:** the size and the rule of this row didn't fit each other. `full` minus the yardstick at the same table had an error of ±1.19 on 10,200 hands. If these two spread alike, 2,000 hands give ±2.7. The rule of `README.md`, section 5, put **twice** the row in the place of the guess: ±5.4 where the guess has ±0.7. So the row would have made the estimate for the real one much blurrier, not better.

**What holds now:**

1. After its 2,000 hands and after the longer stretch, `ten` plays on, unread, until 06:00 UTC on 27 December. With the faster engine that may be 15,000 to 25,000 hands: about ±0.8 to ±1.0, twice that ±1.5 to ±2.0. The time is a guess from the old engine's pace.
2. In the estimate the row doesn't replace the guess. Twice the row and the guess (+0.7 ± 0.7) are averaged, each weighed by one over its error squared. Beside it stand the old rule's figure (twice the row on its first 2,000 hands), twice the whole row alone, and the guess alone.
3. **The end is the clock or the manager's word, never a figure.**
4. If the manager calls this machine for another exam in the night, that is the end, and the row is read as long as it is then.
5. It is read once.

D's exam goes first.

### The practice of `ten` failed one limit by a hair (22:24 UTC on 26 December)

400 practice hands, with the 80 of 12:39 UTC among them. Nobody looked at who won, and no counted hand was played.

| Bot | A hand spreads by (under 1.5 asked) | `odd` | Plain chips from the forks | Thinking a hand |
| --- | --- | --- | --- | --- |
| The usual yardstick | **1.51** | 0 | 0.0 errors | 0.6 core seconds |
| With ten times the time | 0.95 | 0 | 1.2 errors | 8.3 core seconds |

- **By the rule the row doesn't count.** The limit isn't changed, no hand is left out and no more practice is played until it passes.
- **It is no sign of a fault in the instrument:** the two checks for that hold, and the same usual yardstick spread by 0.95 over 10,200 counted hands at this table. One big pot in the first 80 hands does it.
- **The row would hardly help the estimate anyway.** Ten times the time costs 8.3 core seconds a hand, not the 4 or so hoped for. So the night has room for 8,000 hands, not for 15,000 to 25,000. Twice the row would then have an error of about ±2.7, and it would weigh 6% beside the guess: the error of the average would be ±0.68 where the guess alone has ±0.70.
- **Left out, by the manager's word of 22:27 UTC,** as we proposed. The guess stays (+0.7 ± 0.7). Bending the same limit twice for 6% isn't worth it.
- The longer stretch plays since 22:24 UTC.

## Why ours loses to a relative (written at 13:47 UTC, before any figure of it was looked at)

`programs/why.sh` and `programs/why_d.sh` play table numbers again that have been read already, with one habit changed at a time. The seats and the cards are the same, so each change is paired with the row that was read.

| Who | What is changed | It prices |
| --- | --- | --- |
| `full` among five yardsticks (171 numbers) | It is told how the yardsticks really play | The whole wrong guess about the others' hands |
| The same | Its 20% "could be anything" is taken away | The caution alone |
| One yardstick among five of ours (161 numbers) | It plays the average of its thinking everywhere, not the last round | The last round |
| D among five yardsticks (up to 468 numbers, as many as fit before 14:26 UTC) | Told, and without its 20% | The same two for D |

- **How it is read:** the difference to the row as it was, on the same numbers. A habit is named as a cause only from 2.5 errors on. It explains and judges nothing.
- **What it can hardly see:** a difference under about 2. The 20% cost 0.5 on the river among copies (`../strong_guess/README.md`), so a figure for D with 5% would drown here. It isn't played before the exam.
- **What we expect,** said before looking: "told" wins something, because the yardsticks really do think on the flop and turn and our guess reads them by the book. The other two win little.
