# Does leaning also beat a strong player who thinks?

**Read once, 1 January 2027, 04:48 UTC ([FREE.md](FREE.md)): YES, but hardly.** Way a wins +0.26 ± 0.05 bb/100 more than today's thinking from the strong player who thinks, a sixth of its +1.67 ± 0.12 from those who play from a file. Without the brake it wins nothing more from him (-0.03 ± 0.09 at half the trust, -0.31 ± 0.12 at three quarters).

**Changed on 1 January 2027 at 02:30 UTC, before any of its hands was played:** 40,000 hands instead of 20,000, and the ways are those of [FREE.md](FREE.md), part 2 (a as below; no brake at 0.5, 0.65 and 0.75) instead of g, h and i. The rule for way a is the one below. [`real_strong/LEANING.md`](../real_strong/LEANING.md) says why this table matters most: real strong players move more like somebody who thinks than like a book.

**Plan, 1 January 2027, committed before the first counted hand** (test E5 of the review of 31 December, `../review_2026_12_31/REPORT.md`). $0, free machines. It adopts nothing.

**Like you're five.** Our new trick wins from strong players by guessing that they play a bit like our books. Until now almost all of them just read from a book and never stopped to think. A really strong player thinks. Does the trick still win from him?

**What is played.** Real rivers as in [BRAKE.md](BRAKE.md) and [INSIDE.md](INSIDE.md): our best bot's file with its mend, and around it five of the stranger `second`, who now works out every river before he moves, with our own thinking and without our brake (`over:streets=river&stop=0.004&iters=1000/1000/1000&blind=0.2@...`). His cards are sorted otherwise than ours, and he doesn't know ours. The table `thinks` of `brake.sh`, 20,000 hands, seed 1,322,924 (practice: 1,322,960).

| Way | |
| --- | --- |
| today | today's thinking |
| a | lean 0.5 on our own file and the four advisers: the river of the pieces' exam |
| g, h | the same with the brake inside (INSIDE.md), for all moves, for bets and raises alone |
| i | today's thinking with the brake inside |

**The rule.** W is what way a wins more than today's thinking from the one who really sits there, e its error. **Yes** if W is over 2e. Otherwise **no**, and then every page that gives leaning's gain has to say "against bots that don't think". No more hands after that. The other ways are shown and decide nothing.

**What I expect (the manager):** less than from the `second` that doesn't think (+1.12 ± 0.15 on other hands, `../strong_map/OWN_LEAN.md`), but ahead: +0.3 to +1, with an error of about 0.15.

**Beside it, known already:** in whole evenings against five of our own bot that thinks, the panel was +0.95 ± 0.37 ahead (`../strong_map/panel/RESULTS.md`).

**Who plays what.** Four blocks of 5,000 hands in the queue after tonight's exam (`../queue/jobs.txt`), about 1 hour each on 4 cores. Read once, when all four are there: `brake_read.py DIR thinks`.
