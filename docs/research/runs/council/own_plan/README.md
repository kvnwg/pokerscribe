# Two changes to the council, in one test: the fifth plan, and a new gate for raises

**The answer (26 December 2026, 14:01 UTC): no, twice. Neither change passes, and today's council stays as it is.** The new gate for raises, at today's price of 0.06, is only **0.35 ± 0.37** bb/100 ahead at the weak tables (2.5 errors asked) and clearly behind at `amateur`, by **2.70 ± 0.93**. The fifth plan stopped at the first look: at 0.09, the price its safety asks for, it loses **1.09 ± 0.46**. The rest of this page is the plan, written on 26 December 2026 before any counted hand. $0, offline, our own programs only. It adopts nothing, changes no gate of the exam, and no bot plays otherwise unless its name asks for it.

**Two forms are judged, each alone against today's council, on the same cards:**

| | Word | In one line |
| --- | --- | --- |
| **The fifth plan** | `plans=file-before` | When the council tries out a move before the flop, we may play on by our own file |
| **The new gate for raises** | `raises=average` | After the flop, a raise with a good hand in place of the file's call needs the average of the helpers, not every one of them |

(The new gate came into this plan on 26 December at 08:14 UTC, on the manager's word, before any counted hand. It took the place of three rows that would only have explained: the fifth plan on every street. **Commands with the older commits af044e2a3 and e7702e987 are out of date.**)

## Like you're five

Before our bot leaves its book, a council of helpers imagines how the hand would go on. In that picture the others play like weak players. But we ourselves play like a very simple robot in it, not like us. So the council thinks "this hand loses", although we would win with it. Now we put ourselves into the picture: beside the four simple robots there is a fifth one, and that is our own book. The council takes the best of the five.

It does so only before the first three cards are on the table, because that is where we saw the mistake. Later on, the helpers stay as they are.

The second change: when our book says "call" and we have a good hand, a raise is sometimes better. Today every single helper has to say yes to that. If one says no, we only call. In old rows we saw that many of those raises would have won. So now it's enough if the helpers say yes on average.

Two questions, for each change: do we win more that way? And can somebody who knows all this fool us more easily?

**What came out for the first change:** our own book in the picture does help a little. But a clever cheat could then fool us a tiny bit more, so our rule says the council must pay more for each hand it plays. Then it plays less often, and we win less than before. So we leave the first change out.

**And for the second:** the extra raises win against some players and lose against others. In the end it's about even, and against one kind of player we clearly win less. So we leave that out too. Our bot stays as it is, and now we know that these two ideas don't make it better.

## Why

`../../week_bot/why/README.md` (on `claude/week-bot-1`, 26 December): our council folds hands before the flop with which another bot, and our own bot too, wins 13.8 ± 3.1 bb/100 at the `formula` table (nothing at `amateur`). The council thinks that they lose 7.6. With our own file playing on, the same models say +1.4.

For the new gate: "Beside it" near the end of this page. Raises after the flop that today's gate leaves out won +5.8 ± 1.1 blinds each in old rows.

## What is built: the fifth plan

| | |
| --- | --- |
| The judged word | `plans=file-before` in a council's name, for a fixed council (`salt=N`): five plans at our decisions before the flop, the four as always after it |
| The word beside it | `plans=file`: five plans at every decision |
| Without either | The four plans as always, as with `plans=simple` |
| What it does | Every move that is tried, the file's own too, may be followed by any of **five** ways to play on: the four simple ones (`PLANS` in `engine/crates/council/src/playout.rs`) and our own file, which then plays the rest of the hand on every street |
| What stays | Everything else: the models, the cards dealt, the gate, the account, "all kinds must agree, less one error" |
| Where | `BY_FILE` in `deals.rs` and `fixed.rs`, `Trial::by_file` and `ByFile` in `agent.rs` |

**How the best of five is chosen, exactly as it was for four.** All plans play 24 deals, the best two play 72 more, and the better one over all 96 counts. (The page that asked for this measured it in another way: chosen on one half of the deals, counted on the other. The council has never done that. I kept the council's way, so that the fifth plan is the only thing that is new. Choosing among five flatters a move a little more than choosing among four. But it flatters the file's own move just as much, and that is what every move is held against.)

**Tests** (`engine/crates/council/src/deals.rs` and `tests/own_plan.rs`): a hand played out by the file ends as when it is played alone, move by move; the four other plans end as they did without it; both words are off by default; `plans=file` changes moves before the flop and after it; `plans=file-before` is the council with `plans=file` before the flop and today's council after it, move by move and hand by hand; an attacker who asks with every hand at once meets the same council as the one at the table.

## What is built: the new gate for raises

| | |
| --- | --- |
| The word | `raises=average` in a council's name, for a fixed council (`salt=N`) |
| Without it | Every kind of model must see the gain, as today, as with `raises=agree` |
| Which moves | After the flop, where the file's move is a call: a raise with a good hand. Good is what the council calls so already: it beats at least 0.6 of the hands. A raise with a weaker hand is a bluff and stays as today |
| What it asks | The plain average of the kinds must say "better than the call", still less one error, over the same hands played out (24 deals, then 72 more for the best) |
| What is never lost | A raise that every kind lets through is let through here too |
| What stays | Everything else: before the flop, bets in place of a check, raises in place of a fold, bluffs, calls, folds, the account and its price |
| Where | `Weighing.raises` and `judge_by` in `fixed.rs`, `Trial::raises` in `agent.rs` |

**Tests** (`engine/crates/council/tests/raises.rs`): off by default, and `raises=agree` is today's council; hand by hand, the only new moves are raises after the flop, with a good hand, where the file calls; before the flop nothing is new; all hands asked at once get the same answers as one by one (so an attacker meets the same council as the one at the table).

**On 4 practice sessions at `formula`** the first council plays every hand as before, and the new gate raises 8 times after the flop where the file calls, instead of 4. A decision takes as long as today's.

## What a decision costs

In milliseconds, `big-tree` at `formula`, on a busy machine:

| | Middle | 95% | 99% | Slowest |
| --- | --- | --- | --- | --- |
| Today's council | 1.3 | 5.4 | 7.4 | 14 |
| With the fifth plan on every street | 1.9 | 6.9 | 10.7 | 14 |

Before the flop only lies in between. An attacker who reads the council needs about 1.5 times as long on the streets where there is a fifth plan. For that the file now looks up its place in the tree once for all hands (`probs_of_each` in `blueprint/src/table_play.rs`), with the same answers. The new gate costs nothing.

## What practice says of the fifth plan

(Played before the new gate was built. Of that one there is no practice but the few hands above.)

Cards 1,319,710, 12 sessions at each weak table, never counted. **The judged form shows no gain yet, and nobody should expect a big one.** Less today's council, priced, bb/100:

| | `formula` | `amateur` | `learned` | `folk` | Mean |
| --- | --- | --- | --- | --- | --- |
| **Before the flop only, at 0.06** | +2.8 ± 2.8 | -0.2 ± 1.2 | +1.7 ± 1.1 | -3.4 ± 3.0 | **+0.2 ± 1.1** |
| at 0.09 | -1.7 ± 3.6 | +1.3 ± 2.9 | -4.4 ± 2.4 | -4.9 ± 3.1 | -2.4 ± 1.5 |
| at 0.13 | -4.7 ± 4.3 | -0.1 ± 3.0 | -9.4 ± 6.8 | -11.2 ± 6.1 | -6.4 ± 2.6 |
| On every street, at 0.06 | +5.1 ± 5.7 | +3.8 ± 3.2 | -2.8 ± 4.6 | -6.3 ± 6.6 | 0.0 ± 2.6 |
| at 0.09 | +1.5 ± 4.4 | +3.7 ± 3.2 | -6.8 ± 6.3 | -15.1 ± 5.4 | -4.2 ± 2.5 |
| at 0.13 | -3.6 ± 5.2 | +3.9 ± 3.8 | -9.6 ± 6.1 | -15.2 ± 5.4 | -6.1 ± 2.6 |

(40 sessions at `formula` for the form on every street said -0.8 ± 3.1 at 0.06. At the copies no council changed a single move.)

**What do the changes before the flop bring?** A little more from hands that the file folds, and less from raises where the file calls. Blinds a move, all four tables, at 0.06:

| Before the flop | Today's council | Before the flop only | On every street |
| --- | --- | --- | --- |
| Raises where the file folds | 122, each +0.72 ± 0.20 | 146, each +0.86 ± 0.12 | 153, each +0.37 ± 0.31 |
| Calls where the file folds | 4, each +1.6 ± 1.6 | 27, each +1.6 ± 1.2 | 31, each +1.8 ± 1.0 |
| Raises where the file calls | **39, each +7.6 ± 2.4** | **26, each +7.9 ± 3.0** | 24, each +7.7 ± 3.2 |
| All changes before the flop, less today's, bb/100 | | -0.5 ± 0.5 | -1.0 ± 0.5 |

**What were the bets after the flop worth that the form on every street drops?** They win. Bets and raises where the file checks (`read.py bets`), mean of the four tables:

| After the flop, at 0.06 | Bets | Blinds a bet | bb/100 |
| --- | --- | --- | --- |
| Today's council makes them, the form on every street doesn't | 320 | +1.20 ± 0.43 | **+2.7 ± 1.0** |
| Both make them | 223 | +2.12 ± 0.82 | +3.3 ± 1.5 |
| Only the form on every street makes them | 94 | +3.49 ± 1.02 | +2.3 ± 0.7 |

So on every street it takes something good away, and brings about as much that is new. The form before the flop only makes nearly the same bets as today's council (502 the same, 41 dropped, 49 new).

**One reason for both:** a better picture of ourselves makes the file's own move look better too. Then fewer moves are *clearly* better than it, and good raises and bets drop out together with bad ones. The wish was only to see that folded hands can be played.

## Who plays

`big-tree` (small form, sha256 `05a2ae68...`, all numbers the same) with its 200 card groups and the bot's own reading (`read=never-all-in+near-all-in&map=1`) sits under every council.

| | Name |
| --- | --- |
| **Today's best bot** | `salt=1&home=seat&pays=0.06&credit=7.5` |
| **The fifth plan before the flop only, at 0.06** | the same with `&plans=file-before` |
| The same at 0.09 and at 0.13 | dearer. Only one of the three prices is judged: the one that the attackers' part chooses |
| **The new gate for raises, at 0.06** | the same as today's with `&raises=average` |
| The same at 0.09 and at 0.13 | as above: one price is judged, and the attackers' part chooses it |

All sit in the same seat on the same cards. The kind of model that a table is made from sits out in every council, as always: G at `formula`, R at `amateur`, T and D at `learned`.

| Part | Table | Cards | Sessions of 300 hands | On a free machine with 4 cores (from the processor time of practice) |
| --- | --- | --- | --- | --- |
| `formula`, `amateur`, `learned` | the exam's weak kinds, players 1,316,671 (tuning), sessions 2,000 to 2,399 | 1,319,681, 682, 683 | 400 each | about 1.5 hours each |
| `folk` | the folk's open people, 1,317,849, sessions 2,000 to 2,399 | 1,319,684 | 400 | about 2 hours |
| `strong` | five copies of `big-tree`, and five of the outside bot | 1,319,685, 686 | 400 each | about 2.5 hours |
| `trick` | the attackers, below | 1,319,688 to 690 | | about 2 hours |
| `live` | explains only | 1,319,691 | 40 a council | not timed |

No sealed people, no held-out table, no judging seed. The blind kind `gut` isn't in it, because nobody asked for it; its seed 1,319,687 is held.

**Priced and in chips.** Every move that isn't the file's is played out 60 times against the very players at the table; that is the figure that counts, because it has much less luck in it. The chips really won stand beside it.

**Why 400:** in practice the judged form and today's council differed from session to session by 4 to 11 bb/100 at 0.06, and by 8 to 13 at 0.09. So 400 sessions give an error of about 0.2 to 0.3 for the mean of the four tables. Then at 0.06 a gain of 0.7 passes point 2 about 9 times in 10, and one of 0.5 every second time. A smaller one isn't worth a place in an exam. For the new gate, the 400 sessions of the old rows gave an error of 0.43, so the 1,600 here should give about 0.2: a gain of 0.8 passes about 9 times in 10. (The first form of this plan had 800, because the form on every street jumps by about 20.)

## The one command

On a free machine, from the root of any checkout of this repository. The same command goes on after a stop.

```
git fetch origin claude/cheaper-safety-1 && { [ -d ~/own-plan-3 ] || git worktree add --detach ~/own-plan-3 952ebdcc9676a5f6d98e262374ebc3e490d98df7; } && PART=formula bash ~/own-plan-3/docs/research/runs/council/own_plan/helper.sh
```

The others: `PART=amateur`, `PART=learned`, `PART=folk`, `PART=strong`, `PART=trick`, and last, if a machine is idle, `PART=live`. **The older command (`~/own-plan-2`) is out of date: nothing of it counts.** Two machines can share a part: `PART=formula FROM=0 TO=200` and `PART=formula FROM=200 TO=400`, or the attackers' 16 slots, `PART=trick FROM=0 TO=8` and `PART=trick FROM=8 TO=16`.

- It needs `big-tree` at `~/bots/big-tree/strategy.bps` (or `BIG_FILE=`) and checks its fingerprint. The card groups are taken from `~/search-road` if they are there, otherwise made anew (10 minutes). `strong` also needs the outside bot's small file, from there or made anew (about an hour).
- It has a checkout, a build and a folder of its own (`~/own-plan-3`, `~/own-plan-3-files`). If another count of hands runs on the machine, it waits. `NOWAIT=1` changes that: the results don't hang on the clock.
- It first plays two practice sessions, never counted, and holds them against the rows of the first machine (`known/`). It says how many are the same and nothing about who won. (Tried from a clean checkout at `amateur`: 16 of 16.)
- At the end the rows are packed unread in `docs/research/runs/council/own_plan/rows/PART/` of the checkout where the command was given. **Commit that folder on your own branch, first line "FIFTH PLAN, PART: played".**

**Most useful first:** `trick`, `formula`, `amateur`, then `folk`, `learned`, `strong`, and `live` last.

**Who has what (26 December, 13:01 UTC):** `trick`: slots 0 to 8 on `claude/cheaper-safety-1`, whole and packed unread (`rows/trick/`); slots 9 to 15 on `claude/gifted-hypatia-gvgjrh`; the ways of paying on `claude/anchored-1`. `amateur`: `claude/shared-tree-1`. `formula`: 0 to 239 on `claude/shared-tree-1`, 240 to 319 on `claude/cheaper-safety-1`, 320 to 399 on `claude/anchored-1`. `learned`: 0 to 199 and 320 to 399 on `claude/big-pots-1`, 200 to 319 on `claude/quick-bot-1`. `folk`: 0 to 39 on `claude/big-pots-1`, 40 to 119 on `claude/search-road-1`, 120 to 199 on `claude/better-reading-1`, 200 to 399 on `claude/shared-tree-lines-4`. `strong`: 0 to 99 and 350 to 399 on `claude/search-road-1`, 100 to 199 on `claude/exam-four-1`, 200 to 299 on `claude/anchored-1`, 300 to 349 on `claude/better-reading-1`. The price is read once, from `trick`, before anything else; then the first look, when `trick`, `amateur` and `formula` are whole; then the whole answer.

## The rule, written before any counted hand

**"The fifth plan" is the one before the flop only.** Why that one: the finding that started this is about hands folded before the flop, and in practice the bets after the flop that the form on every street drops had won (above). Practice speaks for neither of the two as a whole, so it gave no reason to choose the other.

Each form is judged alone against today's council, by its own three points. `read.py` works them out. Everything is opened once, together, in this order (but for the look below). ± is one standard error.

1. **The price, by equal safety** (`read.py price`, both forms). It is the rule of `../planner/EQUAL_SAFETY.md`: a form gets the lowest of 0.06, 0.09 and 0.13 at which the attacker who knows everything can't be shown to win more than from today's bot at 0.06. In figures: the upper 95% bound of his best plan over 300 hands isn't higher than today's bot's, both from this very part. **If it is higher even at 0.13, that form stops here.**
2. **At the weak tables** (`read.py rule FOLDER own PRICE`, `read.py rule FOLDER gate PRICE`): the form at that price less today's bot, priced, the plain mean of the four tables, is at least 2.5 errors above zero. And no table is clearly behind:
   - the fifth plan: none of the four 2.5 errors below zero;
   - the new gate: none that is 2 errors below zero **and** whose gap, less 2 errors more, is under -2 bb/100.
3. **Among strong players,** both forms: the same difference, less two errors, is above -1 bb/100 at the copies and at the outside bot, priced and in chips.

**Beside the new gate, no rule: `amateur` alone.** The exam looks there, and in old rows such raises lost there (-1.0 ± 1.1 blinds each). The reader prints it on a line of its own.

**If both pass,** whether their gains add up is a second question with cards of its own. It isn't answered by this run. (Two forms are tried, each at 2.5 errors. If neither had anything, one of them would still pass point 2 by luck about 1 time in 80.)

| Answer | What follows |
| --- | --- |
| All three hold | That form goes on the list for the next exam, as `big-tree` with the council that has it, at that price. The exam judges |
| 2 fails for the fifth plan | It stops, with this fact: the picture of ourselves was wrong, but putting it right wins nothing we can see |
| 2 fails for the new gate | It stops: the raises that won in old rows don't win enough here |
| 1 or 3 fails | That form stops |

**A look that can only stop it** (the manager's, added on 26 December at 08:05 UTC, before any counted hand). When `trick`, `formula` and `amateur` are in, those three are opened once: first the price (point 1), then `read.py look FOLDER PRICE`. If the fifth plan at that price less today's bot, priced, the mean of `formula` and `amateur`, is

- below 0, or
- below +0.2 with an error under 0.3,

then the fifth plan is parked with this page. Otherwise everything goes on, and the look says nothing about passing: points 2 and 3 stay as they are and are read once, on all tables. What it may cost: with an error of about 0.26, a true gain of 0.5 is stopped about 1 time in 8, one of 0.7 about 1 time in 40.

**The look is about the fifth plan alone.** It prints nothing about the new gate at the tables, and the new gate has no look: if the fifth plan stops there, the other tables are still played, for the gate. (Only if the attackers' part has stopped the gate too, no machine is needed any more.)

**The attackers' part, `trick`.** It is the council's usual one (`../room_safety/`, `../planner/`):

- Somebody acts weak among five of today's councils until at least three of them are open (40 sessions). The notes are written down.
- Then two attackers who read every seat (`trap6`, `fcpa6`) strike at five councils with those notes, 16 sessions of 300 deals, today's council and the two judged forms on the same notes and deals; and at five plain files.
- 400 sessions say what it costs the attacker to fill the accounts on purpose. From both together comes his best plan at every price, on paper.
- `live` plays that attacker against five live councils that remember (today's, the fifth plan and the new gate, all at 0.06). Its error is wide (about 4 at 40 sessions), so it decides nothing.

**A known weakness of point 1:** the bounds are wide, because 16 sessions tell a strike only to about 0.07 blinds a hand. So "as safe" means "not shown to be less safe, with errors of the same size". And if two councils are truly equally safe, it is chance whether the price comes out at 0.06 or 0.09. `read.py price` also prints the strikes side by side on the same deals, which is much sharper. If a form loses clearly more there (2.5 errors, either attacker) and point 1 still says 0.06, that stands in the first lines of the page, and 0.06 is out: the price is the next one that is safe.

## 1. The price, read once (26 December 2026, 12:57 UTC)

From `trick` alone, whole: 16 slots of 300 deals, and 400 sessions of paying. No table was opened for it.

An attacker who has read all our programs acts weak until five councils open up to him, and then turns on them. What he wins from five open councils more than from five plain files, in blinds a hand (the better of the two attackers, `trap6` for all three): today's bot +0.267 ± 0.087, the fifth plan +0.271 ± 0.090, the new gate +0.268 ± 0.086. On the same deals neither form loses clearly more than today's council:

| Loses more than today's council, blinds an open hand | `fcpa6` | `trap6` |
| --- | --- | --- |
| The fifth plan | +0.004 ± 0.012 | +0.004 ± 0.011 |
| The new gate | -0.003 ± 0.035 | +0.001 ± 0.009 |

His best plan on paper over 300 hands, in bb/100, with the upper 95% bound that the rule looks at. The bar is today's bot at 0.06: +7.9, bound **13.92**.

| Price | The fifth plan | Bound | | The new gate | Bound | |
| --- | --- | --- | --- | --- | --- | --- |
| 0.06 | +8.1 | 14.27 | not as safe | +8.0 | 13.85 | as safe |
| 0.09 | +5.9 | 9.8 | **as safe** | +5.9 | 9.6 | as safe |
| 0.13 | +4.4 | 7.6 | as safe | +4.4 | 7.4 | as safe |

**So the fifth plan is judged at 0.09 and the new gate at 0.06.**

Both are close calls at 0.06. The bounds lie 0.35 above and 0.07 under the bar, and that is far less than the test can tell apart: all three councils are about equally easy to fool. The rule was fixed before, so it decides, and the closeness is said here so that nobody reads "safer" or "less safe" into it. What the fifth plan's higher price costs it is in its figures at the tables, which are played at 0.09 too.

(Two machines wrote the file of the councils' notes, `odds.txt`, with the same 40,000 lines in another order, because several threads write it. The reader makes the same of both.)

## The first look, read once (26 December 2026, 13:20 UTC): the fifth plan stops here

`formula` and `amateur`, 400 sessions of 300 hands each, all paired. The fifth plan at its price of 0.09 less today's bot at 0.06, priced, bb/100:

| | `formula` | `amateur` | **Mean** | The rule |
| --- | --- | --- | --- | --- |
| **The fifth plan at 0.09** | -0.67 ± 0.55 | -1.52 ± 0.74 | **-1.09 ± 0.46** | below 0: **it stops here** |

**It is parked with this page.** Nothing is said here about the new gate: it has no look, and the other tables are still played for it.

**Why it loses: the price, not the plan** (looked at after the answer; it decides nothing). The same form at the other prices, less today's bot at 0.06:

| | `formula` | `amateur` | Mean |
| --- | --- | --- | --- |
| at 0.06, today's price | +1.45 ± 0.41 | -0.10 ± 0.64 | +0.68 ± 0.38 |
| at 0.09 | -0.67 ± 0.55 | -1.52 ± 0.74 | -1.09 ± 0.46 |
| at 0.13 | -3.01 ± 0.67 | -1.80 ± 0.81 | -2.41 ± 0.52 |

- **The plan does what it was built for.** At today's price it wins 1.45 ± 0.41 at `formula`, the table where the folded hands were found, and nothing at `amateur`. That is as the finding had said.
- **But a dearer council plays less often,** and that costs 1.8 from 0.06 to 0.09, more than the plan brings.
- **So its end hung on a close call.** At 0.06 the attacker's bound was 14.27 with the bar at 13.92 (section "1. The price"). At 0.06 it would have come past this look. It would not have been a pass: 1.8 errors on two tables, where 2.5 are asked on four.
- **A price in between doesn't save it either.** On paper the bound is 14.19 at 0.065 and 12.22 at 0.07, so 0.07 would be as safe as today's bot. No hand was played at 0.07. On a straight line between the two prices that were, the plan would be about 0.1 ahead there: nothing.

What would be a new question, and not this one: a safer way to pay for the fifth plan, or many more deals for the attackers' part. It would need its own rule and fresh cards. Nobody has started it.

## The whole answer, read once (26 December 2026, 14:01 UTC): the new gate for raises doesn't pass

400 sessions of 300 hands at each table, all paired, played on eight machines. Less today's bot, bb/100, the judged line in bold:

| | `formula` | `amateur` | `learned` | `folk` | **Mean of the four** | Copies | Outside bot |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **The new gate at 0.06, priced** | +1.08 ± 0.68 | **-2.70 ± 0.93** | +0.09 ± 0.38 | +2.94 ± 0.82 | **+0.35 ± 0.37** | 0.00 | +0.02 ± 0.08 |
| the same in chips | -0.24 ± 0.87 | -4.16 ± 1.28 | -0.06 ± 0.68 | +1.82 ± 1.47 | -0.66 ± 0.56 | 0.00 | +0.05 ± 0.19 |
| at 0.09, priced (not judged) | -0.52 ± 0.74 | -4.17 ± 0.98 | -1.89 ± 0.55 | +2.01 ± 0.84 | -1.14 ± 0.40 | 0.00 | -0.02 ± 0.08 |
| at 0.13, priced (not judged) | -2.79 ± 0.87 | -4.44 ± 1.04 | -3.27 ± 0.61 | -0.06 ± 0.89 | -2.64 ± 0.43 | 0.00 | -0.07 ± 0.10 |
| today's bot more than the plain file | +17.21 ± 1.09 | +11.41 ± 1.33 | +8.55 ± 0.84 | +16.64 ± 1.12 | | 0.00 | +0.26 ± 0.13 |

The rule's three points, word for word:

1. **The price: 0.06,** as safe as today's bot (section "1. The price").
2. **At the weak tables: no.** +0.35 ± 0.37, 0.9 errors above zero where 2.5 are asked. And `amateur` is clearly behind: 2.9 errors below zero, and with two errors more the gap is -4.56, under the -2 that is allowed.
3. **Among strong players: yes.** Two errors off, nothing is under -0.33.

**So the new gate stops: the raises that won in old rows don't win enough here.** It fails point 2 twice, by the mean and by `amateur`. The exam needs no line for it. Today's council stays as it is.

### Why, looked at after the answer (it decides nothing)

**There are more such raises than in the old rows, but each is worth half as much, and part of the gain is lost elsewhere.** Raises after the flop where the file calls (`read.py bets FOLDER C "gate 0.06"`), bb/100:

| | `formula` | `amateur` | `learned` | `folk` | Mean | Blinds a raise | Raises |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Both councils make them | +1.36 ± 0.39 | +1.39 ± 0.46 | +0.55 ± 0.23 | +2.02 ± 0.32 | +1.33 ± 0.18 | +6.03 ± 0.77 | 1,058 |
| **Only the new gate makes them** | +2.31 ± 0.57 | **-0.81 ± 0.62** | +0.31 ± 0.28 | +4.59 ± 0.70 | **+1.60 ± 0.28** | **+2.63 ± 0.46** | 2,914 |
| Only today's council makes them | +0.34 ± 0.18 | +0.53 ± 0.25 | +0.08 ± 0.05 | +0.49 ± 0.16 | +0.36 ± 0.09 | +8.97 ± 2.09 | 193 |

- **In the old rows such a raise won 5.8 ± 1.1 blinds, here 2.6 ± 0.5.** The old rows were where the idea was found, so some of that was luck.
- **The new raises bring 1.2 net, but the whole council gains only 0.35.** The other 0.9 goes missing at the council's other moves, 0.7 of it where the file folds (`read.py where`). That fits hands that went another way after a raise, so that a later good spot didn't come. It isn't taken apart further here.
- **It depends on who sits there.** At `folk` (made of single real people) the gate is ahead by 2.94 ± 0.82, at `amateur` behind by 2.70 ± 0.93. The old rows had said the same about `amateur` (-1.0 ± 1.1 blinds a raise). A gate that wins from some players what it loses to others isn't a better bot, because we don't know who comes.
- **At 0.09 and 0.13 the new gate loses at the weak tables** (-1.14 ± 0.40 and -2.64 ± 0.43), as the fifth plan did at the look: a dearer council plays less often.

**The attacker at five live councils** (`live`, 40 sessions, explains only): from the new gate he wins +1.2 ± 2.1 bb/100 more than from today's bot, from the fifth plan +2.3 ± 2.2 more. No difference can be shown, which agrees with the price step.

**Read it again from this repository:** every share lies in `rows/`. Unpack each into a folder of its own under one folder, all shares of `trick` into `trick`:

```
cd docs/research/runs/council/own_plan; A=$(mktemp -d); for f in rows/*/rows.tar.xz; do n=$(basename $(dirname $f)); d=$A/${n/#trick*/trick}; mkdir -p $d; tar xJf $f -C $d; done
python read.py price $A; python read.py look $A 0.09; python read.py rule $A gate 0.06; python read.py live $A
```

## What each choice may cost (safeguard 1)

| Choice | What it may cost | How it is seen |
| --- | --- | --- |
| The best of five instead of four | A little more luck in the choice, on both sides of every comparison | The tables themselves |
| We are in the picture with our file alone, not with our file and the council | Our real bot plays on better than that against weak players, so the picture is still a little too dark | Not measured here |
| All kinds must still agree, less one error | Many of the hands may stay folded: with our file the models said only +1.4 for them | `read.py where` shows what changes before the flop |
| After the flop the picture of ourselves stays the simple one | What the form on every street would win there. In practice about nothing | No longer measured here: the new gate has its place |
| The new gate lets through raises that some kind of model says are bad | Raises that lose against exactly that kind of player, as at `amateur` in old rows | Point 2, and the line for `amateur` |
| The new gate is for good hands only | What bluff raises in place of a call would win | Not measured. They stay as today |
| Three prices, not every cent | Up to 3 or 4 cents too dear, at weak tables about 0.4 bb/100 a cent | The table prints all three |
| Two attackers in `trick` | Another one may find more | The exam's own attackers, if it gets that far |

## What it can't say

- Made-up weak players and the folk's people, not real ones at a table. No rake.
- How much of what is left is wrong about the others' hands and how much about how they play on.

## Beside it: does the gate leave out good raises where the file calls?

**Yes, after the flop, against four kinds of five.** Asked by the manager on 26 December, answered from rows that were there; nothing new was played. In practice above such a raise is worth about ten times one in place of a fold, and there are few. Is that because every kind of model has to see the gain?

The big-bets study (`../big_bets/rows.tgz`, `raises.py`) has both gates on the same cards, 80 sessions at each of five tables, with our lab file: today's council, and one in which the plain average of the kinds decides (`agree=off&bluffs=agree`, price 0.15). Both take one error off. Raises where the file calls:

| | Raises | Blinds each | bb/100, mean of the five |
| --- | --- | --- | --- |
| Today's council makes | 528 | +8.0 ± 1.0 | +3.5 |
| **Left out by today's, made by the average** | **913** | **+3.4 ± 0.7** | **+2.6 ± 0.5** |
| of these before the flop | 445 | +0.9 ± 0.7 | +0.3 ± 0.3 |
| **of these after the flop** | **468** | **+5.8 ± 1.1** | **+2.3 ± 0.4** |

- At `amateur` they lose: 221 raises, -1.0 ± 1.1 blinds each. At `formula` +5.5 ± 1.8, `learned` +2.7 ± 2.3, `gut` +6.0 ± 1.3, `folk` +2.7 ± 1.5.
- A little is wrong with the count: hands that went another way before are counted as left out, and the average is open less often, because its price is higher. How many raises "one error off" leaves out can't be seen here: both take it off.
- Somebody who knew the players' true play would win 16 bb/100 with good raises where the file calls (`../room/README.md`). Today's council wins about 1 of them there, the average 3.

**So the new gate was built, and this test judges it:** for a raise with a good hand in place of a call, after the flop, the plain average of the kinds decides, still one error off; every other move as today. By these rows it could bring up to 2.3 ± 0.4 bb/100, before the price for safety, which has to be measured anew: when the average decided about *all* moves, the safe price rose from 0.06 to 0.15.

## Left to do

- `cargo test` without `--release` stops at a debug check in `engine/crates/folknet/src/spot.rs:172`: 35 numbers are written where 40 are expected. Five inputs are always 0, and the trained nets know them so. Harmless, and the repository's checks run with `--release`. Left as it is on purpose; found on the way.

## Seeds

Block 1,319,681 to 1,319,710, "council-own-plan", in `../../../seeds.json`: the tables' cards 1,319,681 to 686, `gut` held 687, acting weak 688, the strikes 689, the ways of paying 690, the live sessions 691, practice and speed 1,319,709 and 1,319,710, the rest held. Who acts weak acts like 1,316,627, as in every such part.
