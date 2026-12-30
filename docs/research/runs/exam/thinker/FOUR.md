# The exam of `four-flopturn` with council, thinking and guess

**Status: 29 December 2026: played, and read once ([`RESULTS_FOUR.md`](RESULTS_FOUR.md)).** The owner said yes to it on 28 December, 22:12 and 22:22 UTC, the failed line included ("Start all three runs", "Start the exam now"). The rented machine played from b0f8a024f from 22:34 UTC to its cap (04:49 UTC, $9.64). The manager's machine played what was missing from the same commit: `amateur-2` from session 32 on, `amateur-1` from 1,088 on, and the last fifth of the three checks. `tiny`, which decides nothing, wasn't played whole. One line had failed before a hand was played: the new file has a hole in its own tree, by a hair (5.06 more, 5 allowed), so the page says "don't adopt" whatever the tables show. **And the tables show no win: the whole new bot is level with today's best,** so our best bot stays as it is.

**Like you're five.** Our best bot got a new brain file that practised four times as long and sorts cards more finely. By itself the new file already beat the old one. Now the whole bot sits the exam: new file, council, thinking, and one small new habit. If it beats today's best bot and breaks nothing, it can become our best bot.

## What sits in it

| | The new bot | Today's best |
| --- | --- | --- |
| File | `four-flopturn` (`five`'s tree, four times the practice, 1,000 / 550 / 200 card groups) | `five` |
| Council | today's | the same |
| Thinking | `D`'s, on every street after the flop | the same |
| The council's guess of the others' hands on the last card | **yes** | no |
| The rule against moves the file hardly makes rests after strange bets (`unless=odd`) | no (`G`). Step X said no on 28 December, 19:39 UTC: resting costs 0.82 ± 0.12 at the weak tables and 0.32 ± 0.06 among strangers (`../../adapting/x/result.txt` on `claude/people-kind-1`) | no |
| A mend for very big raises | no | no |

**No mend on either side** (the manager, 28 December 2026), as in `five`'s exam. So `five`'s counted rows and the rented rows fit to the letter. Each file's mend is judged by its own test.

## Three questions, and an adoption needs yes to all of them ([`FIVE.md`](FIVE.md), word for word, every limit too)

1. **The file by itself.** The fifth rented exam ([`RESULTS.md`](https://github.com/kvnwg/pokerscribe/blob/claude/gifted-hypatia-gvgjrh/docs/research/runs/exam/fifth/RESULTS.md) on its branch): `four-flopturn` won, +1.25 ± 0.12 among strong files and +0.17 ± 0.13 at weak tables, and broke nothing there. **Its check for holes failed** (read once by the manager, 28 December, 19:43 UTC): BR6 wins 6.24 ± 0.29 bb/100 from it in its own tree and 1.18 ± 0.46 from R+, so 5.06 more, and 5 are allowed. `five` stood at 4.37, `big-tree` at 0.48. There is no second try. **So this question's answer is no.** The page still gives every other figure.
2. **The thinking by itself, on the new file.** It has to win clearly, twice, and break no limit.
3. **The whole bot against today's best.** A clear win (2.5 errors in both tests) among strong files or at weak tables, and no limit broken.

The whole bot's lead is a sum of three pieces: **the new file's lead** (the rented rows) **+ what council, guess and thinking add to the new file** (fresh rows) **- what council and thinking add to `five`** (`five`'s own exam; fresh rows only for the table with five of `five`, which didn't sit there).

`kit/new_file.py` refuses `five`'s rows unless file, reading, council and thinking there are today's best's, word for word. It reads once, when every row is there.

## The sizes

| Hands a table and test: strong / weak (amateur twice) / other seating | Core hours here | Rented: hours, price | Chance if thinking adds as on `five` | 0.15 less | No better bot |
| --- | --- | --- | --- | --- | --- |
| 100,200 / 100,200 / 50,100 | 377 | 4.2, $6.30 | 66 | 47 | 0 |
| 150,000 / 150,000 / 50,100 | 475 | 5.2, $7.90 | 80 | 64 | 0 |
| **150,000 / 200,100 / 50,100** | **527** | **5.8, $8.71** | **84** | **68** | **0** |
| 200,100 / 200,100 / 50,100 | 573 | 6.2, $9.50 | 86 | 73 | 0 |

Chances in %, if the file brings +1.25 / +0.17 and the guess +0.13 at the weak tables (`four_sizes.py`, from the spreads of `five`'s counted rows). They are the chances that questions 2 and 3 come out as a yes. The rented hours count a core there as 1.6 of ours. Nothing has measured that for these programs yet: the first hour will.

**Taken: the row in bold.** What is hard is not the win among strong files. It is showing that no weak kind is 2 behind, error included.

| What we save, and what it may cost | How it would show |
| --- | --- |
| wide-T gets 40,000 hands (`five`: 80,000; the formal size is 22,000). Cost in play: none | His error is about 6 instead of 4, under a limit of 20 |
| Fewer hands among strong files than `five` had (150,000 a table and test, not 200,000) | About 1 chance in 100 less |
| No mend sits here, and today's best plays with one. `five`'s costs 0.71 at the weak tables | Each mend's own test, and then the short test "mend and thinking together" |
| One machine plays the same sessions twice, not two machines. Both workers are the same kind of core | It wouldn't show by itself. Here, the same rows came out of the job and of the kit to the last digit |
| The hole finder and the player who fools the notes haven't met this very bot | The page says "NOT TO BE ADOPTED YET" until both are in the settings |

## Start: one rented machine ([`rented/README.md`](rented/README.md))

One c4a machine with 64 cores, Spot, plays all parts from one queue: 16 workers with 4 cores each, pieces of about 12 minutes, every finished piece in the bucket at once. `rented/plan.json` is the plan, the lab job (`../../lab_machine/`) runs it, and the manager launches it.

1. **No trial** (28 December): it couldn't be launched in time. Instead the first piece of every part is played first, so that whatever can't be played shows within about 45 minutes. The README says what must be seen when, and what to stop it for.
2. **The switch:** closed at G. While it was open, `lab.py` would have launched nothing.
3. **The launch**, only after the owner's yes to playing it in spite of the hole, and before midnight UTC. The commands stand at the top of the README.
4. **The rows** come home through the manager and are put together unread (`rented/play.py gather`). Then they are read once.

**The owner's yes** is written down in the manager's record (`docs/research/MANAGER.md`, 28 December, 12:00 UTC) and quoted in the plan. It ends at midnight UTC. After that `lab.py` refuses this plan's $10.00.

**If the cap comes before the end,** free machines play what is missing, from **exactly the launched commit**, or the reader refuses all rows. `EXAM=FOUR python3 rented/play.py missing FOLDER` prints the commit and the commands. `kit/four.sh` would play the whole exam on twelve free machines in 11.3 hours, if nothing can be rented (`kit/deal_four.py` prints who plays what).

## Checked before the start

- **The job in miniature, here, on practice seeds:** all 21 parts that need only our own two files. It was stopped after three pieces, lost everything but what would be in the bucket, and went on with the rest. Every row is the same to the last digit as the kit's own, and so are the sessions played twice. Not tried in this job: the two strangers and the outside bot. The kit seated them in `five`'s exam, before it was cut into pieces.
- **The switch's other place (G)** and the counted way of playing were tried, too, on practice seeds.
- **An independent reading** ([`results/FOUR/review/README.md`](results/FOUR/review/README.md), 14:15 UTC): nothing makes the verdict wrong. Its three faults are mended or, for the last one, written down below: the repeats no longer come last, leftovers are played from the launched commit, and the reading needs the fifth exam's raw rows.
- **Today's engine plays `five` as it did in its exam:** 22 counted sessions of seven kinds once more, every row the same to the last digit but the clocks.
- **`five`'s page** comes out of the changed program the same to the letter.
- **A second program** (`results/FOUR/second.py`), written before a hand is played, comes to the same figures on made-up rows.

**After it:** the fifth exam's `raw.tar.xz` has to lie in `../fifth/results/` first (it comes through the manager; without it the reading can't begin). Then the rented page goes into the settings, one line and one commit, before the one reading. The check for holes stands there already. Seeds: 1,320,161 to 1,320,200 for the deals, weak players 1,316,736 and 1,316,737.
