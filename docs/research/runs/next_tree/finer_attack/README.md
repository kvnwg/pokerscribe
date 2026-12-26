# Do finer cards make our file easier to attack? The plan ($0)

**Written on 26 December 2026 at 14:41 UTC, before anything here was trained.** It adopts nothing and stops nothing. The rule that chooses the cards stays the one of [`../../shared_tree/FINER_FIVE.md`](../../shared_tree/FINER_FIVE.md). This page puts one more figure beside its answer.

**Like you're five.** The bot sorts hands into drawers. With more drawers it tells hands apart better, but each drawer gets less practice. Somebody who knows our book looks for drawers with too little practice. Does he win more when there are more drawers?

**Why:** in the lab the attacker with ordinary bets (fcpa6) won **3 to 4 more** from the same tree with 60 card groups than with 36, on both machines and from both trees (`../longer/results/finer.txt`). `FINER_FIVE.md` says itself that no attacker plays there. The tree is bought once, and its cards may be chosen at 15:35 or 17:05 UTC.

**What is at stake is less than it sounds.** `big-tree` stood 1.2 under the fixed file (R+) in its exam. By the exam's own program (`../one_tree/chances.py`, a quarter of the lead lost) the file is stopped by fcpa6 in 0 of 100 cases if he wins 3 more than from R+, in 10 if he wins 5 more, and in 53 if he wins 7 more. **So finer cards may cost up to about 5 before the exam's answer is in danger.** Below that it is only a price that should be known.

## The test

- **The small tree and the real card tables of `FINER_FIVE.md`:** 200 groups on every street (`k200`), and `flop`, `flopturn`, `flopriver`, each trained for the same 20 million rounds. The tables have to have the same sums as there.
- **fcpa6 plays 200,000 deals against each file, the same deals for all.** Two sets of trainings (seeds 1,319,715 and 716, deals 1,319,717).
- **The order:** set 1 first, `k200` and `flop` before the other two. Then set 2. About 2 hours (estimated), one machine.

## How it is read

- **The figure:** what fcpa6 wins more from a row than from `k200`, bb/100 for one seat. Its error is the larger of the deals' and how far the two sets lie apart. **Set 1 alone doesn't show the luck of the trainings.**
- **It is an estimate, not a gate, so it may be looked at more than once:** when `flop` is there (about 15:30), when set 1 is through, and at the end.
- **What I say then:** 5 or more, by 2 errors: I advise against that row. Under 5: no objection, and the figure stands beside the row.

## What it can't see

- The tree is small and well practised for its size, `five` isn't. The lab's 3 to 4 came from trainings by the clock, where more groups meant fewer rounds for each. At full size the groups on the turn and the river get what they get today, and those on the flop a fifth of it.
- One attacker, one kind. wide-T has much more room in the exam (20) and isn't played.
