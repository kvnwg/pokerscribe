Working report of one lane of the audit (23 December 2026), as it was handed in. Later results may have
overruled parts of it: `../REPORT.md` and `../APPENDIX.md` are the final word. Paths starting with `A/` were
the audit's working folder.

# Evaluation and statistics: audit report (23 Dec 2026)

Lane: do the tests measure real improvement, are the error bars right, and how can the same
evidence be had for less compute. Everything ran in this container on one thread, $0. The repo was
not changed and nothing was published or launched. bb/100 throughout, ± one standard error (SE).

How far to trust each figure:

- **M**: measured by me, from the raw rows in the repo or from a small run of mine.
- **R**: measured by the project; I read it and did not re-derive it.
- **E**: estimated: a calculation or simulation from measured inputs.
- **U**: unknown.

## 1. Verdicts

1. **The error bars over deals are right.** The error bars that are wrong are two others: the one
   for "this training recipe is better" (about 1.1 to 1.7 times too small), and the missing one for
   "better against bots we didn't pick" (up to 8 times larger than the one printed).
2. **The seven tuning tables are a precise answer to a narrow question.** Two training gains come
   79% to 98% from one table of calling stations. The same tables gave +13.7 ± 4.5 to a searcher
   that loses 24.9 ± 7.4 among copies of its own base.
3. **The held-out tables are nearly the same bots.** They test off-menu bet sizes, not a new kind
   of opponent.
4. **No board and no LBR6 exploiter is safe alone.** Purification read better among copies (+2.49 ±
   0.25) and harder to beat by wide-T (-11.0 ± 2.4), yet a best response wins 254 more against it.
   Best response (BR6) is a condition only for storage changes; elsewhere it is only reported.
5. **The S1b gate can't be won by an equilibrium-style agent from where the project stands.** A
   searcher that is truly +3 better at every board passes 0.14% of the time (E). Measured from the
   incumbent's real position, no gain under about +16 passes at all (E).
6. **Evaluation compute is not the bottleneck for blueprints** (about $0.60 a base gate, R). For a
   searcher it is, and 89% of that is three exploiter readings that are not allowed to stop early.
7. **The largest savings are in decisions, not in hands**: test candidates together, pool the two
   readings, stop early, and stop asking one question of the wrong opponents.

## 2. Are the standard errors right?

The unit is the deck: one deal played in six seats. Bots are static (`bot_decide`, seven numbers a
style, no memory with profiles off), so hands don't depend on each other across decks. The six
replays of a hand are averaged inside the deck.

Re-derived from the judged search run's raw rows (35,000 decks), M:

| Figure | Mean | Published SE | Resampling decks | Resampling shards | Hands as units |
| --- | --- | --- | --- | --- | --- |
| Search minus R+ | +8.72 | 1.23 | 1.19 | 1.28 | 1.22 |
| Search with preflop minus R+ | +7.97 | 1.24 | 1.26 | 1.25 | 1.24 |
| R+ minus B0 | -14.63 | 1.13 | 1.12 | 1.13 | 1.11 |

- Tails are heavy (kurtosis 29 to 35) but harmless at this size: the resampled 95% interval for
  search is +6.36 to +11.06, the normal one +6.31 to +11.13. One deck moves the figure by at most
  0.11.
- The luck adjustments add no visible bias: raw, adjusted and replayed figures agree (12 checks,
  largest z 2.08).
- The LBR6 report's SE, recomputed from its deal rows, is identical (7.666).

What is wrong:

| Problem | Size | Effect |
| --- | --- | --- |
| **G4 (1 Dec) used one seed for all tables**, so tables share decks | True SE 3.08 and 3.05, printed 2.35 and 2.32 (31% too small), M | The verdict stands. Later runs use a seed a table, but `compare.py` line 225 still leaves the table out of the hand seed |
| **Recipe comparisons (3 runs against 3)** use the spread of the runs only. All runs play the same decks, so an error shared by an arm is invisible | True SE 1.07 to 1.32 times the expected one at the tables, 1.14 to 1.68 at LBR6-wide-T, M | A false "ahead" happens 3.0 to 5.1% (tables) and 3.6 to 8.6% (wide-T) of the time, not 2.5%. No main crossover verdict flips |
| **No error term for the choice of lineups** | Next section | Every "better" means "better at these seven tables" |

Fix for recipes: SE² = (deck-level SE of the arm contrast)² + run-to-run variance x (1/m + 1/n).

## 3. What the seven tuning tables measure

### 3.1 Where each gain comes from (M)

| Change | mixed | stations | nits | tags | lags | maniacs | fish247 | Pooled |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Search minus R+ | +1.9 | +6.4 | +9.5 | +9.5 | +9.0 | +17.2 | +7.5 | **+8.72** |
| Merged limps minus control, 2,048M lab, 3 runs each | +4.5 | +6.1 | +4.5 | +3.7 | +3.7 | -0.9 | +2.9 | **+3.48** |
| 2,048M minus R+ (repeat, "failed") | +0.8 | **+5.4** | -0.5 | +0.2 | -0.1 | -0.8 | +0.5 | **+0.79** |
| 4,096M minus R+ (both readings) | +0.7 | **+10.5** | +0.8 | +0.1 | -0.3 | **-2.5** | +2.9 | **+1.74** |
| Re-raise menu minus control, 1,024M lab (rejected) | -0.6 | -3.4 | -2.4 | -2.5 | -2.2 | +1.3 | +0.5 | **-1.31** |
| Read rule N with purification P minus Mark 3 (screen, R; N was kept) | +17.6 | +8.3 | +2.4 | +11.3 | +31.9 | **+78.1** | -1.5 | **+21.2** |
| R+ minus B0 | -10.8 | **-57.6** | +9.3 | +6.7 | -8.1 | -25.6 | -16.4 | **-14.63** |

- Stations gives 98% of the 2,048M gain and 79% and 95% of the two 4,096M readings. Without it they
  are +0.02 ± 0.27 and +0.29 ± 0.23.
- **Share of the pooled variance** (search row): stations 51%, maniacs 15%, mixed 12%, lags 7%,
  fish247 7%, nits 4%, tags 3%. Half of the compute buys precision about one style.

### 3.2 The missing error: other lineups (M, the spread between tables; indicative, 6 degrees of freedom)

| Change | Pooled | SE over decks | SE for new weak-bot lineups | t | Without stations |
| --- | --- | --- | --- | --- | --- |
| Search minus R+ | +8.72 | 1.23 | 1.73 | 5.0 | +9.12 ± 1.00 |
| Merged limps, 2,048M | +3.48 | 0.54 | 0.82 | 4.3 | +3.05 ± 0.49 |
| 4,096M minus R+ | +1.74 | 0.28 | **1.57** | 1.1 | +0.29 ± 0.23 |
| 2,048M minus R+ (repeat) | +0.79 | 0.33 | **0.80** | 1.0 | +0.02 ± 0.27 |
| R+ minus B0 | -14.63 | 1.12 | **8.53** | -1.7 | -7.47 ± 1.06 |

So search and merged limps are broad gains. More training is, at these tables, a gain against
callers. A repeat on fresh decks can't show this, because the lineups repeat too.

### 3.3 The boards disagree

| Change | Seven tables | Among copies of its base |
| --- | --- | --- |
| Read rule N | +21.8 | +0.22 ± 0.29 |
| Purification P (dropped 4 Dec) | -0.41 ± 0.76 | **+2.49 ± 0.25** |
| Search, original lab file | +13.44 ± 2.14 | +0.07 ± 3.67 |
| Search, merged-limp lab file | **+13.68 ± 4.45** | **-24.9 ± 7.4** |
| Merged limps, lab file | +3.40 ± 0.63 | +0.73 ± 0.17 |
| 2,048M (both readings pooled) | +1.07 ± 0.28 | +1.24 ± 0.17 |
| 4,096M | +1.74 ± 0.28 | +1.46 ± 0.17 |

(R, except the pooled figures.) The defect repeats on a second lab base (-24.0 ± 7.4). It has not
been read on Mark 3. Neither board can replace the other: the tables miss defects among strong
players, copies on the same menu miss anything about off-menu bets, and copies *liked* purification,
which a best response beats by 254.0 ± 1.2 more on Mark 3 and 348 ± 3 more in the lab.

### 3.4 Is the equal-weight mean a sound headline for "the strongest six-max engine"?

No. It is a sound *no-worse* check and a sound measure of play against weak bots. Reasons: the
tables are soft (raw win rates B0 +43.2 ± 2.1, R+ +27.6 ± 2.5, search +41.0 ± 3.0, M), B0 was tuned
on them, one style drives half the variance and most of two gains, and they passed the defect above.

### 3.5 How many decisions, and what bias

- About **60 candidate comparisons** since 1 Dec on the same seven tables, plus about 12 options of
  the rule engine (my count from `experiments.md`). The repo keeps 1,771 raw table files for 33
  distinct agent pairs (M, a lower bound).
- Decks are fresh each time, so the bias from *noise* is only the usual first-reading shrinkage:
  2,048M 1.73 to 0.79 and 4,096M 2.55 to 1.74 (x0.46 and x0.68). Lab search went from 13.44 to 8.72
  at full scale (x0.65), on another base, so not only noise.
- The bias toward *these lineups* is not removed by any repeat. Taking the best of 8 similar ideas
  carries about 1.4 times the lineup SE, so about **+1 to +2.4 bb/100** that would vanish at new
  lineups (E).
- One change was read on both sets, read rule N: about +22 on tuning and about +26 on held-out
  tables, so it carried over (R). I found no base or searcher since then read against its incumbent
  anywhere but the seven tables and copies.

### 3.6 The held-out tables

- Same `bot_decide`. All seven numbers of every held-out style lie inside the tuning styles' range.
  The nearest tuning style is at distance 0.13 to 0.32; tuning styles are 0.11 to 0.40 from each
  other (M). Station and fish247 are only 0.11 apart, so callers fill 2.2 of the 7 tuning tables.
- `switchers` is literally station and maniac by turns. `wildcards` is five fixed random draws of
  the same seven numbers.
- New in them: over-bets, tiny bets, traps, style changes.
- R0-P minus B0, two readings each: tuning -18.7 ± 2.0, held-out -18.7 ± 2.6. That is no sign of
  overfitting, and also what one expects when both sets sample one population.

## 4. The exploiter gates

Condition: excess De + 1.96 SE < limit, 10 for fcpa6 and 20 for wide-T and wide-H.

### 4.1 Power (E, from measured SEs)

| Design | SE | Pass if truly equal | If excess is half the limit | At the limit |
| --- | --- | --- | --- | --- |
| fcpa6, 20,000 deals (old) | 3.38 | **0.84** | 0.32 | 0.025 |
| fcpa6, 100,000 (since 22 Dec) | 1.51 | 1.00 | 0.91 | 0.025 |
| wide-T, 6,000 (old) | 8.64 | **0.64** | 0.21 | 0.025 |
| wide-T, 22,000 (since 22 Dec) | 4.51 | 0.99 | 0.60 | 0.025 |
| S1b's sizes | 2.67 / 5.33 | 0.96 | 0.47 | 0.025 |

- At the old sizes an equally robust file failed at least one condition 49% of the time (R). The new
  sizes fix that for about $0.99 a gate. Good decision.
- Training noise remains: files of one recipe differ by about 5 to 7 bb/100 on wide-T, so an equally
  robust *recipe* still fails one reading 9 to 15% of the time.
- 4,096M was stopped on 17 Dec by +10.32 ± 6.59 and read +0.78 ± 3.52 on fresh deals. That false
  fail held the file back until 23 Dec.

### 4.2 What they can and can't detect

| Test | Known answer | fcpa6 | wide-T | ABR6 (learned) |
| --- | --- | --- | --- | --- |
| 1M against 16M lab file. BR6: 224 against 38, so the 1M file is far weaker (R) | 1M weaker | 47.8 against 58.5, **reversed**, z -3.4 (also reversed in an earlier pair) | right, z 4.4 | right, z 53 |
| **Purified against plain.** BR6: +254 on Mark 3, +348 in the lab (R) | Purified far weaker | right, +30.3 ± 1.3 (lab) | **wrong way on Mark 3, -11.0 ± 2.4**; lab +4.5 ± 5.6 | not read |
| My 0.3M against 1.2M lab file (M) | 0.3M weaker | right, 131 against 43 | | |
| Merged limps against standard, lab (R) | not known | worse, +5.77 ± 1.43 | better, -29.9 ± 6.6 | better, -10.3 ± 4.2 |

- **Each LBR6 setting has ranked one huge known gap the wrong way, in opposite cases.** They back each
  other up; neither is enough, and dropping either one loses a case the other missed.
- fcpa6 plays the incumbent's own preflop, then only pot or all-in, one step ahead. It can't punish a
  preflop leak.
- BR6 is the reference here: a best response trained inside the file's own game. So it can only compare
  two files of the *same* game (more training, purification, storage), and it knows nothing of
  off-menu bets. In the base gate and S1b it is reported, not a condition. One run on two Mark 3 files
  costs about $1.70 (R: $3.32 for two runs).
- What fcpa6 found in merged limps is real but local (limped flops of three or more, +6.34 ± 0.40).
  "More exploitable overall" is not supported.
- All of them are lower bounds from one seat, and the *difference* of two lower bounds is not a bound
  at all. A pass says "this exploiter wins no more", nothing else.

### 4.3 Do they block the wrong things, and are they worth it?

- For blueprints: worth it, they cost cents, and fcpa6's veto is what stops a file like the purified
  one. But Route L (+4.61 ± 0.45 over the 4,096M file, z 10)
  was stopped by two noisy readings, +9.27 ± 3.38 and +11.89 ± 8.64. The same estimates would still
  fail at the new sizes, narrowly (12.23 and 20.73). Fresh deals would decide; nobody has read them.
- **The gate reads the noisier of its two estimators.** A6 (score each showdown against every hand
  the opponent could hold) is computed in the same run at no cost. Its variance on the paired
  difference is 0.69 of all-in equity's on blueprints, 0.71 to 0.79 on searchers (M).
- **Bias check for A6, new (M).** Blueprints, every report in the repo pooled: fcpa6 -0.17 ± 0.31
  (18 seeds), wide-T +0.18 ± 1.58 (27 seeds). Searchers, wide-T, in the paired difference the gate
  reads: seven contrasts on 48,000 deals, largest z 0.96; three on 12,000 deals, largest z 1.44. One
  warning: the *level* on one searcher is off by -3.30 ± 1.61 (z -2.1). fcpa6 and wide-H on a
  searcher are not measured (U). The owner declined A6 as the decider on 8 Dec, before these checks existed.
- **For a searcher they are 89% of the S1b gate's CPU** (R), because "exploiter conditions are read
  once". In the lab, search cuts wide-T's winnings by 170 ± 7. A test of "not 20 worse" on an agent
  that is 170 better needs about 650 deals, not 21,600 (section 6).

## 5. The full S1b gate

Every gated condition, each passed once and then repeated on fresh seeds:

| # | Condition | Bar | Size: blueprint / searcher at edge 5 |
| --- | --- | --- | --- |
| 1 | One seat among five B0 | z >= 2.5 | 268,000 / 42,900 deals |
| 2 | Four held-out tables pooled, against B0 | z >= 2.5 | 1,230,000 / 197,000 hands |
| 3 | One seat among five Mark 3 | z >= 2.5 | 1,072,000 / 58,000 deals |
| 4 | fcpa6 against the fixed anchor | bound < 10 | SE 2.67 |
| 5 | wide-T | bound < 20 | SE 5.33 |
| 6 | wide-H (first use is the gate) | bound < 20 | SE 5.33 |

Around them: leave-one-out first; a written investigation of any of 11 tables whose lower bound is
under -2; reported rows for C against R0 at every table, rake and BR6. The investigation trigger
fires with no real regression 83% of the time at SE 2.0, 48% at 1.0, 2% at 0.5 (E).

### 5.1 Chance to pass everything (E)

| True edge | Blueprint sizes | Searcher sizes |
| --- | --- | --- |
| 0 | about 0 (3.9e-5 for each strength condition alone) | about 0 |
| +2 at every board | 0.33 | 0.00001 |
| **+3 at every board** | **0.78** | **0.0014** |
| +5 | 0.80 | 0.27 |
| +8 | 0.80 | 0.79 |

- 0.80 is the ceiling for an agent exactly as robust as the anchor (six exploiter readings at 0.963).
  A searcher that is truly harder to exploit is not held back by them; then +3 passes 0.18% and +5
  passes 34%.
- Half a chance needs +2.2 (blueprint) or +5.7 (searcher). At the cheaper "edge 10" sizes +5 passes
  0.01% and +10 passes 21%.

### 5.2 Chance from where the incumbent really stands (E)

Condition 2 asks for a win over B0 at bot tables. R0-P stands at -14.9 ± 3.5 there (4 Dec; -18.7 ±
2.6 with 3 Dec).

| True gain over the incumbent | Blueprint sizes | Searcher sizes |
| --- | --- | --- |
| +3 or +8.7 (search as judged) | 0 | 0 |
| +16.2 (search, limps and training, if they add up fully) | 0.11 | 0.002 |
| +20 | 0.80 | 0.53 |

**The gate is not winnable in practice for an equilibrium-style agent.** An equilibrium strategy
doesn't chase the most money from bad players; B0 does, and was tuned on such bots. The project's own
rule already says a candidate needs an expected +19.8 to clear this bar (R). The false-pass risk is
not the gate's problem: a no-better agent can't pass. The risk is the base gate's: a file whose only
gain is +10 at stations passes it 86% of the time, and one with +2 at the tables and -1.5 among
copies 99% (E, section 7.3).

### 5.3 "Twice at 2.5" is an expensive way to be strict (E)

Against one pooled reading of the same hands: where the pair passes 64% of the time, one pooled test
passes 78% at the *same* false-pass chance (z 3.95) and 95% at a false-pass chance of 0.1% (z 3.09).
For 80% power the pair needs 1.8 times the hands of the pooled test at 0.1%. Example: 2,048M "failed"
its repeat at z 2.40; both readings together are +1.07 ± 0.28, z 3.85, and the arena reads z 7.3.
That is no reason to re-read it, but it shows the cost.

## 6. Cheaper evidence

Compute at equal precision; 1.00 is today's design.

| Idea | Compute | Status | Verdict |
| --- | --- | --- | --- |
| **Early stopping of exploiter readings** (5 looks, from 3% to 100% of the deals) | wide-T 0.03 if the true excess is -170, 0.12 at -50, 0.64 at 0; fcpa6 0.26 at -10. Passes an equal agent 0.93 instead of 0.96 | E. False passes held at 2.2 to 2.8% when I resampled the lab's real deals (nominal 2.5%, M) | **Do it.** S1b's searcher gate: about $134 to about $50 if the lab's effect carries over, about $100 if De is 0 |
| **Early stopping of strength readings** (adopted 3 Dec) | 0.74 with no edge, 0.94 at the sized edge, 0.67 at twice it, 0.51 at three times | R | **Use it.** No paid gate since 3 Dec has |
| **Many candidates in one shared run** | 8 blueprints: 5.0 readings instead of 9.5 to 10.1 for the same gain adopted. 4 searchers: 3.0 instead of 4.3, adopting 2.1 of 3.1 bb/100 available instead of 0.9 | E, simulated | **Do it** |
| **AIVAT for a searcher in the arena** | 0.52; with the base's known-zero result as a control, **0.41** | M, lab; no bias in 5 arms (largest z 0.61) | **Validate, then use.** The running test's 24,000 deals would be about 10,500 |
| Same control on all-in equity | 0.77 | M | Free after the running test, reported beside |
| Common random numbers (same decks, keyed bot draws) | 0.42 to 0.68 of two separate runs; 0.10 to 0.12 with all-in equity and replays on top. LBR6 paired by deal: 0.21 to 0.25 | M | Already on |
| **A new lineup for every deck** (a fixed population mixture, sampled) | Same compute; the SE for "new weak-bot lineups" falls from 1.57 to about 0.4 for the 4,096M contrast | E | **Do it** (section 7) |
| A6 as the exploiters' figure | 0.69 blueprint, 0.71 to 0.79 searcher | M | Do it after one check |
| Shared randomness in the blueprint arena | 0.70 | R, validated, not switched on in the jobs | Switch it on |
| Neyman split across tables, by spread and cost | 0.79 searcher, 0.93 blueprint; with the best replay count a table 0.76 and 0.88 | M | Only if the seven tables stay the headline |
| Control variate at the bot tables | Bound 0.35 searcher, 0.13 blueprint. Removing half to 70% of the luck: 0.73 to 0.61, and 0.60 to 0.43 | Bound M, gain E | Later: new code and a new validation |
| All-in equity | 0.66 to 0.71 of raw variance | M | Already on |
| Replays a deck (6 now) | 3 or 4: 0.95 to 1.02; 1: 1.30 to 1.63 | M | Already right |
| Stratify by "did the two agents part" | None: hands that don't part already score 0 and cost little | M | Skip |
| **Importance sampling of big pots** | Perfect foresight 0.15 to 0.41. With what is known at the split (street, pot): **0.94 mixed, 0.86 tags, 0.99 stations** | M, on tiny lab files | **Skip.** 1% of hands hold 57 to 97% of the variance, but the pot at the split doesn't tell which |
| Coupling the two agents' random draws better | Parted decisions x0.82 to 0.84 | M, tiny lab files | Cheap, small; second line |
| Reuse the incumbent's rows | About $0.07 a blueprint gate | E | Fine for a screen, not worth design effort |
| Drop stations from the headline | 0.52 to 0.69 | M | Changes the question; a new population is the honest form |

Two warnings:

- **Small trainings pick wrongly.** The re-raise menu read -7.5, -3.9, -2.2, -1.3, -1.0 at 64M to
  2,048M, merged limps +0.3, +2.1, +2.3, +2.8, +3.5 (M). Screen by *evaluation* hands, not by cutting
  training below about 256M to 512M lab iterations.
- **Money isn't what is short**: about $59 of $2,000 is spent (R). For blueprints, spend more hands,
  not fewer.

Calendar: 2,048M, 4,096M and Route L's file all existed on 17 Dec. They went through four separate
gates, two on 17 Dec, one on 22 and one on 23 Dec, and Route L's question is still open. One shared run
at today's sizes on 17 Dec would have cost about $2.50 (E). About 2.5 of the six days were a
forced stop.

## 7. A testing framework

### 7.1 Tiers

| Tier | What runs, with its SE | Cost (E) | Decides |
| --- | --- | --- | --- |
| **0. Sanity**, every build | Legality; an agent against itself is exactly 0; spot bank; off-tree share; searcher's untrained rows | $0, minutes | Fix or go on |
| **1. Shared screen**, once a cycle, all candidates and the incumbent together | Blueprints: one candidate among five incumbents *and* one incumbent among five candidates, 1M deals each (SE 0.25 to 0.29); 260,000 hands on new bot lineups (0.8). Searchers: 6,000 arena deals (2.5), 52,000 hands (1.7 to 2.5) | 8 blueprints $1 to $2, under 1 h. A searcher about $1.30 to $2.60 | Drops the worse half and anything that collapses. **Promotes nothing** |
| **2. Confirm**, at most two finalists, fresh deals, one test with four looks | Blueprints: 3M arena deals a pool and seating (0.17), 1.05M hands on new lineups (0.39), fcpa6 100,000 and wide-T 22,000 on A6, **BR6 if the game is unchanged**. Searchers: 24,000 arena deals with AIVAT and control (1.24), 210,000 hands (0.8 to 1.2), exploiters with early stops | Blueprint $2 to $4. Searcher $8 to $15 if clearly robust, $16 to $32 if not (S1b today: $129 to $252) | **Promotion**, by 7.2 |
| **3. Milestone**, each major version | Held-out tables, B0, wide-H, ABR6 with a long budget, BR6, heads-up Slumbot, decision speed. Sealed set only at final validation | $5 to $20 | Reports; a clear failure goes to the owner |

### 7.2 The promotion rule at tier 2

1. **Win somewhere**: z above about 3.3 at the last look, on the bot lineups *or* among strong
   opponents (0.05% each, 0.1% together, looks included). A win among strong opponents must also
   show, z >= 2, against the pool from other trainings.
2. **Lose nowhere**: 97.5% lower bounds above -2 (lineups) and -0.75 (strong opponents). For a
   searcher -3 and -3, which its sizes can support.
3. **No easier to exploit**: De + 1.96 SE < 10 (fcpa6) and 20 (wide-T) as today, against one fixed
   anchor, with early stops. **BR6 becomes a condition whenever candidate and anchor share a game**
   (limit for the owner; 5 would do). ABR6 joins for changed games and searchers once it has passed
   its Mark 3 check (about $1.60).
4. **No separate repeat.** The looks are played in two halves on two machines, which must agree
   within 3 SE. That keeps what the repeat really protects against: a wrong file or a bad build.
5. The seven tuning tables are played and reported for two more cycles, for continuity.

### 7.3 Would it have judged past cases better? (E)

Chance to pass, with the measured effects put in as the truth:

| Case | Base gate today | Proposed |
| --- | --- | --- |
| No better, no worse | 0.00004 | 0.001 |
| About the 2,048M gain (+1.1 tables, +1.2 copies) | 0.46 | 1.00 |
| +1 everywhere | 0.37 | 1.00 |
| +2.5 among copies, truly no easier to exploit | 0.00 | 0.98 |
| **Purification** (+2.5 among copies, BR6 +254) | 0.00 | 0.00, but **0.98 if fcpa6 had no veto** and BR6 no say |
| Gain against bots only (read rule N) | 0.99 | 1.00 |
| **Searcher with the multiway defect** | **1.00** | **0.00** |
| **+2 at the tables, -1.5 among copies** | **0.99** | **0.00** |
| +10 at stations only | 0.86 | 0.07 |
| Searcher, +3 everywhere (searcher sizes) | 0.44 | 0.50 |

This is a back-test on cases I had already seen, so it shows the rule is sensible, not that it is
proven.

### 7.4 Against overfitting to the bots

- **A new lineup for every deck**, drawn from a written generator. `wildcard(j)` in
  `tools/simulate.py` already draws the seven numbers; it needs j from the deck's seed instead of
  five fixed bots. The deck's SE then already contains the choice of lineup.
- **Three separate ranges of generator seeds**: tuning, judging, sealed.
- **At least two other bot families** in the lineups: B0, the arena's built-in bots, old blueprints
  with other menus, trained ABR6 exploiters.
- **Strong opponents from different trainings**: R+, 4,096M, Route L's file, the lab arms.
- **A ledger**: how many candidates each board has judged. The number tested goes into the report.
- The confirm never reuses the screen's deals, so picking the best of eight costs no bias.

## 8. Attacking my own top two

### 8.1 "Judge on new lineups and strong opponents, win somewhere and lose nowhere"

| Attack | Holds? | Revision |
| --- | --- | --- |
| Random lineups still run the same `bot_decide`. The new SE covers one family of weak bots, not players | Yes | Two other code families are a condition of the change, not an extra |
| **It would have promoted purification**, the change a best response punishes most, on +2.49 ± 0.25 among copies. wide-T would have waved it through | **Yes. My first version made fcpa6 a mere diagnostic and left BR6 out, and it fails here** | BR6 is a condition whenever the game is unchanged. fcpa6 keeps its veto. A win among strong opponents counts only if it also shows (z >= 2) against the pool from *other* trainings |
| I built the rule after seeing the cases | Yes | Only for tests registered later. No old verdict is re-read. First use is a reported pilot beside today's gate |
| The limits -2 and -0.75 are my choice | Yes | They are the owner's to set. The pilot shows what each would cost |
| It is easier to pass than today | Yes: 0.1% false passes instead of 0.004% | Fair price for tiny steps, which are cheap to undo. Keep the stricter bar for a public claim of strength |
| It loses comparability with 60 past readings | Partly | The seven tables stay as a reported row for two cycles ($0.42 each time) |
| The -24.9 defect is a lab result on two merged-limp files | Yes, and the running test reads S_off and S_fix, not S | The claim is "the tables can pass such an agent", not "Mark 3's searcher has it" |

### 8.2 "Read the exploiters on A6, with early stops"

| Attack | Holds? | Revision |
| --- | --- | --- |
| The lab's -170 may not carry over to Mark 3 | Yes, unknown | Quote the saving as a range: 36% if De is 0, 97% if it is -170. Size the largest N for De 0 |
| Early looks could pass agents by luck | No: 2.2 to 2.8% false passes on the lab's real, heavy-tailed deals | Bars fixed in advance: z 3.62, 3.19, 2.80, 2.48, 2.06 at 3, 10, 25, 50, 100% |
| A stop at 650 deals leaves De ± 30, useless as a measurement | Yes | Gate on the stop, then let the reading run on to a fixed small size for the record |
| A6 may be biased on a searcher | Not shown in paired differences; one level figure at z -2.1 | Two steps. Early stops on all-in equity need no validation and give most of the saving: **do them first**. A6 decides only after S1b's searcher readings show the paired gap within 2 SE for fcpa6 and wide-T, at $0 extra |
| Faster tests of a weak exploiter are still tests of a weak exploiter | Yes | Spend part of the saving on ABR6 |
| fcpa6 ranks files wrongly, so why keep it? | It was right on purification, where wide-T was wrong by about 265 | Keep it as a veto. Before ABR6 replaces it, ABR6 must rank *both* known cases: 16M against 1,024M, and purified against plain |

### 8.3 What I recommend after the attack, in order

1. **Now, $0**: turn on the early stops already adopted; put the table in `compare.py`'s hand seed;
   print the lineup SE beside the deck SE; fix the recipe SE; shared randomness on in the arena jobs.
2. **Next cycle, about $2 to $5**: a reported pilot of tier 1 on the files that exist (R+, 2,048M,
   4,096M, Route L's), on new lineups and both seatings. It decides nothing; it shows whether the
   training gain exists away from stations.
3. **For the owner**: replace S1b's condition 2 ("beat B0 at the held-out tables") with "beat the
   incumbent there and don't lose to B0 head to head". Without this, buying the S1b gate is close to
   buying a certain fail.
4. **For the owner**: exploiter readings may stop early; BR6 becomes a condition for same-game changes;
   one pooled test instead of "twice"; the two-board rule. All prospective.

On the four proposals of 22 Dec: 1 (varied opponents) yes, with new lineups and not fixed ones; 2
(both seatings) yes; 3 (one fixed anchor) yes; 4 (fcpa6 as a diagnostic) **no, not now**: the
purification case shows its veto is earning its place.

## 9. Unknown, and the cheapest way to find out

| Unknown | Cheapest test |
| --- | --- |
| Whether S_off or S_fix gains on Mark 3, at tables or among copies | Running since 23 Dec |
| What any exploiter wins from a full-scale searcher | The planned second stage; with early stops, a few dollars |
| Whether training's gain exists at new lineups | The pilot above, about $1 |
| Whether Route L's file is really more exploitable | Its two readings on fresh deals at the new sizes, newly registered, $0.15 to $0.25 |
| A6 on a searcher for fcpa6 and wide-H | Free with the second stage's rows |
| AIVAT at bot tables | New code; not before the pilot |
| How any of these boards relates to strength against strong outside six-max players | **Nothing in the repo measures it.** Heads-up Slumbot is the only outside opponent so far |

## 10. What surprised me

1. The tables gave +13.7 to an agent that loses 24.9 among copies of its base, and copies gave +2.5 to
   a change that a best response beats by 254. Each board has passed something bad.
2. A searcher truly +3 better everywhere passes S1b once in about 700 tries.
3. Early stopping was adopted on 3 Dec and no paid gate has used it.
4. Both LBR6 exploiters have been wrong about a huge known gap: fcpa6 rates a nearly untrained file as
   harder to beat than one trained 16 times longer (best response: six times easier), and wide-T
   rates Mark 3 purified as harder to beat (best response: 254 bb/100 easier).
5. The gate reads the noisier of two figures that come out of the same run.
6. 1% of the hands hold 57 to 97% of the variance, yet sampling big pots gains almost nothing.
7. The held-out bots sit inside the tuning bots' range on all seven numbers.
8. The replay count, the luck adjustment and the deck-level error bars are close to the best possible.

## 11. Reproduce

Folder: `/tmp/claude-0/-home-user-pokerscribe/e1ef31d4-fe74-568d-aef4-ecab94dce7e2/scratchpad/audit/stats/`,
outputs in `out/`.

| Section | Scripts |
| --- | --- |
| 2 | `se_judged.py`, `g4.py`, `unbiased.py`, `xo2.py` |
| 3 | `shares.py`, `hetero.py`, `styles.py`, `levels.py`, `count_cmp.py` (run from the repo root) |
| 4 | `expl.py`, `lbr_est.py`, `a6val.py`, `a6search.py`, `a6fcpa.py` |
| 5 | `gate.py`, `seq_select.py` |
| 6 | `alloc.py`, `var_decomp.py`, `tails.py`, `is_read.py`, `mw2.py`, `select.py`, `seq_expl2.py`, `seq_boot.py` |
| 7 | `twoboard.py`, `tiers.py` |
