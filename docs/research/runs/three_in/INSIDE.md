# Thinking with three or more in, inside our best bot (30 December 2026)

The step after the real file's yes ([`README.md`](README.md): +0.31 ± 0.04 over `five` among two real strangers). $0. ± is one standard error, wins are bb/100. **Nothing is adopted. Today's best bot is unchanged to the letter; the new word is off unless it is named.**

**Where it stands (10:35 UTC, 31 December):** the word is built, and the whole bot was tested with it on the real file, 315,000 hands. **The answer is BETWEEN: neither yes nor no.** It is +0.30 ± 0.22 bb/100 ahead at the strong tables, 1.4 errors where 2.5 were asked, and -0.14 ± 0.22 at the weak ones. It stays off and doesn't go on to the full exam. All of it is under "The answer" at the end.

## Like you're five

Our bot now has a new switch. With it on, it also stops and thinks when three or more players are still in. First we check that the switch changes nothing when it is off. Then we let the bot with the switch and the bot without it sit in the same chair and look only at the hands where they disagree.

## 1. What is built

**One word for the thinker, `many=FLOP/TURN`** (rounds of a solve). Today's best thinks with

`over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01`

and the new one with the same and `&many=1000/2000` behind it. Where three or more came to the flop or the turn, the yardstick's solver thinks, as it was measured on the real file. Everything else is the same thinker as ever.

| It meets | What happens |
| --- | --- |
| **The council** | As in pots of two: where the council changes the file's move, its move stands. Only where it would play as the file is the thinker asked. Nothing had to be built for that |
| **`hands=`** (the council tells the thinker what the others hold) | Only in pots of two, as before. The solves of three and more don't hear it |
| **`known=0.01`** (the brake) | Its share is the brake of these solves too. `many=` without `known=` is refused, and so is `only=`, `at=` or `upto=` beside it: nobody measured that |
| **`blind=0.2`** (the doubt) | Not in these solves. It won nothing there in the lab |
| **`unless=odd`** | In pots of two as ever. The brake of three and more never rests for it: without the brake there was nothing to win among strangers |
| **`unless=lost`**, other stacks | As in pots of two: where the file can't follow the hand, its silence holds nothing back |
| **`patch=`** (the mend for big raises) | Where the mend answers before the flop, the others' hands and its own are read by the mend, in both kinds of solves |
| **`tiny=check`** | Only in pots of two. A solve of three and more has every bet that was really made in its tree, a tiny one too |
| **The third leaves on the flop** | The turn is then a pot of two, and the usual thinker plays it. It knows its own hands by the moves that it really made on the flop, not by the file's |
| **The river with three and more** | The file, as today |

The test `our_searcher_with_a_crowd` (`engine/crates/search/tests/yardstick.rs`) holds: with three and more it plays as the solver that was measured, to the last digit; in pots of two that were so from the flop on it is today's thinker, to the last digit; after a third has left it reads its own hands right and everybody else's as ever; and names that don't go together are refused. `whole.py` writes today's best bot's name; it is the frozen page's, letter for letter.

## 2. What it costs

| | |
| --- | --- |
| **Seconds a decision, `five`** | About 7 s on one core among strangers with all four cores busy (the ten machines' rows, 4.5 such decisions in 100 hands): 0.3 s a hand. In the lab about 15 s |
| **On four cores** | The same. One solve uses one core. Four boards at once would be possible, but it isn't built |
| **Memory** | Up to 2.7 GB for the solves of two such bots on four threads in the lab: each keeps the last 64 rounds. The whole bot in one chair on two threads took 2.0 GB. With `five` it isn't measured |

## How much do half the rounds lose? (the plan, 19:08 UTC, before the first counted hand)

On the lab file, among the lab's strangers, the brake with 1,000/2,000 rounds and the brake with 500/1,000 (flop/turn) on the same cards at the forks: seed 1,321,156, 12,000 hands (tables 0 to 599), 1,000 pairs a fork, read once at full length. Half the rounds are good enough if they lose less than 0.3 bb/100 with two errors added. That error will be about 0.2 to 0.3, so a no may only mean "not shown". It decides no part of the real file's row, which has begun with 1,000/2,000.

**Read once at full length (00:21 UTC, 31 December): half the rounds are not good enough.** 12,000 hands, `odd` 0. Over the book, 1,000/2,000 wins +1.40 ± 0.30 bb/100 and 500/1,000 wins +1.03 ± 0.28, on the same cards **0.37 ± 0.18 less**; with two errors added the loss may be 0.73, and 0.3 was allowed. By the parts, half the rounds win +0.28 ± 0.10 on the flop instead of +0.56 ± 0.12, and +0.75 ± 0.25 on the turn instead of +0.84 ± 0.27 (these parts weren't asked beforehand). They take 1.30 s a hand instead of 2.67. So the thinking with three or more in stays at 1,000/2,000 rounds.

**With `five` in this very form (the whole bot, both in one chair) nobody has measured it: the file isn't on this machine.** What is known: such a decision takes about 7 s, and today's thinking 0.35 s a hand in the exams on a rented core. The rows of the test bring the rest, and the reader prints the seconds a hand.

## 3. The test of the whole bot (the rule, written 20:29 UTC, before the first counted hand)

**The new bot and today's best in one chair,** as the exams measure a small change (`more:NEW than TODAY`, `../exam/thinker/NEXT.md`): both are asked at every decision, both keep their notes, and only where they differ is the move priced. The files, the council's words, the pairs and the choice of hands are those of the last exam (`../exam/braver/settings.json`). Today's best is the bot of `../exam/braver/FROZEN_BRAVER.md`, mend and all.

| Table | Seed | Sessions of 300 hands |
| --- | --- | --- |
| Five of `second`, five of `small`, five of `big-tree` | 1,321,157 to 159 | 100 each |
| `formula`, `amateur`, `learned` | 1,321,160 to 162 | 250 each |

315,000 hands. At the strong tables all hands of a fork are averaged, at the weak ones the bot's own, as in the exams. Each group's three tables count alike.

- **Yes, on to the full exam:** the strong tables together are ahead by 2.5 errors, the weak tables together aren't behind by two errors, and no table is behind by more than 0.75 with two errors counted.
- **No:** the strong tables together, two errors added, are under 0.1; or the weak tables together are behind by 2.5 errors. If it is only the weak tables, the next question is to let it rest where a weak player is in, and that is another test.
- **Anything between** is told as it is, with what more hands would cost.
- `odd` has to be 0 and the chips within 3 errors of the forks. Read once, when all machines are done.
- **It adopts nothing.** Attackers, the other seating, the outside bot's file, the search for holes and the repeat on fresh cards are the full exam's, and after it comes the owner's word.

**The chances, as far as they can be known:** in the lab a session at the strong table is off by about 1 bb/100. So 300 sessions have an error of about 0.06, and a true +0.3 would be seen nearly always, +0.15 about every second time. A session at `formula` is off by about 3 there. With `five` there are a third as many such decisions, so I reckon with an error of 0.05 to 0.1 at the weak tables. That isn't measured.

**The seeds 1,321,157 to 1,321,162 are used here for the first time.** They stand in our own block, and no other page or program names them.

**Time:** the lab took 1.5 core seconds a hand at the strong table and 2.6 at `formula`, on a crowded machine and with three times as many such decisions. I reckon with 1.2 for `five`: about 105 core hours, so 2.6 hours on ten machines, building not counted.

**Who plays it (changed 20:45 UTC, before the first counted hand):** three machines, each all pieces of its own tables (`TABLES=`), because they hold the files between them: `big-tree` and `formula`; `second` and `amateur`; `small` and `learned`. Hands, seeds and rule are the same. That is about 35 core hours each, so about nine hours.

**The start line,** one a machine, from the repository's root. It comes back at once, and the same line goes on after any stop:

```
C=7d7b05c745a4704fb2a73e9eda9fc3bb7726f1db; git fetch -q origin $C && git checkout -q --detach $C && TABLES=big-tree,formula COMMIT=$C MACHINE=1/3 BRANCH=claude/next-tree-1 bash docs/research/runs/three_in/programs/whole.sh
C=7d7b05c745a4704fb2a73e9eda9fc3bb7726f1db; git fetch -q origin $C && git checkout -q --detach $C && TABLES=second,amateur COMMIT=$C MACHINE=2/3 BRANCH=claude/bold-rented-1 bash docs/research/runs/three_in/programs/whole.sh
C=7d7b05c745a4704fb2a73e9eda9fc3bb7726f1db; git fetch -q origin $C && git checkout -q --detach $C && TABLES=small,learned COMMIT=$C MACHINE=3/3 BRANCH=claude/one-bot-1 bash docs/research/runs/three_in/programs/whole.sh
```

`bash docs/research/runs/three_in/programs/whole.sh look` says what it is doing. Every 20 minutes it pushes its rows unread, at the end the headline "ALL ITS ROWS ARE THERE".

**Checked before the start:** all 455 tests of the search crate passed (21:02 UTC), and so did one more, written after they had begun: a mend reads the moves before the flop. The council's 288 passed too. The same start line ran through once in small on the lab files (`PRACTICE=1`), and a second start played nothing again. Today's best bot plays the same digits with the old and the new program (120 hands each at `second` and `formula`, a mend in it). With the mend and the new word together, 240 hands on the lab files had no odd move.

## 4. The answer (read once at full length, 10:34 UTC, 31 December 2026): BETWEEN

All 1,050 sessions are there, none twice. `results/whole.txt` has the reader's words. bb/100 over the best bot of 30 December, that bot with `many=1000/2000` against the same bot without it:

| Table | Ahead | Two errors off | Forks in 100 hands |
| --- | --- | --- | --- |
| Five of `second` | +0.64 ± 0.49 | -0.34 | 2.4 |
| Five of `small` | -0.15 ± 0.37 | -0.89 | 2.2 |
| Five of `big-tree` | +0.40 ± 0.20 | 0.00 | 3.1 |
| **The strong tables alike** | **+0.30 ± 0.22** (1.4 errors) | -0.14 | |
| `formula` | -0.83 ± 0.40 | -1.63 | 9.1 |
| `amateur` | +0.45 ± 0.45 | -0.45 | 15.2 |
| `learned` | -0.05 ± 0.30 | -0.65 | 6.6 |
| **The weak tables alike** | **-0.14 ± 0.22** (0.6 errors behind) | -0.59 | |

**By the rule of section 3:**

| Condition | |
| --- | --- |
| Yes: the strong tables ahead by 2.5 errors | **not met**, 1.4 |
| Yes: the weak tables not behind by two errors | met |
| Yes: no table behind by more than 0.75 with two errors counted | **not met**: `formula` 1.63, `small` 0.89 |
| No: the strong tables, two errors added, under 0.1 | doesn't hold, +0.73 |
| No: the weak tables behind by 2.5 errors | doesn't hold, 0.6 |
| `odd` 0, the chips within 3 errors of the forks | met; the largest gap is 2.3 errors (`big-tree`) |

**What it means.** The +0.30 is what the file alone won with this thinking on the real file (+0.31 ± 0.04), but this test by itself doesn't show it: the truth may be nothing. `formula` is 2.1 errors behind. One table of six that far off can be luck, and the small practice sessions had pointed the same way (-2.8 ± 1.4), so it isn't waved away either.

**My reckoning of the error was wrong.** I had expected 0.06 at the strong tables and got 0.22, nearly four times as much. A few sessions carry it: at `second` two of the hundred are +28.5 and +36.0, at `small` one is -32.7. Such pots are rare and large, and the lab's few sessions didn't show them.

**It was measured on the bot of 30 December, not on `next`,** our best bot since this morning. At strong tables the two should be close, at weak ones they play very differently; neither is measured with this word.

**One thing about the rows.** Sessions 130 to 249 of `amateur` were played by a fourth machine (claude/trainer-average-1), to save time. The three others carry the engine and the programs of the start line's commit. That branch carries another tree, and nothing on it says which program played, so I can't show that it was the same one. Its sessions look alike (+0.28 ± 0.61 against +0.61 ± 0.66 before them, 47 forks a session against 44). Without them the weak tables are -0.09 ± 0.28, and the answer is the same.

**What more hands would cost** (no money; machines with four cores, fresh cards, a new rule; these hands may not be counted again unless that rule says how):

| Question | Sessions a table | Core hours |
| --- | --- | --- |
| Strong tables, a true +0.30 seen 1 time in 2 | 320 | about 55 |
| Strong tables, a true +0.30 seen 4 times in 5 | 575 | about 98 |
| Weak tables, each to be cleared of -0.75 if the truth is nothing, 4 times in 5 | `formula` 570, `amateur` 720, `learned` 320 | about 325 |

Strong and weak together at 4 in 5 are about 420 core hours: ten machines for 11 hours, for a gain of about 0.3 at strong tables only. **A cheaper form would rest where a weak kind is in**, so that the weak tables stay as they are and only the strong ones are asked, about 25 machine hours. The sign for it is built (`gear=`, `../two_gears/README.md`), but whether `many=` can stand among a gear's words isn't tried. In the lab that sign let the thinking work in about 80% of the pots at one strong table and 23% at the other, so part of the gain would go too. Nothing of this is started.
