# One bot with both: the council, and search on the river

**Played and read: not shown, at one weak table (`RESULTS.md`).** The code isn't in main, because it isn't proven and it touches the council, which is frozen for the exam. It is on the branch `claude/council-river-1`, commit `2cb995e5`.
`run.sh` here needs a checkout of that.

24 December 2026, $0, lab files. **Status at 15:40 UTC: ordered by the manager for tonight on the six machines of the
river match, right after it.** Their bases and strangers are there, it takes about 2.6 hours each, and `run.sh` does it all. It is read once, when all six are done

## Why

Today a version has one or the other. The council wins against weak players and is quiet among strong ones. Search on the river may win a little against everybody. They
hardly touch each other, so one bot should have both.

## How it is built

`council:FILE?...&river=0.2` (0.2 is the blind share). Off without that word: a session with the frozen name came out the same to the last digit with the
old program and the new one.

- **Only one thing changes: the council's own move** on the river of a pot of two. It used to be the file's. Now it is the move search finds there (`over:`, the search
  that stands on any file). It is the move the council plays when it is quiet, and the one it compares other moves with when it isn't.
- **All else stays the file's**: who is like us, what the others hold, what a move is worth against copies of us, how a hand is played out. So nothing gets slower but
  those rivers.
- It works on the outside bot's file too.
- **Known and left as it is:** search guesses our own cards by what the file would have done before the river. If the council played another move earlier in the hand, that
  guess is a little off.

**For the exam's freeze:** this touches `engine/crates/council/src`. The exam's kit refuses a council that changed after the freeze. So this branch goes into
main after the exam has started, or the council is frozen again.

## Does it still know its own kind?

The council acts only against players who are surely unlike its file. A copy of the new bot plays its rivers by search, a little unlike the file. So I sat
the new bot with five others for 12 sessions of 300 hands (`search/examples/gate.rs`, tuning seed 1,316,660). The line, set before: 5%.

| Five copies of | A player taken for somebody else | The council acted |
| --- | --- | --- |
| the plain file | 0% of 18,000 | 0 of 5,380 decisions |
| the new bot (search on the river) | 0.4% of 18,000 | 9 of 5,374 decisions (0.17%) |

The safer council (`pays=0.06&credit=7.5`), which waits until a player has paid, acted at 1 of 5,374 decisions among copies of the new bot.

**Far under the line.** The few cases come in the first 100 hands. So no exception for rivers is needed.

## The match

**The question:** is "both" at least as good as the better of the two alone at every table, and how much of the two gains adds up?

**Four players on the same cards:** the file; the council (the safer one: `pays=0.06&credit=7.5`); the file with search on the river; both.

**Tables:** the exam's three weak kinds, and five strangers (a file that sorts cards differently). 300 hands a session.

**A shortcut that saves most of the hands.** What the river alone adds at each table is being measured by the river match, with 1,200 sessions a weak kind and 7,200 among
strangers (`../river/SPLIT.md`). I don't measure it again. What is new here is only what gets lost or won when the two are put together:

> together = (both minus council) minus (river minus file)

It swings about half as much as "both minus council" does by itself. So:

> both minus council = the river match's "river minus file" + this match's "together"

**The rule**, as code in `read.py`, written before the first hand and before anybody has read the river match:

1. At every weak kind: "both" minus the council, and "both" minus the river alone, each above -1 bb/100 with two errors counted.
2. Among strangers: "both" minus the council above 0 by 2.5 errors.
3. No illegal move.

If all three hold, the word is "both together it is". If one doesn't, the word is "not shown", with the table's name. "Both" against the river alone is read from this match only.
It needs no help: the council wins a lot there.

**Sizes.** Six machines, 14 rounds each of 20 sessions a weak kind and 10 among strangers: 1,680 sessions a weak kind and 840 among strangers. From a pilot of 12 sessions a table (seed 1,316,660; its averages decide nothing):

| Table | A session swings by: both minus council | together | Core seconds a session, four players |
| --- | --- | --- | --- |
| formula | 33 | 17 | 42 |
| amateur | 38 | 20 | 41 |
| learned | 28 | 17 | 34 |
| strangers | 20 | 8 | 34 |

So "together" gets an error of 0.4 to 0.5 at a weak kind and 0.3 among strangers, and "both minus council", with the river match's own error, 0.65 to 0.8 and 0.33. **If the river
adds 1.5 everywhere and nothing is lost**, the weak kinds pass with chances 0.87 to 0.97, all three together with 0.8, and strangers with 0.98. So "not shown" can still
happen to a good bot, about once in four times. Half the rounds would have made that a coin flip.

**One finding of the pilot.** Its stranger was half-trained (15 million iterations). The council wasn't quiet against it: it took it for a weak player and acted. A stranger trained as long
as the base is needed for this question. That is another reason to use the six machines' files.

**Seeds.** The match: 1,316,683, a tuning seed of the exam that the manager kept for it. (Until 15:40 UTC this page said 1,316,673. That one had been used once,
in `../../outside_bot/GAPS.md`. No hand of this match had been played.) The pilot: 1,316,660, on the lab file
M1 (training 1,317,281) and the stranger 1,317,340 at 15 million iterations. Bases and strangers of the match: the river match's.

**What this can't show:** how much the two win at full size, on R4 or on the outside bot's file. The bases are lab files. A lab file leaves search more to win than R4 does.
