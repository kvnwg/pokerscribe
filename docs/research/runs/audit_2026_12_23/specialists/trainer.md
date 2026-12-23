Working report of one lane of the audit (23 December 2026), as it was handed in. Later results may have
overruled parts of it: `../REPORT.md` and `../APPENDIX.md` are the final word. Paths starting with `A/` were
the audit's working folder.

# The blueprint trainer: convergence and speed

Audit report, 23 Dec 2026. Every number is marked MEASURED (here or in the project's logs), ESTIMATED
(my calculation or judgement) or UNKNOWN. bb/100 throughout; +- is one standard error unless a range is
given. Production always means the project's own `blueprint train`.

## Summary

1. **Training length on today's tree is nearly used up.** Each 4 times more training is worth 0.42 to 0.46
   of the step before. The last (1,024M to 4,096M) gave +1.46 +- 0.17. ESTIMATED: the next gives about
   +0.65 for about $12, and everything beyond it about +0.6 more.
2. **The tree is the limit.** Merged limps gave +4.6 +- 0.45 at the same iterations, though exploiters also
   win more against that tree.
3. **A trainer that updates every hand at once is far faster early on.** On the real tree, at 3.2M
   iterations, it needs 44 times less processor time than production for equal strength, and 15 to 21
   times less for equal exploitability (MEASURED, one thread, production on the index layout). Against the
   dense layout, today's setting, that is about 23 and 8 to 11.
4. **Most of that will not survive to Mark 3's length.** My estimate at 1,024M to 4,096M iterations is 4 to 5
   times against the dense layout, with a range from 1 to 13. The late test decides.
5. **On today's tree it would save a few dollars, which is no reason to build it.** The reasons would be
   training the real 200-bucket tree in the free lab, and cheaper bigger trees.
6. **The best easy speed-up is already taken.** Route L used the dense layout, 1.92 times as fast (MEASURED
   by the project). Without changing the algorithm, about 1.2 to 1.35 times is left (ESTIMATED).
7. **I found no error that makes an existing file wrong.** "Linear weighting" does stop at 280M
   iterations, so 93% of the 4,096M run was plain MCCFR.

**Order I recommend**

| # | Do | Cost | Go on if |
|---|---|---|---|
| 1 | Read the late k10 test (queued) | $0 | The 60-minute vector snapshot beats production's 512M file |
| 2 | The same test on k200 against Mark 3's own 64M, 256M and 1,024M files, with a best response against each | $0 to $2 | At least 4 times against dense, by the exploiter as well as in play |
| 3 | Test in the lab whether linear weighting to the end beats stopping early | $0 | It gains more than 2.5 SE over three seeds |
| 4 | Build the vector trainer only if step 2 passes, or if a tree is chosen that costs over $100 to train | $2 to $5 | Its acceptance tests (4.6) |
| 5 | Choose the next tree in the lab at k200, then train one candidate | up to $50 | Exploiters win no more than against today's |

## 1. What the trainer does, and where documents and code differ

Paths are under `engine/crates/`.

| Topic | What the code does | Where |
|---|---|---|
| Sampling | External-sampling MCCFR. The seat being trained (the traverser) tries every action; the other seats play one action sampled from their current strategy | `cfr/src/mccfr.rs:466` |
| Who traverses | One iteration is six traversals, one per seat, each on its own fresh deal, updated at once | `mccfr.rs:432` |
| Cards | The whole deal is drawn at the start of a traversal: every seat's hand and all five board cards, then 24 bucket look-ups and 6 hand ranks, needed or not | `abstract_game/src/table_game.rs:618` |
| Endings | `winnings` splits every pot for every seat on the one dealt board. No average over runouts in an all-in | `table_game.rs:239`, `:787` |
| Weighting | Every I iterations all regrets and sums are multiplied by k/(k+1), and only until iteration U. Mark 3 and Route L: I = 7M, U = 280M | `mccfr.rs:940` |
| Regrets | 32-bit integers at 1/100 bb; steps computed in 64 bits, then held between a floor of -3.1M bb and +21.5M bb | `cfr/src/store.rs:426` to `:490` |
| Average | At the other seats' decision points the current strategy is added with weight 1, as 64-bit floats | `mccfr.rs:536` |
| Memory | 12 bytes a slot. Index layout (hash table, only sets met) or dense layout (whole tree, 35.5 GB at k200) | `cfr/src/dense.rs` |
| Threads | Threads take iteration numbers from one counter and share the tables without locks (relaxed load, then store, so an update can be lost). They stop together only at discounts | `mccfr.rs:996` |
| Export | 16-bit probabilities from the average; the current strategy where a visited set has no average; uniform where never visited | `blueprint/src/file.rs:669` |

**Where documents and code differ**

1. **"Linear weighting" covers only the start.** It ends at 280M iterations. So the last 73% of a
   1,024M run and the last 93% of a 4,096M run are plain, equally weighted MCCFR. The Phase 6 README
   explains the choice (Pluribus's 3.5% of its run, carried over as a fraction), but many texts just say
   "linear weighting". I found no test of the choice against weighting to the end.
2. **"Simple averaging, as in OpenSpiel and Pluribus" (`mccfr.rs:45`) is not what either does with three
   or more seats.** OpenSpiel adds at one seat's nodes per traversal; Pluribus uses a separate walk. Here
   a set's weight is its own reach times the reach of the other seats that aren't traversing, which
   changes over time. The average is proven right with two seats only. In three-player Leduc I found no
   harm: exact NashConv kept falling (5.25, 1.73, 0.35 at 3k, 30k, 300k iterations).
3. `table_game.rs:3` says the game "exists to measure training speed and memory". It is the production
   game now.
4. The lab's mapping "18.4 times the iterations, by iterations per information set" over-predicted the
   gain from 1,024M to 4,096M: +3.6 predicted, +1.97 +- 0.23 measured (my pooling of four readings).

**Correctness risks, most to least important**

| Risk | Judgement |
|---|---|
| Sets with no average: 33.5M of the 184.1M visited at 4,096M (18%) are exported from a few noisy regrets | Real, small in self-play, because the seat itself hardly ever gets there. It could matter to an exploiter. UNKNOWN |
| Never-visited sets: 86.7% of the tree, played uniformly | About 7 in 100,000 self-play decisions fall on sets with fewer than 8 visits. An exploiter can steer there |
| Lost updates with 64 threads | Accepted by design. I found no test of 64 threads against few at equal iterations. UNKNOWN, probably small |
| Average with 3 or more seats (point 2) | No harm seen in Leduc |
| Overflow, clipping | Fine: 64-bit steps, clamped; 0.013% to 0.043% of visited slots sit at the floor |
| Biased sampling | None found: hands are dealt without replacement, opponents sampled from their current strategy |

## 2. Convergence: training length on this tree is nearly used up

**Six-lean, k200, one seat among five of the earlier file** (bb/100, project records; both runs shown)

| Step (4 times the training) | Run | Repeat |
|---|---|---|
| 16M to 64M | +19.88 +- 1.16 | +16.19 +- 1.16 |
| 64M to 256M | +8.07 +- 1.07 | +7.01 +- 1.06 |
| 256M to 1,024M | +3.45 +- 0.99 | +3.02 +- 0.96 |
| 1,024M to 4,096M | +1.46 +- 0.17 | |

Each step is worth 0.42 to 0.46 of the one before. Best-response wins (BR6): 115.7 at 16M, 13.9 at
256M, 6.1 and 5.6 at 1,024M.

**Against the seven tuning tables, compared with the 1,024M file (R+)**

| File | Gain over R+ |
|---|---|
| 2,048M | +1.73 +- 0.51, +0.79 +- 0.33 |
| 4,096M | +2.65 +- 0.60, +2.46 +- 0.64, +1.93 +- 0.39, +1.55 +- 0.39 |
| Merged limps (Route L), 4,096M | +7.52 +- 0.71 |
| Merged limps, 4,096M minus 2,048M | +0.18 +- 0.47 |

79% to 95% of the 4,096M gain comes from one table (the calling stations). LBR6 shows no gain from
1,024M to 4,096M: +0.00 +- 1.27 (fcpa6), +0.78 +- 3.52 (wide-T).

**Lab scale, k10, three trainings an arm, minus the lab's reference**

| Iterations | Today's tree (C) | Merged limps minus C | Extra re-raise minus C |
|---|---|---|---|
| 64M | +0.83 +- 0.23 | +0.28 +- 0.63 | -7.53 +- 0.28 |
| 256M | +6.37 +- 0.35 | +2.08 +- 0.36 | -3.87 +- 0.73 |
| 512M | +7.72 +- 0.31 | +2.29 +- 0.48 | -2.17 +- 0.43 |
| 1,024M | +8.35 +- 0.38 | +2.76 +- 0.46 | -1.31 +- 0.40 |
| 2,048M | +8.71 +- 0.37 | +3.48 +- 0.74 | -1.01 +- 0.50 |

**What more training would buy on today's tree** (ESTIMATED: the fall of 0.42 to 0.46 a step continued)

| From 4,096M | One seat among five | Rough price, resumed on 64 threads |
|---|---|---|
| 2 times | +0.4 | $4 |
| 4 times | +0.65 | $12 |
| 16 times | +0.95 | $60 |
| Without end | +1.2 | |

At the tuning tables the last step was worth more (+1.97 +- 0.23), nearly all of it from one table, so
there I would plan on +0.5 to +1.5 for the next 4 times.

**Visits at 4,096M** (ESTIMATED from the count of sets met at each stage: 43, 58, 73, 89, 107, 126, 145,
164 and 184M at 16M to 4,096M, of 1,384.7M). The middle visited set has about 29 visits, 32% have fewer
than 8, and 86.7% of all sets were never visited. But only about 7 in 100,000 self-play decisions fall
on sets with fewer than 8 visits.

**The limit now is the tree, not the length.** Four times more training bought +1.5 to +2. A menu change
at the same iterations bought +4.6 +- 0.45 (merged limps against today's tree, both at 4,096M), though
its exploiters also win more (fcpa6 +9.3 +- 3.4), so it is not a free gain. In the lab, LBR6-wide-T wins
more as training goes on (307 to 335 on today's tree), a sign that the strategy is fitting the menu
rather than the game.

## 3. Speed of today's trainer

**Where an iteration's time goes** (MEASURED: `perf`, six-lean k200, index layout, one x86 thread, this
shared machine)

| Part | Share |
|---|---|
| Finding the information set in the hash table | 33.6% (one memory load alone 27.7%) |
| Dealing: bucket look-ups, tree steps | 17.5% |
| Reading regrets, regret matching | 13.8% |
| The traversal itself | 9.5% |
| Hand numbering for the bucket tables | 7.8% |
| Paying out endings for every seat | 7.5% |
| Copying game states | 5.3% |

It is waiting for memory, not computing.

**Iterations a second**

| Machine | Setting | Iterations a second | Per thread |
|---|---|---|---|
| x86, here, shared | k200 index, 1 thread, first 0.8M / next 2.4M | 4,650 / 4,220 per CPU second | |
| x86, project record | k200 index, 1 / 4 threads | 6,188 / 18,766 | 4,690 at 4 |
| x86, project record | k10 index / dense, 4 threads, same container | 16,200 / 25,240 | 4,050 / 6,310 |
| Arm cloud, 64 threads | k200 index, 16M to 4,096M | 240,000 to 464,000 | 3,750 to 7,240 |
| Arm cloud, 64 threads | k200 dense | 481,000 (1.92 times the index) | 7,520 |

**Parallel efficiency at 64 threads: UNKNOWN.** No log has a one-thread figure on that machine. On x86, 4
threads reach 76% (k200) to 93% (a 20bb game) of four times one thread. One minute at 1, 8, 32 and 64
threads on the next cloud run would settle it.

**Speedups that don't change the algorithm.** Items 2 to 4 can be checked bit for bit against today's
golden files.

| # | Change | Factor | Basis | Work | Risk |
|---|---|---|---|---|---|
| 1 | Dense layout | 1.92 (k200, cloud), 1.56 to 1.61 (k10) | MEASURED by the project | Done: Route L used it, Mark 3 did not | None: same algorithm. Needs 35.5 GB |
| 2 | Look up buckets and ranks only when a seat acts on that street | 1.1 to 1.2 | ESTIMATED from the profile | About 60 lines | None |
| 3 | Pay out only the traverser at an ending | 1.05 | ESTIMATED | About 40 lines | None |
| 4 | Undo moves instead of copying states | 1.05 | ESTIMATED | About 60 lines | Low |
| 5 | 32-bit float sums from the flop on (8 bytes a slot, not 12) | Memory down a third, speed 1.0 to 1.1 | ESTIMATED | About 80 lines, new file version | Low. Not preflop: a sum of millions no longer takes in a step of 0.01 |
| 6 | Huge pages | 1.00 on the cloud, 1.04 to 1.15 on x86 | MEASURED by the project | Done | None |

**Speedups that change the algorithm**

| # | Change | What I would expect | Basis |
|---|---|---|---|
| 7 | Update every hand of the traverser at once (section 4) | Large early, shrinking with training | MEASURED early |
| 8 | Linear weighting to the end | Same speed; perhaps worth 1.3 times the training | ESTIMATED. A lab arm costs $0 |
| 9 | Regret-based pruning | 2% of nodes saved up to 1,024M, 6.7% up to 4,096M. A harsher threshold ran 22% faster and lost 4.5 +- 1.7 in BR6 | MEASURED by the project. Leave as it is |
| 10 | Variance-reduced baselines | UNKNOWN. Published gains are mostly for outcome sampling | No test here |
| 11 | Warm start from a smaller or older file | Only saves the cheap early part: 64M of 4,096M iterations is 2.4% of the time | MEASURED times |
| 12 | 16-bit regrets | Half the memory traffic of regrets, but the range (-3.1M to 21M bb) doesn't fit without rescaling | Not advised |
| 13 | Several runouts per traversal, or all-in equity | Small: fewer than a tenth of the time is spent in endings | ESTIMATED |

## 4. The vector kernel: every hand of the traverser at once

**What it does.** Everything is the production method except one thing. Production updates the one hand
the traverser was dealt. The vector kernel deals the other five hands and the board, samples the other
seats' actions, and then computes values and regrets for all 666 hands the traverser could hold, exactly.
Inside a street, all hands of a bucket share a strategy, so the work is on rows of 200 (or 10) numbers.

### 4.1 Is it right?

- **Same regrets on average.** The opponents' sampled actions don't depend on the traverser's hand, so
  each hand gets an unbiased sample. The lead read the code and agreed.
- **The average had a mistake, found by the lead, and it's fixed.** Exact NashConv in Leduc:

| | 1,000 | 10,000 | 100,000 | 1,000,000 iterations |
|---|---|---|---|---|
| 2 seats, production trainer | 2.443 | 0.616 | 0.150 to 0.156 | 0.0426 +- 0.0015 |
| 2 seats, vector, average at the opponents' nodes (now the default) | 1.055 | 0.209 | 0.053 to 0.055 | **0.0188 +- 0.0001** |
| 2 seats, vector, average at the traverser's nodes (my first version) | 1.460 | 0.689 | 0.333 to 0.351 | **0.329: a floor** |

  With three seats at 300,000 iterations: production 0.354, vector 0.109, my first version 0.518.
- **The evaluator is right.** I play one file at one seat among five of another, exact over that seat's
  hands. The project's `table-match` agrees on the real tree: +19.5 +- 2.2 and -25.8 +- 2.3 against my
  +19.3 +- 0.9 and -25.3 +- 0.8. For the same error bar mine needs about 20 times less processor time.

### 4.2 How many times less processor time for the same result?

Real tree: six-lean, six seats, 100bb. One thread each. Production is `blueprint train` with the index
layout; its time is training alone. Three readings:

- **Head to head**: each file at one seat among five of the other, both ways.
- **Strong field**: each file at one seat among five of the longest vector file.
- **Exploiter**: a best response trained for 40 and for 120 processor seconds against each file.

Brackets are 95% ranges from the match errors only.

| Tree | Production run | Its time | Head to head | Strong field | Exploiter |
|---|---|---|---|---|---|
| k200 | 0.8M iterations | 171 s | **69** (66 to 73) | over 78 | about 20 |
| k200 | 3.2M | 740 s | **44** (43 to 46) | 78 (73 to 83) | **15 to 21** |
| k10 | 0.8M | 158 s | **81** (79 to 82) | 74 (68 to 79) | not read |
| k10 | 3.2M | 728 s | **60** (56 to 65) | 54 (49 to 60) | not read |

- **It shrinks here.** For 4.3 times more production time the head-to-head factor falls to 0.64 of itself on
  k200 and 0.74 on k10. The strong-field and exploiter readings on k200 show no clear fall.
- **Equal strength is not equal robustness.** The table below shows what the exploiter wins. The 20-second
  vector file about ties production's 3.2M file head to head, yet it loses 256 to the exploiter against
  137. The likely reason is coverage. After about equal time (720 and 740 s) the vector file holds more
  information sets (40.5M against 26.1M) but half as many decision points (0.50M against 1.02M of 6.93M),
  and unvisited ones are played uniformly.
- **At equal time the vector file is far harder to exploit**: at 720 s the same exploiter wins nothing.

| File | Training time | Exploiter trained 40 s | Exploiter trained 120 s |
|---|---|---|---|
| Production 0.8M | 171 s | +250 +- 4 | +351 +- 5 |
| Production 3.2M | 740 s | +65 +- 1 | +137 +- 2 |
| Vector | 10 s | +234 +- 3 | +334 +- 4 |
| Vector | 20 s | +161 +- 3 | +256 +- 3 |
| Vector | 45 s | +24 +- 1 | +146 +- 2 |
| Vector | 180 s | -5 +- 1 | +20 +- 1 |
| Vector | 720 s | -10 +- 1 | -4 +- 1 |

  A negative number means that the response hasn't learned enough to beat the file, not that the file
  can't be beaten. For scale, the project's longer BR6 won 115.7 against Mark 3's 16M file.
- **Against the dense layout, today's setting, divide by 1.9 on k200 and by 1.6 on k10.** Dense k200 doesn't
  fit on this machine, so I couldn't run it here.
- The exploiter's "about 20" at 0.8M is read a little past the shortest vector file I tested (10 s).
- Processor time is noisy on this shared machine: the same vector stage ran at 2,200 to 3,400 iterations a
  second. Read every factor as +- 25%. One training seed per file.
- **k10 is not the hard case.** I expected a smaller factor with 10 buckets and wrote so in the late-test
  folder's README. Head to head it is larger. So the late k10 test is not a lower bound for k200.

**The vector file's own curve** (bb/100 at one seat among five of the 720 s file, +- 0.5 to 1.1): 2 s
-100.8, 5 s -74.2, 10 s -55.5, 20 s -41.6, 45 s -32.7, 180 s -19.1. At the same strength, 4.3 times more time
gains 43 for the vector kernel and 54 for production. That gap is the shrinking.

### 4.3 Late training, in games small enough to get there on one core

All with 200 buckets and the six-test menu. "Iterations a set" is production's; Mark 3 has 0.74 at 1,024M
and 3.0 at 4,096M. Production here is its solver with the **dense** layout, so nothing needs dividing.

| Game | Sets | Production's iterations a set | Factor in play | Factor by exploiter |
|---|---|---|---|---|
| 6 seats, 10bb | 1.59M | 0.5 | 58 or more | 33 to 37 |
| 6 seats, 10bb | 1.59M | 2.2 | 70 to 78 | 40 to 61 |
| 4 seats, 100bb | 0.48M | 2.7 | 13 to 15 | not read |
| 4 seats, 100bb | 0.48M | 10.8 | 12 | not read |
| 2 seats, 100bb | 0.04M | 26 to 78 | not read | 2 to 3 |

- With six seats the factor held late, at a point where 4 times more production training was worth only
  +4 bb/100 (Mark 3's step from 256M to 1,024M was worth +3).
- With fewer seats it is much smaller. Most big pots after the flop have two or three players, so the
  six-seat row may flatter the real tree.

### 4.4 My best estimate for 1,024M and 4,096M iterations (ESTIMATED, not measured)

| At production's | Same strength, against index | Same exploiter loss, against index | The smaller one, against dense |
|---|---|---|---|
| 1,024M | about 15 (5 to 50) | about 10 (3 to 25) | **about 5 (1.5 to 13)** |
| 4,096M | about 12 (3 to 50) | about 8 (2 to 25) | **about 4 (1 to 13)** |

The last column is the one to plan with: a gate checks exploiters too, and dense is today's setting. It
assumes that one x86 thread's ratios carry over to 64 Arm threads.

How I get there, from 44 at 3.2M iterations over 4 to 5 more steps of 4:

- The head-to-head fall continued (0.66 a step): 8 at 1,024M, 5 at 4,096M.
- The two slopes at equal strength (each 4 times of production costs the vector kernel 5.7 times): 10 to 18,
  then 7 to 12.
- No further fall, as in the six-seat small game and the strong-field reading: 44 to 78.
- By exploiter: 20, then 15 to 21 on the real tree, 33 to 61 in the six-seat small game, 2 to 3 with two
  seats. No clear fall with training, but a lower start.

The centre is my judgement between these, not a fit. The range is wide because the step is long: Mark 3's
4,096M is 1,300 times past my last measurement.

**What would prove it wrong.** For the late k10 test on 4 threads I predict that the vector run ties
production's 64M file after 1 to 3 minutes and its 512M file after 7 to 35 minutes, head to head. So the
5-minute snapshot should beat the 64M file and the 60-minute one should beat the 512M file. If either fails,
my estimate is too high. If the 5-minute snapshot already equals the 512M file, it is too low.

### 4.5 What it buys

| | Today, index | Dense | Vector, at the exploiter's factor above |
|---|---|---|---|
| 1,024M-equivalent, 64 threads | 3,725 s, $1.70 | about 1,950 s, $0.90 | about 6 minutes (2 to 20), $0.20 |
| 4,096M-equivalent, 64 threads | 11,497 s, $5.10 | about 6,000 s, $2.70 if 1.92 holds late | about 25 minutes (8 to 100), $0.65 |
| 1,024M-equivalent on the real k200 tree in a free 4-core container | 15 hours | doesn't fit in 16 GB | about 1.5 hours (0.6 to 5) |
| 4,096M-equivalent, the same | 61 hours | doesn't fit | about 8 hours (2.5 to 30) |

- **On today's tree the money saved is a few dollars. That is not a reason to build it.**
- **The reasons are the lab and bigger trees.** The free lab could train the real 200-bucket tree
  overnight instead of a 10-bucket stand-in. A design priced at $39 to $157 (B) or $127 to $507 (C) would
  cost about a fifth to a quarter of that against the dense layout, with the same wide range.
- **It adds no strength of its own.** On today's tree it reaches the same place sooner.

### 4.6 Building it for real

| Part | File | Size |
|---|---|---|
| Per-board bucket rows (bucket of all 1,326 hands for each of 152,646 distinct boards, 0.2 GB) | new, `abstraction` | about 200 lines |
| Row reads and writes on the shared tables (copy through relaxed atomics into local buffers) | `cfr/src/store.rs`, `dense.rs` | about 110 |
| The traversal | new, `blueprint/src/vector.rs` | about 600 |
| Choice of kernel in the spec, run loop, a mark in checkpoint and file so runs can't be mixed | `spec.rs`, `train.rs`, `file.rs` | about 200 |
| Tests | | about 600 |

- **Time.** The prototype, its evaluator and the checks took about two hours in this session. The code
  is one session's work. The acceptance runs take longer: about 10 to 15 hours in a free container and
  one cloud calibration of an hour ($2 to $5). Allow two days from start to gate.
- **Threads.** The same design as now: shared tables, no locks, everyone stops at a discount. The first
  preflop decision points need a buffer per thread, merged every few thousand iterations, because every
  thread rewrites those same rows in every traversal.
- **Memory at 64 threads.** 35.5 GB with today's 12 bytes a slot, 23.6 GB with 32-bit sums from the
  flop on, plus 0.2 GB of bucket rows and a few MB a thread; about 6 GB more while a file is written.
- **Formats.** The dense layout already keeps all buckets of a decision point side by side, so
  checkpoint and strategy file can stay as they are.
- **Limits.** Rows hold bucket numbers in one byte: design B's 1,000 flop buckets need two. Unequal stacks
  (side pots) need a slower ending. Rake and antes are untested in the prototype.

**Acceptance tests, in order; each must pass before the next**

1. One deal, same sampled opponents' actions: the vector update of every set equals the sum of the
   scalar updates over the 666 hands, to 1e-9 in 64-bit, for 2 to 6 seats and three menus.
2. The scalar path stays bit for bit the same (`tests/golden.rs`).
3. Kuhn and Leduc, 2 and 3 seats: exact NashConv at or below the scalar trainer's at 10k, 100k and 1M
   iterations, three seeds; two-seat game value against OpenSpiel's.
4. Stop and resume gives the same file on one thread. 1, 4 and 64 threads at equal iterations play
   within the project's no-worse bar.
5. Same strength as production's own files at 256M and 1,024M: no-worse bar both ways, fresh deals, BR6,
   LBR6 fcpa6 and wide-T paired, no exploiter winning more.
6. Only then a new file trained by it goes through the ordinary promotion gate.

### 4.7 My attack on it

| Objection | What I know |
|---|---|
| **Shared errors.** In one traversal every hand sees the same opposing hands and board, so their errors point the same way and don't average out over a range. Production's do. Late in training this matters more, and there the vector kernel has fewer independent deals a second (2,000 to 2,900 against 4,200) | Probably why the factor shrinks. The 2012 paper on public chance sampling (Johanson et al.) saw it too: with few buckets, or in small games, plain sampling won. Against it: in Leduc the vector kernel needed 4 to 6.6 times fewer iterations from 1,000 all the way to 1M, with only 4 hands to gain from |
| **Coverage.** It updates many hands at fewer decision points, and an exploiter finds the gaps | MEASURED: it cuts the factor by up to 70% (4.2, 4.3). It should ease as coverage saturates, and did in the six-seat small game. A little extra exploration in the opponents' sampled actions might fix it (untested) |
| **The average is thin.** One sampled hand a node, about half of production's samples a second | Leduc shows the average is right. At short budgets most of the file must be the current strategy, since few sets get a sample (not counted) |
| **Memory at 35 GB** | It reads about 0.8 GB a second a thread, in rows, so 64 threads need about 50 GB a second (ESTIMATED). I ran it on 2.5 GB at most. UNKNOWN beyond |
| **64 threads** | MEASURED at 2 only: 1.94 times the speed, -0.65 +- 0.25 bb/100 at equal processor time. UNKNOWN beyond |
| **More than one memory node** | As far as I know the 64-core Arm machine is one socket. Check with `lscpu` on the next run |
| **One seed, one machine, a prototype** | True of every factor above |

## 5. Other findings about the trainer, ranked

Each with its evidence and the strongest argument against it.

| # | Finding | Evidence | Strongest counter-argument |
|---|---|---|---|
| 1 | **Training length on today's tree is nearly used up.** Money for training should go to a different tree or stay unspent | MEASURED: each 4 times more is worth 0.42 to 0.46 of the step before; the last was +1.46 +- 0.17 | At the tuning tables the last step still gave +1.97 +- 0.23, and the next costs about $12. As a cheap finishing touch it may pay |
| 2 | **More training has stopped lowering what the LBR6 exploiter wins** | MEASURED: LBR6 from 1,024M to 4,096M +0.00 +- 1.27 (fcpa6), +0.78 +- 3.52 (wide-T); lab wide-T rises 307 to 335 | The wide-T error bar is large, and the lab figure is k10 |
| 3 | **"Linear weighting" stops at 280M iterations, so 93% of the 4,096M run is plain MCCFR.** Test weighting to the end in the lab, $0 | The code (`mccfr.rs:940`) and the spec. The gain is ESTIMATED at up to 1.3 times the training | Pluribus did the same. The first 280M weigh only about 3.5% of the 4,096M average, so little is left to forget |
| 4 | **The lab's "18.4 times" mapping doesn't hold.** Iterations per information set is not the right scale | It predicted +3.6 for 1,024M to 4,096M; measured +1.97 +- 0.23 | The lab did get the sign and rough size of merged limps right (+2.8 to +3.5 in the lab, +4.6 at full scale) |
| 5 | **About a quarter of the time goes to work that isn't needed**: buckets and ranks for seats that have folded, pots for all seats, state copies | MEASURED profile; the saving is ESTIMATED at 1.2 to 1.35 times | Small next to the dense layout's 1.92, already taken, and it pays for itself only if much more scalar training is bought |
| 6 | **33.5M visited sets (18%) have no average** and are exported from a few noisy regrets | MEASURED, in the stage logs | Self-play almost never gets there, and no reading so far ties a loss to them |
| 7 | **One thread on the 64-core machine, and 64 threads against few at equal iterations, seem never measured** | I found neither in the logs | The results are good anyway, and lost updates are rare on a tree this size |

Nothing I found makes an existing file wrong. Items 1 and 2 change what to buy next; 3 to 7 are cheap to
fix or test.

## 6. What I would not do

- **Not quote 44 to 81 times as the saving for a real run.** Those are the first 0.1% of Mark 3's training.
- **Not replace the production trainer before the late test is read.** Until then the vector kernel is for
  short screens, best responses and matches.
- **Not buy 16 times more training on today's tree** ($60 for about +0.95) before a better tree is chosen.
- **Not average at the traverser's own nodes** ("own"): wrong in Leduc by a floor of 0.33 NashConv.
- **Not average several independent short runs** into one file. Averages of strategies from separate runs
  aren't an equilibrium approximation, and with several seats not even a sensible mix.
- **Not tune pruning, 16-bit regrets, variance-reduced baselines or a GPU port now.** The first is measured
  and worth little, the second doesn't fit the range, the other two have no evidence here.
- **Not judge a new tree at the lab's k10 alone** when its gain is under about 1 bb/100.

## 7. Where to spend

Prices use $0.024 a core-hour and today's trainer with the dense layout. Gains are bb/100.

| Budget | Best use | Expected gain | Sure? |
|---|---|---|---|
| **$50** | $0 to $2: the late test (section 8). About $12: 4 times more training on today's best file, as a finishing touch. The rest: one candidate tree (merged limps plus one more raise size after the flop) trained to 1,024M and read against exploiters | +0.65 (one seat among five) to +1.5 (tuning tables) from length; +2 to +5 at the tuning tables from the tree, if it keeps merged limps' measured +4.6 +- 0.45 | Length: fairly. Tree: UNKNOWN whether the extra raise closes the exploiters' +9.3 +- 3.4 |
| **$200** | The candidate tree that passes, to 4,096M iterations, with two training seeds and full gates. Design B only if a lab reading at k200 shows at least +1 first | +0 to +3 more | Weak: no reading of design B's strength exists yet |
| **$1,000** | **Not on training.** No curve here supports it: today's tree has about +1.2 left at any length | | If a bigger tree shows a gain that is still growing at 4,096M, I would change my mind |

For scale: search added +8.72 +- 1.23 over the same blueprint at the tuning tables, more than all the
training beyond 1,024M can. Pluribus's 12,400 core-hours are not a target: its tree was larger, and
today's file is past the point where length matters.

**What would change my mind**

- The late test shows a factor of 8 or more at 512M lab iterations: then train the bigger trees first,
  because their price falls by that factor.
- A tree with twice the slots gains more than +3 at equal iterations per decision point, with exploiters
  winning no more: then $200 to $500 on that tree is right.
- LBR6 or BR6 starts falling with length on some tree: then length is worth buying again there.

## 8. The cheapest decisive experiment

**Question: how much of the vector kernel's factor is left late in training?** The script is ready and
tried on k10; step 2 also needs Mark 3's files fetched.

| Step | What | Cost | Decides |
|---|---|---|---|
| 1 | The late k10 test the lead has queued: vector snapshots at 5, 15, 30 and 60 minutes against production at 64M to 512M | $0 | Whether any factor survives at 0.8 to 7 iterations a set |
| 2 | The same script on k200 for 4 to 10 hours on one 4-core container, against Mark 3's own 64M, 256M and 1,024M files | $0 plus fetching three files of 5.9 GB, about $2 or less | The factor on the real tree at the real length, with no extrapolation |

Step 2 is the one that settles it. Rule fixed now: at Mark 3's 1,024M, a factor of 4 or more against
the dense layout means build it; 1.5 to 4 means build it only if a bigger tree is chosen; under 1.5 means
drop it as a trainer and keep it for best responses, matches and short screens.

## 9. My two main recommendations, attacked and revised

**A. "Build the vector trainer."**

- The money saved on today's tree is a few dollars; the project has spent about $60 on everything.
- Against production at its best (dense) the late factor may be as low as 1, and dense is already there.
- At equal strength its files are easier to exploit, and the gates check that.
- A second training kernel has to be tested and kept in step for good.
- Every factor on the real tree is one seed, one thread, and the first 0.1% of Mark 3's length.

**Revised:** don't build it yet. Run the two late tests first; the rule is in section 8. Use the prototype
now only where a mistake can't reach an agent: matches between files on one tree (about 20 times less
processor time for the same error bar) and quick best responses.

**B. "Stop buying length; put the money into a better tree."**

- At the tuning tables the last step was worth +1.97 +- 0.23, and the next costs about $12. That is cheap
  strength by this project's standards.
- No better tree has passed every condition. Merged limps gained but lost more to exploiters. The extra
  re-raise lost 1.0 +- 0.5 in the lab, though LBR6-wide-T won 74 +- 4.5 less against it.
- Search is worth +8.7 +- 1.2 on top of the blueprint and may hide part of any blueprint gain. UNKNOWN.

**Revised:** choose the next tree in the lab first, for $0. Pay for one candidate only, up to $50. Then
train the winner 4 times longer as the last step, where $12 or so buys its +0.5 to +1.5.

## 10. Measured, estimated, unknown

| Measured | Estimated | Unknown |
|---|---|---|
| Convergence tables (section 2) | What more length buys | Any gain from design B's bigger tree |
| Profile and speeds (section 3) | Factors for items 2 to 5 and 8 in section 3 | Efficiency at 64 threads |
| Vector factors at 0.8M and 3.2M on two trees, and in three small games | Factors at 1,024M and 4,096M | The same factors with 64 threads and 35 GB of tables |
| Leduc: which averages converge | Cost and hours saved | Whether blueprint gains survive under search |
| Coverage: decision points and sets in each file | Visits per set at 4,096M | Whether extra exploration cures the coverage gap |

**What surprised me**

- Two files that tie head to head can differ by a factor of two in what an exploiter wins.
- The vector kernel's factor is as large with 10 buckets as with 200, against the 2012 paper and my own guess.
- In Leduc the vector kernel needs 4 to 6.6 times fewer iterations though a traverser has only 4 possible
  hands, so there is more to it than the number of hands.
- Training is so cheap (about $5 for the longest file) that it isn't what limits this project.

**One conflict to settle.** The repository's log for S_4 (`docs/research/runs/s1b/limp_review/mechanism/
results/train.jsonl`) shows the index layout, 12,181 processor seconds for 64M iterations and sha256
b6f846221912abb2... The lead reports the worker's S_4 as dense, 8,726 processor seconds. Those are
probably two trainings with one name. Check the sha256 of the file being played before using either time.

## 11. Files

All under `/tmp/claude-0/-home-user-pokerscribe/e1ef31d4-fe74-568d-aef4-ecab94dce7e2/scratchpad/audit/training/`.

| What | Where |
|---|---|
| Working notes | `notes.md` |
| Late-test folder (source, script, README) | `ship/` |
| Prototype and Leduc test | `engine_src/engine/crates/blueprint/examples/vec_lab.rs`, `engine_src/engine/crates/toygames/examples/vec_leduc.rs` |
| Real tree: trainings, matches, best responses, coverage | `logs/real_prod.log`, `real_vec*.jsonl`, `real_eval5.jsonl`, `real_tm.jsonl`, `real_br*.jsonl`, `cover.jsonl` |
| k10, six seats at 10bb, four seats, Leduc | `logs/k10_*.jsonl`, `s6*.jsonl`, `t4opp*.jsonl`, `leduc2.txt`, `leduc3.txt` |
| How a tie is computed | `runs/tie.py` |

`real_vec_first.jsonl`, `real_vec2.jsonl` and `real_eval1` to `real_eval4` are from runs with a weaker discount
than meant (my bug, worth about 2 to 4 bb/100 at 180 to 720 s). The report uses only the reruns.
