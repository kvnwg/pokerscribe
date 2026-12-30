# Judge a stranger by the company he keeps: how much is it worth at most? ($0)

**Status, 30 December 2026: the plan. Written before the first counted hand; nothing is counted yet.** Nothing here adopts anything.

**Like you're five.** Our robot only plays tricks on kids it knows to be weak, so with every new kid it waits and watches first. But if four kids at the table are surely weak, the fifth one probably is too. So the robot could wait less for the fifth. Before anybody builds that, we let the robot not wait at all, and count how many more sweets it gets. The idea can't bring more than that.

**The question** (the manager, 30 December, 12:00 UTC, from the owner's brainstorm). Waiting until everybody in the hand is surely weak costs our council about 9 bb/100 at weak tables ([`../rest/README.md`](../rest/README.md)). The idea: beside four players who are surely weak the fifth starts part of the way, instead of at zero.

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
