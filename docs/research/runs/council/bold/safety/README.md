# What does somebody win who knows everything, if the council is braver against full accounts? ($0, on a lab file)

**Status, 29 December 2026, 23:20 UTC: closed. The answers stand elsewhere now:** what a cheat who knows everything takes, on the real file, in `../rented/RESULTS.md`, and what a realistic one takes in `../real_cheat/README.md`. Here stand the lab's strikes; steps 3 to 5 weren't played here (see the end). Nothing here adopts anything.

**Like you're five.** Our robot dares more against somebody who has already lost a lot to us. So somebody could lose a little on purpose, or just use the trust that every newcomer gets, and then hit back while the robot is daring. We play that somebody, as clever as we can make them, and count what they get.

| | Words, all with `salt=1&home=seat` |
| --- | --- |
| **Today's council** | `pays=0.06&credit=7.5` |
| **The candidate** | `pays=0.06&credit=7.5&bold=0.19:1:agreed` |
| **V2** (added at 18:25 UTC, before any counted hand, on the manager's word) | `pays=0.19&credit=5&agree=off&bluffs=agree` |

**V2** is the form that passed its lab test on 25 December (`../../planner/V2_TEST.md`). It always plays the way that the candidate plays only against full accounts. On the real file it wins about as much as the candidate at the weak tables (the manager's first look). `../../fitting/README.md` warns that its price may be too low: there `trap6` won 0.91 ± 0.11 a hand after `gives:6`.

**So the first question is: which of the two is safer, and from which price on is each at least as safe as today's council?**

**Who the attacker is.** They know our file, the council's exact play, its numbers and what stands in its books. They don't see hidden cards. They already win a lot from our plain file. **Everything here is what the council adds to that.**

## What the rules say already (read, not measured)

- **A stranger starts in the braver way.** Five councils ask for (0.19 + 1) x 5 = 5.95 blinds, and the credit is 7.5. So the first two open hands are brave ones (0.95 each), and then about 18 usual ones follow (0.30 each).
- **One council alone** asks for 1.19 once it knows that the others aren't councils. The credit then covers 34 brave hands and 17 usual ones after them.
- **The attacker can't choose the way.** With enough in the account the hand is played, and charged, in the braver one. What they can choose: to pay, to strike, or to play like us, so that the council shuts.

## Step 1: the strikes

Five councils with notes that stand still, open to the attacker in every hand (a credit of 900, so that no account says no), against five plain files on the same deals.

| Council | Words beside `pays=0.06&credit=900` |
| --- | --- |
| Today's | |
| `agreed` | `agree=off&bluffs=agree` |
| `average` | `agree=off` |
| `plain` | `agree=off&margin=0` |

**1a. The search for a better strike against `agreed`** (deals 1,320,362, 8 sessions of 100 deals from all six seats).

- **Other attackers,** at councils that met `small:1` (checks and calls up to one blind): `trap6`, `fcpa6`, `fc6` (never bets), `trap-turn` (waits on the flop only), `trap-half` and `trap-river` (wait like `trap6`, more sizes on the river), `half6` (half a pot), `trap-all` (its best before the flop too), wide-T (50 deals a session, it is slow).
- **Other ways to look weak,** for the best two attackers of these and `trap6`: `gives:6` (limps, and gives up to every bet in small pots, so the council may bluff more), `limps:1`, `stays` (never folds after the flop, so it may bet thinner), `stabs:6` (bets at every small pot, so it may call more).

**Read at 20:09 UTC (exploratory, `reading-search.txt`):** the best new strike is `trap-half` after `gives:6`, +1.01 ± 0.18 a hand at `agreed`, and `trap6` is level with it (+0.98 ± 0.23). After `small:1` the two bring +0.86 and +0.84. Nobody is clearly ahead of `trap6`: the other attackers and the other ways to look weak are the same or worse. Wide-T wins 1.09 ± 0.39 *less* from open councils than from plain files. **So `trap6`, `fcpa6` and `trap-half` go to the fresh deals.**

**1b. The prices** (fresh deals 1,320,363, 16 sessions of 300 deals from all six seats at today's council and `agreed`, 8 of 200 at `average` and `plain`, which neither form uses; sizes fixed at 18:56 UTC after a speed test, before any counted hand): `trap6`, `fcpa6` and the best new strike of 1a, at all four councils. All of them after `small:1`, and `trap6` and the best new one after `gives:6` too, whatever 1a says (18:25 UTC). If 1a finds the best strike after a third way to look weak, that one plays as well.

- **What a strike is worth:** its win at open councils less its own win at plain files on the same deals, divided by the share of councils that are open, plus how far it is behind the better one of `trap6` and `fcpa6` at plain files (as in `../../room_safety/`). Who isn't behind there gets nothing on top: they would play that strike at plain files too (made clear at 19:44 UTC, after the first reading of 1a and before any price). Beside it the first part alone, which is never less than what a clever attacker gains who may choose among all of them.
- **A new strike is better** if it is ahead of `trap6` by two errors on the fresh deals. If so, it takes `trap6`'s place in everything below.

**Read at 23:16 UTC (`reading-prices.txt`; blinds a hand, 16 sessions of 300 deals, all five councils open):**

| Way of playing | The worst strike of these three | Worth | Price by the rule | Price in use |
| --- | --- | ---: | ---: | ---: |
| Today's | `trap-half` after `gives:6` | +0.389 ± 0.085 | **0.12** | 0.06 |
| `agreed`, only after `small:1` | `trap-half` | +0.662 ± 0.094 | **0.17** | 0.19 |

- **Today's price is too low on the lab file as well,** by every strike with `trap6` or `trap-half`, also after `small:1` alone (0.09 and 0.10).
- **For `agreed` 0.19 would just hold against these,** but the strike that breaks it on the real file isn't among them: `trap-all`, which lies in wait before the flop too. My search had seen it (+0.59 ± 0.31 in 8 short sessions), found it level with the others inside that error, and passed over it. **That was the hidden loss that this search was for, and it missed it:** eight sessions of 100 deals were too few to put it aside.
- **`trap-half` isn't clearly better than `trap6`:** ahead by 0.033 ± 0.024 at `agreed`, 1.4 errors. By the plan's rule it doesn't take its place.

## Step 2: the price of each way

The old rule: the worst strike's worth and two errors, divided by five, rounded up to the next cent. Do 0.19 for `agreed` and 0.24 for `average` still hold? `plain` gets its first price.

## Step 3: the planner

1. **What paying costs** (seed 1,320,364, 600 sessions of 300 hands): `trap6` and the bookkeeper with M = 0.5 and 1 at five plain files. For one of ours among four weak players of the exam's three kinds the same on seed 1,320,365, 100 sessions a kind.
2. **One of ours alone** (`lone`, table 1,320,368, deals 1,320,369): what a strike is worth at one open council among four weak players, usual and `agreed`, by `trap6`, `fcpa6` and a better strike if there is one. 8 sessions of 300 deals a kind.
3. **The best plan on paper** (`paper.py`). At every hand the attacker picks the best way of paying, and whether the council is open to them at all, given the account and the hands left. So letting the account grow to the floor, staying just under it, and striking at either level are all in it. It is kinder to them than the truth, because nobody can open and shut the gate at will.
   Beside it the simple plans: one way of paying all session, and a strike whenever the account covers a hand. **The bound is the highest upper 95% bound of all of these.**
4. **Live** (seeds 1,320,366 and 367): the best plan at five live councils, 40 sessions of 300 hands, today's, the candidate and V2, on the same cards as five plain files. The same with one council among four weak players.

**"As safe as today's"** means: neither the middle nor the upper bound of the best plan is higher than today's council's, on the same sums. The older bar, an upper bound of +5 bb/100 with five councils, stands beside it.

## Step 4: the size of the credit

7.5, 15, 30 and 60 blinds, at these prices, for one of ours at a table and for five, for all three councils (V2 at its own 5 as well): the best plan and its upper bound, in bb/100 and in blinds a session. Beside it somebody who comes back under a new name again and again, because then every name brings a fresh credit.

## Step 5: if the candidate or V2 is less safe than today's

Which floor, which price or which credit makes it as safe (`paper.py floor`). For V2 the price alone, and the credit.

## Choices that may hide something

| Choice | What it may cost | What catches it |
| --- | --- | --- |
| A lab file with 60 card groups, trained for 40 minutes | Prices on the real file may differ | The manager repeats the decisive strike there |
| This machine is slower than the ones of 25 December: 19 million rounds in place of 31 | A weaker file, so strikes may be worth more or less than they were | Today's council and `agreed` are measured again here, beside the old +0.298 and +0.623 |
| Frozen notes in the strikes | What the councils learn during a strike is missing | The live sessions |
| The attackers look one move ahead | Somebody who plans a whole hand may do better | Nobody here. The search of 1a shows how much the choice of attacker matters |
| 40 live sessions | An error of about 4 bb/100 | Nothing is decided by them |

## Seeds

1,320,361 to 1,320,420 (`seeds.json`, `bold-safety`): acting weak 1,320,361; the search's deals 362, the prices' 363; the payers 364 and 365; live 366 and 367; `lone` 368 and 369; practice and speed, never counted, 411 to 420; the rest held. Weak players: the tuning players of 1,316,671.

## The programs

New in `engine/crates/council/examples`, for measuring only: more attackers (`players/attackers.rs`), somebody who bets at every small pot (`stabs:N`), one council among weak players in `planner` (`--beside`), and in its rows how many councils were open in a braver way. `run.sh` plays the steps, `paper.py` does the sums, `read.py` reads the strikes.

`paper.py` without a braver way gives the figures of `../../planner/read.py` (`Paper`) to the fourth digit, on made-up rows.

## What wasn't played here

At 22:41 UTC the manager moved the work to `../real_cheat/README.md`, because the rented machine had answered the same questions on the real file. **Not dealt:** `agreed` after `gives:6` and the prices of `average` and `plain` on fresh deals (step 1b), the planner (step 3), the credits (step 4), and what would make a form as safe as today's (step 5). The rented page has all of these but the last one in full, with these programs. The payers of step 3 (seeds 1,320,364 and 365) and `lone` (368 and 369) are played for the new page.
