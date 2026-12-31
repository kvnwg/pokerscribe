# What would `bc` cost our best bot of today, `next`? (step 3 written anew, 31 December 2026, $0)

## Like you're five

We have a small mend for a small leak. Before we put it into our best bot we want to know if it makes the bot worse against ordinary people. First we tried whether it fits in at all: it does, at all eight tables that we tried. Then we looked how many hands we would need to be sure. Far too many: the leak costs us half a blind in a hundred hands, and to see a cost that small takes as long as a whole exam of the bot. So we can only look for a *big* cost. That takes eight machines about two hours.

**Status (14:00 UTC): a plan, not started.** By the manager's word of 11:49 UTC it is played only if B1 says shut (it does, by a little: [MEND.md](MEND.md), 4d), and behind the big exam. **It asks less than the old step 3 did, because that one can't be paid for: see "What it can see".**

## 1. Does `bc` go together with `next`? Yes

`next` is [`told/FROZEN_NEXT.md`](../../told/FROZEN_NEXT.md), sitting alone. `bc` changes one thing in its name, at both places where the file stands (under the council and under the thinker): `read=never-all-in+near-all-in+tiny-first` gets `+small-folds-many+big-between` behind it.

- **The reading word beside `tiny-first`:** goes. Both new words were built to stand beside it.
- **The mend for very big raises (`patch=`):** goes, the same mend file. It speaks before the flop, `bc` after it.
- **Planning ahead (`ahead=`, `trust=`), the locks, the guess on the river, `unless=lost`:** go. `programs/mend.sh` writes the name with `AS=next`. Without `bc` it is the frozen page's to the letter.

Practice, cards 1,321,760, 400 hands a table, `next` with `bc` against `next` without. **Nobody looked at who won.** `odd` 0 everywhere. Seconds are core seconds on this machine, which is slow.

| Table | Decisions that differ in 100 hands | Seconds a hand |
| --- | --- | --- |
| Five `formula` | 5.0 | 1.8 |
| Five `amateur` | 12.0 | 2.5 |
| Five `learned` | 4.5 | 1.6 |
| Five of the folk | 8.8 | 0.9 |
| Five of `gut` | 6.2 | 2.3 |
| Mixed: two `formula`, three `second` | 7.5 | 2.0 |
| Five `second` | 0.0 | 0.4 |
| Five `small` | 0.2 | 0.4 |

**One thing I hadn't expected:** some of these decisions lie before the flop or in pots of two, where `bc` says nothing. I think that is the council: it asks what our file would answer later, and that answer has changed a little. So `bc` isn't quite as local in the whole bot as in the file.

## 2. What it can see, and what not

How far one hand is off decides how many are needed. The old step 3 reckoned with 0.2 blinds a hand, from one short practice. **That was much too little.** A few big hands carry nearly everything (the five largest of 400 hold over 90%), and a short practice misses them. Today's practices:

| How it is asked | One hand is off by, in blinds | Seconds a hand |
| --- | --- | --- |
| `next`, only the hand that it was dealt (as in the told exam) | 0.6 to 6.4 at the weak tables | 0.9 to 2.5 |
| `next`, every hand that it could hold | not measured | over 11, stopped after 20 minutes |
| **`next` without planning ahead (`AS=unplanned`), every hand** | folk 0.2 to 1.9, `formula` 0.9, `amateur` 1.2 to 2.2 | **1.0 to 1.6** |

With one blind a hand in the best case and two in the middle, at the calmest form:

| What we want to be sure of (nothing lost, two errors, about 5 times in 6) | Hands | Core hours |
| --- | --- | --- |
| It loses less than 0.5, the old line | about 1.4 million | about 500 |
| It loses less than 0.2 | about 9 million | about 3,000 |
| **It isn't as bad as the wider mend was (1.9 at the folk)** | **about 180,000** | **about 60** |

What we get for it is about 0.5 blinds in a hundred hands, and only from somebody who plays for this leak (MEND.md, 4c and 4d). The told exam of the whole bot took about as much as the first line. **So I don't propose the old lines any more, only the third.**

## 3. The look, about 60 core hours

`next` without planning ahead, with `bc` against without, both in one chair on the same cards (1,321,731).

| Table | Hands | Error in bb/100, about | Core hours |
| --- | --- | --- | --- |
| The folk's open people (1,317,856) | 60,000 | 0.5 | 18 |
| `amateur` (tuning seed 1,316,690) | 42,000 | 1.1 | 16 |
| `formula`, `learned` | 42,000 each | 0.5 to 1.0 | 23 |
| `second`, `small`, with planning | 2,400 each | 0.02 | 1 |
| The outside bot, with planning | 6,000 | 0.3 (from the old plan) | 1 |
| Mixed, with planning | 6,000 | not known | 3 |
| **Together** | **203,000** | **0.45 in the mean of the first four** | **about 62**: eight machines, two hours |

**The rule, written before any counted hand:**

- **`bc` is out** if the mean of the folk and the three weak kinds, each a quarter, is behind by two errors; or if one of the four, or the mixed table, is behind by more than 1 with two errors taken off; or if the mean of the three strong ones isn't better than -0.2 with two errors taken off.
- **Otherwise it says "no big loss seen", with the figures and errors.** It doesn't say "free", and it adopts nothing. A true loss of 1.9 everywhere is caught nearly always, one of 1 about 6 times in 10, one of 0.5 about 2 times in 10.
- **If an error comes out larger than in the table, it stands beside the answer.** No hands are added after the rows are read.
- `g-good`, the player with the opposite habits (MEND.md, 4b), comes after it, 27 core hours, and only if `bc` isn't out.

**What is given up, by name:**

| | The cost to play | Who would see it |
| --- | --- | --- |
| Planning ahead is left out at the weak tables | Not known. `next` plans there in nearly every hand, and `bc` moves what it plans with | Only an exam of the whole bot |
| A loss of up to about 1 can get through | Up to 1 at weak tables | The same, and only from about 2 upwards at the tables with weak ones |

By the owner's rule an unknown cost counts as over the line of 2, so **`bc` can't go into the best bot on this look alone.**

## 4. What I'd do

**Leave `bc` in the drawer.** Its gain is half a blind against somebody we have never met, and nobody can afford to prove that it costs less. It gets cheap at one moment only: **when a new whole bot goes to the big exam anyway.** Then this look first, and if it finds no big loss `bc` can ride along, and the exam judges the whole bot with it. For that the owner has to be told that the exam can't tell a loss of 0.5 by `bc` from luck.

Start line, once on each machine, files and commit as in MEND.md, 4b, with `programs/mend.sh` of this branch: `AS=unplanned SEED=1321731 HANDS=300 FIRST=... COUNT=... OUT=... bash $M cost bc folk` (then `formula`, `amateur`, `learned`), and `AS=next` with `second`, `small`, `bot`, `mixed`. The shares for eight machines and the reader's lines are written when the manager says that it is played.
