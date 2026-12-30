# Judge a stranger by the company he keeps: how much is it worth at most? ($0)

**Status, 30 December 2026, 14:27 UTC: played and read once. By the manager's line the idea is dead: at five weak ones not waiting is worth +0.1 ± 2.3 bb/100, and the line was +3.** The part that belongs to the fifth stranger is +1.4 ± 0.7. One thing stays for the manager: with the price switched off too (the third arm) the whole roof is +5.9 ± 2.5, but the fifth stranger's part is still only +2.7 ± 0.8, close to the line and under it. Nothing here adopts anything.

**Like you're five.** Our robot only plays tricks on kids it knows to be weak, so with every new kid it waits and watches first. But if four kids at the table are surely weak, the fifth one probably is too. So the robot could wait less for the fifth. Before anybody builds that, we let the robot not wait at all, and count how many more sweets it gets. The idea can't bring more than that.

**The answer, like you're five.** We let the robot stop waiting, and it didn't get more sweets. Most of the time it already knows all five kids. It knows exactly four of them in only one hand of ten, so there is little left to win there.

**The question** (the manager, 30 December, 12:00 UTC, from the owner's brainstorm). Waiting until everybody in the hand is surely weak costs our council about 9 bb/100 at weak tables ([`../rest/README.md`](../rest/README.md)). The idea: beside four players who are surely weak the fifth starts part of the way, instead of at zero.

## The answer

bb/100, priced, one standard error; five kinds count the same; the full tables are in [`reading.txt`](reading.txt).

**Five weak ones** (240 sessions of 300 hands, 12 whole rounds):

| Less B | `formula` | `amateur` | `learned` | `gut` | folk | **All five** |
| --- | --- | --- | --- | --- | --- | --- |
| **No waiting: the roof** | +7.0 ± 4.8 | -1.5 ± 4.5 | +1.5 ± 2.6 | -8.6 ± 7.3 | +2.2 ± 5.1 | **+0.1 ± 2.3** |
| of it, the first 20 hands | +0.1 ± 0.7 | +0.5 ± 1.4 | +0.3 ± 0.5 | +3.0 ± 1.8 | -0.6 ± 1.0 | +0.6 ± 0.5 |
| **of it, the fifth stranger** | +0.9 ± 1.9 | +0.0 ± 1.5 | +2.0 ± 1.4 | +1.7 ± 2.3 | +2.5 ± 1.1 | **+1.4 ± 0.7** |
| **No waiting, one price: the roof** | +13.0 ± 6.0 | -0.4 ± 4.2 | +9.9 ± 4.3 | -2.0 ± 7.7 | +9.0 ± 5.2 | **+5.9 ± 2.5** |
| of it, the first 20 hands | +2.1 ± 1.4 | +1.5 ± 1.4 | +1.6 ± 1.1 | +6.1 ± 2.5 | +1.3 ± 1.7 | +2.5 ± 0.8 |
| **of it, the fifth stranger** | +2.6 ± 1.9 | +2.4 ± 1.8 | +2.5 ± 1.6 | +2.8 ± 1.9 | +3.2 ± 1.4 | **+2.7 ± 0.8** |

In chips the two roofs are +3.9 ± 3.6 and +6.6 ± 3.8. B itself wins +36.0 ± 2.8 over the file alone.

**By the rules fixed before the count:**

1. **The roof is +0.1, under +3: dead.** The error is ± 2.3, so this doesn't show that the true roof is under 3; the line was set on the figure itself.
2. **The fifth stranger's part, the idea's own roof, is +1.4 ± 0.7.** That one is measured more sharply, and it is under the line.
3. **Three weak among strangers** (120 sessions, decides nothing): not waiting is worth -3.4 ± 1.6, so there it rather costs.
4. **The third arm says something else in one place.** Its whole roof is over the line (+5.9 ± 2.5), so its parts are told: +2.5 ± 0.8 in the first 20 hands of a session, +2.7 ± 0.8 at the fifth stranger (the two overlap). By rule 2 the idea is dead there too, but only just: 2.7 with an error of 0.8 can't be told from 3. **So the manager decides.** To earn it, the idea would have to trust the fifth fully and at once, for the price as well. "Part of the way" brings less.

**Why so little:** B's notes are sure of all five in 78 hands of 100. They are sure of exactly four in 11, and those hands are all the idea could touch.

**What stands beside it, not asked:** at three weak ones the third arm wins +11.4 ± 3.5 more than B (+16.1 ± 6.0 in chips), because the price keeps B shut there: it is open in 9 hands of 100, against 89. That isn't a reason to drop the price. The strangers here never try to fool us, and that is what the price is there for. The idea doesn't touch it either: four sure ones are rare at such a table.

**Against the earlier +9** ([`../rest/README.md`](../rest/README.md), +9.0 ± 4.1): that came from the small lab file, a purse without end and three kinds of players. The same three kinds here give +2.3 ± 2.4, and +7.5 ± 2.8 without the price. The errors are too big to say that the two pages disagree.

**My guess before the count** was a roof of a few bb/100 at most and a fifth's part under 2. It held for the ordered arm. For the third arm both came out higher than I guessed.

**Beyond the order:** it took 2 hours and 10 minutes, not one hour (why: "Size" below); the third arm; one line in `room`'s list of seeds. No illegal move in any row. Seeds used: 1,321,501 to 510, and 531 to 540 for practice. The rows are in `rows.tar.xz` (unpack it, then `python3 read.py rows`).

## What is played

The real file `five` with its mend for very big raises, the program `room`, 300 hands a session, every changed move priced by 60 play-outs against the very players at the table. The same cards and dice in every arm.

| Arm | Words | What it is |
| --- | --- | --- |
| **B** | `trim-rise-0.02` of [`../alone/forms.txt`](../alone/forms.txt) | The council of today's best bot, without the thinking |
| **No waiting** | B with `gate=off` | It acts against anybody from the first hand. The purse is as it is |
| No waiting, one price (beside) | B with `gate=off&shared=off` | The same, and nobody unknown makes a hand dearer |

**Why the third arm** (mine, not in the order). The price of a hand also asks how many of the others are surely unlike us: beside four unknown ones a hand costs 25 times as much. `gate=off` leaves that as it is. The idea would make the fifth surely weak for the price too, so its true roof may lie above the second arm. The third shows how far. **Neither of the two may ever be fielded.**

**Tables:** five weak ones; then three weak ones beside two copies of the small stranger (`--weak 3`). Weak ones: `formula`, `amateur`, `learned`, `gut` (people 1,316,671) and the folk's open people (1,317,849), sessions from 410,000 on. The folk's sealed people play nowhere.

**Size, fixed now:** 12 rounds at five weak ones (48 sessions a kind, 240 in all), then 6 rounds at three (24 a kind, 120 in all). Practice (one round of each) gave an error of 8.2 bb/100 for the roof from 20 sessions, so I expect about ± 2.4 from 240, and ± 2.1 from 120 at three weak. About 2 hours and a quarter, longer than the hour in the order; one hour would leave ± 3.5, too much for a line at +3. If the manager's kit FALSE DRAWS comes, it goes first and this waits.

**Seeds:** 1,321,501 to 505 (five weak, by kind in the order above), 506 to 510 (three weak), 531 to 540 practice, never counted, on other people (sessions from 400,000 on). The rest is held. `room` refuses seeds that aren't in its own list, so this block was added there (`engine/crates/council/examples/players/seeds.rs`, one line). No other program is changed.

## How it is read, fixed now

Read once, when all rounds of a kind of table are there (`python3 read.py ROWS`). bb/100, priced, one standard error by session, the five kinds count the same; the chips stand beside it and decide nothing.

1. **The roof** is "no waiting" less B, at five weak ones. **Under +3: dead** (the manager's line, on the figure itself). From +3: how much of it comes in the first 20 hands of a session, and how much at the fifth stranger.
2. **The fifth stranger's part** is the roof from those hands before which B's notes are sure of exactly four of the five (its line: 2.94 + 0.02 a hand). Only there would the idea change anything, so **this is the idea's own roof**, and it is told in any case. If the roof is from +3 but this part is under +3, I say that the idea is dead all the same, and why.
3. **Three weak among strangers** decides nothing: four sure ones are rare there. It shows what not waiting costs when strong ones sit in the hand.
4. If the third arm's figures say something else than the second's by the same lines, the page says so and the manager decides.
5. No sessions are added after the reading.

**My guess, before the count:** the roof is a few bb/100 at most and the fifth stranger's part under 2, because beside weak players the notes are sure of all five in about three hands of four, and the hands with exactly one unsure are about one in nine (practice).
