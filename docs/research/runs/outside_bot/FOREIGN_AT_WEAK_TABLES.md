# Foreign sizes at weak tables: why does B, who knows more sizes, win less from weak players? ($0)

## The answer (25 December 2026, 15:45 UTC)

**In one sentence:** yes, misreading pays against weak players, but only the misreading of **large first raises** before the flop; a next tree that learns the open to 2 big blinds and the re-raise of 1.25 pots gives nothing away.

**For a five-year-old:** weak players shout when they have nothing. Our robot is a bit deaf, so it isn't scared and wins.

What it brings B to know a kind of raise by others before the flop, instead of hearing it as our tree does. Everything else is the same file. bb/100, ± one error:

| B knows | Among five of B | At the exam's three weak kinds | formula | amateur | learned | The folk |
| --- | --- | --- | --- | --- | --- | --- |
| **Small opens** (to 2 big blinds) | **+0.63 ± 0.18** | **+0.18 ± 0.03** | +0.35 | +0.04 | +0.15 | -0.37 ± 0.35 |
| **Large opens** (to 3.5 and 6) | +0.09 ± 0.03 | **-1.38 ± 0.09** | -2.41 | -0.68 | -1.04 | -1.60 ± 0.54 |
| **Re-raises** (1.25 pots) | **+0.79 ± 0.17** | -0.05 ± 0.03 | 0 | 0 | -0.16 | +0.51 ± 0.24 |
| All of them, three times on fresh cards (the third without re-raises) | +1.55, +1.67, +0.72 | **-1.24, -1.36, -1.20** (each ± 0.10) | | | | +0.54, -0.03, -1.97 (each ± 0.7) |

**The three reasons of the plan:**

1. **Holes in B's file: no.** Where B has nothing stored, its own simple rule does better than our file: letting ours answer there costs 0.75 ± 0.04 at weak tables.
2. **Sizes that B doesn't know either: no clear part.** The loss is shared by sizes B has (-0.14 ± 0.09) and sizes it hasn't (-0.18 ± 0.13).
3. **Misreading pays: yes.** It explains about 1.2 of the 2.64 that B is behind `big-tree` at weak tables. That difference is between two readings of B's own file, so it doesn't depend on our file. The rest is B being the poorer file there.

**By street and size** (`foreign` minus the lab file, at the weak kinds):

| First foreign raise | Smaller than our smallest | Between two of ours | Larger than our largest | Together |
| --- | --- | --- | --- | --- |
| Before the flop | **+0.51 ± 0.06** | none | **-0.99 ± 0.12** | -0.48 ± 0.14 |
| On the flop | +0.07 ± 0.03 | +0.09 ± 0.04 | -0.15 ± 0.05 | +0.01 ± 0.07 |
| Later | +0.20 ± 0.03 | -0.06 ± 0.03 | 0.00 ± 0.02 | +0.15 ± 0.05 |

**What happens there.** Facing a large raise before the flop, our file folds 73 to 79% and calls 15 to 20%. B folds 81 to 86% and calls 8 to 12%. Both raise equally often. Folding more is right against somebody who raises large with good hands only. Weak players raise large with too many hands, so calling wins.

**What it means for the next tree:**

| Size to know | Say of this measurement |
| --- | --- |
| Re-raise to 1.25 pots | **Take it.** It pays among strong files and costs nothing we can see at weak tables |
| Open to 2 big blinds | **Take it.** It pays at both |
| Opens to 3.5 or 6 | **Not for free.** Knowing them costs about 1.4 at weak tables |
| More sizes on the flop | Not shown to cost: 0.01 ± 0.07 there in all |

**Limits:**

- **The +0.09 for large opens isn't the price of leaving them out.** At most one of B's opens in eight is a large one, so five of B can hardly show it. An attacker who opens large can: an old tree with opens to 2 and 5 lost 69.3 ± 6.8 less to one (`WHERE.md`). So leaving them out is a choice, not a free gain. The other way is a file that knows them and a council that calls more against weak players.
- **"Costs nothing" for re-raises is partly "hardly ever comes".** Formula and amateur players never make one that the two readings hear differently.
- **It is B's knowledge, not a tree of ours.** A new tree spreads its training over more places, and that cost isn't in here. Its own bets change too.
- **The folk** agree on large opens (3 errors) in the only run that shows them apart. In the first two runs knowing everything cost nothing we can see among them. Their errors are large.
- In the lab `foreign` itself lost only 0.32 ± 0.16 (`big-tree`: 2.14 ± 0.16). So the table by street and size is the lab's. The first table doesn't need our file.
- The second and third part were added after reading the one before, each written down and pushed before its fresh cards were played. Nothing is adopted.

Readings: `foreign_weak/results/`. Programs: `foreign_weak/`, `engine/crates/folk/examples/borrow_weak.rs`, `Walk::blunt`.

# The plan

Written on 25 December 2026, 14:10 UTC, before anything was built or played. The question is the manager's.

**What needs a reason** (`WHERE.md`; `big-tree`, on the rented machine). Our file plays, and B answers only after somebody bet a size that our menu doesn't have (`foreign`). Among strong files that gains a little. At the exam's three weak kinds it **loses 2.14 ± 0.16**.
B always loses 2.64 ± 0.18 there. So nearly all of B's shortfall at weak tables sits behind foreign sizes. If knowing sizes costs money against weak players, the next tree, which will know more of them, could pay for its gain there.

## Three possible reasons

| | Reason | What it would mean for a tree of ours with more sizes |
| --- | --- | --- |
| 1 | **Holes in B's file.** Weak players take B to places where it has nothing stored, and there it plays a crude rule | Nothing. Our files have few such holes, and it is B's own weakness |
| 2 | **B doesn't know those sizes either.** Weak players bet other sizes than B's | Little: the loss isn't the price of knowing them |
| 3 | **Misreading pays against weak players.** Taking their bet for another one makes us fold, call or raise in a way that happens to punish them | **Danger: the next tree would give that up** |

## The tests

All with the lab file of `WHERE.md` (60 card groups) and B's file, one seat among five weak players, everybody on the same cards. 40,000 tables of 300 hands for each of the exam's three kinds, 4,000 of the folk's open people.

1. **Where the loss sits.** Every hand belongs to the first foreign raise that our seat meets in it, and B plays on from there. So the hands fall into separate piles, and **the piles add up to `foreign` exactly** (not among the folk: they remember their last hands, so one changed hand changes later ones; seen in practice, before the counted run). The piles: the street of that raise (before the flop, flop, later),
   its size (smaller than our smallest, between two of ours, larger than our largest, all in not counted) and whether B's own menu has it.
2. **Holes:** `foreign~stored`: B answers only where its file has something stored, and ours elsewhere. What `foreign~stored` wins more than `foreign` is what the holes cost.
3. **Knowing against misreading, with everything else the same:** B against **`B~blunt`: the same file, but it reads the first and second raise before the flop as we would.** It knows only one size there: of its own sizes the one nearest to ours (an open to 2.5 big blinds,
   3 from the small blind, 1.5 more a limper; a re-raise to three times the raise), and all in. Only the reading of other people's raises changes. Those raises make three quarters of the cost among strong files. The same pair also plays among five of B, where knowing must pay, else the test measures nothing.

Beside them: how often ours and B fold, call and raise right after such a raise, by pile.

## How it is read (fixed now)

- The figure is the mean of the exam's three kinds. The folk stand beside it. "Clear" is over 2.5 errors.
- **Test 3 answers the question.** `B~blunt` clearly better than B at weak tables: misreading pays there, and the page says how much. Clearly worse: knowing pays there too. Neither: the page says what the most is that knowing can cost, with two errors.
- **Tests 1 and 2 say why `foreign` loses.** If the holes are clearly over 0, that part has nothing to do with sizes. If piles that B doesn't know hold most of the loss, neither.
- **What it can't show.** It is B's file that knows or misreads, not a tree of ours. The lab file is much weaker than `big-tree`: here `foreign` lost only 0.23 ± 0.51 at weak tables before. If the loss doesn't show here at all, test 1 has little to split. Tests 2 and 3 don't need our file to be strong.
- Nothing is chosen or adopted.

## The second part: opens or re-raises? (written at 15:12 UTC, after the first reading and before any of it was played)

The first reading says that knowing costs B 1.24 ± 0.10 at weak tables. The next tree can take the open to 2 big blinds, or the re-raise of 1.25 pots, or both. So it matters **which** knowledge costs.

- `B~blunt-opens` misreads only the first raise before the flop, `B~blunt-reraises` only the second one. Both together are `B~blunt`.
- What knowing one of them costs is read twice, against B and as the last step against `B~blunt`, and averaged. The two averages add up to the whole.
- Five versions (ours, B and the three) on **fresh cards**: 40,000 tables a kind, 4,000 of the folk, and 1,000,000 deals among five of B. So it repeats test 3 as well. The people are the same as before.
- It explains a figure and chooses nothing. The size of our own next raises isn't in it: only the reading of other people's.

## The third and last part: small opens or large ones? (written at 15:30 UTC, after the second reading and before any of it was played)

The second reading says that all of the cost is in knowing first raises. The next tree's candidate is a small one, the open to 2 big blinds. But weak players mostly open larger than 2.5.

- `B~blunt-small` misreads only opens smaller than ours (to 2 it hears 2.5), `B~blunt-large` only larger ones (to 3.5 or 6 it hears 2.5). Both together are `B~blunt-opens`.
- Read as in the second part: as the last step, alone, and the average of the two. Fresh cards again, the same numbers of hands.
- **For the tree:** if knowing small opens doesn't clearly cost at weak tables, an open to 2 can go in for that part. If it does, the page says so.
- After this no further cut is made. Every new cut of the same thing would find something by luck sooner or later.

## Seeds

Cards 1,318,179 (the exam's kinds), 1,318,180 (the folk) and 1,318,181 (among five of B); the second part 1,318,182 to 1,318,184 and the third 1,318,185 to 1,318,187 in the same order. Players: tuning seed 1,316,700 and the folk's open 1,317,851, as in `WHERE.md`. Practice 1,318,224.

**A mistake:** the run script counts on from its first seed, and nothing stopped it at the end of our range. Two practice runs dealt cards from 1,318,226 to 1,318,229, which belong to small-own-file: 4,000 deals among five of B (1,318,226, 1,318,229), 400 tables a weak kind (1,318,227) and 100 of the folk (1,318,228), with the lab file and B only. Nothing was chosen by them and none of it is counted. The script now refuses a seed whose nine don't fit into our range. No sealed people, no judging seed.
