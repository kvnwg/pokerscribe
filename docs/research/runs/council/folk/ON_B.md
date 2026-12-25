# The new council on the outside bot's file B, against single real people ($0)

**Written on 25 December 2026, before the first counted table of the new council. Nothing is chosen or adopted by it.** It says what the next council would add on B, the bot that may become our best.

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
