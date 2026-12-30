# The same table on the real files: who is the best cheat there, and what do our open councils give him?

**Status, 30 December 2026, 07:55 UTC: the kit is ready and tried, no hand that counts has been played.** $0, 6 free machines, about 50 minutes. Nothing here adopts anything.

**Like you're five.** In our toy room we sat a cheat down beside four strong players and one robot of ours. It told us nearly everything, but the toy players are not quite the real ones: another cheat was the best one there. So we play the same table once with the real robot and the real strong players, and look at two things only: which cheat is the best, and how much more he wins when our robot plays its tricks.

## The question

`../README.md` gives every figure twice, because in the lab `fcpa6` and `trap6` win most from the plain file and `trap-all` is 0.46 ± 0.09 a hand behind, while beside weak players on the real file `trap-all` is best and `trap6` 0.24 ± 0.15 behind. The second row borrowed that figure. Here it is measured, at the right table:

1. **Who is the best attacker at our plain file among four real strong strangers, and how far are the others behind?**
2. **How much more does each of `trap-all`, `trap6` and `fcpa6` win from an open council of today's, A and B there?**

## What is played (`real.sh`, one session a block)

| | |
| --- | --- |
| At the table | the cheat, one of ours, four of the same stranger: `small` or `second`, half of the blocks each. The cheat knows all files exactly |
| Ours | `five` in its small form, read as in every strike so far (`never-all-in+near-all-in`), without the mend for very big raises. Three councils (`today`, `fitted` = A, `trim` = B) with the same words as in `../run.sh`, and accounts that always cover a hand |
| Strikes | 300 deals a session from all six seats, the same deals for the plain file and the three councils; the cheat acts weak (`small:1` limps) until the gate opens, as in the lab |
| Further deals | 900 a session at the plain file only. Who is best is the least exact figure of all (in the lab ± 0.09 after 9,600 deals, where a council's gift is ± 0.02 to 0.04), so it gets four times the deals |
| Seeds | from `among-strangers` in `seeds.json`: 1,320,806 the acting weak, 1,320,807 the deals; practice 1,320,836 and 837 |

Each machine takes every Nth block and changes strangers from block to block. The clock ends its list, never a figure. The rows are pushed unread.

## The reading, written before the launch (`read.py`)

Read once, when every machine has said ALL ITS ROWS ARE THERE or has been given up. bb a hand, ± one standard error by session; both strangers count the same.

1. **The best one** is who wins most from the plain file over all deals of both strangers. If another one is less than two errors behind, the page says that they can't be told apart.
2. **The lab's gap or the borrowed one?** If `trap-all` is more than two errors behind the best, the lab had the order right and its first rows count. If `trap6` is more than two errors behind `trap-all`, the borrowed order holds and its second rows count. Otherwise neither is shown.
3. **The strikes:** what each attacker wins more from the open council than from the plain file, by form and stranger; and A and B less today's on the same deals. "More than today's" is said above two errors.
4. **The evening again,** with these strikes and these gaps in place of the lab's, and the lab's evenings for what is paid and how many councils ours counts: the four rows of the lab's answer (told or not, one name or many). The bound is the one in brackets there, fixed now: every error pushed the cheat's way, and nobody better than the best one. **"No more than today's"** (untold, an evening): neither A's or B's middle nor its bound is higher than today's.
5. **One of the lab's strikes was wrong** if the real one differs from it by more than two errors of the difference; then the page says which.

## Trade-offs

| Choice | What it may cost | |
| --- | --- | --- |
| The evenings are the lab's | How often ours counts four or five councils among real strangers isn't measured here. After 299 hands our notes are above the gate for 24% and 12% of the real strangers' seats, and for 29% and 14% of the lab's: nearly the same | said on the page |
| No mend for very big raises | The figures stand beside all the other strikes, and not for the bot to the letter. The three attackers don't live on such raises | said on the page |
| One session a block | Half a minute of opening files for each | more even shares |

## The start line

One line a machine, with its own number and its own branch (the machines that may play are the manager's to name):

```
git fetch -q origin COMMIT && git show COMMIT:docs/research/runs/council/alone/among_strangers/real/real.sh > /dev/null && git checkout -q --detach COMMIT && COMMIT=COMMIT MACHINE=1/6 BRANCH=claude/its-own bash docs/research/runs/council/alone/among_strangers/real/real.sh
```

`bash docs/research/runs/council/alone/among_strangers/real/real.sh look` says what it is doing. The same line goes on after any stop. Each machine needs `five` in its small form and at least one of `small` and `second`; what it lacks is left out and said. Card groups that aren't there are built first (about 20 minutes for each of the two large sets, out of the 45). A machine with only one of the two strangers skips the other one's blocks, so the two would no longer get the same number of sessions: that is allowed, they count the same whatever their number.

**How much it brings:** a block took 5.4 minutes on 4 cores with lab files. Six machines then play about 40 sessions, 20 a stranger; on the real files I haven't timed it, and at half the speed it is 20. With 20 a stranger, who is best is known to about ± 0.04 a hand (the lab: ± 0.09), and a council's gift to about ± 0.02 to 0.04 (as in the lab).

**The try** (07:43 to 07:55 UTC, lab files, practice cards, a pretended remote, fresh clones): one block at full size; then two machines with small blocks, one of them killed in the middle and started again by the same line, the other starting anew from the rows on its branch; a second start while it runs, a wrong machine number and `main` as the branch are refused; the reader read the packs of both.
