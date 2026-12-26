# The fifth plan: when the council tries out a move, we may play on by our own file

**The answer: not played yet.** This page is the plan, written on 26 December 2026 before any counted hand. $0, offline, our own programs only. It adopts nothing, changes no gate, and no bot plays otherwise unless its name asks for it (`plans=file-before` or `plans=file`).

**Judged is one form only: the fifth plan before the flop** (`plans=file-before`). The one on every street stands beside it and explains. That was written before any counted hand too.

## Like you're five

Before our bot leaves its book, a council of helpers imagines how the hand would go on. In that picture the others play like weak players. But we ourselves play like a very simple robot in it, not like us. So the council thinks "this hand loses", although we would win with it. Now we put ourselves into the picture: beside the four simple robots there is a fifth one, and that is our own book. The council takes the best of the five.

It does so only before the first three cards are on the table, because that is where we saw the mistake. Later on, the helpers stay as they are.

Two questions: do we win more that way? And can somebody who knows all this fool us more easily?

## Why

`../../week_bot/why/README.md` (on `claude/week-bot-1`, 26 December): our council folds hands before the flop with which another bot, and our own bot too, wins 13.8 ± 3.1 bb/100 at the `formula` table (nothing at `amateur`). The council thinks that they lose 7.6. With our own file playing on, the same models say +1.4.

## What is built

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

**What a decision costs,** in milliseconds, `big-tree` at `formula`, on a busy machine:

| | Middle | 95% | 99% | Slowest |
| --- | --- | --- | --- | --- |
| Today's council | 1.3 | 5.4 | 7.4 | 14 |
| With the fifth plan on every street | 1.9 | 6.9 | 10.7 | 14 |

Before the flop only lies in between. An attacker who reads the council needs about 1.5 times as long on the streets where there is a fifth plan. For that the file now looks up its place in the tree once for all hands (`probs_of_each` in `blueprint/src/table_play.rs`), with the same answers.

## What practice says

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
| The fifth plan on every street, at 0.06, 0.09 and 0.13 | `&plans=file`. Explains, is never judged |

All sit in the same seat on the same cards. The kind of model that a table is made from sits out in every council, as always: G at `formula`, R at `amateur`, T and D at `learned`.

| Part | Table | Cards | Sessions of 300 hands | On a free machine with 4 cores (from the processor time of practice) |
| --- | --- | --- | --- | --- |
| `formula`, `amateur`, `learned` | the exam's weak kinds, players 1,316,671 (tuning), sessions 2,000 to 2,399 | 1,319,681, 682, 683 | 400 each | about 1.5 hours each |
| `folk` | the folk's open people, 1,317,849, sessions 2,000 to 2,399 | 1,319,684 | 400 | about 2 hours |
| `strong` | five copies of `big-tree`, and five of the outside bot | 1,319,685, 686 | 400 each | about 2.5 hours |
| `trick` | the attackers, below | 1,319,688 to 690 | | about 1.5 hours |
| `live` | explains only | 1,319,691 | 40 a council | not timed |

No sealed people, no held-out table, no judging seed. The blind kind `gut` isn't in it, because nobody asked for it; its seed 1,319,687 is held.

**Priced and in chips.** Every move that isn't the file's is played out 60 times against the very players at the table; that is the figure that counts, because it has much less luck in it. The chips really won stand beside it.

**Why 400:** in practice the judged form and today's council differed from session to session by 4 to 11 bb/100 at 0.06, and by 8 to 13 at 0.09. So 400 sessions give an error of about 0.2 to 0.3 for the mean of the four tables. Then at 0.06 a gain of 0.7 passes point 2 about 9 times in 10, and one of 0.5 every second time. A smaller one isn't worth a place in an exam. (The first form of this plan had 800, because the form on every street jumps by about 20.)

## The one command

On a free machine, from the root of any checkout of this repository. The same command goes on after a stop.

```
git fetch origin claude/cheaper-safety-1 && { [ -d ~/own-plan-2 ] || git worktree add --detach ~/own-plan-2 af044e2a3f5e6c30e741b941620a4ae9be28461e; } && PART=formula bash ~/own-plan-2/docs/research/runs/council/own_plan/helper.sh
```

The others: `PART=amateur`, `PART=learned`, `PART=folk`, `PART=strong`, `PART=trick`, and last, if a machine is idle, `PART=live`. Two machines can share a part: `PART=formula FROM=0 TO=200` and `PART=formula FROM=200 TO=400`, or the attackers' 16 slots, `PART=trick FROM=0 TO=8` and `PART=trick FROM=8 TO=16`.

- It needs `big-tree` at `~/bots/big-tree/strategy.bps` (or `BIG_FILE=`) and checks its fingerprint. The card groups are taken from `~/search-road` if they are there, otherwise made anew (10 minutes). `strong` also needs the outside bot's small file, from there or made anew (about an hour).
- It has a checkout, a build and a folder of its own (`~/own-plan-2`, `~/own-plan-2-files`). If another count of hands runs on the machine, it waits. `NOWAIT=1` changes that: the results don't hang on the clock.
- It first plays two practice sessions, never counted, and holds them against the rows of the first machine (`known/`). It says how many are the same and nothing about who won.
- At the end the rows are packed unread in `docs/research/runs/council/own_plan/rows/PART/` of the checkout where the command was given. **Commit that folder on your own branch, first line "FIFTH PLAN, PART: played".**

**Most useful first:** `trick`, `formula`, `amateur`, then `folk`, `learned`, `strong`, and `live` last.

## The rule, written before any counted hand

**"The fifth plan" in this rule is the one before the flop only.** Why that one: the finding that started this is about hands folded before the flop, and in practice the bets after the flop that the other form drops had won (above). Practice speaks for neither of the two as a whole, so it gave no reason to choose the other. `read.py` works it out. Everything is opened once, together, in this order (but for the look below). ± is one standard error.

1. **The price, by equal safety** (`read.py price`). It is the rule of `../planner/EQUAL_SAFETY.md`: the fifth plan gets the lowest of 0.06, 0.09 and 0.13 at which the attacker who knows everything can't be shown to win more than from today's bot at 0.06. In figures: the upper 95% bound of his best plan over 300 hands isn't higher than today's bot's, both from this very part. **If it is higher even at 0.13, the fifth plan stops here.**
2. **At the weak tables** (`read.py rule FOLDER PRICE`): the fifth plan at that price less today's bot, priced, the plain mean of the four tables, is at least 2.5 errors above zero, and at none of the four 2.5 errors below.
3. **Among strong players:** the same difference, less two errors, is above -1 bb/100 at the copies and at the outside bot, priced and in chips.

| Answer | What follows |
| --- | --- |
| All three hold | It goes on the list for the next exam, as `big-tree` with the council that has the fifth plan before the flop, at that price. The exam judges |
| 2 fails | It stops, with this fact: the picture of ourselves was wrong, but putting it right wins nothing we can see |
| 1 or 3 fails | It stops |
| The form on every street does better than the judged one, however clearly | It isn't chosen here. It would need a plan and fresh cards of its own |

**A look that can only stop it** (the manager's, added on 26 December at 08:05 UTC, before any counted hand). When `trick`, `formula` and `amateur` are in, those three are opened once: first the price (point 1), then `read.py look FOLDER PRICE`. If the fifth plan at that price less today's bot, priced, the mean of `formula` and `amateur`, is

- below 0, or
- below +0.2 with an error under 0.3,

then the other tables aren't played and the fifth plan is parked with this page. Otherwise everything goes on, and the look says nothing about passing: points 2 and 3 stay as they are and are read once, on all tables. What it may cost: with an error of about 0.26, a true gain of 0.5 is stopped about 1 time in 8, one of 0.7 about 1 time in 40.

**The attackers' part, `trick`.** It is the council's usual one (`../room_safety/`, `../planner/`):

- Somebody acts weak among five of today's councils until at least three of them are open (40 sessions). The notes are written down.
- Then two attackers who read every seat (`trap6`, `fcpa6`) strike at five councils with those notes, 16 sessions of 300 deals, today's council and the judged form on the same notes and deals; and at five plain files.
- 400 sessions say what it costs the attacker to fill the accounts on purpose. From both together comes his best plan at every price, on paper.
- `live` plays that attacker against five live councils that remember (today's, the judged form at 0.06 and at 0.13). Its error is wide (about 4 at 40 sessions), so it decides nothing.

**A known weakness of point 1:** the bounds are wide, because 16 sessions tell a strike only to about 0.07 blinds a hand. So "as safe" means "not shown to be less safe, with errors of the same size". And if both are truly equally safe, it is chance whether the price comes out at 0.06 or 0.09. `read.py price` also prints the strikes side by side on the same deals, which is much sharper. If the fifth plan loses clearly more there (2.5 errors, either attacker) and point 1 still says 0.06, that stands in the first lines of the page, and 0.06 is out: the price is the next one that is safe.

## What each choice may cost (safeguard 1)

| Choice | What it may cost | How it is seen |
| --- | --- | --- |
| The best of five instead of four | A little more luck in the choice, on both sides of every comparison | The tables themselves |
| We are in the picture with our file alone, not with our file and the council | Our real bot plays on better than that against weak players, so the picture is still a little too dark | Not measured here |
| All kinds must still agree, less one error | Many of the hands may stay folded: with our file the models said only +1.4 for them | `read.py where` shows what changes before the flop |
| After the flop the picture of ourselves stays the simple one | What the form on every street would win there | Its rows stand beside the judged ones, `read.py where` and `bets` |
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

**A gate that asks less of such a raise, in two lines (not built, not tested):** for a raise with a good hand in place of a call, after the flop, the plain average of the kinds decides, still one error off; every other move as today. By these rows it could bring up to 2.3 ± 0.4 bb/100, before the price for safety, which has to be measured anew: when the average decided about *all* moves, the safe price rose from 0.06 to 0.15.

## Left to do

- `cargo test` without `--release` stops at a debug check in `engine/crates/folknet/src/spot.rs:172`: 35 numbers are written where 40 are expected. Five inputs are always 0, and the trained nets know them so. Harmless, and the repository's checks run with `--release`. Left as it is on purpose; found on the way.

## Seeds

Block 1,319,681 to 1,319,710, "council-own-plan", in `../../../seeds.json`: the tables' cards 1,319,681 to 686, `gut` held 687, acting weak 688, the strikes 689, the ways of paying 690, the live sessions 691, practice and speed 1,319,709 and 1,319,710, the rest held. Who acts weak acts like 1,316,627, as in every such part.
