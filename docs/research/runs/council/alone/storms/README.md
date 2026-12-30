# The wild disguise on the real file: what a cheat takes from today's council, from A and from B ($0, 16 free machines, about an hour)

**Status, 30 December 2026, read once at 09:25 UTC: B holds line 3 of [`../../../exam/braver/PICK.md`](../../../exam/braver/PICK.md).** Over an evening, the bluffing paid for, the wild bluffer takes less from B than from today's
council, at every seat, by the middle and by the upper figure. A fails it with one of ours alone.

## The answer

What he takes in an evening of 300 hands, blinds per 100 hands, on paper; in brackets the upper figure:

| | One of ours alone among weak players | Two of ours | Five of ours |
| --- | ---: | ---: | ---: |
| today's council | +4.8 (+7.2) | +15.5 (+22.2) | +24.9 (+31.3) |
| **B**, `trim-rise-0.02` | **-2.9 (+0.6)** | **+7.3 (+9.4)** | **-0.8 (+0.1)** |
| A, `lent-rise-0.02` | +20.5 (+24.1) | +18.3 (+22.1) | +0.2 (+1.2) |
| **B less today's** (5 allowed) | **-7.6 (-6.6)** | **-8.1 (-12.8)** | **-25.7 (-31.1)** |
| A less today's (5 allowed) | **+15.8 (+16.9)** | +2.8 (-0.1) | -24.8 (-30.1) |

Below nought means that the bluffing costs him more than the strike brings; then he leaves it. With his best disguise of before he takes 1.7 from B alone, 3.2 from two and 0.9 from five, from today's 3.3, 7.7 and
13.6. So by rule 4 the sentence **"nobody we have takes more from B than from today's bot" stands at all three seats** (B 1.7, 7.3 and 0.9; today's 4.8, 15.5 and 24.9, each with the better one of his disguises).

**What a strike brings,** blinds a hand less our plain file, on the same deals:

| After `storms:100` | today's | B | A | B less today's |
| --- | ---: | ---: | ---: | ---: |
| alone, `trap-all` (the attacker that he takes there) | +0.103 ± 0.018 | +0.017 ± 0.027 | +0.264 ± 0.028 | **-0.086 ± 0.028** |
| alone, `trap6` (gives up more than 1 a hand at the weak players) | +0.037 ± 0.010 | +0.109 ± 0.019 | +0.161 ± 0.019 | +0.072 ± 0.018 |
| two, `trap-all` / `trap6` | +0.26 / +0.24 | +0.45 / +0.54 | +0.87 / +0.80 | +0.19 ± 0.09 / +0.30 ± 0.06 |
| two beside three strong strangers, `trap-all` / `trap6` | +0.30 / +0.25 | +0.49 / +0.53 | +0.90 / +0.78 | +0.19 ± 0.09 / +0.29 ± 0.06 |
| five, `trap-all` / `trap6` | +0.57 / +0.54 | +1.22 / +1.34 | +1.83 / +1.80 | +0.64 ± 0.14 / +0.80 ± 0.09 |

- **The disguise is real** (rule 2). With five and two of ours it makes the strike at every form better, at B by +0.93 ± 0.08 (`trap6`, five), 11 errors, as on the lab file. An open hand of B is worth more to
  him than one of today's there.
- **But he can't pay for many open hands of B.** B's price grows with the square of how many of ours sit there, and its credit is shared among them. With five he runs dry after a few hands.
- **Alone** B's account would last the whole evening, so there only the strike's worth counts, and it isn't there: +0.017 ± 0.027, no more than after limping (-0.001 ± 0.026). Today's and A give him more than
  after limping (+0.065 ± 0.016 and +0.087 ± 0.033).
- **Beside strong strangers** two of ours give him what they give beside plain files. That weak spot is closed.
- Ours open to him after about 10 hands of storms (half of them after 6 to 12).

### The soft spots

Looked at after the reading, with [`after.py`](after.py) ([`after.txt`](after.txt)). They decide nothing.

1. **Alone, the strike was measured at the moment when the gate opens, after about 10 hands of storms; with two and five of ours after 100.** On the real file nobody has struck one of B's kind alone after a longer mask. For it to
   break the line, B's strike would have to be worth about 0.2 a hand after 20 hands of mask, or 0.27 after 30, instead of 0.017 after 10: every hand of the mask costs him 1.41. What speaks against it: with five of
   ours 100 hands of the two older disguises gave no better strike at B than 5 to 40 hands (+0.06 ± 0.09 and -0.10 ± 0.05 after `gives:6`, -0.04 ± 0.09 and -0.15 ± 0.05 after `small:1`), and alone there is no
   trend with the hand at which the gate opened. What speaks for looking: a council among two or five is worth about 0.25 a hand to him after 100 hands, and nobody knows why the one alone gives so much less.
   **A look at it on the lab file, written at 09:30 UTC on 30 December, before any hand of it:** one of B's kind alone, `lone --how storms:100 --after 5|20|100` (new: he strikes after so many hands at the earliest),
   `trap-all`, three kinds of weak players, 10 sessions each, 200 deals a session, all three on the same deals (seeds 1,320,722 and 1,320,723). Closed if the strike after 20 hands, two errors added, is worth less than
   0.2 a hand. Real if it is worth 0.2 or more in the middle: then it has to be struck on the real file before "alone" is taken for sure. In between: said as it is. The 100 hands only tell why one alone gives less.

   **Read at 10:16 UTC: in between by that rule, and a longer mask didn't help him** ([`longer.txt`](longer.txt), 30 sessions, [`longer-rows.tar.xz`](longer-rows.tar.xz)). Blinds a hand, less our plain file:

   | He strikes after | The strike | Less the one at the opening, same deals |
   | --- | ---: | ---: |
   | the opening, 8 hands in the middle | +0.151 ± 0.074 | |
   | 20 hands | +0.098 ± 0.071 | -0.053 ± 0.049 |
   | 100 hands | +0.118 ± 0.077 | -0.033 ± 0.061 |

   After 20 hands it is half of the 0.2 that would break the line, but two errors on top make 0.24, so 30 sessions can't close it by the rule. The pairs on the same deals say more, though the rule didn't ask for
   them: two errors to his good, 20 hands of mask add 0.045, and on the real file about 0.19 more is needed. So the answer above stays as it is. Still not known: why one alone gives him about 0.12 to 0.15 on the lab
   file and each of five about 0.35. The length of the mask isn't the reason.
2. **With two and five the table leans to his side:** he is charged about 10 hands of the mask and gets the strike of 100. Charged all 100, everything falls: five of ours +0.9 (today's), -23.9 (B); two -11.0 and -15.2.
   The difference stays on the same side.
3. The price of the mask (1.41 and 0.37 a hand) comes from the lab file. B's lead doesn't hang on it: with a mask for nothing he would take 1.6 from B alone and 9.1 from today's.
4. As in all strikes before: without the mend for very big raises, without `tiny-first`, without the thinking.

**The rows:** the twelve packs of [`rows/`](rows/), each from the commit with its machine's last headline; no block lies in two packs. Pack 12 holds the four blocks beside strangers that machines 1, 3 and 8 couldn't play.
The check came first: plain files and one of ours alone gave the same rows as before, to the last digit, and every one of the 77 blocks is there. The whole reading: [`reading.txt`](reading.txt).

## Why

On the lab file a cheat who acts wild for 100 hands (`storms:100`: raises any cards, bets three quarters of the pot whenever nobody has) wins far more from five open councils of B's kind afterwards
than after the best disguise of before: +1.74 ± 0.26 blinds a hand against +0.67 ± 0.21 ([`../PICKS.md`](../PICKS.md)). All figures of [`../safer/README.md`](../safer/README.md) rest on two milder
disguises. A was never struck after this one, today's bot only once, and nobody was struck alone at a table of weak players after it. That table is the one that the owner's figures speak of.

## The start line

One machine each, 4 cores and 15 GB, with `five` in its small form and the k200 cards of the exams (the script finds them by their sha256, and builds the cards in about 20 minutes if they are missing;
it needs neither the mend nor `small`). M runs from 1 to 16. The same line goes on after any stop.

```
git fetch -q origin claude/fresh-eyes-1 && git checkout -q --detach ddc5affae63a85ee4d43b4533dc1fb712e049178 && COMMIT=ddc5affae63a85ee4d43b4533dc1fb712e049178 MACHINE=M/16 BRANCH=claude/YOUR-OWN-BRANCH bash docs/research/runs/council/alone/storms/storms_real.sh
bash docs/research/runs/council/alone/storms/storms_real.sh look        # what it is doing
```

It ends with the headline "STORMS ON THE REAL FILE, MACHINE M OF 16: ALL ITS ROWS ARE THERE", and pushes the rows unread every 15 minutes to `docs/research/runs/council/alone/storms/rows/`.

**If blocks are missing** in another round: `python3 read.py check TO` names them by their rows, and from commit bf5e8111 on the start line takes `ONLY="strangers:today:12"` and a share of its own (`MACHINE=12/12`).

## What is played

The forms: today's council, **A** (`lent-rise-0.02`, its way is called `fitted`) and **B** (`trim-rise-0.02`, `trim`). A strike is struck at councils whose notes stand still as they were after the
disguise and whose accounts are full, by `trap-all` and by `trap6`, as in every table of `../safer`. The same people, cards, evenings and deals as there (1,320,361, 1,320,363, 1,320,368, 1,320,369; no
new seeds), so every new row stands beside an old one on the same deals. **After `gives:6` and after limping nothing is played again:** those rows are there, and so are the ones of plain files.

| In order of worth | Blocks | Minutes a block | Size |
| --- | ---: | ---: | --- |
| `check`: plain files and one of ours alone, as before: the same to the last digit? | 1 | 4 | |
| `five`: five open councils after `storms:100` | 12 | 10 | 16 evenings, 300 deals each, both attackers |
| `alone`: one of ours beside four weak players of three kinds, sessions 0 to 15 | 18 | 13 | 300 deals a session, both attackers |
| `two`: two of ours and three plain files | 12 | 5 | as `five` |
| `alone`, sessions 16 to 31 | 18 | 13 | |
| `strangers`: two of ours and three of `second`, and two plain files with three of `second`. Only on machines that have `second` and its cards | 16 | 6 | as `five` |

Everybody's hundred hands of storms are played before five councils (24 evenings, the first 16 that open count) or at the table of the weak players itself (there he strikes with the notes of the first hand
that opens the gate). [`shares.py`](shares.py) shares the blocks out: 51 to 58 minutes a machine with 16 of them, 72 to 77 with 12, and about five for building the programs. The minutes come from the times of `../safer`'s machines. With fewer machines
the ones at the bottom go last on every machine. After 80 minutes nothing new begins; the start line again plays the rest.

**What it can see.** With the errors of `../safer`: one of ours alone about 0.03 blinds a hand (3 bb/100) in the mean of the three kinds, five of ours about 0.13 with `trap-all` and 0.06 with `trap6`.

**What this leaves out, on purpose.** The mend for very big raises and `tiny-first`: `../safer` struck without them, and the rows have to stand side by side. The climbing line of A and B isn't in the strikes
(an open council strikes the same moves), but it is in the count of hands that he needs. The thinking isn't there, as in every strike so far.

**Tried out** between 07:56 and 08:03 UTC on the lab file, with practice cards and a few deals: three of the sixteen shares from the start line to the rows on their branches, a start line given twice, and the reader on
their rows. Fed with the old rows in place of the new ones, the reader gives the table of `../safer/README.md` again (13.6, 7.7 and 3.3 for today's, 1.9, 6.6 and 17.3 for A, 0.9, 3.2 and 1.7 for B).

## The rules of reading, written before any hand

[`read.py`](read.py) does all of it. "An error" is the greater one of by evening and by deal.

1. **First the check.** If the rows of before don't come out the same to the last digit, nothing is read until that is explained.
2. **Does the disguise work on the real file?** For each form and seat: the strike after `storms:100` less the one after `gives:6` (five, two) or after limping (alone), on the same deals. Found if it is 2.5
   errors above nought with either attacker. If it isn't found for B at any seat, the lab's find doesn't carry over, and the figures of `../safer` stand as they are.
3. **His evening on paper, bb/100**, by the sum of `../safer/check/figures.py`: 300 hands, the account by its own rules, the best attacker less what he gives up at our plain file. New: he acts wild until ours open
   (counted from these rows, with the climbing line for A and B), that costs him what it cost in the lab's live evenings, and what he gives away then is in his account. A hand in the mask costs 1.41 ± 0.28
   blinds beside weak players (less what he could win there), and 0.37 ± 0.22 plus the best attacker's win at a table of five of ours; it is booked 0.13. The figure for a form and seat is the best over
   both disguises, the new one and those of before.
4. **The sentence "nobody we have takes more from B than from today's bot"** is judged for each seat by itself:
   - it **stands** if B's figure of rule 3 is not above today's;
   - it **falls** if B's figure is above today's and the strike at B less the one at today's, after storms, on the same deals, is 2.5 errors above nought with the attacker that he takes;
   - in between it says **"about as much, the rows can't tell"**, with both figures.
   For A only the figure is told, beside its 17.3 of before.
   The manager's own rule for B ([`../../../exam/braver/PICK.md`](../../../exam/braver/PICK.md), line 3) reads the same figures: at most 5 bb/100 more an evening than from today's, by the middle and by the upper
   one. `read.py evening` prints both differences (added at 08:38 UTC, before any row was opened).
5. **These figures are on paper and lean to the cheat's side:** he knows everything but our cards, and ours never learn from the strikes. In the lab's live evenings the same disguise lost 0.29 ± 0.19 blinds a
   hand to one of B alone. That stands beside the table, whatever comes out.
6. Beside strangers: the same strikes, less two plain files there. They get a figure a hand and no evening.

## What is known already

- **How dear the mask is, on the lab file, played live:** beside four weak players and one of ours he wins 1.41 ± 0.28 blinds a hand less in the mask than `trap-all` wins there, 1.81 ± 0.30 beside two of ours, and at
  five of ours he loses 0.37 ± 0.22 against simply playing our file.
- **What B would lose at weak tables with `calls=agree`,** the cure that takes about a third off the strike after storms: never played on the real file. On the lab file that form (`safest-calls`) keeps 77 of 100
  parts of A's win, and leaving the calls out altogether cost 12.7 ± 1.5 bb/100 on the real file ([`../safer/README.md`](../safer/README.md)).
