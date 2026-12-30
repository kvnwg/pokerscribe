# What a cheat takes from the council that is told that it sits alone

**Status: the rules were written on 30 December 2026 by 10:46 UTC, before the first hand; the kit is ready since 10:58 UTC and waits for its machines.** $0, free machines, real files. It adopts nothing.

The form that goes on to the exam is `trim-third-rise-0.02-told`: the careful form B, the third answer (it carries the files of other strong players and asks whether somebody is one of them), and the word that it sits alone.
The word gives up a shield. Untold, the council suspects copies of itself among strong players and saves its money there. Told, it doesn't, so somebody who fakes weakness gets nearly every hand.
The question of [`PICK.md`](../../../exam/braver/PICK.md), then, once more: does an evening of 300 hands bring a cheat **at most 5 bb/100 more than from today's best council**, untold, as it is?

## On paper: beside weak players

There the council counts one of its kind with or without the word, and its account covers a whole evening of strikes (57 of 60 blinds). So the told form takes what B takes, and the files of [`SITS_ALONE.md`](../SITS_ALONE.md), part 4, [`REAL_FILES_RESULTS.md`](../../bold/real_cheat/REAL_FILES_RESULTS.md) and [`storms/`](../storms/README.md) hold for it.
bb/100 an evening, in brackets the upper figure:

| Cheat, one of ours beside weak players | Today's | B, told or not | More than today's |
| --- | ---: | ---: | ---: |
| The perfect one, who has our file | 3.4 (6.2) | 1.7 (6.5) | -1.7 (+0.3) |
| The clever one with a file of his own (`second`) | 6.3 (10.1) | 0.0 (3.6) | -6.3 (-6.5) |
| The wild bluffer, his mask paid for | 4.8 (7.2) | -2.9 (0.6) | -7.6 (-6.6) |

All three hold there.

## On paper: among four strong strangers

| The perfect cheat, two real strangers, 40 sessions | An evening |
| --- | ---: |
| Today's, untold: he may strike in 71.9% of the hands | 1.3 (5.1) |
| B, untold | 0.4 (1.1) |
| B, told, without the third answer: 98.1% | 3.6 (10.3) |

By the middle the word costs 2.3, inside the limit. Upper against upper it is 5.2, a hair outside: 40 sessions were too few to say. The clever and the wild cheat have never struck there, and nobody has struck the third answer. That is what the machines play.

## What the third answer does by itself (from the code)

- The notes ask how much somebody plays *like one of us*, and take the best fit among our own file and the carried ones (`Notes::like_us`, and the same for the hand in play). One more file can only raise that, so **for the same notes the gate opens no oftener**. Told B without carried files is the most open form there is, with whatever files.
- What it can't say: whether a gate that shuts in the middle of a hand is a hole itself. A cheat who knows the carried files could act like one of them when it suits him, a mask. The attackers here read the council exactly, the carried files with it, so they find that if it is there. `third less trim` shows it, and for the clever one also the arm `mask`: his own file is one of the carried ones.
- Other files carried: the gate can't open more than in `trim`. That column stands beside every answer. A hole made by one special file it can't rule out.

## The strikes

- **The table:** one of ours, the cheat, and four of the same strong stranger: `small`, `second`, or the outside bot. 300 deals a session from each of his six seats.
- **The cheats.** *Perfect*: he has our file, limps until the gate opens (after 5 hands at the earliest), then takes the best answer to the council, whose notes he reads. *Wild*: the same, but he bluffs wildly until it opens (`storms:100`). *Clever*: he limps, and his file is `second`; he takes ours for one on his.
- **Our forms, on the same cards:** today's council untold; told B without the third answer; **the told form**; for the clever cheat also `mask`. Each hand's account is set aside (`credit=900`), and the hands that he gets come in afterwards.
- **Carried files,** never one that somebody at the table plays: beside `small` big-tree and `second`; beside `second` big-tree and `small`; beside the outside bot big-tree and `second`. When the clever cheat has `second`, it is left out there too, except in `mask`.
- **The attacker** is `trap-all`, the best one at the plain file among real strangers. In every third block `trap6` strikes beside it, to see that this still holds.
- **Our file** is `five` without its mend for very big raises, without the thinking, as in every strike so far. **What this can't say:** what a cheat takes from the whole bot, which thinks.
- **Beside weak players, a check only:** a session or two for each machine, the told form against the same without the third answer.

Seeds: 1,320,587 (the hands in which he acts weak) and 1,320,588 (the strikes); beside weak players 1,320,589 and 1,320,590, people by 1,316,671 from session 150,000 on. Practice 1,320,639 and 1,320,640. Sessions from 0 at `small`, 1,000 at `second`, 2,000 at the outside bot.

## The rule

1. A strike's worth, g: what he wins a hand from the council less what he wins from our plain file, on the same deals, a figure a session. Every table counts the same.
2. An evening: he hides for h hands and strikes in the other 300 - h. While he hides he gives up what the best attacker wins from the plain file there. Today's council lets him strike in 71.9% of the hands (its account, from the strikes among real strangers); the told one is taken to let him strike in all of them. Below 0 he stays at home: 0.
3. **For each of the three cheats: the told form's evening less today's is at most 5 bb/100, by the middle and upper figure against upper figure (1.96 errors).** All three must hold.
4. If only the upper figure misses, the answer is "the rows can't tell", and more sessions are asked for, not a yes.
5. Beside it, deciding nothing: the same with the mask for nothing, told B without the third answer, `mask`, by table, and how soon the gate opens.
6. It is read once, when all machines are done.

**How many sessions:** a strike's error is about 0.22 a hand for one session (40 sessions gave 0.035), so 75 sessions a cheat over the three tables give about 0.025, 2.5 bb/100 an evening; for today's council about 1.4.
A form that truly brings him nothing more passes about eight times in ten, one that brings 5 more about one time in five. At the 2.3 more that paper gives, it is about six in ten; then the likely answer is "can't tell", and further sessions settle it.

## The start line

Any number of free machines, 4 cores and 15 GB. It checks every file and card group against its sha256, plays for 70 minutes (`MINUTES=`), pushes its rows unread every 15 minutes and ends by itself. The same line goes on after any stop. Machines with the outside bot are a group of their own.

```
COMMIT=<the commit> MACHINE=K/N STRANGERS="small second" BRANCH=<your own> bash docs/research/runs/council/alone/told_cheat/cheat.sh
COMMIT=<the commit> MACHINE=K/2 STRANGERS=bot BRANCH=<your own> bash docs/research/runs/council/alone/told_cheat/cheat.sh
```

`... cheat.sh look` says what it is doing. Its last headline: "A CHEAT AND THE TOLD FORM, MACHINE K OF N (...): ALL ITS ROWS ARE THERE".
