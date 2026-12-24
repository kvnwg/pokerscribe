# Our own stranger for the exam: one training (cap $3)

**Not launched. It launches only after the faster trainer's own full-size run (fast64) has passed**
(`../../../fast_trainer/full_size/PLAN.md`), and two values in here come from that run.
Written on 24 December 2026, before any run. `LAUNCH.md` has the commands.

**What it is for.** The exam adopts nobody before two full-size strangers sit in it: strong files that sort cards
in another way than ours. One is an outside bot. This is the other (`../README.md`).

**What runs**, as one job on one rented machine (c4a-highcpu-64, Spot):

1. One training on today's tree, seed 1,317,262, on new card tables with 200 groups.
2. The file against R+ (Mark 3's 1,024M file), both ways round: alone among five of R+, and R+ alone among five
   of it. 3 million deals each, seeds 1,317,263 and 1,317,264.
3. The exam's `thinker` (R+ with the quick thinking step) against R+ in the same seat among five of the new
   file. 5 x 3,000 sessions of 300 hands, on the exam's tuning seeds 1,316,645 to 1,316,649, the only kind `exam play` takes.

No attackers, no BR6, no speeds.

**The pass mark, fixed now** (`tools/fast_trainer/stranger.py`, `verdict`). It is a stranger if both are true:

| | Must be | Why |
| --- | --- | --- |
| Strong enough | In each of the two seatings, the lower end of the 95% range is above -2 bb/100 against R+ | A weak file would be beaten by anybody, and its table would say little |
| Really strange | `thinker` reads at least 2.5 standard errors below R+ | It wins only from copies. The audit's X31 and the exam's own check used it the same way |

A file that is stronger than R+ passes too. If one fails, nothing goes into the exam and the figures go to the manager.
The checkpoint stays in the bucket, so a file that is only too weak can train on from there, under a new short plan.

**How sure it is.** One standard error is about 0.23 for a seating. A file 1 bb/100 behind R+ both ways passes 98 times in
100, one 1.5 behind 34 times, one 2 behind almost never. For the thinker it is about @TSE@: a true loss of 2 is seen
@TPOW@ times in 100.

## Decided, and why

- **Today's tree (`six-lean`), without limps from every seat.** The lab's tree test read +0.68 against strangers that know limps
  and -0.51 against those that don't, so the exam needs one of each. The outside bot can call at every decision, so it is the
  first kind. This tree is also the smaller one: 35 GB of memory and 5.9 GB a file, against 99 and 16.5.
- **As long as fast64's fourth point**, with its discounts. fast64's third point, about 8 minutes on 64 cores, is meant to tie R+.
  The fourth is twice as long. The second half costs about $0.20 and is worth about 0.4 bb/100 (the lab's figure for a
  doubling). It pays for card tables that may be a little worse than R+'s.
- **Machine, memory, discounts, number format**: fast64's, so that everything but the cards and the seed was measured before.

## The cards

@CARDS@

## What the faster trainer's run decides

`prepare.py settings` reads these from its results. Nobody types them. Write them in here before the launch.

| From fast64 | Value | What it changes |
| --- | --- | --- |
| Outcome | ____ | Only `PASSES` launches. With anything else `settings` refuses |
| Speed at 64 cores over its whole run, iterations a second | ____ | The length in iterations is its fourth point, fixed from its speed. The minutes stay near 12 to 16 at any speed. If its fourth point took over 30 minutes, this plan's price is wrong: look again before launching |
| How many times less computing than R+ gave a tie | ____ | Under 4: it hasn't passed, no launch. 4 to 5: our length has a margin of about two. Above that: more margin, and the length still stays, because the extra minutes cost cents |

## The free check, before paying ($0)

@FREE@

## Trade-offs

| Choice | What it may cost, in bb/100 | Who would see it |
| --- | --- | --- |
| Cards described by equity alone, not by strength against 8 groups of hands | @TCARDS@ | The strength mark |
| The faster trainer's file, with fewer passes over rare situations | Unknown, small if fast64 passes | The strength mark, for what R+'s play reaches |
| No attackers and no BR6 | Unknown: how easy the file is to attack isn't measured. It costs a version nothing: the file is only an opponent, and is never adopted | Nobody here |
| No limps from other seats | 0 for this job. A version that limps is tested on that by the outside bot | The exam's other stranger |
| One training seed | Unknown, luck between trainings | The strength mark sees this file, not another seed's |
| The mark allows 2 bb/100 | Up to 2: a file that much weaker than R+ would still be a stranger | The exam compares versions at the same table, so a weaker opponent is no advantage to either |

Unknown costs count as over the line of 2 bb/100. The owner has asked for this stranger; the manager shows this table
before the launch.

## Coverage

- **Tested**: strength against R+ in both seatings, on the same tree. Whether an idea that only works against copies fails here.
- **Not tested**: weak players, bets off the tree, attackers, other stacks. The job doesn't need them. The exam meets
  this file with R+'s and newer trees, so bets off its tree will come up there: it plays them with R+'s reading rules.

## Time and money

| Part | Minutes (estimates) |
| --- | --- |
| Start, 5.9 GB of R+, builds | 10 |
| Training with its checkpoints and the file | 16 to 20 |
| Matches, 6 million deals | 3 |
| The thinking step, 5 tables | 3 to 5 |
| Last uploads | 3 |

**About 40 minutes and $1.00** at $1.52 an hour. **Cap $3**, almost 2 hours: the machine stops itself before that. A Spot stop
loses little: training goes on from its last checkpoint (every 10 minutes), the rest from the last finished shard or table.

At $5 or less and under 3 hours this is a small paid run: this plan, the free check and the cap are what it needs.

## The dry run

@DRY@

## Seeds

| Seed | Use |
| --- | --- |
| 1,317,261 | The new card tables |
| 1,317,262 | The full-size training |
| 1,317,263, 1,317,264 | The two matches against R+. 1,317,265 to 1,317,267 are free |
| 1,316,645 to 1,316,649 | The thinking step, the exam's tuning seeds |
@SEEDS@

No judging or sealed seed, no held-out table and no LBR6-wide-H.
