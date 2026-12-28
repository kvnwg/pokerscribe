# The exam of `four-flopturn` with council, thinking and guess

**Status: 28 December 2026, 13:00 UTC: the program is written and tried, the reviewer can read it. No counted hand is played.**

**Like you're five.** Our best bot got a new brain file that practised four times as long and sorts cards more finely. By itself the new file already beat the old one. Now the whole bot sits the exam: new file, council, thinking, and one or two small new habits. If it beats today's best bot and breaks nothing, it can become our best bot.

## What sits in it

| | The new bot | Today's best |
| --- | --- | --- |
| File | `four-flopturn` (`five`'s tree, four times the practice, 1,000 / 550 / 200 card groups) | `five` |
| Council | today's | the same |
| Thinking | `D`'s, on every street after the flop | the same |
| The council's guess of the others' hands on the last card | **yes** | no |
| The rule against moves the file hardly makes rests after strange bets (`unless=odd`) | **the switch:** `GO` = yes, `G` = no. Set after step X, about 17:00 UTC | no |
| A mend for very big raises | no | no |

**No mend on either side** (the manager, 28 December 2026), as in `five`'s exam. So `five`'s counted rows and the rented rows fit to the letter. Each file's mend is judged by its own test.

## Three questions, all of them yes ([`FIVE.md`](FIVE.md), word for word, every limit too)

1. **The file by itself.** The fifth rented exam ([`RESULTS.md`](https://github.com/kvnwg/pokerscribe/blob/claude/gifted-hypatia-gvgjrh/docs/research/runs/exam/fifth/RESULTS.md) on its branch): `four-flopturn` won, +1.25 ± 0.12 among strong files and +0.17 ± 0.13 at weak tables, and broke nothing. Its check for holes runs until about 15:25 UTC.
2. **The thinking by itself, on the new file.** It has to win clearly, twice, and break no limit.
3. **The whole bot against today's best.** A clear win (2.5 errors in both tests) among strong files or at weak tables, and no limit broken.

The whole bot's lead is a sum of three pieces: **the new file's lead** (the rented rows) **+ what council, guess and thinking add to the new file** (fresh rows) **- what council and thinking add to `five`** (`five`'s own exam; fresh rows only for the table with five of `five`, which didn't sit there).

`kit/new_file.py` refuses `five`'s rows unless file, reading, council and thinking there are today's best's, word for word. It reads once, when every row is there.

## The sizes

| Hands a table and test: strong / weak (amateur twice) / other seating | Core hours | Hours on 12 machines | Chance if thinking adds as on `five` | 0.15 less | No better bot |
| --- | --- | --- | --- | --- | --- |
| 100,200 / 100,200 / 50,100 | 377 | 8.3 | 66 | 47 | 0 |
| 150,000 / 150,000 / 50,100 | 475 | 10.3 | 80 | 64 | 0 |
| **150,000 / 200,100 / 50,100** | **527** | **11.4** | **84** | **68** | **0** |
| 200,100 / 200,100 / 50,100 | 573 | 12.3 | 86 | 73 | 0 |

In %, if the file brings +1.25 / +0.17 and the guess +0.13 at the weak tables. Hours with 0.4 for building and the last checks (`four_sizes.py`, from the spreads of `five`'s counted rows).

**Taken: the row in bold.** What is hard is not the win among strong files. It is showing that no weak kind is 2 behind, error included.

| What we save, and what it may cost | How it would show |
| --- | --- |
| wide-T gets 40,000 hands (`five`: 80,000; the formal size is 22,000). Cost in play: none | His error is about 6 instead of 4, under a limit of 20 |
| Fewer hands among strong files than `five` had (150,000 a table and test, not 200,000) | About 1 chance in 100 less |
| No mend sits here, and today's best plays with one. `five`'s costs 0.71 at the weak tables | Each mend's own test, and then the short test "mend and thinking together" |
| The hole finder and the player who fools the notes haven't met this very bot | The page says "NOT TO BE ADOPTED YET" until both are in the settings |

## Start

**One command a machine,** with its number and its own branch. It can be given from now on, best by 16:15 UTC:

```text
git fetch -q origin claude/exam-thinker-1 && git show FETCH_HEAD:docs/research/runs/exam/thinker/kit/four.sh > ~/four.sh && bash ~/four.sh 3 claude/its-own-branch
```

It builds, makes the card tables (about 12 minutes for the new ones, 20 in all on a machine that has none), waits until the exam is closed and the files are there, plays, packs every part unread, and pushes the rows to that branch, every two hours and at the end. The same command goes on after a stop. The log is `~/four-exam.txt`; its last line is "MACHINE 3: ALL DONE". The only thing the session does is keep a background wait open: `until grep -q "ALL DONE\|DONE BUT" ~/four-exam.txt; do sleep 60; done`.

**The machines start playing when I push the commit "FOUR'S EXAM: CLOSED, the word is GO" (or G).** I do that on the manager's word: `python3 kit/deal_four.py close GO`, one commit. They find it by themselves within a minute.

| n | Machine | Plays | Needs | Hours |
| --- | --- | --- | --- | ---: |
| 1 | has the outside bot | `bot-1` 0-499, `bot-2` 0-499, `alone-bot-1` 0-166, `check-strong` 0-3333, `again-five-1` 0-15, `tiny` 180-243 | four-flopturn, five, bot | 11.3 |
| 2 | has the outside bot | `alone-bot-2` 0-166, `five-1` 0-499, `five-2` 0-499, `fcpa6` 0-1515 | four-flopturn, five, bot | 11.3 |
| 3 | fresh | `small-1` 0-499, `small-2` 0-499, `alone-small-1` 0-166, `fcpa6` 1516-3031 | four-flopturn, small | 11.3 |
| 4 | fresh | `alone-small-2` 0-166, `amateur-1` 1056-1333, `amateur-2` 1056-1333, `learned-2` 528-666, `tiny` 96-179 | four-flopturn, small | 11.3 |
| 5 | fresh | `second-1` 0-499, `second-2` 0-499, `alone-second-1` 0-166, `fcpa6` 3032-4547 | four-flopturn, second | 11.3 |
| 6 | fresh | `alone-second-2` 0-166, `wide-t` 0-1999, `check-bad` 0-3333, `check-weak` 0-3333, `again-formula-1` 0-15 | four-flopturn, second | 11.2 |
| 7 | fresh | `best-five-1` 0-499, `best-five-2` 0-499, `alone-five-1` 0-166, `tiny` 0-95 | four-flopturn, five | 11.3 |
| 8 | fresh | `alone-five-2` 0-166, `best-alone-five-1` 0-166, `best-alone-five-2` 0-166, `learned-1` 528-666, `fcpa6` 4548-4999, `tiny` 244-249 | four-flopturn, five | 11.3 |
| 9 | fresh | `amateur-1` 0-1055 | four-flopturn | 11.3 |
| 10 | fresh | `amateur-2` 0-1055 | four-flopturn | 11.3 |
| 11 | fresh | `formula-1` 0-666, `learned-1` 0-527 | four-flopturn | 11.3 |
| 12 | fresh | `formula-2` 0-666, `learned-2` 0-527 | four-flopturn | 11.3 |

From the start to the last row: 11.3 hours

| File | Goes to | Size | On machines |
| --- | --- | ---: | --- |
| `four-flopturn` | `~/bots/four-flopturn/strategy.bps` | 1.28 GB | all twelve |
| `five` | `~/bots/five/strategy.bps` | 0.75 GB | 1, 2, 7, 8 |
| `small` | `~/bots/stranger/strategy.bps` | 0.4 GB | 3, 4 |
| `second` | `~/bots/second/strategy.bps` | 0.42 GB (its small form) | 5, 6 |
| the outside bot | `~/thinker-exam/B` | lies there | 1, 2: any two of exam-four-1, better-reading-1, search-road-1 |

**Memory:** 3.1 GB where the new file sits alone, up to 5.3 GB where a second file of ours sits with it (measured here with `five`), 1.8 GB for the card tables. So 8 GB are enough for 3 to 12, and 4 cores each. Disk: about 6 GB. The keys come in the manager's own message to each machine, never on a page.

## Checked before the start

- **Today's engine plays `five` as it did in its exam:** 22 counted sessions of seven kinds once more, every row the same to the last digit but the clocks.
- **`five`'s page** comes out of the changed program the same to the letter.
- **A second program** (`results/FOUR/second.py`), written before a hand is played, comes to the same figures on made-up rows.

**After it:** the rented page and the check for holes go into the settings, one line and one commit each, before the one reading. Seeds: 1,320,161 to 1,320,200 for the deals, weak players 1,316,736 and 1,316,737.
