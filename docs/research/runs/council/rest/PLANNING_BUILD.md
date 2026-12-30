# Planning ahead: the build's plan ($0, 11:51 UTC, 30 December 2026, before anything of it is played)

**Decided by the manager (11:48 UTC):** planning ahead is the next big project, although the folk's figure missed the page's bar by 0.3 ([PLANNING.md](PLANNING.md)). Nothing here adopts anything.

**The question.** A fairy who knows the weak players and plans her later moves wins +636 ± 16 bb/100 at the exam's three and +81 ± 12 at the folk; without a plan +246 ± 10 and +42 ± 9. Our bot doesn't know the players, it guesses. How much is left for it?

**What is built: one more plan in the council's own judge** (`ahead=N:K`, off, `engine/crates/council/src/again.rs`). Today each move is played out with four simple plans for our later moves and counts by the best of them. The new plan is "we ask the council again": at each later decision in the play-out it judges anew, by N deals of each kind (16) and only K of its models for each player and kind (4), drawn by what it believes at the root and weighed anew by what they did on the way. It never learns which model the play-out was drawn from, else it would plan as if it could see them. Everything else stays: the average over the four kinds, the caution, the gate, the price, the purse, `bluffs=off&sizes=agree` (for the later moves too).

## 1. How much of +636 is left, measured first

The ladder again, each rung with and without the plan on the same cards. What is known is the lab file's; the shares play the real file, on cards nobody has played (from session 800 on):

| Rung | Without a plan (known, mean of the three / folk) | With it |
| --- | ---: | ---: |
| The truth | +246 / +42 | **+636 / +81** (known) |
| The five in our types' words (`see=words`) | played beside | ? |
| Our four kinds, no caution | +105 / +3 | ? |
| **B** | +34 / +34 | **?** this one is judged |

- **The first step is already playing:** B with our own file as a fifth plan, 64 sessions at five tables, read at about 13:00 UTC. It is the cheapest form of "our later moves make sense".
- **What speaks against it:** a plan is only as good as the answers in it, and our kinds expect wrong answers to a bet. On practice cards the four kinds without caution were 28 ± 29 and 23 ± 48 *behind* with the file as fifth plan. If the plan pays with `see=words` and not with our kinds, the learner for the answers ([climb/README.md](climb/README.md), worth up to +24.2 ± 1.6 to B even without a plan) comes first.
- **Part of the wrong answers is a mistake that another session has found** (`../draws/README.md`): two of our kinds take one heart in the hand and two on the flop for a strong draw, so they expect 34 folds of 100 where there are 56 to 67. The word `draws=real` mends it, off so far. If it is taken, the pair is judged with it in both forms (`WORDS='draws=real'` in front of the start line), by the same rule.
- **How it is read (once, all shares in, at least 32 sessions a table, priced):** the plan goes on in B if it is ahead of B by **10 bb/100 and 2.5 errors** in the mean of the folk and the exam's three, and not behind by more than one error at the folk or at `gut`. If B fails and `see=words` with the plan is ahead of itself without it by the same bar, the learner is built first and the plan waits for it. If both fail, planning needs the truth and is dropped for the council.

## 2. Time a move

| One core, lab file | The folk | `formula` |
| --- | ---: | ---: |
| B today | 77 ms | 61 ms |
| The fairy without a plan, with one | 7.5 ms, 333 ms | 0.8 ms, 92 ms |
| B with the plan | **not known;** the prototype says it before a share starts | |

Where the time goes: reading each model's 1,326 hands anew at each later spot. What can be made faster, in this order: fewer models (`few=2`), the plan only for moves that survive the first look, later spots shared between deals (they are remembered already), four cores for the four kinds. And if the plan pays: a small network that has learned the later move from many planned hands, so that it costs one lookup. Speed is reported, it is no bar.

## 3. What a cheat takes

The gate, the price and the purse stay, so the *number* of hands in which he can meet an open council stays. What may change is **what one open hand is worth to him:** pots get bigger when we plan. So before the exam: the storms and the lone cheat of [alone/BREAK_IT.md](../alone/BREAK_IT.md) and [exam/braver/PICK.md](../../exam/braver/PICK.md) on B with the plan, by the same three lines and the same 5 bb/100. The price of 0.19 is measured again, and if it has to rise, B is judged at the dearer price (that is what killed the fifth plan on 26 December). The dear part: a cheat who knows our move with every hand asks about hundreds of hands at once. So this is only played for a form that has passed part 1.

## 4. Shares for free machines, from about 13:45 UTC, 90 minutes each

| Share | Table | Forms |
| --- | --- | --- |
| 1 to 5 | `formula`, `amateur`, `learned`, folk, `gut` | **B, B with the plan** (the pair that is judged) |
| 6 to 8 | `formula`, `amateur`, `learned` | What explains it, each without and with the plan: the truth, the five in our types' words, our four kinds without caution |
| 9 to 16, if there are more | the same again | Later cards |

One line a machine, `planning_build/free.sh` (made from the climb's), packs unread to `planning_build/rows/`; `python3 planning_build/read.py FOLDER...` reads them by the rule above. **Before that, here:** the plan built and tested (off changes no move; it sees no cards; told the truth it wins what the fairy wins), a miniature on practice cards for the time and for a warning. If B with the plan loses clearly on practice cards at both `formula` and the folk, no share starts and this page says why.
