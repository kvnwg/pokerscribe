# The new council on the outside bot's file B, against single real people ($0)

**Written on 25 December 2026, before the first counted table of the new council. Nothing is chosen or adopted by it.** It says what the next council would add on B, the bot that may become our best.

## The answer (read once, 25 December 2026, 09:41 UTC, 600 tables of 300 hands, no illegal move)

**On B the new council with its safe price wins 3.4 ± 2.2 bb/100 more from single real people than today's safer council. That is 1.6 errors: not shown.** On our lab file it was 7.4 ± 2.3 at the same 600 tables.

| bb/100, ± one error | All 600 | Tables 0 to 199 | 200 to 399 | 400 to 599 |
| --- | --- | --- | --- | --- |
| B alone | +20.3 ± 2.7 | +27.2 ± 4.9 | +17.6 ± 4.5 | +16.0 ± 4.5 |
| Today's safer council | +37.1 ± 2.7 | +44.2 ± 4.8 | +34.0 ± 4.8 | +33.1 ± 4.6 |
| **The average with its safe price, 0.24** | **+40.5 ± 2.9** | +45.2 ± 5.0 | +41.2 ± 5.2 | +35.1 ± 4.6 |
| The average at 0.06, not safe | +50.8 ± 3.0 | +59.9 ± 5.4 | +49.4 ± 5.2 | +43.1 ± 4.9 |
| **0.24 minus today's** | **+3.4 ± 2.2** | +1.0 ± 3.8 | +7.2 ± 3.9 | +2.0 ± 3.6 |
| 0.06 minus today's | +13.7 ± 2.6 | +15.7 ± 4.6 | +15.4 ± 4.6 | +10.0 ± 4.4 |

- **Nearly all of the gain is there with today's council already:** +16.8 ± 1.4 over B alone, the same in all three blocks.
- **The price eats most of the new council's extra:** 10.3 ± 2.4 between 0.06 and 0.24. The 0.06 version can be milked, so it isn't a choice.
- **The old rule bot B0 won 45.3 ± 3.0 at these same tables.** With 0.24 we are 5 behind it, with today's council 8. Those two gaps have no error by table here, since B0's rows by table weren't at hand.
- **Choosing between the two bots now: this page gives no strong reason to wait for the new council on B.** It would probably add something against such people, perhaps 0 to 8.
- **It doesn't say that 0.24 is safe on B.** That was worked out on a lab file, and on B only today's council was attacked.

`on_b/results/`: the reader's own print and every table's rows. Tables 600 to 999 came later, below. They don't change this answer.

## The other 400 tables (13:48 UTC, no illegal move)

Planned before the first figure, whatever the first 600 would say. **They lean further to the new council: 8.4 ± 3.0 more than today's on their own, 5.4 ± 1.8 over all 1,000.** The answer that was fixed beforehand stays the one of the 600, not shown.
But the 400 are fresh tables, and they point the same way.

| bb/100, ± one error | Tables 0 to 599 | 600 to 999 | All 1,000 | All 1,000, minus B0 at the same tables |
| --- | --- | --- | --- | --- |
| B alone | +20.3 ± 2.7 | +14.7 ± 3.3 | +18.1 ± 2.1 | -27.6 ± 2.5 |
| Today's safer council | +37.1 ± 2.7 | +29.6 ± 3.5 | +34.1 ± 2.1 | -11.6 ± 2.5 |
| **The average with its safe price, 0.24** | +40.5 ± 2.9 | +38.1 ± 3.6 | **+39.5 ± 2.2** | -6.2 ± 2.6 |
| The average at 0.06, not safe | +50.8 ± 3.0 | +46.2 ± 3.7 | +49.0 ± 2.3 | +3.3 ± 2.6 |
| **0.24 minus today's** | +3.4 ± 2.2 | **+8.4 ± 3.0** | +5.4 ± 1.8 | |
| 0.06 minus today's | +13.7 ± 2.6 | +16.6 ± 3.4 | +14.9 ± 2.1 | |

- **B0 stays ahead of every safe version on B.** Its tables are now there one by one (`../../exam/after/b0-rows.jsonl`), so these gaps have errors.
- **On B alone and today's council the averages over all 1,000 are those of the first time they were played, to the last digit.** The reader first said "not the same": newer Python adds up more exactly, by 0.00000000000003. It now adds as the old program did.

**The question.** On our lab file the new council, "the average" (`agree=off`), wins more from single real people than today's safer council: 7.4 ± 2.3 bb/100 more with its safe price of 0.24, and 20.3 ± 2.7 more at 0.06, which isn't safe
(`README.md`, "A second look"). Does that hold on B?

## What is played

All four sit in the same seat, on the same cards, against the same five people.

| | Words after the file |
| --- | --- |
| **B alone** | |
| **Today's safer council** | `kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5` |
| **The average with its safe price** | the same with `pays=0.24` and `agree=off` |
| **The average at today's price** | the same with `pays=0.06` and `agree=off`. It isn't safe and only shows what the price costs |

- **Tables:** `folk play`, seed 1,317,844, sessions 0 to 599, 300 hands each: the same as in the second look. Only the tuning people. The sealed ones stay shut.
- **B alone and today's council play again.** They have played these tables before (`claude/folk-on-b-1`, +18.1 ± 2.1 and +34.1 ± 2.1 over 1,000), but only the averages were kept, not each session.

## How it is read

- **Once, after all 600.** The figure is **the average at 0.24 minus today's council, by session**, with one standard error. Beside it: the average at 0.06 minus today's, all wins, and the three blocks of 200. No bar, because nothing is decided.
- **Then sessions 600 to 999 play too,** whatever the first 600 say. They are shown on their own and with the 600. The answer stays the one of the 600.

## Checked before

- **Today's council plays as before.** Sessions 0 to 19 with the old build and with this one: B alone and the council come out the same to the last digit. After all 1,000 the reader compares both averages with the old ones, to the last digit.
- **Time:** 8 practice sessions on the timing seed 1,317,845 took 65 seconds, so 600 take about 80 minutes. They aren't counted.

## What it can't show

- **That 0.24 is safe on B.** That price was worked out from the attackers' wins on a lab file (`../room_safety/`). On B only today's council was tested, and it stands exactly on the line.
- **The softer versions.** They aren't in this code and aren't played.
- **People who adapt, and other people.** The sealed ones judge the version that is chosen, once.

## The build

`claude/after-exam-1` at 56a7d61e with `on_b/lab.diff`: a council's name may say `agree=off`, and `folk play` prints every session. `on_b/run.sh` plays, `on_b/read.py` reads.
