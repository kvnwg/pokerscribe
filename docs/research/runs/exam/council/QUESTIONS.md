# The council's exam: the questions that a plain file doesn't raise

Beside `PLAN.md`. Every figure here is from the lab, 24 December 2026, $0: small files, made-up settings (12 models of each kind, a hedge of 0.6), tuning seeds 1,316,642 and
1,316,649. Only the version with memory is still in the race. The other one stands beside it, because it was measured before that was known.

## Speed, memory, attackers

**Is it slower? Yes, some hundred times.** R4 needs about 15 millionths of a second a hand. The council plays the rest of the hand out many times before it moves. Measured in the
lab on one core, a hand of the exam: 2.4 to 3.3 thousandths of a second *without* memory, 10 to 15 *with* it, because the notes after each hand cost more than the decisions. In
the other seating five councils think, so five times that. "Time and price" has the sum. No clock is involved: the council has no
time limit here, because then its moves would depend on the machine. A setting with a limit is refused.

**Does every new table start its memory fresh? Yes.** Each session of 300 hands makes its own players, and a council begins with empty notes. Five
councils at one table keep five separate notebooks. Tested in `engine/crates/exam/tests/council.rs`.

**Is a figure the same whatever the order and the number of threads? Yes, to the last digit.** The same sessions played together on 4 threads, and one by one
backwards on one thread by councils that had never played, gave the same results, in both seatings, with memory and without. Also with the
versions in another order. So it doesn't matter how the job splits the work, or whether a Spot stop falls in between. A council without a single model
is the file itself: it reads exactly 0 against it.

**BR6 can't run on it.** The owner's rule: plain files only. The page says "not asked" and why, and fcpa6 and wide-T decide.

**What can fcpa6 and wide-T see?**

| | What they meet | What a pass says |
| --- | --- | --- |
| *Without* memory (out) | The very council that would play. Its answers to a spot are fixed, and the attacker is told the chances of every move, as with a file | Something about the council |
| *With* memory | A council with empty notes, in every hand. The gate stays shut: in the lab 0.1% of the deals changed and fcpa6 won -0.3 ± 0.2 more | **Something about R4 only.** Nothing about what happens once the notes say "weak" |

To see the second, the notes have to be frozen after some hands of acting weak, and the attacker then plays against that. The council's session has
done this in the lab (`PLAN.md`). It isn't in the exam, because the exam's rules don't change for one version.

**What if somebody knows the council and fakes weakness?** Not in the exam. The lab's figure stands beside every verdict (`PLAN.md`).

**What does the other seating say?** What one strong file wins more from five councils than from five plain files, bb/100, sessions of 300 hands. The exam's limit is 0.75:

| The one strong file | The council | Sessions | It wins more |
| --- | --- | --- | --- |
| A copy of our lab file | without memory, hedge 0.6 | 120, then 240 fresh ones | +6.4 ± 2.6, then +9.1 ± 2.0, together +8.2 ± 1.6 |
| The same | without memory, hedge 0.9 | 240 | +8.5 ± 1.8 |
| A stranger (200 card groups, trained for a quarter of an hour) | without memory, 0.6 | 200 | +4.4 ± 2.1 |
| A copy of our lab file | with memory, 0.6 | 60 | 0.00, no hand changed |
| The stranger | with memory, 0.6 | 24 | -0.35 ± 0.22 |

One council alone among five copies won 6.4 ± 2.7 more than the file did. So a win in the first seating says nothing about the second.

## Time and price

`c4a-highcpu-64`, Spot, $1.52 an hour. Core hours, from the lab's time a hand on a full free container:

| | Without memory | With memory |
| --- | --- | --- |
| Sessions a table and test: strong files, outside bot, other seating, weak, old | 5,000, 3,500, 2,500, 1,500, 300 | 3,000, 1,500, 900, 1,000, 150 |
| Strong files | 7 | 18 |
| The other seating (five councils) | 29 | 36 |
| Weak and old tables | 3 | 9 |
| fcpa6, all 100,000 deals | 15 | 2 |
| wide-T, all 22,000 deals (it may stop early) | 36 | 4 |
| **Together** | **90** | **69** |
| On 64 cores as fast as the lab's | 85 minutes | 65 minutes |
| Everything else, as for a plain file (building, R4 and R+ at the tables, the exam's checks on itself) | about 50 minutes | about 50 minutes |
| **The whole exam** | **about 2.2 hours, $3.40** | **about 1.9 hours, $2.90** |
| If the rented cores are only half as fast | 3.7 hours, $5.60 | 3.1 hours, $4.70 |

- **Cap $5** (3.3 hours). In the audit's runs a rented core was between half and 1.7 times as fast as a lab core. If a run ever reaches the cap, the
  page says "not yet", and nothing is lost: finished tables stay in the bucket.
- The 50 minutes are an estimate from the first exam's real 77 for two files. They grow if BR6 trains longer (`../br6_length/README.md`).

**What the smaller sizes cost in certainty.** One standard error, both tests together, bb/100:

| | Without: here, usual | With: here, usual |
| --- | --- | --- |
| Strong files, against R4 | 0.18, 0.11 | 0.07, 0.03 |
| Strong files, against R+ | 0.25, 0.15 | 0.25, 0.11 |
| The other seating, against R4 | 0.19, 0.09 | 0.06, 0.02 |
| One kind of weak player, against R4 | 0.68, 0.20 | 0.85, 0.20 |
| Adopted, case 1 of `PLAN.md` | never | 0.78, 0.98 |

So a good council is refused or left open a little more often. A bad one isn't adopted more often: every limit counts the error against it.

## The small whole run

Not done yet. It starts when the lab's last file is trained (24 December, about 10:25 UTC).
