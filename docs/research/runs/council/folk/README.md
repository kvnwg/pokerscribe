# Today's safer council against single real people ($0)

**Read on 25 December 2026, 05:20 UTC. The safer council wins 18.9 ± 1.2 bb/100 more than its file alone from single real people it has never seen. The old rule engine B0 still wins 15.6 ± 3.1 more than this lab file with the council.** It decides nothing and adopts nothing.

| The same seat at the same 1,000 tables, 300 hands each, seed 1,317,844 | bb/100 | More than the plain file |
| --- | --- | --- |
| The lab file alone | +11.2 ± 2.2 | |
| **The lab file with today's safer council** | **+30.1 ± 2.2** | **+18.9 ± 1.2** |
| `tag`, a simple tight player | +27.2 ± 1.8 | +16.1 ± 2.4 |
| B0, the old rule engine (played before, `engine/crates/folk/README.md`) | +45.7 ± 2.2 | |

- **The council's gain holds up at the kind of player that nobody built it for:** 15.8 errors, and between +14.6 and +22.8 in each of the five blocks of 200 tables. At the exam's three weak kinds it was 12, at the blind kind `gut` 30.
- **The file is the weak part here, as expected.** Real people limp a lot, and this file knows limps from the small blind only. Our next full-size file and the outside bot's both know limps from every seat, so the next question is what they win at these tables.
- **`tag` came out the same as in the folk's own page**, so these are the same tables.
- Looked at once before the end, after 400 tables (+19.2 ± 1.9). The size had been fixed before, and nothing was changed.
- **The same tables with the outside bot's file:** `ON_B.md`.

The plan as it was written before its first figure (04:25 UTC):

The new weak players of `engine/crates/folk` are made of single real people, and whoever wrote them never saw the council. Their tuning people are open to builders. The sealed ones stay shut: they judge the next version of the council, once.

## Questions

1. What does the safer council (`../FROZEN_PAYS.md`) win from them on top of its file?
2. How does our file stand there, alone and with the council, beside B0, the old rule engine? B0 wins 45.7 ± 2.2 bb/100 at these very tables (`engine/crates/folk/README.md`).

## Method

- **The file:** a lab file with all 200 card groups, in today's tree (`six-lean`, limps from the small blind only), from one hour of the fast trainer on 4 cores (the audit's X25, seed 2). It isn't R4, whose file isn't on this machine.
- **Seats:** the plain file and the same file with the safer council, in the same seat, on the same cards, against the same five people. `folk play`, seed 1,317,844 (what simple players win), sessions from 0 on, 300 hands each.
- **Size:** 1,000 sessions, 0 to 999, the very tables of B0's figure. Fixed at 04:27 UTC after a timing of 8 sessions on seed 1,317,845 (3 seconds a session on 4 cores), before the first counted one.
- **Read once:** the plain file's win, the council's, and the difference by session with its standard error.

**What to expect.** At the exam's three weak kinds the safer council wins 12 more than the file, at the blind kind `gut` 30. Limped pots are common here and this file knows little about them, so the plain file may stand far behind B0.

## A third look: a safety that costs less

**Read on 25 December 2026, 10:29 UTC, once, after all 600 tables. The council that never adds a bluff wins 12.1 ± 2.2 bb/100 more than today's from single real people, at its safe price of 0.15.** No other version with a safe price has won as much here, and it stands level with the old rule engine B0 (+44.2 ± 2.8 against +45.3 ± 3.0). It decides nothing and adopts nothing.

| The same seat at the same 600 tables, 300 hands each | bb/100 | More than today's council |
| --- | --- | --- |
| Today's safer council, price 0.06 | +32.1 ± 2.8 | |
| **The average without extra bluffs, at its safe price of 0.15** | **+44.2 ± 2.8** | **+12.1 ± 2.2** |
| The same at 0.06, which isn't safe | +48.8 ± 2.9 | +16.7 ± 2.5 |
| *From the second look:* the average at its safe price of 0.24 | +39.5 ± 2.9 | +7.4 ± 2.3 |
| *From the second look:* the average at 0.06, which isn't safe | +52.4 ± 3.0 | +20.3 ± 2.7 |
| *From the second look:* B0, the old rule engine | +45.3 ± 3.0 | |

- **Leaving out is cheaper than a high price.** The ban on extra bluffs costs about 4 of the 20 that the average brings, and then the lower price costs 4.6 more. The price of 0.24 alone costs 13.
- **By blocks of 200 tables** it leads today's by 8.2 ± 4.1, 7.4 ± 3.5 and 20.6 ± 3.9.
- **The two safe forms against each other:** 4.7 for the one without extra bluffs. By the three blocks (5.5, 0.4 and 8.2) the error is about 2.3, so that isn't shown yet.
- **Today's council came out as before, to the last digit.**
- **Still open:** the best trick against this form is being measured again with a sample that is big enough (`../room_safety/`), and all of this is a lab file. The next step plays on our best bot's own file (`../next_version/PLAN.md`).

**The plan as it was written on 25 December 2026, 08:35 UTC, before its first figure:**

The second look (next section) says that the average's safe price of 0.24 costs 13 of its 20 bb/100 at real people. `../room_safety/` found a version that needs a lower price: **the average that never adds a bluff** (`bluffs=off`: no bet or raise with a
weak hand where the file checks, calls or folds). Its own strikes give it a price of 0.15.

- **The question:** how much more than today's safer council does it win at real people with that price, and how much without?
- **Played:** the same 600 tables as in the second look (sessions 0 to 599 of seed 1,317,844), the same lab file and lab build, on the same cards: today's at 0.06; `agree=off&bluffs=off` at 0.15; the same at 0.06, which isn't safe and shows what the price costs.
- **Read once**, when all 600 are played, with the blocks of 200. Today's has to come out as before to the last digit. Beside it stand the figures of the second look: the average at 0.24 +7.4 ± 2.3 more than today's, at 0.06 +20.3 ± 2.7, B0 +45.3 ± 3.0.
- **It chooses nothing.** The next version is chosen at the weak kinds by the rule in `../room_safety/README.md`, and judged once on the sealed people.

## A second look: the new council with a safe price

**Read on 25 December 2026, 07:11 UTC, once, after all 600 tables. The new council wins more from single real people than today's, also with its safe price: +7.4 ± 2.3 bb/100. Without that price it is +20.3 ± 2.7, and then it stands level with the old rule engine B0 or above it (+7.1, about 1.7 errors). So the price for safety is what keeps us behind B0 here.** It decides nothing and adopts nothing.

| The same seat at the same 600 tables, 300 hands each | bb/100 | More than today's council |
| --- | --- | --- |
| Today's safer council, price 0.06 | +32.1 ± 2.8 | |
| Today's with its own safe price, 0.09 | +30.9 ± 2.8 | **-1.3 ± 0.4** |
| **The average with its safe price, 0.24** | **+39.5 ± 2.9** | **+7.4 ± 2.3** |
| The average at 0.06, which isn't safe | +52.4 ± 3.0 | +20.3 ± 2.7 |
| *From other runs:* the lab file alone, these 600 tables | +13.1 | |
| **B0, the old rule engine, the same 600 tables** (played after the reading, 07:16 UTC) | **+45.3 ± 3.0** | about +13 |

- **A safe price for today's council is cheap here:** 1.3.
- **For the average it costs 13**, two thirds of what the average brings. A form that is safe by what it leaves out, and not by its price, may keep more (`../room_safety/`, "A safe version").
- **By blocks of 200 tables** the average at 0.24 leads by 2.7 ± 4.2, 7.0 ± 3.7 and 12.4 ± 3.9; at 0.06 by 13.3, 22.6 and 24.9, each ± 4.7.
- **The lab build plays the same as main's:** today's council came out as in the first look in every block (+41.21, +32.78, +22.42).

**The plan as it was written on 25 December 2026, 05:35 UTC, before its first counted figure:**

The new council, "the average" (`../room/`, branch `claude/council-room-1`), wins far more at the exam's weak kinds than today's, but it can be milked at today's price. With a price of 0.24 for a big blind of risk it is meant to be safe (`../room_safety/`, branch `claude/outside-base-1`). What is left of its win then, against people whom nobody built it for?

- **Tables:** the same as above, seed 1,317,844, sessions 0 to 599, 300 hands each, the same lab file. The sealed people stay shut.
- **Four versions in the same seat on the same cards:** today's (price 0.06); today's with its own safe price (0.09); **the average with its safe price (0.24)**; the average at 0.06, which isn't safe and only shows what the price costs.
- **The question's figure:** the average at 0.24 minus today's at 0.06, by session, with its standard error. Read once, when all 600 have played. The other two differences are read beside it.
- **It decides nothing.** The safe version is chosen by `../room_safety/`'s own rule. This look only says whether its gain carries over to real people. The sealed people judge the chosen version later, once.
- **The program:** the lab build of `../room_safety/build.sh` with the folk crate from main, `folk play`. Four practice sessions on seed 1,317,845 took 68 seconds; they aren't counted.
