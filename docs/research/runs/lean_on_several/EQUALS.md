# Choosing among equals

**Plan and rule, 1 January 2027, 07:46 UTC, before a single hand was played with it.** $0. It changes no bot: the word is off unless a name has it.

**Where it stands since 11:13 UTC, 1 January 2027: OUT on the river, in every form** ([KNOWN.md](KNOWN.md#what-came-out-on-the-river)). Somebody who knows our play by heart wins 63.33 ± 4.10 bb/100 more there from half the trust with this choice than from today's bot; the limit was 5. So `equals` and `equals-inside` go into no exam as they stand, and their whole evenings are called off: 15 of 25 packs of the first and all twenty of the second were never played. Ten packs of `equals` were; they can't let it in any more and are looked at only after [MORE_TRUST.md](MORE_TRUST.md)'s evenings are read, because they stand on the same cards. What this page says below about "next to nothing" that can be lost was wrong for somebody who knows the rule. The flop and the turn are asked next (KNOWN.md); a choice on one of them alone would need a plan of its own. Point 2 (the turn's rows) and point 3 (before the flop, where REAL.md's rule asks the one who knows it) stay as they are.

**Like you're five.** Our bot thinks, and often it ends up with two or three moves that are equally good to it, so it rolls dice: bet six times in ten, check four times. Against somebody who never makes a mistake it makes no difference which of them comes. But nobody is like that. Our five books say which of the two wins more from players who learned as they did. So we let the books choose, **but only among the moves that the bot itself finds good already**. If the books are wrong about somebody, we have lost next to nothing: we still played one of our own good moves.

## Where it comes from

[FLOP.md](FLOP.md) was read at 07:09 UTC: the files' own move, played outright, wins +2.89 ± 0.23 bb/100 on the flop, and nobody knows what it costs against somebody who thinks. So its rows, and older ones, were looked at once more: how much of that is left if the move must also be one that the thinking makes itself? **All of these rows had been read before, and the question was made up while looking at them. So nothing below is a result. It is the reason for the plan.**

Real files, one move at a time, bb/100 over what is named, the outside bot's table, `second` and `small` alike. The move with the largest mean lead of our five files, if that is more than one error over nothing, never an all-in, and only if the mix beside it makes it at least so often with the hand:

| Least chance in our own mix | none | 0.05% | **1%** | 3% | 10% | 20% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Before the flop, over the file ([BEFORE.md](../strong_map/BEFORE.md), 2,000,000 hands a table) | +3.18 ± 0.14 | +2.93 ± 0.12 | +2.49 ± 0.11 | +2.38 ± 0.11 | +1.98 ± 0.09 | +1.73 ± 0.08 |
| Flop, over today's thinking (24,000 hands a table) | +3.51 ± 0.24 | +2.30 ± 0.17 | +1.85 ± 0.14 | +1.61 ± 0.12 | +1.21 ± 0.10 | +0.92 ± 0.09 |
| Flop, over form b (half the trust, no brake) | +2.74 ± 0.22 | +2.81 ± 0.20 | **+2.14 ± 0.16** | +1.83 ± 0.14 | +1.39 ± 0.10 | +0.97 ± 0.08 |
| River, over today's thinking ([OWN_LEAN.md](../strong_map/OWN_LEAN.md), 240,000 hands a table) | +3.90 ± 0.24 | +3.37 ± 0.17 | +3.10 ± 0.16 | +2.92 ± 0.15 | +2.50 ± 0.13 | +2.09 ± 0.12 |
| River, over half the trust with the old brake | +2.63 ± 0.23 | +2.15 ± 0.15 | **+2.05 ± 0.14** | +1.84 ± 0.13 | +1.57 ± 0.12 | +1.42 ± 0.10 |

- At 1% the three tables say the same: flop over b +2.0, +2.3, +2.2; river over half the trust +1.7, +1.8, +2.7.
- It comes on top of the leaning. On the river half the trust wins +1.50 in these rows, and with the books choosing among its moves +3.55.
- Worked out as the bot will do it (the lead over b's own mix, not over today's, for which the rows were written) the flop's figure over b is +2.54 ± 0.17 at 1% (+2.27, +2.50, +2.86), as much as the files' own move from half a blind on wins over b, +2.51 ± 0.23.
- On the flop two thirds of what the files win is in spots where nobody has bet: they bet more often than our thinking, and bigger (the pot, or one and a half).

**Why it should cost little where the books are wrong.** A solve mixes two moves only if they are worth the same to it. A move that has at least 1 in 100 of the average over all rounds was good to it for a good part of them. So against somebody who plays as well as the solve expects, and who doesn't know our rule, any of them is as good as the mix. That is theory. What it isn't:

- **free against somebody who knows the rule.** Whoever knows that our books choose knows which of our hands bet. How much he wins from it is measured below.
- **shown against somebody who thinks.** By the same theory it is about nothing there, neither won nor lost. The evenings' table `think` says so or doesn't.

**What flatters these figures:** every move was paid with our plain file playing on afterwards in our chair, not our thinking, and the files' leads are worked out the same way. On the river little comes after the move; before the flop a lot. Only whole evenings can say.

## The word

`adviser-among=0.01`, beside `adviser=`, `adviser-and=`, `adviser-form=mean` and `adviser-streets=flop+turn+river`: of the moves that the thinking (with its leaning) makes at least once in 100 with the hand, the one with the largest mean lead. Moves that it never makes aren't even played out, and where it is sure nobody is asked, so it is cheaper than asking about everything. From 0.01 on the solve goes on knowing our hand for the rest of the round. Before the flop, where nobody thinks, the file's own chance counts: `--among 0.03` in the program of [the book](../book/README.md), which makes a page with that rule.

## What is asked

1. **Whole evenings, the test that counts** ([`evenings/`](evenings/README.md), the arm `equals`): half the trust without the brake on all three streets, on the flop with `lean-ends=on` (FLOP.md's form b), and the books choosing among the thinking's moves from 1 in 100 on, on all three streets. Held straight against v (`half-free`), 80 evenings of 150 hands at each of the four strong tables, cards that nobody has used (1,323,641 to 644). D is what it wins more than v at the four together, e its error.
   - **Changed at 08:10 UTC, before a hand of it was read:** the first set of whole evenings was read at 08:06, and v may not take f's place ([there](evenings/README.md#what-came-out-of-the-first-set)). So f, the form of the refused exam, stays what everything is held against, and `equals` is held straight against **f** (`lean-half`), not v: what counts is whether the whole new form beats the one we have. `equals` itself stays as it is, without the brake. D is what it wins more than f; the lines below stay. One pack at `small` had begun against v; it isn't read.
   - **It goes on** into the next bot if D is over 0 by 2.5 errors and it is 2 errors behind at no table.
   - **It is dead** if D + 2e is under +0.5, or it is 2 errors behind at a table and still is after 80 evenings more there.
   - In between: 80 evenings more at all four, all read together with 2.7 errors, the last word.
   - The table `think`, somebody who thinks like us, is shown by itself whatever comes out, and gets 160 evenings: the two halves are read together as that one table.
2. **The turn, one move at a time:** nothing has been looked at there. [ENDS.md](ENDS.md)'s twelve blocks hold what it needs. Read with them, once: the books choosing among b's moves from 1% on, less b: yes if over 0 by 2.5 errors and nowhere 2 behind; the other chances are looks.
3. **Before the flop:** three more pages beside those of [REAL.md](../book/REAL.md), by its rule: `equal1`, `equal3` and `equal10`, for at least 1, 3 and 10 in 100 in the file.
4. **What somebody who knows everything wins from it on the river,** as [BRAKE.md](BRAKE.md) asked of the leaning (today's thinking +23.3 over the file's +13.0, half the trust without the brake 15.6 less than today's): before any exam. The kit's words are there (`SET=equal` in [brake.sh](brake.sh)); asked hand by hand, with a thousand play-outs for each file and move, it would take days, so the program has to learn to work the leads out for all hands at once first. It may not give him more than today's thinking does.
5. Then the weak kinds with the council in front, and the attacker of [ATTACKER.md](ATTACKER.md), with everything else that is in the next bot.

**What I expect (the manager):** D about +2.5 for the four tables together: about +4 at the three that play from a file and nothing at `think`. (Held against f: the same, +3 at most, because v was level with f at the four together.)

## The second form: the choice inside the solve

**Written 1 January 2027, 09:40 UTC, before a hand of it was played and before a pack of `equals` was opened.**

**Like you're five:** to choose between its good moves, the bot used to play every one of them a thousand times to the end for each of five books. That works, but it takes ages. Now it works the same question out with the tables that its thinking has anyway. No dice, and no more time.

**Why.** `equals` makes the bot think six to eight times as long (42 seconds where f needs 6, in the attacker's practice). The exam of 31 December took 645 core hours with a bot as quick as today's. A bot like `equals` couldn't sit one.

**What it does** (`lean-pick=0.01`; `engine/crates/search/src/lean.rs`, `flop.rs`, off unless named). When the leaning solve is through, its tree is looked at once more, with the other player surely one of our five books. With every hand, from the last decision of the round to the first, of the moves that the solve makes at least once in 100 (never all in) the one is made that is worth the most there, if it is worth more than the mix. That costs about one round of the solve's thousand and is the same for all our hands at once. In its test the choice is the best reply wherever every move may be chosen, and no single move and no mix is better at any place that was tried. What it doesn't know: how the hand is played after the round's end. There it takes what the thinking's own tables say, where the play-outs go on to the end of the hand.

**What it looked like, and this is no result either.** FLOP.md's rows once more, the same that `equals` was found in: 835 decisions of the outside bot's 24,000 hands, drawn by how much a choice there could change, over form b, one move at a time, bb/100:

| | The outside bot's table | Other moves in 100 hands |
| --- | ---: | ---: |
| `equals`: the play-outs' choice from 1 in 100 on | +2.45 ± 0.34 | 7.1 |
| inside the solve, he goes on from the flop's end as our file does | +1.26 ± 0.36 | 8.7 |
| inside the solve, he goes on as the book does that he is | **+1.48 ± 0.34** | 7.6 |

Where the play-outs choose, the choice inside the solve is the same in 76 of 100 (70 with the first ending). So it keeps about half to two thirds of what they find; the second ending is taken, because it is a little ahead and says the same of him as the choice itself, for a flop that takes half as long again. The other two tables weren't looked at. The ruler favours the play-outs: it pays every move with our plain file playing on behind it, which is exactly what they assume. Only whole evenings can judge.

**How it is asked:** the arm `equals-inside`, on the same cards and the same number of evenings as `equals`, held straight against f, by the same lines (point 1 above). If both may go on, this one does, unless `equals` is ahead of it by 2 errors on the same evenings. Two tries at 2.5 errors give luck two chances: at most 1.2 in 100 instead of 0.6; the exam decides after that.

**So it is also the form that the other questions are put to first:** the attacker ([ATTACKER.md](ATTACKER.md)) and whoever knows the rule ([KNOWN.md](KNOWN.md)). If `equals` goes on instead, they are asked about it then.

**What I expect:** D about +2 for the four tables together, half a blind less than `equals`, and the two no more than 2 errors apart.
