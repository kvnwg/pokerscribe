# The brake inside, in whole evenings

**Plan, 1 January 2027, committed before the first hand, and before [INSIDE.md](../INSIDE.md), [MORE_LEAN.md](../MORE_LEAN.md) and [ENDS.md](../ENDS.md) (added at 01:00 UTC) were read.** $0, free machines. It adopts nothing. **It starts only after a yes there, with the arms that those three let through.**

**Changed on 1 January 2027 at 02:30 UTC, before the first hand,** because [BRAKE.md](../BRAKE.md) found that the thinking needs no brake once it leans. The arms without a brake are new, and they play in the place of those with the brake inside: f always; of v, w, x and y the share that [FREE.md](../FREE.md) lets go on, and beside it the next smaller one; h, i or j if [ENDS.md](../ENDS.md) says yes to the round's end (`b less a` or `e less d`), with that share (for y: j). m, n, o, p, q, r, s and u play only if the brake inside wins in FREE.md or ENDS.md. The rule below is the same for all of them; "half the trust" in its third line means v and h too. Whoever isn't shown harmless at the weak kinds in FREE.md plays them with the council in front before an exam.

**And at 02:39 UTC, before the first hand: every arm is held straight against f,** in one chair and on the same hands, no longer each of them against the bot without leaning. That is calmer and costs an arm less; what f wins more than today's best bot is tonight's exam to say. Both have the council of tonight's exam (`deals=2&margin=0.7`). **w and x start at once,** right behind FREE.md's blocks and without waiting for its answer: BRAKE.md has let x go on already, and w is the next smaller share. Their rows stay unread until FREE.md is read. If FREE.md stops lower, v is played beside them, if it goes to 0.85, y; the arm with the round's end comes after ENDS.md. All are read together, once, by the rule below. So f isn't named among the arms, and the kit takes the three weak kinds too (`TABLES=formula,amateur,learned`: evenings of 300 hands, each move priced as in the exam, players from 1,316,691, the range for trying things out).

**And at 05:33 UTC, before any row was read:** [FREE.md](../FREE.md) stopped at half the trust. So v plays too, held against f as all arms are, and by the rule only v can take f's place. w and x were on their way before that answer came; they are read together with v, as looks.

**Like you're five.** Two tests ask about the last card alone: does our new safety rule work, and may we trust our books more with it? If they say yes, the whole bot plays whole evenings that way against strong players. Only then does it go into an exam.

## What is played

Our best bot [`next`](../../exam/told/FROZEN_NEXT.md), to the letter, with leaning while its council is shut, on the turn and the river, on our own file and the four advisers: as in the panel's `lean-half` ([the panel](../../strong_map/panel/README.md)), which plays tonight's exam. Every arm less f, on the same cards, by the panel's own kit (`SET=inside`).

| Arm | Trust | Where the brake stands |
| --- | --- | --- |
| f) `lean-half` | 0.5 | laid over the plan afterwards, as today: **always played, the others are held against it** |
| m) `half-inside` | 0.5 | inside the solves of the turn and the river |
| o) `half-all` | 0.5 | inside those of the flop too |
| q) `more-inside` | 0.65 | as m |
| n) `most-inside` | 0.75 | as m |
| p) `most-all` | 0.75 | as o |
| r) `nearly-inside` | 0.9 | as m |
| s) `half-ends` | 0.5 | as m, and he goes on from the end of the turn as our file does (`lean-ends=on`) |
| u) `most-ends` | 0.75 | as s |
| v) `half-free` | 0.5 | nowhere: the turn's and the river's solves have no brake (`lean-known=0`) |
| w) `more-free` | 0.65 | as v |
| x) `most-free` | 0.75 | as v |
| y) `nearly-free` | 0.85 | as v |
| h) `half-free-ends`, i) `more-free-ends`, j) `most-free-ends` | 0.5, 0.65, 0.75 | as v, and he goes on from the end of the turn as our file does |

- **Who plays:** f; m if INSIDE.md says yes to way g; the one share that MORE_LEAN.md picks (q, n or r); of the largest share that is let through the form with the flop (o or p; for 0.65 and 0.9 there is none); and if ENDS.md says yes to `b less a` or `e less d`, the form with the round's end of the nearest share at or under the one let through (s or u).
- **Where:** five of the outside bot, of `second`, of `small`, of our own bot that thinks. 80 evenings of 150 hands a table, on cards that nobody has used (1,323,041 to 044). The weak kinds: 100 evenings of 300 hands each (1,323,045 to 047), for the arm that goes on.

## The rule

D is what an arm wins more than f, evening by evening, at the four tables together, each counted alike; e is one standard error.

1. **Nobody takes f's place who is 2 errors behind it at any single table.**
2. **More trust (q, n, p, r, u)** takes it if D is over 0 by 2 errors.
3. **Half the trust with the brake inside (m, o, s)** is there for safety, which INSIDE.md has measured. It takes f's place if D - 2e is over -0.5.
4. **Of several** the one with the largest D; of those within one error of it (of the two arms, on the same evenings) the one with the smallest share, of two alike the one without the round's end, and then the one with the brake on the flop too.
5. **If nobody does,** tonight's form stays. No more evenings after that.

Whoever goes on is played at the three weak kinds with the council in front before an exam: harmless if what it wins more than f there, less 2 errors, is over -0.5 for the three together.

**Size:** in the panel 80 evenings gave errors of 0.22 to 0.24 for an arm over the bot and 0.22 between two arms; straight against each other they should be smaller. Two arms take about 20 hours of one machine, so an hour and a half of fifteen. `python3 -B read.py noise ROWS...` prints how many evenings there are and the errors, never a mean.

## For the machines

A line in [the queue](../../queue/jobs.txt): `SET=inside TURN=yes ARMS=w,x COMMIT={COMMIT} MACHINE=K/N kit docs/research/runs/strong_map/panel/play.sh`, with the arms that go on and without f; for the weak kinds `TABLES=formula~~amateur~~learned EVENINGS=100` beside it. `MADE=yes` only where a machine has copies of the four advisers that it made itself. Read once: `python3 -B read.py ROWS...`, strong tables and weak ones each by themselves, when every arm has every evening.
