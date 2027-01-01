# Whom does he play like? Leaning on the file that fits, on the real files

**Read once, 1 January 2027, 18:11:43 UTC: NO, all five files count the same.** Leaning on the file that a stranger plays most like (after 100 hands) wins 0.27 ± 0.07 bb/100 **less** on the river than leaning on all five alike (outside bot -0.02 ± 0.13, `second` -0.27 ± 0.13, `small` -0.53 ± 0.12), and it is the same after 50, 150 and 300 hands. One file and ours together win +1.26 to +1.45 over today's thinking, our own alone +1.02 ± 0.13, all five +1.58 ± 0.11: five half-right guesses are worth more than the likeliest one. The lab had said the same that morning.

**Status, 31 December 2026, 20:50 UTC: the plan and the rule, before any counted row.** $0, the manager's container. A look at one question for the leaning: it adopts nothing.

**1 January 2027, 00:47 UTC, nothing read:** whom the strangers look like (three files) is played. The twelve river blocks need 9 GB of memory and died twice beside other work in the manager's container, so they go to a machine of the [queue](../queue/README.md), one block a job, with a check number from 300 practice hands. The question, the seeds and the rule stay.

**Like you're five.** Our bot expects a strong player to play a bit like one of five playbooks of ours. Today it counts all five the same, whoever sits there. But after some hands we could say: "he plays most like the fourth one." Then we'd lean on the fourth one more. Does our real bot win more like that?

**Why:** in the lab the right family of files is worth +18.8 ± 1.1 bb/100 and a wrong one +5.4 ± 1.2, and taking whichever file he looks like at once costs nothing where none fits ([`../siblings/README.md`](../siblings/README.md)). There the right file was a real brother of the stranger. Here nobody is: `near`, `elder`, `other` and `coarse` ([`ADVISERS.md`](ADVISERS.md)) were made without a look at the three strangers of our exams.

## What is played ([`whom.sh`](whom.sh))

1. **Whom he looks like.** Five of `small`, five of `second`, five of the outside bot, our file in the sixth seat, 40 sessions of 300 hands each, so 200 players a table. After every move of theirs each of our five files says how likely it was, over all hands that the player could hold; what counts is the kind of the move (fold, check, call, raise), as in the council's notes. The program is `families.rs` of `claude/yardstick-2`. Beside them the stranger's own file, as the ceiling. Seeds 1,322,764 to 766.
2. **What each file is worth.** The river in pots of two, 160,000 fresh hands a table, the same way to pay as in [`OWN_LEAN.md`](OWN_LEAN.md), six forms with the share 0.5: on `five` alone; on `five` and one of the four, once each; on all five. Seeds 1,322,761 to 763.

## What is read, once, when all fifteen files are there ([`whom_read.py`](whom_read.py))

- After 50, 100, 150 and 300 hands: for how many of 200 players is each of the five files the likeliest?
- **What weighing would win:** each form's gain at a table (`five` alone for `five`, else the pair with that file), weighed by those shares after 100 hands, less the gain of the form with all five. Hand by hand on the same cards, so the difference has an error of its own.
- **The line:** the weighing goes on to the real bot if that difference is at least 2.5 errors ahead over the three tables together and at no table 2 errors behind. Else all files count the same, as today.
- Beside it, and it decides nothing: the best single file at each table (the roof), and how many bits a hand each file is behind the stranger's own.

## What it can't show

- A pair counts both files the same, so it's only half of the way to "all on the likeliest". If the pairs win, the weighing should win more; if they don't, that isn't the last word on a sharper weighing.
- One decision at a time, the river alone, three strangers of which two are cousins. They also sit in our exams: one yes or no is asked of them here and no file is chosen by them.
- Whoever knows our files could play like one of them for a while. What he gets from that at the share 0.5 is worked out by `claude/yardstick-2`.
