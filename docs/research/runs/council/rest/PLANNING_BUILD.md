# Planning ahead: the build's plan ($0, 11:51 UTC, 30 December 2026, before anything of it is played)

## The answer (read once, 30 December 2026, 16:35 UTC): IT GOES ON

**B that plans ahead (`ahead=12:2`) wins +33.1 ± 2.5 bb/100 more than B in the mean of the folk and the exam's three.** The rule asked for 10, and for 2.5 errors; it is 13.4 errors. It is ahead at every table. $0, **the real file `five`** (its small form), seven free machines, 520 sessions of 300 hands, one start line (`7d406a13`).

| bb/100 more than our plain file, priced | Folk (96) | `formula` (184) | `amateur` (72) | `learned` (112) | `gut` (56) | Mean of the first four |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B | +21.8 ± 3.8 | +47.7 ± 3.1 | +16.7 ± 5.2 | +26.2 ± 2.2 | +76.9 ± 9.8 | +28.1 ± 1.9 |
| B that plans ahead | +48.1 ± 6.1 | +95.3 ± 4.5 | +60.1 ± 6.5 | +41.6 ± 3.4 | +139.3 ± 18.0 | +61.3 ± 2.6 |
| **The plan brings** | **+26.2 ± 5.8** | **+47.5 ± 3.6** | **+43.4 ± 6.4** | **+15.4 ± 3.3** | **+62.5 ± 13.0** | **+33.1 ± 2.5** |
| The same in chips won | +29.0 ± 8.3 | +43.1 ± 5.2 | +44.8 ± 8.9 | +19.4 ± 5.9 | +67.1 ± 13.4 | +34.1 ± 3.6 |

- **Like you're five:** our robot used to choose each move as if it would play the rest of the hand by the book. Now it asks itself first "and what will I do then?". Against weak players that doubles what its braver play wins.
- **The chips say the same.** They know nothing of our way of pricing, so the pricing doesn't fool itself here.
- **It plays more poker:** 583 moves a session in place of 451, and it leaves our file's move in 22 of 100 in place of 12. The council is open in as many hands as before. No illegal move in 303,253.
- **Correction, 17:20 UTC:** this page first said "lab file". That was wrong. The kit takes `five` itself and checks it by its sha256 (`free.sh`, line 69), and the manager has laid 608 of the rows (the plain file and B, 38 blocks) beside the ones of `fifth_real/`: the same to the last digit. So this is the lead over our best bot's council on its own file. Only the practice check in section 4 was played on the lab file.
- **What this isn't:** a table with strong players, or a clever cheat. Bigger pots may be worth more to a cheat too; that is asked next (section 3). The time for a move is about ten times B's (section 2). Nothing is adopted.

[reading.txt](planning_build/reading.txt), the seven packs in [rows/](planning_build/rows). The shares "of 8" (does it still help on top of the fifth plan?) are read by themselves when they are whole.

**Decided by the manager (11:48 UTC):** planning ahead is the next big project, although the folk's figure missed the page's bar by 0.3 ([PLANNING.md](PLANNING.md)). Nothing here adopts anything.

**The question.** A fairy who knows the weak players and plans her later moves wins +636 ± 16 bb/100 at the exam's three and +81 ± 12 at the folk; without a plan +246 ± 10 and +42 ± 9. Our bot doesn't know the players, it guesses. How much is left for it?

**What is built: one more plan in the council's own judge** (`ahead=N:K`, off, `engine/crates/council/src/again.rs`). Today each move is played out with four simple plans for our later moves and counts by the best of them. The new plan is "we ask the council again": at each later decision in the play-out it judges anew, by N deals of each kind (12) and only K of its models for each player and kind (2; the first idea was 16 and 4, which costs nearly twice as much), drawn by what it believes at the root and weighed anew by what they did on the way. It never learns which model the play-out was drawn from, else it would plan as if it could see them. Everything else stays: the average over the four kinds, the caution, the gate, the price, the purse, `bluffs=off&sizes=agree` (for the later moves too).

## 1. How much of +636 is left, measured first

The ladder again, each rung with and without the plan on the same cards. What is known is the lab file's; the shares play the real file, on cards nobody has played (from session 800 on):

| Rung | Without a plan (known, mean of the three / folk) | With it |
| --- | ---: | ---: |
| The truth | +246 / +42 | **+636 / +81** (known) |
| The five in our types' words (`see=words`) | played beside | ? |
| Our four kinds, no caution | +105 / +3 | ? |
| **B** | +34 / +34 | **?** this one is judged |

- **The first step has been played (14:16 UTC): B with our own file as a fifth plan is ahead of B by +10.4 ± 2.4** (lab file, 64 sessions at each of four tables; the folk alone +5.8 ± 4.9, `gut` +24.6 ± 7.9; [PLANNING.md](PLANNING.md)). It is the cheapest form of "our later moves make sense", so there is something left for a bot that only guesses.
- **What speaks against it:** a plan is only as good as the answers in it, and our kinds expect wrong answers to a bet. On practice cards the four kinds without caution were 28 ± 29 and 23 ± 48 *behind* with the file as fifth plan. If the plan pays with `see=words` and not with our kinds, the learner for the answers ([climb/README.md](climb/README.md), worth up to +24.2 ± 1.6 to B even without a plan) comes first.
- **Part of the wrong answers is a mistake that another session has found** (`../draws/README.md`): two of our kinds take one heart in the hand and two on the flop for a strong draw, so they expect 34 folds of 100 where there are 56 to 67. The word `draws=real` mends it, off so far. If it is taken, the pair is judged with it in both forms (`WORDS='draws=real'` in front of the start line), by the same rule.
- **How it is read (once, all shares in, at least 32 sessions a table, priced):** the plan goes on in B if it is ahead of B by **10 bb/100 and 2.5 errors** in the mean of the folk and the exam's three, and not behind by more than one error at the folk or at `gut`. If B fails and `see=words` with the plan is ahead of itself without it by the same bar, the learner is built first and the plan waits for it. If both fail, planning needs the truth and is dropped for the council.

## 2. Time a move

| One core, lab file | The folk | `formula` |
| --- | ---: | ---: |
| B today | 77 ms | 61 ms |
| The fairy without a plan, with one | 7.5 ms, 333 ms | 0.8 ms, 92 ms |
| **B with the plan** (`ahead=12:2`; this machine, three times loaded) | **about 0.6 to 0.8 s** | about the same |

A move looks at about 1,150 later spots. Half of the time goes into reading each model's 1,326 hands anew at each of them, a third into the play-outs. Boards that come again are kept since 12:56 (14 parts of 100 faster, the same moves). What can be made faster, in this order: fewer models (`few=2`), the plan only for moves that survive the first look, later spots shared between deals (they are remembered already), four cores for the four kinds. And if the plan pays: a small network that has learned the later move from many planned hands, so that it costs one lookup. Speed is reported, it is no bar.

**Since the evening of 30 December 2026 a planned move takes about half of that, and no move changed:** [PLANNING_FASTER.md](PLANNING_FASTER.md).

## 3. What a cheat takes

The gate, the price and the purse stay, so the *number* of hands in which he can meet an open council stays. What may change is **what one open hand is worth to him:** pots get bigger when we plan. So before the exam: the storms and the lone cheat of [alone/BREAK_IT.md](../alone/BREAK_IT.md) and [exam/braver/PICK.md](../../exam/braver/PICK.md) on B with the plan, by the same three lines and the same 5 bb/100. The price of 0.19 is measured again, and if it has to rise, B is judged at the dearer price (that is what killed the fifth plan on 26 December). The dear part: a cheat who knows our move with every hand asks about hundreds of hands at once. So this is only played for a form that has passed part 1.

## The shares of 8: planning ahead together with the fifth plan (how they are read, written 18:10 UTC, before they are)

Three machines have played `plans=file` with and without `ahead=12:2` on the first cards of the shares above: the folk (6 rounds of 8 sessions), `formula` (8) and `learned` (9). So on the same sessions there are four forms: B, B with the fifth plan, B that plans ahead, B with both. Read once with `planning_build/both.py`, priced, session by session.

**The rule:** both together are worth sending on instead of planning ahead alone if they are ahead of it by 2.5 errors in the mean of the three tables and not behind by more than one error at the folk. Else planning ahead goes on alone: it is one word less, and the fifth plan has its own trouble with the cheat ([fifth_cheat.md](fifth_cheat.md)). `amateur` isn't there, so the mean isn't the one of the answer above.

**The answer (18:08 UTC): PLANNING AHEAD GOES ON ALONE.** The fifth plan on top of it brings +4.8 ± 3.6, 1.3 errors where 2.5 were asked; in chips -1.7 ± 5.6. The other way round planning is worth much on top of the fifth plan: +21.5 ± 3.9.

| bb/100, priced, the same sessions, the real file | Folk (48) | `formula` (64) | `learned` (72) | Mean |
| --- | ---: | ---: | ---: | ---: |
| The fifth plan alone, more than B | +11.7 ± 4.8 | +17.8 ± 3.9 | +9.9 ± 2.8 | +13.2 ± 2.3 |
| Planning ahead alone, more than B | +28.3 ± 6.5 | +47.7 ± 6.4 | +13.4 ± 4.0 | **+29.8 ± 3.3** |
| Both, more than B | +42.2 ± 7.4 | +43.3 ± 6.9 | +18.3 ± 5.6 | +34.6 ± 3.9 |
| **The fifth plan on top of planning** | +13.9 ± 6.9 | -4.3 ± 6.6 | +5.0 ± 4.9 | **+4.8 ± 3.6** |

- **Like you're five:** both tricks fix the same thing, playing the rest of the hand badly in one's head. Whoever has the better trick hardly needs the other.
- At the folk alone both together look better (+13.9 ± 6.9, 2.0 errors), but the chips don't show it (-3.6 ± 12.1). It is a hint, no reason.
- **A slip on the way:** my first reading had only 16 of the folk's 48 sessions, because a later fetch had put an older pack over the whole one. The figures here are from the whole packs, which lie in [rows/](planning_build/rows) and give the first answer's figures to the last digit. With the 16 sessions the rule said the same (+4.1 ± 4.8). [reading-both.txt](planning_build/reading-both.txt).

## 4. Shares for free machines, from about 13:45 UTC, 90 minutes each

| Share | Table | Forms |
| --- | --- | --- |
| 1 to 5 | `formula`, `amateur`, `learned`, folk, `gut` | **B, B with the plan** (the pair that is judged) |
| 6 to 8 | `formula`, `amateur`, `learned` | What explains it, each without and with the plan: the truth, the five in our types' words, our four kinds without caution |
| 9 to 16, if there are more | the same again | Later cards |

One line a machine, `planning_build/free.sh` (made from the climb's), packs unread to `planning_build/rows/`; `python3 planning_build/read.py FOLDER...` reads them by the rule above. **Before that, here** (done, 13:01 UTC): the plan is built and tested. Off it changes no move (B's rows are the old ones to the last digit), it sees no cards, a hand gets the same answer alone and among others, and told the truth it wins what the fairy wins (practice cards, `formula`: +1295 ± 205 beside her +1325 ± 175). Every test of the council passes on the programs that the shares play (149, 13:24 UTC).

**The practice check: no warning, so the shares may start.** It was to stop them if B with the plan lost clearly at both tables. Practice cards, 4 sessions each, hints that decide nothing. At the folk it looks good, at `formula` like nothing:

| B with the plan less B | |
| --- | ---: |
| The folk, `ahead=12:2` | +79 ± 26 |
| The folk, both with `draws=real` | +26 ± 22 |
| `formula`, `ahead=16:4` | +39 ± 47 |
| `formula`, `ahead=12:2` (read at 13:39 UTC, after the start line) | -2 ± 22 |
| `formula`, `ahead=12:2`, both with `draws=real` (the same) | -12 ± 50 |

**What a share brings:** about ten rounds of 8 sessions in 90 minutes at shares 1 to 5, so about 80 sessions a table. From session to session the lead walks by about 90 bb/100, so the mean of four tables gets an error of about 5: a true lead of 20 is seen, one of 10 isn't.

**The start line (13:38 UTC; tried from end to end on a small file, a stop in between and the push included):**

```
git fetch origin claude/council-judge-1 && git checkout 7d406a13b51d52d90e2b115d878ff728fe03972c
COMMIT=7d406a13b51d52d90e2b115d878ff728fe03972c MACHINE=K/8 BRANCH=the-machine's-own bash docs/research/runs/council/rest/planning_build/free.sh
```

`WORDS='draws=real'` in front of `COMMIT` puts real draws into both forms of the pair (all eight machines the same way). The same line goes on after any stop; `free.sh look` says what it is doing. A share needs our file `five` in its small form in `~/bots/five/` (sha256 `8853ca44...606c1d`) and its card groups `k200` (`2f5dad0a...85ef325`; built in about 20 minutes if they aren't there), four cores and 15 GB.
