# Foreign sizes at weak tables: why does B, who knows more sizes, win less from weak players? ($0)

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
