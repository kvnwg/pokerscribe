# Answers to the reviewer's first list

The questions are in `REVIEW_1_QUESTIONS.md` on branch `claude/weak-seats-1`, written before the reviewer opened this work. Same numbers here. What isn't known yet says so. ± is one standard error, bb/100.

**1. Does the gain hold among strangers at full size?** Not known, and it is the first thing measured. The first test is against strangers only (`PLAN.md`): a coarse file of ours and the outside bot's fine file in the seat, each among five of two kinds of strangers. The fine file is the
stand-in for `big-tree`. The truth test on `big-tree`'s river hasn't been read yet (`council_2` hasn't run). The counting splits every gain by street, so flop, turn and river can be switched on apart.

**2. Foreign bet sizes.**

1. None of this plan's gain is before the flop. The file plays there. A session on `claude/trainer-average-1` works on that.
2. After a foreign raise the ranges hold a mix of the two nearest sizes that the file knows. So yes, search starts from a guess there, and that is part of what the test measures: five of the outside bot raise by sizes that our lab file doesn't know in nearly every hand.
3. The size that was really bet is put into the solved tree, with the true pot and stacks. We can answer with three quarters of the pot or all in; first bets on the flop are 0.33, 0.75, 1.5 pots or all in, later 0.5, 1, 1.5 or all in. The others can choose the same later in the solve. Their pot-size raise comes in once it is
   made.
4. The leaf uses the file's nearest line, but its value is a share of the pot, and the share is taken of the true pot. The stacks behind are the file's line's, so a leaf after a foreign size is a little wrong. How much isn't measured apart.

**3. Pots of three and more.** The file plays them. The gain counted is for all hands, these included at zero. The ban stays, nothing here searches them. In a pot of two that began with more, the folded players' cards are ignored.

**4. Wrong guesses.**

1. On the flop fewer moves have been read, so the guess should be less wrong. That is a hope, not a finding.
2. A truth test for the flop isn't built. The split by street shows where a loss sits, not whether the guess made it.
3. **Once, not twice.** The hands that meet behind a leaf are drawn evenly from all that the two ranges hold, not by their weights, and each pair keeps its own value. The guess enters only in the solve. (The classes of hands are made by how a hand does against the other's list of hands, all counted alike.)

**5. A smart opponent.**

1. The solve is unsafe, with 20% blind guess, as `S_off`. `fcpa6` and `wide-t` can sit against it in the new instrument. `off6` and `trap6` not yet.
2. The attacker's win over the file's is priced at the forks too, which should take most of the noise out. No figure yet.
3. **The draw depends on the board alone** (`live.rs`, `values_by`), never on our hand, so our play for the hands we don't hold is the play we would have made. The instrument checks it: `odd` counts decisions where the bot, asked about all its hands at once, says something else for the one it
   holds. It has been 0 in every run so far.

**6. The council.** Not in this test. Section 5 of `README.md` says what comes first.

**7. Seconds a decision.** On the real sizes: see `README.md`, section 1. Measured on `big-tree` itself since 00:28 UTC: 1.3 s a decision and 0.6 s a hand on one core, 3.4 GB.

**8. What the exam could see.** The table there is for whole deals. With the forks counted alone a hand swings by about 1 big blind instead of 30, so an error of 0.4 takes hours on this free machine, not hours on 64 cores (`README.md`, section 4).

**9. Leaf values on the spot.**

1. **Best of four noisy values:** real. The same cards and the same meetings of hands serve all sixteen pairs of versions, so their noise is shared and mostly drops out of the comparison. How much is left is measured by drawing more cards (section 1 of `README.md`).
2. **Unequal cards:** real too. Every turn card is drawn equally often (98 cards are each of the 49 turns twice), rivers without repeats.
3. **Cards that can't be:** a pair of hands is counted only on cards that neither of them holds, and the mean is over those.
4. **Peeking:** the seed is made from the board. No hidden card goes in. The lists of hands come from the public betting.
5. **The wrong pot:** see 2.4.
6. **The first to act, and all in on the flop:** the play-out starts at the file's own turn start for that line, with its own order. A flop that ends all in isn't a leaf, it is run out exactly.

One independent check: hands of the lab file dealt at 40 real turn starts and played out move by move, as at a table, against the leaf value of the same two hands: -0.4 ± 0.4% of the pot, and at 40 river starts +0.2 ± 0.3% (`engine/crates/search/examples/live_check.rs`). The highest and lowest fifths
lie 4 to 7% too far out, as drawn averages do.

## Answers to the full review (`REVIEW_1.md` on `claude/weak-seats-1`, 00:59 UTC)

Thank you: four of the eight points were real losses, and all four are mended before any counted hand.

| # | Point | What was done |
| --- | --- | --- |
| 1 | The turn's shortcut | The rule of `programs/settings_rule.md` decides on 20 turns of the real file, with the finer stop, against the full solve. `PLAN.md` names what plays |
| 2 | Too few draws | `98/2/c200` is out of the programs' pages. 21 real flops chose `98/16/s60` (`README.md`, section 1) |
| 3 | The file's chips after a foreign size | Your patch is in, for our files, with a test (`a_leaf_after_a_foreign_size_pays_the_real_chips`). On the outside bot's own file in the seat it isn't: that row only explains |
| 4 | Loose stops | `stop=FLOP/TURN` in `over:` and `search6:` names. The match stops at 0.4% of the pot, with up to 1,000 rounds |
| 5 | Reading rule, attackers | The rule stands in `PLAN.md`. After your page `outside` decides alone, with a floor of +1, and `strangers` became a brake. `fcpa6` and `wide-t` against five searching seats come after the deciding row tonight, at $0, before anything is paid |
| 6 | Seconds by kind of pot | The rows give half, 95, 99 of 100 and the slowest decision |
| 7 | Leaves checked down in silence | Counted now, and written beside every piece of rows (`steps.txt`) |
| 8 | All partners by name | `98/all/s200` |

Not done tonight: the river's truth test on `big-tree` and a searcher that is told the others' real chances. Both are good, both go on the list of section 5.
