# Is the new trainer held back by a thin average? ($0)

Written on 24 December 2026, before any of the runs below.

**What happened.** The new trainer (`every_hand`) failed its full-size test. Against R+ (Mark 3's 1,024M file) it was
5.7, 3.4, 1.6 and 0.5 bb/100 behind after 4.5M, 9M, 18M and 36M rounds (averages of the two seatings). In the lab, with 10 card
groups in place of 200, it needed 22.9 times less computing. So something is lost between 10 and 200 groups.

**The idea to test.** In every traversal the regrets of all of the trained player's hands are updated. The *average* strategy,
which is what we save and play, only gets the one hand each other player was dealt. With 200 groups, a visit feeds 1 group in 200.
So the regrets run ahead and the average stays thin.

| Per group, in millions of rounds (worked out, not measured) | Regrets learned from | Average fed |
| --- | --- | --- |
| R+, 1,024M rounds of today's trainer, 1 hand in 200 | 5.1 | 5.1 |
| New trainer, 18M rounds, 200 groups | 18 | 0.09 |
| New trainer at its tie in the lab, about 8M rounds, 10 groups | 8 | 0.8 |

**The repair.** At another player's decision, add the current strategy of *every* hand that player could hold, each weighted by the
chance that it is the one, given how that player has played on the way here.

## Is the repair right? Checked on paper first: yes

Take one decision point of player q on one path of a traversal. Whether the traversal gets there depends on the actions drawn, and on
nothing else about q's hand. Given the board, the other hands dealt and those actions, q's hand is h with chance
`w(h) = reach(h) / sum of the reaches`, where the reach is the product of q's chances to play as it did. Today we add `strategy(h)` for the
hand drawn. Its expected value given all that is `sum of w(h) x strategy(h)`, which is what the repair adds. So the expected sums are the
same and only luck is removed. This holds for any number of players. Three details:

- **Which hands.** All that aren't blocked by the board or by the *other* dealt hands. The trained player's hands are 666 of q's 741. The
  missing ones are q's own hand and the 74 that share one card with it. Leaving them out would shift the weights a little towards hands far from
  the range's centre. They cost 75 look-ups a round, so they are added and the set is exact. Nothing has to be argued away.
- **The drawn action** still comes from the dealt hand, with the same arithmetic. So on one thread the regrets are the same bit for bit.
- **It isn't free.** A visit now reads and writes 200 rows in place of 1.

## The averages compared

One training collects them side by side from the same regrets, so luck between trainings cancels.

| | At another player's decision | Weight of round t |
| --- | --- | --- |
| A | the dealt hand (today) | 1, and today's discounts of the first 1.2M rounds |
| B | every hand | as A |
| C | every hand | t (no discounts on the average) |
| D | every hand, but only in one round in four | as B |
| Last | none: the last strategy as it is | reported only |

D is my addition. If B costs much time, collecting it in fewer rounds could keep most of the gain for a quarter of the price.

## 1. Exact games

Leduc with two players (10 seeds, 1,000 to 1M rounds) and three (6 seeds, 1,000 to 300,000 rounds). Distance from perfect play for A, B, C, D and
Last after the same rounds. Before that, the code must match a slow reference that works one hand at a time.

**Go on if** B isn't worse than A by more than 2 standard errors (paired by seed) at either of the two longest points, and B's distance still
falls between them. Otherwise stop and find out why.

### What came out, and a change to the rule (24 December 2026, written before any run of part 2)

**The condition above failed as written.** B isn't worse with three players, but with two it is, by a little and clearly:

| Leduc | Rounds | Seeds | A | B | C | D | Last |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2 players | 100,000 | 10 | 0.0588 | 0.0607 (+0.0019 ± 0.0004) | 0.188 | 0.067 | 2.1 |
| 2 players | 1M | 10 | 0.0174 | 0.0182 (+0.0008 ± 0.0001) | 0.084 | 0.020 | 2.0 |
| 3 players | 100,000 | 6 | 0.2420 | 0.2429 (+0.0009 ± 0.0007) | 0.347 | 0.255 | 2.2 |
| 3 players | 300,000 | 6 | 0.1114 | 0.1125 (+0.0010 ± 0.0005) | 0.230 | 0.117 | 2.4 |

So I stopped and looked for the reason. It isn't a bias:

- **With the regrets held still, A and B add the same on average.** 4,689 numbers compared in three-player Leduc: the mean squared error is 1.00 of what luck
  gives, and the largest gap is 3.9 standard errors. This is a test in the code now.
- **A profits from a link that B lacks.** A's average is made of the very hands that the regrets were trained against, so part of the errors of the two cancel. I took
  both averages in a second walk on fresh cards that teaches no regret (same regrets, bit for bit). Then B beats A, as the idea says. After 1M rounds: A 0.0207, B 0.0199, difference
  0.0007 ± 0.0002. With the link they are 0.0174 and 0.0182.

My paper check missed this link. It costs B about 4% of a small distance in a game with 6 cards, where every hand is fed all the time. With 200 groups the thin average should weigh
far more, but that is what part 2 measures, link included.

**The change:** part 2 goes on, because B goes to the same place and its small loss is explained. The condition "not worse" stays recorded as failed for two players. The
reading rule below doesn't change.

**C is not a good idea in theory either, and Leduc shows it** (5 times further from perfect play at 1M). The regrets weigh all rounds alike after the first 1.2M, and an
average that weighs late rounds more has no guarantee then. It stays in part 2 as planned.

## 2. Today's tree with all 200 card groups

Settings of the failed run (`../fast_trainer/full_size/fast64.json`): six-lean, k200, whole-number regrets, its discounts (every 30,375 rounds up
to 1,215,000), but 4 threads and another seed. Files at 4.5M, 9M and 18M rounds. B, C and D are kept as 32-bit numbers outside the first betting
round, to fit in memory. Before the flop they are 64-bit, because 90 million small additions to one 32-bit number would lose the last ones.

## 3. Matches

The audit's evaluator (`../audit_2026_12_23/programs/vec/`, `eval`), which is exact over the single player's hands and agreed with the project's own
in two tests. Each pair is played both ways round, one player with file X among five with Y and the reverse, on the same deals. **d is half the
difference.** At least 200,000 deals each way, and more until the standard error of d is 0.15 or less (0.3 is the limit). One pair is also
played with the project's own `table-match` as a check. Pairs at every point: B, C, D and Last against A, and C against B. Held-out tables and LBR6-wide-H are never
used.

## 4. Price

c is the time a round takes, divided by A's. Both are measured with the real code, one average at a time, on 4 threads, after 2 million rounds of
warm-up, in turns of about half a minute (A, B, D, A, B, D, ...) so that a noisy machine hits all alike. Memory of the whole process is reported too.

## The reading rule, fixed now

d is the edge over A at 18M rounds. One doubling of rounds was worth 1.07 bb/100 from 18M to 36M. The net gain is **d - 1.07 x log2(c)**.

- **Build it** if the net gain is at least 0.5, at least 3 of its standard errors above 0, and the edge at 9M has the same sign.
- **Otherwise don't build**, and say what else looks like the bottleneck.
- If several pass, the one with the largest net gain. If C beats B by 2 errors and D's net gain is larger than B's, the two changes are
  combined (every hand, growing weight, one round in four), and that combination must pass the same rule in a check of its own.

For scale: p3 of the failed run needs about +1.6 to tie R+ at 6.8 times less computing.

### Added after 4.5M rounds were read, before 9M (24 December 2026, 02:45 UTC)

**What 4.5M showed** (measured, 400,000 deals, half the difference of the two seatings, bb/100): B - A -0.06 ± 0.01, D - A 0.00 ± 0.01, C - A +2.29 ± 0.02,
C - B +2.37 ± 0.02, **Last - A +9.64 ± 0.03**.

**Why C and Last can't be taken at face value.** The current strategy is what did best against how the others played so far, on average. And that average is
A. So Last, and in part C, is close to a counter strategy to the very file it is measured against. It can beat A by a lot and still be a worse player. In Leduc Last is
more than 100 times further from perfect play than A, and C 5 times.

The reading rule above stays as it is, and I report what it says. But it was written for a file that has less luck in it, not for one that may counter A. So
if C passes, three checks go next to the result, fixed here before any of them runs:

1. **Leduc, exact:** what C and Last win from A head to head, beside their distance from perfect play. If they beat A there too while being further from perfect play, the
   mechanism is real and an edge over A isn't strength.
2. **A stranger:** today's trainer (one dealt hand, another seed) on the same tree and tables makes a file Z. C, Last and A each play Z, both seatings, same deals. C's edge
   counts as strength only if C also does better than A against Z, by 3 standard errors, and by at least half of its edge over A.
3. **Attackers:** fcpa6 and wide-T against A, C and Last at 18M on the same deals. C must not lose more than A by 2.5 standard errors.

**Check 1, read (24 December 2026, 03:00 UTC, exact, 10 and 6 seeds): the mechanism is real, but it isn't the whole story early in a training.**

| Leduc | Rounds | C wins from A | C's distance | Last wins from A | Last's distance | A's distance |
| --- | --- | --- | --- | --- | --- | --- |
| 2 players | 1,000 | +0.197 | 1.16 | +0.391 | 1.88 | 1.10 |
| 2 players | 100,000 | +0.0043 | 0.188 | +0.0222 | 2.14 | 0.059 |
| 3 players | 1,000 | +0.300 | **3.79** | +0.623 | **3.81** | 4.36 |
| 3 players | 10,000 | +0.098 | 1.40 | +0.212 | 2.61 | 1.37 |
| 3 players | 100,000 | +0.020 | 0.347 | +0.047 | 2.24 | 0.242 |

Both beat A every time, mostly while being further from perfect play. So an edge over A isn't strength. But with three players and only 1,000 rounds both were
also closer to perfect play than A. A training of today's tree may still be that young. Checks 2 and 3 decide.

If C passes the rule but fails check 2 or 3, I report "passes as written, but not shown to be stronger" and leave the decision to the manager. Seeds: Z trains on 1,317,391, its
matches 1,317,392 and 1,317,393 (from the held ones).

### Added after 18M and the prices were read, before the stranger (24 December 2026, 05:35 UTC)

**The rule, applied as written.** c = 2.40 (measured: 7,899 rounds a second against 3,285, eight turns each). Net gain of B: -1.39 ± 0.05. Net gain of C: 1.82 - 1.07 x log2(2.40) = **+0.47 ± 0.05**, just
under the 0.5 it needs. **So neither B nor C is built.**

**The combined version.** The plan above asks for it, because C beats B and D is cheaper than B. But B = A at all three points says that feeding every hand is worth nothing, so all of C's edge comes from the
weight that grows. That needs no other hands at all. So two versions are checked, in one new training with its own A (seed 1,317,386, 18M rounds):

- **E**: every hand in one round in four, weight t.
- **F**: today's dealt hand, weight t. It should cost almost nothing.

This training runs **only if** C does better than A against the stranger (check 2). Otherwise a growing weight isn't strength and there is nothing to combine. E and F must pass the same rule (net gain at least 0.5 at 18M, 3
errors, same sign at 9M), **and** checks 2 and 3 with the same numbers as C. The price of F is measured like the others.

**One more candidate for the bottleneck, reported only.** The failed run stopped discounting after 1.2M rounds: 27% of its first file, but 7% of p3 and 3% of p4. R+ discounted during 27% of its whole training. So the late files of the
new trainer carry more old play than R+ does. **G** is today's trainer code with only the setting changed: discounts every 121,500 rounds up to 4.86M (27% of 18M), regrets and average alike. Seed 1,317,387. It is read against
the stranger, beside A. It decides nothing here. If it does better than A by 0.5 or more, the next full-size test should use it.

**Leduc on G, exact, 6 seeds (24 December 2026, 05:37 UTC).** Discounts in 40 steps during so much of the run: S 6.75% (as p3 of the failed run), G 27% (as R+), H all of it. F and C for comparison.

| Distance from perfect play | None | S | G | H | C | F |
| --- | --- | --- | --- | --- | --- | --- |
| 2 players, 100,000 rounds | 0.0597 | 0.0579 | 0.0534 | 0.0559 | 0.189 | 0.191 |
| 3 players, 10,000 rounds | 1.365 | 1.267 | 1.148 | 1.112 | 1.401 | 1.416 |
| 3 players, 100,000 rounds | 0.242 | 0.197 | 0.173 | 0.170 | 0.347 | 0.346 |

With three players the longer discount is about 9 to 12% closer to perfect play than the failed run's. With two the difference isn't clear. F does what C does, as it should. So on the real tree **H** (discounts every 450,000 rounds up to 18M, seed
1,317,388) is read beside G, also reported only.

**Check 2, read (24 December 2026, 06:11 UTC): passed.** Against the stranger Z, half the difference of the two seatings: A +8.46 ± 0.04, B +8.44, C +9.47, Last +9.88. C does 1.01 ± 0.06 better than A, more than half of its 1.82. So the training
of E and F runs, before G and H. Its matches: 1,317,389 at 9M, 1,317,390 at 18M. Against Z and the attackers: the same deals as A and C.

**Check 3, first half, read (24 December 2026, 06:19 UTC): failed.** fcpa6, 100,000 deals, same deals, luck-adjusted: it wins 37.5 from A, 43.2 from C, 74.2 from Last. C loses **5.71 ± 0.83** more than A, 6.9 standard errors, where 2.5 was
the limit. So the growing weight wins head to head and against the stranger, but is easier to exploit.

**E and F are not trained, a change to the plan.** The section above says to train them. But F is C with more luck: their sums are equal on average (tested), and in Leduc both are equally far from perfect play. F would have to pass this same check, which C misses by 6.9
standard errors. The four hours of processor go to G and H instead.

**G and H, one more condition, written before either runs.** They still decide nothing here. But I recommend one for the next full-size test only if it does better than A against the stranger by 0.5 or more **and** neither fcpa6 nor wide-T wins more from it than from A by 2.5 standard errors.

## Reported, never decides

The share of visited situations without any average in each file. fcpa6 and wide-T against A's and the winner's 18M files on the same deals, if time
allows.

## What this can't show

- 64 threads. A holds a lock for one row, B for 200, so the price could be higher there.
- One training. The luck between trainings cancels in d, but the gain itself is measured on one set of regrets.
- Other opponents than files of the same tree and card groups.

## Trade-offs (quality safeguard 1)

| Choice | Possible cost to play | Who would see it |
| --- | --- | --- |
| 32-bit sums for B, C and D in the test | Under 0.01 bb/100 (estimated): a sum of 5 million additions keeps 3 or more digits of each | Nobody. The real code uses 64 bits |
| 18M rounds in place of 36M | None for the decision. The gain should shrink with more rounds, so 36M would show less | The next full-size test |

Seeds 1,317,361 to 1,317,400 (`docs/research/seeds.json`, "trainer-average"): Leduc 361 to 370, the training 371, speeds 372, matches 373 to 379,
attackers 380 and 381, tests and pilots (never read for strength) 382 to 385, checks of a combined version 386 to 390, the stranger Z 391 (training), 392 and 393 (matches). The rest is held.
