# Do the new trainer's numbers fit? ($0, 23 December 2026)

Regrets are whole numbers that stop at a largest value, 21.5 million big blinds.
The new trainer adds a whole card group's hands to one regret, so its regrets grow faster than today's, and
one cut off there would do silent damage. Measured at $0 on this tree with all 200 groups (4 threads, seed
1,316,548, the discounts this run would have at 120,000 iterations a second):

| Iterations | Highest preflop | Flop | Turn | River | Above a quarter | At the top | At the floor, river |
|---|---|---|---|---|---|---|---|
| 5.3M | 0.5% of the top | 1.6% | 1.9% | 1.9% | none | none | 0.07% |
| 10.0M | 0.8% | 2.4% | 2.8% | 3.1% | none | none | 0.19% |
| 20.1M | 1.2% | 3.5% | 4.3% | 4.5% | none | none | 0.44% |

## What it means for the run

A doubling of the training makes the highest about 1.5 times as high. That puts it near 7% at p3 (about 40M)
and 10% at p4 (about 90M). Even if it grew in a straight line from here it would be at 15%. So nothing is cut
off in this run and nothing has to change. The run counts them again in every file, and `result` prints it.
If a later, longer training passes half of the top, a smaller scale should be tested first.

## The floor

The floor (3.1 million below zero, as today) is reached more often than by today's trainer: 0.44% of the river
regrets here, 0.006% in R+. It holds only actions that have done very badly. I expect no harm from it, but
that isn't measured on its own. The matches and attackers would see it.

## The speed

The new trainer starts fast and settles: here from 8,900 iterations a second in the
first ten seconds to 5,300 after 2 million iterations, and level from there to 20 million. The minute at 64
cores should run well past that point. The ones at 1 and 8 cores won't, so they will read a little too fast.

`reports.jsonl` has the reports up to 20 million iterations and `config.json` its settings (the folder of the card tables
shortened). The run was stopped by hand. It is a measurement of the numbers' size and never read for strength.
