# The fifth plan: when the council tries out a move, we may play on by our own file

**The answer: not played yet.** This page is the plan, written on 26 December 2026 before any counted hand. $0, offline, our own programs only. It adopts nothing, changes no gate, and no bot plays otherwise unless its name asks for it (`plans=file`).

## Like you're five

Before our bot leaves its book, a council of helpers imagines how the hand would go on. In that picture the others play like weak players. But we ourselves play like a very simple robot in it, not like us. So the council thinks "this hand loses", although we would win with it. Now we put ourselves into the picture: beside the four simple robots there is a fifth one, and that is our own book. The council takes the best of the five.

Two questions: do we win more that way? And can somebody who knows all this fool us more easily?

## Why

`../../week_bot/why/README.md` (on `claude/week-bot-1`, 26 December): our council folds hands before the flop with which another bot, and our own bot too, wins 13.8 ± 3.1 bb/100 at the `formula` table (nothing at `amateur`). The council thinks that they lose 7.6. With our own file playing on, the same models say +1.4.

## What is built

| | |
| --- | --- |
| The word | `plans=file` in a council's name, for a fixed council (`salt=N`). Without it, or with `plans=simple`, the four plans as always |
| What it does | Every move that is tried, the file's own too, may be followed by any of **five** ways to play on: the four simple ones (`PLANS` in `engine/crates/council/src/playout.rs`) and our own file, before the flop and after it |
| What stays | Everything else: the models, the cards dealt, the gate, the account, "all kinds must agree, less one error" |
| Where | `BY_FILE` in `deals.rs` and `fixed.rs`, `Trial::by_file` in `agent.rs` |

**How the best of five is chosen, exactly as it was for four.** All plans play 24 deals, the best two play 72 more, and the better one over all 96 counts. (The page that asked for this measured it in another way: chosen on one half of the deals, counted on the other. The council has never done that. I kept the council's way, so that the fifth plan is the only thing that is new. Choosing among five flatters a move a little more than choosing among four. But it flatters the file's own move just as much, and that is what every move is held against.)

**Tests** (`engine/crates/council/src/deals.rs` and `tests/own_plan.rs`): a hand played out by the file ends as when it is played alone, move by move; the four other plans end as they did without it; the word is off by default; it changes moves before the flop and after it; an attacker who asks with every hand at once meets the same council as the one at the table.

**What a decision costs,** in milliseconds, `big-tree` at `formula`, on a busy machine:

| | Middle | 95% | 99% | Slowest |
| --- | --- | --- | --- | --- |
| Today's council | 1.3 | 5.4 | 7.4 | 14 |
| With the fifth plan | 1.9 | 6.9 | 10.7 | 14 |

An attacker who reads the council needs about 1.5 times as long. For that the file now looks up its place in the tree once for all hands (`probs_of_each` in `blueprint/src/table_play.rs`), with the same answers.

**Practice** (cards 1,319,710, never counted; 40 sessions at `formula`, 12 at each of the others). The fifth plan less today's council, priced, bb/100:

| | `formula` | `amateur` | `learned` | `folk` | Mean |
| --- | --- | --- | --- | --- | --- |
| At 0.06 | -0.8 ± 3.1 | +3.8 ± 3.2 | -2.8 ± 4.6 | -6.3 ± 6.6 | **-1.5 ± 2.3** |
| At 0.09 | -3.1 ± 2.9 | +3.7 ± 3.2 | -6.8 ± 6.3 | -15.1 ± 5.4 | -5.3 ± 2.3 |
| At 0.13 | -5.0 ± 3.3 | +3.9 ± 3.8 | -9.6 ± 6.1 | -15.2 ± 5.4 | -6.5 ± 2.4 |

- **It shows no gain yet**, and it is far too small to show a loss at 0.06. The dearer prices look worse.
- **The fifth plan does two things, not one.** Before the flop it plays more of the hands that the file folds (12 sessions a table: 50 instead of 27 at `formula`, 66 instead of 42 at `amateur`, 23 instead of 17 at `folk`, 45 instead of 40 at `learned`). That was the wish. But after the flop it bets much less often where the file checks (317 instead of 543 times at the four tables). The file's own check looks better too, once we may play on well after it, so fewer bets are clearly better than it.
- What the first wins, the second may lose. `read.py where` shows them apart. A council with the fifth plan before the flop only isn't built: the task asked for both.

## Who plays

`big-tree` (small form, sha256 `05a2ae68...`, all numbers the same) with its 200 card groups and the bot's own reading (`read=never-all-in+near-all-in&map=1`) sits under every council.

| | Name |
| --- | --- |
| **Today's best bot** | `salt=1&home=seat&pays=0.06&credit=7.5` |
| **The fifth plan at 0.06** | the same with `&plans=file` |
| The fifth plan at 0.09 and at 0.13 | the same, dearer. Only one of the three prices is judged: the one that the attackers' part chooses |

All sit in the same seat on the same cards. The kind of model that a table is made from sits out in every council, as always: G at `formula`, R at `amateur`, T and D at `learned`.

| Part | Table | Cards | Sessions of 300 hands | On a free machine with 4 cores |
| --- | --- | --- | --- | --- |
| `formula`, `amateur`, `learned` | the exam's weak kinds, players 1,316,671 (tuning), sessions 2,000 to 2,799 | 1,319,681, 682, 683 | 800 each | about 2 hours each |
| `folk` | the folk's open people, 1,317,849, sessions 2,000 to 2,799 | 1,319,684 | 800 | about 2.5 hours |
| `strong` | five copies of `big-tree`, and five of the outside bot | 1,319,685, 686 | 400 each | about 2 hours |
| `trick` | the attackers, below | 1,319,688 to 690 | | about 3 hours |
| `live` | explains only | 1,319,691 | 40 a council | not timed |

No sealed people, no held-out table, no judging seed. The blind kind `gut` isn't in it, because nobody asked for it; its seed 1,319,687 is held.

**Priced and in chips.** Every move that isn't the file's is played out 60 times against the very players at the table; that is the figure that counts, because it has much less luck in it. The chips really won stand beside it.

**Why 800:** in practice the difference between the two councils jumped by about 20 bb/100 from session to session. So 800 sessions give an error of about 0.7 a table, and 0.4 for the mean of the four.

## The one command

On a free machine, from the root of any checkout of this repository. The same command goes on after a stop.

```
git fetch origin claude/cheaper-safety-1 && { [ -d ~/own-plan ] || git worktree add --detach ~/own-plan e7702e98754854cec1c37e88db4ad99b2820f04f; } && PART=formula bash ~/own-plan/docs/research/runs/council/own_plan/helper.sh
```

The others: `PART=amateur`, `PART=learned`, `PART=folk`, `PART=strong`, `PART=trick`, and last, if a machine is idle, `PART=live`. A weak table can be shared: `PART=formula FROM=0 TO=400` and `PART=formula FROM=400 TO=800`.

- It needs `big-tree` at `~/bots/big-tree/strategy.bps` (or `BIG_FILE=`) and checks its fingerprint. The card groups are taken from `~/search-road` if they are there, otherwise made anew (10 minutes). `strong` also needs the outside bot's small file, from there or made anew (about an hour).
- It has a checkout, a build and a folder of its own (`~/own-plan`, `~/own-plan-files`). If another count of hands runs on the machine, it waits. `NOWAIT=1` changes that: the results don't hang on the clock.
- It first plays two practice sessions, never counted, and holds them against the rows of the first machine (`known/`). It says how many are the same and nothing about who won.
- At the end the rows are packed unread in `docs/research/runs/council/own_plan/rows/PART/` of the checkout where the command was given. **Commit that folder on your own branch, first line "FIFTH PLAN, PART: played".**

**Most useful first:** `trick`, `formula`, `amateur`, `folk`, `learned`, `strong`, `live`.

## The rule, written before any counted hand

`read.py` works it out. Everything is opened once, together, in this order. ± is one standard error.

1. **The price, by equal safety** (`read.py price`). It is the rule of `../planner/EQUAL_SAFETY.md`: the fifth plan gets the lowest of 0.06, 0.09 and 0.13 at which the attacker who knows everything can't be shown to win more than from today's bot at 0.06. In figures: the upper 95% bound of his best plan over 300 hands isn't higher than today's bot's, both from this very part. **If it is higher even at 0.13, the fifth plan stops here.**
2. **At the weak tables** (`read.py rule FOLDER PRICE`): the fifth plan at that price less today's bot, priced, the plain mean of the four tables, is at least 2.5 errors above zero, and at none of the four 2.5 errors below.
3. **Among strong players:** the same difference, less two errors, is above -1 bb/100 at the copies and at the outside bot, priced and in chips.

| Answer | What follows |
| --- | --- |
| All three hold | It goes on the list for the next exam, as `big-tree` with the council that has the fifth plan, at that price. The exam judges |
| 2 fails | It stops, with this fact: the picture of ourselves was wrong, but putting it right wins nothing we can see |
| 1 or 3 fails | It stops |

**The attackers' part, `trick`.** It is the council's usual one (`../room_safety/`, `../planner/`):

- Somebody acts weak among five of today's councils until at least three of them are open (40 sessions). The notes are written down.
- Then two attackers who read every seat (`trap6`, `fcpa6`) strike at five councils with those notes, 16 sessions of 300 deals, today's council and the fifth plan on the same notes and deals; and at five plain files.
- 400 sessions say what it costs the attacker to fill the accounts on purpose. From both together comes his best plan at every price, on paper.
- `live` plays that attacker against five live councils that remember (today's, the fifth plan at 0.06 and at 0.13). Its error is wide (about 4 at 40 sessions), so it decides nothing.

**A known weakness of point 1:** the bounds are wide, because 16 sessions tell a strike only to about 0.07 blinds a hand. So "as safe" means "not shown to be less safe, with errors of the same size". `read.py price` also prints the strikes side by side on the same deals, which is much sharper. If the fifth plan loses clearly more there (2.5 errors, either attacker) and point 1 still says 0.06, that stands in the first lines of the page, and 0.06 is out: the price is the next one that is safe.

## What each choice may cost (safeguard 1)

| Choice | What it may cost | How it is seen |
| --- | --- | --- |
| The best of five instead of four | A little more luck in the choice, on both sides of every comparison | The tables themselves |
| We are in the picture with our file alone, not with our file and the council | Our real bot plays on better than that against weak players, so the picture is still a little too dark | Not measured here |
| All kinds must still agree, less one error | Many of the hands may stay folded: with our file the models said only +1.4 for them | `read.py where` shows what changes before the flop |
| Three prices, not every cent | Up to 3 or 4 cents too dear, at weak tables about 0.4 bb/100 a cent | The table prints all three |
| Two attackers in `trick` | Another one may find more | The exam's own attackers, if it gets that far |

## What it can't say

- Made-up weak players and the folk's people, not real ones at a table. No rake.
- How much of what is left is wrong about the others' hands and how much about how they play on.

## Seeds

Block 1,319,681 to 1,319,710, "council-own-plan", in `../../../seeds.json`: the tables' cards 1,319,681 to 686, `gut` held 687, acting weak 688, the strikes 689, the ways of paying 690, the live sessions 691, practice and speed 1,319,709 and 1,319,710, the rest held. Who acts weak acts like 1,316,627, as in every such part.
