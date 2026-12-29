# Does fitting the models to each player help the next council? The plan ($0, on lab files)

**Read: yes, by 2.59 errors. The answer is in `README.md`.**

**One question, one pair of councils, read once.** The manager asked it on 25 December 2026, 19:56 UTC. The last page (`../after_next/README.md`) gave the hint: the council with single real people and fitted models was 2.3 errors ahead, and the part that looked alive was the fitting. That was seen afterwards, so it is asked here alone, on fresh cards. **It adopts nothing.** It decides what the council's version after the next one starts from.

**Fitting** (`pull=1:1:0.03`): every model we ask about a player is corrected a little, so that it folds, calls and raises as often as this player really did at this kind of spot. "1:1" is how strongly before and after the flop, and 0.03 is how close to never or always a move may get.

## The two councils

| | Words | Price of an open hand |
| --- | --- | --- |
| **V2**, the next council | `salt=1&home=seat&pays=0.20&credit=5&agree=off&bluffs=agree` | 0.20, the planner's careful one (`../planner/`) |
| **V2F** | the same and `pull=1:1:0.03` | 0.20, or more if the strikes below ask for it |

No single people, no debts. The code is `claude/exam-four-1` (07439e35c) merged into this branch, so an agreed bluff is weighed by the kind that sees the least (5903579d0), as in the version that would be bought.

## Step 1: does the fitting need a higher price?

Somebody acts weak for up to 40 hands, the council opens, and then they play their best against five open councils. Both councils are struck in the same sessions, after the same number of hands, on the same deals (300 a session, from all six seats).

| How they acted weak | Attackers | Sessions |
| --- | --- | --- |
| `small:1`: checks and calls up to one blind (as on every page before) | `fcpa6` and `trap6` | 16 |
| `gives:6`: limps, and gives up to every bet after the flop | `trap6` | 8 |

- **`trap6` beside `fcpa6`:** the manager named `fcpa6`. In every council so far `trap6` was the worse one and set the price, so it plays too.
- **`gives:6` is new, and it is my worry about the fitting.** A fitted model learns from the player. Somebody who always gives up teaches it that they give up, the council bluffs more, and then they stop giving up. If the fitting has a weak point of its own, it is there.

**The price.** For each council the worst of the three readings (its loss and two errors) is turned into the lowest cent at which nobody who plans a session wins +5 bb/100 more, by the planner's bound for a credit of 5 (`../after_next/bound.py`). If V2F's cent is higher than V2's, and V2F loses more than V2 at its worst reading by one paired error or more, V2F pays 0.20 plus the difference. Otherwise both pay 0.20.
**Why one error:** the difference has an error of about one cent. Without that condition chance alone would raise V2F's price in about a third of the cases, and then more than the fitting would be measured. A price that is one cent too low makes V2F look about 0.5 bb/100 better than it is. Before anything is bought, the version gets strikes of its own on the real file anyway.

**The answer (22:57 UTC, read once): V2F pays 0.23, V2 stays at 0.20.** V2F loses more in all three readings. At the worst one (`gives:6`, `trap6`) it is +0.065 ± 0.035 a hand more, 1.9 errors. `readings/strikes.txt`.

**A mistake of mine in the program, found on this reading and before any hand at the tables.** The planner's table ends at 0.25. Where no price up to there holds, my program said 0.25 for both councils and so "both pay 0.20". The rule above says something else: carried on by `bound.py`'s own lines, V2 needs 0.29 and V2F 0.32. The program now goes on past the table's end, with a test. The correction goes against V2F. If only the bound's last printed prices are used for the lines, the difference is two or three cents, depending on where one starts; `bound.py`'s own lines were taken because they were written before.

## Step 2: the weak tables

Both councils and the plain file in the same seat, with the same players, cards and dice. The kinds of model related to the players sit out, as for X1 and X2.

| | Formula | Amateur | Learned | `gut` | Folk |
| --- | --- | --- | --- | --- | --- |
| Models that stay | T, D, R | G, T, D | G, R | all four | all four |
| Players | 1,316,667 | 1,316,667 | 1,316,667 | 1,316,667 | 1,317,854 |

The players are sessions 1,000 and up of those seeds, so none of them has met a council of ours. The folk are its tuning people. **The sealed people, the held-out tables and the judging seeds stay shut.**

**The figure that chooses: the priced one, over the five kinds, each counted once.** Every move that isn't the file's is played out 60 times against the very players at the table. The chips really won stand beside it.

Fixed on 25 December 2026, 20:28 UTC, before the first counted hand. The manager expected chips to be better by the hour. On this code they aren't: most of the time goes into the notes on the players, which both figures need, so the play-outs cost next to nothing.

| One session's difference between the two councils, bb/100 | Formula | Amateur | Learned | `gut` | Folk | Hours for an error of 1.0 |
| --- | --- | --- | --- | --- | --- | --- |
| Priced, practice (24 sessions a kind) | 30 | 29 | 8 | 43 | 23 | 1.2 |
| In chips, the same sessions | 26 | 28 | 22 | 70 | 32 | 2.1 |
| *Priced, the fitting's pair of the last page (X2 less X1, 120 to 200 sessions a kind)* | *36* | *32* | *15* | *63* | *32* | |
| Seconds a session for both councils, priced | 5.2 | 4.0 | 2.5 | 9.4 | 7.2 | |

**The size: 1,650 sessions of 300 hands,** in 15 rounds of 24 at formula, 24 at amateur, 14 at learned, 30 at `gut` and 18 at the folk. So 360, 360, 210, 450 and 270. Kinds that jump more get more, kinds that take longer get fewer.

- With the larger spread of the last page the error is 0.90, with the practice's 0.67. **A true lead of +3.5 passes with a chance of 0.92 at least,** one of +3 with 0.80, one of +2.5 with 0.61. Without any true lead it passes with 0.6%.
- 2.8 hours on one machine. **Part 1 plays 3 rounds after its strikes, part 2 plays 12.** The two parts end at about the same time.
- **Part 2 doesn't wait for the strikes.** It could play both councils at 0.20 at once. The strikes asked for more, so V2F's tables are played at 0.23, in a new folder, and any at 0.20 are never read: the reader refuses them.

## The rule

V2F takes V2's place as the starting point of the version after the next one if both hold:

1. **Over the five kinds, each counted once, it is ahead of V2 by 2.5 errors or more;**
2. **at no kind is it behind by 2.5 errors or more.**

Otherwise V2 stays as it is. Read once, when every planned session of every part has played. `read.py` shows nothing before that. No second form, strength or floor of the fitting is tried on these cards.

**Shown beside it, deciding nothing:** the mean of the exam's three kinds (formula, amateur, learned) and the amateurs alone. The exam would refuse V2 because of them (4.4 ± 1.3 behind today's council, `../next_version/EXAM_KINDS_2.md`).

## What this can't tell

| Choice | What it may cost | What catches it |
| --- | --- | --- |
| Lab files (60 or 200 card groups, an hour of training) | The size of the gain on the real file | The rented job plays the version again |
| Two or three lab files, one a machine | A little more noise between the parts, none between the two councils | Every difference is taken on one file |
| Only two ways of acting weak | A cleverer fake against fitted models | The trick on paper and the planner's sessions, before it is bought. **Neither is played here** |
| Weak tables only | V2F may lose a little more among strong strangers | The rented job |
| The strength 1:1 and the floor 0.03 were chosen on other players (`../reading/`) | Another strength might be better | Nobody: it stays a guess |
| More thinking: the notes take about twice as long | Nothing that is decided here | Reported (`../after_next/README.md`, step 3) |

## Seeds

The block 1,318,771 to 1,318,800, `council-fitting` in `seeds.json`: acting weak 1,318,771, the attackers' deals 1,318,772. Cards, in the order formula, amateur, learned, `gut`, folk: part 1 1,318,773 to 1,318,777, part 2 1,318,778 to 1,318,782, part 3 1,318,783 to 1,318,787. A second lab file's training 1,318,788. Practice, never counted, 1,318,800, with players 1,316,610 and 1,317,845. Who acts weak: 1,316,627. The rest is held.
The measuring programs allow the block in `engine/crates/council/examples/players/seeds.rs` and not in the council's own code, so the mark of that code in the exam's kit stays `37a69baa593ba117`.
