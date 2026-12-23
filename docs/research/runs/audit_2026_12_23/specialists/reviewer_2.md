Working report of one lane of the audit (23 December 2026), as it was handed in. Later results may have
overruled parts of it: `../REPORT.md` and `../APPENDIX.md` are the final word. Paths starting with `A/` were
the audit's working folder.

# Critic 2: an attack on the audit's plan

23 December 2026, written 11:32 to 11:45 UTC, with the audit's results up to 11:37. bb/100, "±" is one standard error. "Lab" is a k10 file on this machine.
Everything I ran is in this folder (section 6). I changed nothing outside it.

## 0. Verdict

- **The add-on should not be the main project.** Its gain appears when the player at the table is one its library already describes, and shrinks to about nothing, or a loss, when he isn't.
- **A better base file is the only change measured so far that never lost at any kind of table**, strong or weak. It should be the main project. Longer training alone now gives little (+1.5 to +1.9 for four times more), so start with the known hole in its tree (section 1.5).
- **The learned players are a real step forward for the exam.** Three attacks of mine on them failed. They are not yet a reason to build the add-on.
- **The exam's three questions are the right split, and far better than S1b.** As written it can't measure the add-on, still misses half of the truly better searchers, and has loopholes.
- **"Three times faster" should go. The faster trainer survived** its late test at 11:36, with three things still to check (1.7).

## 1. What should change in the report, strongest first

### 1.1 The add-on works only against players its library already describes. Very sure.

| Opponents | Is their kind in the library? | Library | Gain over the file | Base | Source |
|---|---|---|---|---|---|
| Stations | yes, nearly the same formula | 300 invented | +737 ± 23 | 512M | x14/s4 |
| Mixed five | yes | 300 invented | +106 ± 9 | 512M | x14/s4 |
| Average of the real shares | no | 300 invented | **-91 ± 9** | 512M | x14/s4 |
| Five unlike, real shares | no | 300 invented | **-22 ± 7** | 512M | x14/s4 |
| The same two tables | no | bent file | **-176 ± 16, -129 ± 13** | base-600 | x16 |
| The same two tables | no | learned, 16 types | **-28 ± 15, -45 ± 13** | base-600 | x18/cross-a |
| Loose amateurs, two makes | no | learned, 16 types | -47 ± 33, **-83 ± 28** | base-600 | x18/cross-a |
| Learned types, other files | yes | learned, 8 types | +126 ± 16 | base-600 | x18/play-small-a |
| Doubles of single people | no | 300 invented | -3 ± 5 | base-600 | x18, NOTES 11:34 |
| Doubles of single people | no | learned tables | +19 ± 16 | base-600 | same |
| Doubles of single people | yes, other people, same net | learned net | +89 ± 22 | base-600 | same |
| Average of the real shares | the exact player | the truth | **+142 ± 18** | vb-180 | mine |

A stronger base makes it worse, not better. When the gate is open the file is not used at all, so the raw result stays put while the file improves: -82 ± 22 on the 2M file and -71 ± 9 on the 512M one at the average table, -11 ± 20 and -5 ± 7 at the five-unlike one.

**Change:** short version points 2 and 5, and the roadmap: "main project" becomes "research question with an entry test". The entry test: no loss at any table whose make was left out of the library, on the certified file.

### 1.2 The exam cannot measure the add-on. Very sure.

Question 2 deals "a new table every deal"; the add-on learns over 300 hands with the same five players. I ran it with a new table every hand (2M lab file, unhedged). If a deal is played from all six seats the add-on would see six hands, not one, which is still far from 300.

| Table | Gain with 300-hand sessions | Gain with a new table every hand | Gate open |
|---|---|---|---|
| Stations | +833 ± 81 | **+25 ± 8** | 5% |
| Mixed | +155 ± 33 | **+7 ± 7** | 4% |
| Amateurs | +296 ± 63 | **+12 ± 12** | 5% |
| Five unlike | +52 ± 22 | +22 ± 8 | 6% |
| Nits | +104 ± 10 | +6 ± 1 | 3% |

**Change:** "a new table every session of 300 hands"; the session is the unit for the error; the sizes are worked out again; seat replays and AIVAT are not used for an agent with memory until validated.

### 1.3 The gate asks "is this player different from us?", not "is he weak?". Very sure for relatives of our file, fairly sure beyond.

- Five of another file of the same recipe (3.2M production against my base): the bent reader's gate opens on 32% of decisions in 300-hand sessions and **91% in 3,000-hand ones**. It gained there (+29 ± 9, +81 ± 23) because that stranger is inside its model.
- Five of another training that limps: open 7.6%, and it lost 4.9 ± 2.7 (x14/s4). A sensible bot: 66%.
- "0.0 among strong players" is measured only against copies and near copies. Nothing has been played against a searcher, the outside bot or professionals.
- LBR and BR6 can't read an agent with memory, so test 7 (attackers) passes with the gate shut and says nothing.

**Change:** say "0 against files of our own recipe". Add three strangers to the tests, with sessions of 300 and 3,000 hands.

### 1.4 The exam: much better than S1b, with four loopholes. Sure (from stats/out/gate.txt and twoboard.txt).

- A searcher truly +3 everywhere passes the new exam 0.495 of the time. S1b as registered passes it 0.001, and today's ordinary promotion rule 0.444. At +1 the new exam passes it 0.016. A searcher's wider margins (-3 and -3) are not in the report.
- "Truly better everywhere would almost surely fail" S1b is true only of a searcher. A **file** truly +3 passes S1b 0.780.
- **Ratchet:** a version truly about 0.4 worse among strong files still passes that check half the time, and "today's best" then moves down with it. Ten adoptions can lose several bb/100 unseen. Keep one fixed anchor (R+), as the 22 December proposals already ask.
- **One family can carry Question 2:** it is read pooled. T10 is the case: +45 on the recipe's tables, nothing elsewhere, -6 among strong players. T50 is worse: +204, then -153 and -192 at two other makes and -122 among strong players.
- **At weak tables B0 is only printed beside.** The bar against B0 is head to head, which our file already clears, so an agent well behind B0 at weak tables can pass.
- **BR6 is not "a perfect attacker"** and can't run on search, the add-on or play-outs, which is most of what the roadmap submits.

**Change:** Question 2 passes only if no single make is lost (each make's lower bound above its margin); a fixed anchor; B0's line is a bar for any claim about weak players; name what replaces BR6 for non-files.

### 1.5 The stop list drops the best lead. Sure.

- The "bet sizes 0.12, card groups 0.26, already answered" figures cover the turn and river only (MANAGER.md).
- A pot-size raise in pots of three or more closes the limp hole: X3 from +6.87 ± 0.58 to +2.10 ± 0.58, and with L2's limps to +0.09 ± 0.55. The next step there was one training of about $12.
- The merged-limp tree is the only tree change known to gain at both strong and weak tables: +4.6 ± 0.45 over Mark 3's 4,096M, and +8.4 ± 2.7, +7.5 ± 3.9 and +3.5 ± 2.8 at three tables of weaker players (x14/s3, 512M). It failed the attacker check as it stood (fcpa6 +9.3 ± 3.4), which is the hole the pot-size raise closes.

**Change:** "stop studying limps" becomes "one training of the repaired tree, then stop".

### 1.6 The comparison with the other team is unfair to use as it is. Sure (their own documents).

Their loss and their repair were on two-player flops solved by sampling (-42 ± 36 there; 3-way -9 ± 22; four or more -0.4 ± 6, 95% ranges, mbb). They write that big pots are not the problem. Ours solves two-player pots exactly and fails in big ones.

**Change:** remove "-15 to +9 by fixing the same two faults" as support for the big-pot fix.

### 1.7 The faster trainer: it survived. Fairly sure.

- The late test (NOTES 11:36) gives a factor of 24 against the dense layout at 512M iterations, k10, head to head. That is a later stage of training per card group than Mark 3's 4,096M, by my estimate. My own forecast, about 1.7 at 4,096M, was wrong.
- Still open: an exploiter as the judge (at k200 it cut the early factor from 44-81 to 15-21), k200 itself, and 64 threads. One seed.
- It saves only a few dollars on today's tree. It pays for the free lab and for bigger trees, which the stop list forbids.

**Change:** short version point 3: "about 24 times less computing at 512M iterations on a lab-sized file, one seed, not yet judged by an attacker". Tie the build to a decision to train a bigger tree.

### 1.8 "About three times faster". Weak.

The report says working time is the limit. A third of the calendar time then needs three times as much work a week, or a third of the questions. Shorter sessions give 1.5 (E). The rest is dropping questions, which the owner asked to see separately.

**Change:** two numbers: "about 1.5 times faster at the same work (E); the rest is doing fewer things".

## 2. The coordinator's two messages

### 2.1 Is the diagnosis right?

**Half of it.** I split the loss at the average table (vb-180 base, same deals):

| Whose model | Our later moves by four simple styles | Our later moves by the file |
|---|---|---|
| 300 invented types | -25 ± 30 (-22 ± 23 on a longer run) | -91 ± 31 |
| The true player | **+142 ± 18** | **+106 ± 18** |

- The model is the cause. The play-outs work.
- The gate is not the cause at these tables: opening there is right, since a true reader earns +142.
- I expected the four simple styles to be the culprit. They aren't. Letting the file play on is, if anything, worse.

### 2.2 What breaks the bent file

It fits how often a player acts, not with which hands. With one endless session of 15,337 hands it predicts the player far better than our file (about +7,900 on the scale where the gate opens at +3) and still **loses 182 ± 26**. More data doesn't help. A gate that tests prediction will open on a model that loses.

### 2.3 Where the wrong models lose

I priced every departure from the file with the true players (100 play-outs each):

| Average table | The model's promise | Its true worth |
|---|---|---|
| Invented types: moves where the file folds and it doesn't | -55 | **-141 ± 6** |
| Invented types: everything else | +189 | **+68** |
| Bent file: moves where the file folds and it doesn't | +76 | **-143 ± 6** |
| Bent file: everything else | +154 | **+38** |

- Most of that is before the flop (-132 of the -141, -104 of the -143).
- It holds at the five-unlike table (-62 ± 5 against +69). It reverses for nits (+46 ± 3) and tags (+14 ± 4).
- Dropping those moves is not the same as subtracting them, so I ran two guards:

| Guard | Average table | Five unlike |
|---|---|---|
| None | -22 ± 23 | -5 ± 21 |
| A fold of the file stays a fold | +47 ± 20 | +15 ± 14 |
| The file alone before the flop | +48 ± 14 | +8 ± 12 |

Priced with the true players, which is quieter, the guarded gains are only +0 ± 4, +11 ± 7, -5 ± 4 and -2 ± 5. So a guard removes the loss. It does not prove a gain there. I haven't measured what it costs at nits or stations.

### 2.4 The learned players: what I tried in order to kill them

| Attack | Result | Verdict |
|---|---|---|
| The fit repeats its starting guess | Started from "no idea which hands do what", it finds the same tables in common spots. The library gains **+138 ± 12** against them | attack failed |
| Straights and flushes fold 19 to 21% to a half-pot river bet, which people don't do, and a fold is never shown | Refitted so two pair or better never folds. Same score on unseen hands (0.0000 ± 0.0003 bits). Gain **+134 ± 13** | attack failed |
| Library and bots sort hands the same way | Bots refitted with ranks and draws instead of 25 named kinds; as good on unseen hands (1.4438 against 1.4451 bits). Gain **+127 ± 18**; invented types +81 ± 13 | attack failed |
| Fresh seed | 9300 in all of the above | holds |
| Library and bots are the same 8 averaged types | Bots refitted with 40 types: the fit hit my five-minute limit before it saved | **not tested** |

Two things did come out of it:

- **The size of the gain is not known.** All these fits are within 0.005 bits on 27,063 unseen player-hands. Against them the file alone earns +22 to +52, and a perfect reader +156 to +308. The recordings can't say which is true.
- **"Mostly form matching" is not the right name for the drop against doubles.** Changing how hands are sorted changed nothing. A better guess: my bots and the library are the same 8 averaged types, while a double is one real person. If so, the library needs many more, narrower types or a model with the player's own numbers in it. The net library's +89 ± 22 fits that guess but doesn't prove it, because it shares the net's form with the doubles.
- **What to expect against real people is the step down, not the matched figure.** Invented types against learned tables gained +56 to +80. Learned tables against the richer doubles gained +19 ± 16. The net against real people is the next step of that ladder, so I would plan for +0 to +40 (my estimate), not +89.
- **Next test, about 4 minutes a table:** the net library at the hand-category and sensible tables, as in `cross-a`. If it loses there too, it isn't safe yet.

What I did not test: the situations table is still shared by library and bots in all my versions; splitting by person; adapting players; bet sizes that mean something; other stakes; 2026.

### 2.5 The new three-part claim

1. **"The most valuable asset the project lacks is a model of people."** Agree for the exam. Disagree as the top priority: the approved goal is strength per dollar, with robustness and equilibrium strength as the gates and exploitation reported (ROADMAP 2.7). "Practice in training" follows the same law as the add-on. Practising against learned people (NOTES 11:37) gains +19, +64 and +130 at learned tables with 10, 25 and 50% practice, costs **-5.6 ± 1.1, -18.4 and -78.7** among strong players, and loses at the amateur tables of another make (-8, -26, -57). Even the smallest dose fails the exam's -0.75. The recorded-hands tools are also marked "shelved" in CLAUDE.md, so reopening them is the owner's decision.
2. **"First the gate plus B0's moves, then the learned library."** The gate plus B0 is safe: at worst about -6 among strong files. But it gains only against invented loose bots: +168 ± 18 there, +30 ± 7 at five unlike, +12 ± 8 and +10 ± 7 elsewhere, and **+1 ± 15** against learned people. It is a cheap floor, not a step forward. The learned library is not ready: it reads below zero at five of the seven tables of other makes, two of them clearly (z -3.5 and -2.9).
3. **"Realistic tables should be learned players."** Yes, with one rule: **the add-on's library and the exam's players must never come from the same fit.** Use at least three makes (learned tables, doubles, hand-made), more than one equally good fit of each, and pass only if no make is lost.

### 2.6 The design I would trust

1. The file is the player. A departure needs a gain under **every** model that explains this player's past about as well as the best one does, and the models must be of different makes (learned, invented, doubles).
2. A fold of the file stays a fold unless this player's own folding record in that spot supports the bluff.
3. The gate asks about money, not identity: expected gain under those models against the loss if he is our equal.
4. Evidence is capped and fades, so a player who changes can close the gate within a few hands. Today, after a switch to strong play it went -231 ± 168 and the recovery (z 0.7) isn't shown.

What would break even this: models that share a blind spot (all of ours treat bet size as saying nothing about cards), and few hands per player.

## 3. The nine questions, briefly

1. **Exam.** Better in kind, not easier among strong files, too weak for a searcher, gameable as in 1.4. The bad agent that passes: a T10-style file with one more point of base strength.
2. **Add-on.** No, not as the main project (1.1). Simpler and as safe: the gate plus B0. Stronger and more general: a better base. From 2M to about 180 CPU seconds of the vector trainer the file gained +57 ± 9 and +73 ± 9 at the matched tables and +128 ± 13 at the amateurs, at $0.
3. **Roadmap.** Out of order: the add-on comes before the test that could end it. Missing: the project's own success test (beating PIR at matched scale), the four gate proposals of 22 December, other stack depths and rake.
4. **Three times faster.** Not defensible (1.8).
5. **Stop list.** Keep the limp repair and one bet-size item (1.5). The rest I would stop too.
6. **Trainer.** The evidence is now sound early and late, head to head (1.7). I would still need an exploiter's reading and one k200 run on many threads.
7. **Search.** The causes are plausible and the cheap check first is right. The other team's result doesn't support it (1.6).
8. **Overlooked.** Section 5.
9. **Impressive but weak.** "A kind it had never seen" (the library was written after failing at those bots); "then recovered" (z 0.7); "both ended up where we are"; "I replayed past decisions" (a calculation with assumed effects); the river comparison (15 spots); +79 and +11 at the matched tables (hedge chosen after seeing the same deals, and gone on a better base).

## 4. What survived

- S1b as written is not worth buying for a searcher.
- Separating strength, weak players and attackers into three questions.
- Training on weak tables teaches the recipe. T10, T25, T50 and R50 now show it cleanly.
- Working time, not computers, is the limit.
- Checking solve quality before paying for search again.
- B0 in Rust and the standing test job.
- The faster trainer, head to head (1.7).
- The learned players, as exam opponents (2.4).
- Both code faults are real: `make_config.py:70` still carries `mmin=4096`, and `compare.py:225` seeds hands from the seed and deal without the table.

## 5. Overlooked, with the cheapest test of each

1. **Strangers as strong as us.** Run the gate and the add-on over the 10,000 recorded Pluribus hands (`tools/phh`, same blinds and stacks, all cards known). Count how often it calls Pluribus and the professionals weak. $0, about an hour. If it is more than a few percent, "0 among strong players" is false. Observations only, never labels.
2. **The hole before the flop.** LBR6-wide-T wins +320 ± 18 against Mark 3. Odd bet sizes are 126 of that, and 70% of those are before the flop: re-raises of about 2 pots, 1.1 pots and the minimum are worth 76 together (experiments.md:8405). Nothing in the plan touches it. Add the largest one or two to a lab tree at $0 and read wide-T again, paired.
3. **Leave one make out, as a standing test.** Every future opponent model is scored only at the makes left out of its library. The code exists: `x18` with `--arms` and `cross-a`. Four minutes a table. On a good base it would have stopped the 300 types, the bent file and the learned library at once.

## 6. What I ran

All on this machine, one process at a time, 1 or 2 threads, $0, at most five minutes each. No held-out table was used.

| What | Files here |
|---|---|
| New table every hand | `s1-*.txt` |
| True player and kind of play-out | `t-avg-*.txt`, `c2a/` |
| Bent file: endless session, strangers | `bent-*.txt` |
| Price of every departure, guards | `split-*.txt`, `guard*.txt`, `c2b/`, `split_sum.py` |
| Refits of the recorded hands, scores, play | `learn-*`, `score-*`, `play-lib-v-*.txt`, `pops/`, `c2c/`, `tables_diff.py` |

Limits:

- One seed for most rows. The bases are k10 lab files, not the certified one.
- The price of a departure uses the file for our later moves.
- My first three refits were void: I had patched files that aren't compiled, and all three came out identical. I deleted them and ran them again.
- I stopped my own runs against the "polar" and "rank" fits to save time, so those two have scores but no play result.
- The 40-type fit didn't finish.
- An earlier draft of 1.4 said the new exam barely helps a searcher. That was my misreading of twoboard.txt, corrected above.
