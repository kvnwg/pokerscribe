Working report of one lane of the audit (23 December 2026), as it was handed in. Later results may have
overruled parts of it: `../REPORT.md` and `../APPENDIX.md` are the final word. Paths starting with `A/` were
the audit's working folder.

# Research alternatives: what could beat the current design, and the cheapest way to find out

Literature lane of the audit, 23 Dec 2026. Based on 80 papers and theses and the logs of two open six-max
projects, read for the parts that bear on the questions (text in `pdf/`, notes in `notes.md`), plus small
checks of my own (section 4). Nothing in the repository was changed.

Marks: **[E]** established in a reviewed paper or thesis. **[U]** unreviewed preprint or self-reported.
**[M]** measured in this project, its record or this audit today. **[I]** my inference.
1 mbb/hand = 0.1 bb/100.

## 1. The answer

1. **For the exam the project set itself (beat B0 at tables of weak bots): yes, by a lot.** The gap to
   B0 is an exploitation gap, not an equilibrium gap. Reviewed work since 2007 agrees: equilibrium agents
   win little from weak players, and responses built on a model of them win from a third more to six times
   more. It has worked with more than two players: one static "data biased response" won the 3-player
   limit events of the 2013 and 2014 computer poker competitions [E].
2. **For strength among strong players: no cheap leap found.** I found no reviewed method that beats
   external-sampling linear MCCFR plus search in six-max. More iterations, buckets and bet sizes have gone
   flat here and in an independent six-max project. The one new route is regularised self-play on rented
   GPUs: two 2026 papers reach Slumbot's level heads-up, from scratch, for roughly $180 to $420 of GPU
   time. No six-max result exists.
3. **The two best bets both use a model of weak players, at different places.** In training (rank 1): best
   supported, least code, and it carried over best to unfamiliar weak players in my toy. At the table, by
   rollouts (rank 2): far larger wins on the simulator's bots, but only as good as its list of player types.
4. **For the population-training test already running: how the bots are mixed in matters.** In an exact
   3-player toy, whole tables of bots cost little safety. Bots mixed in seat by seat won slightly more from
   weak players and were 2 to 4 times as open to a best responder (section 4.2).

## 2. Ranking

| Rank | Alternative | Best evidence | Plausible gain here | Extra compute | Cheapest kill test |
| ---: | --- | --- | --- | --- | --- |
| 1 | **Robust response in training**: a share of the hands against tables of weak styles | [E] 3-player competition winner twice, +34% and +35% over the same team's equilibrium agent, 1 bb/100 lost to it head to head | Up to +7 pooled from stations alone, more at the other weak tables [I] | $0 lab; about $11 to $30 a full run [I] | Lab, whole bot tables at p 0.25 and 0.5 against self-play |
| 2 | **Rollout layer at the table**: one step of improvement over the blueprint against a model of the opponents, held near the blueprint or gated | [M] prototype today: +279 to +614 bb/100 at the seven training tables without learning, B0 +27 to +78. Against bots of another form its narrow list of types lost, a broader one won, small samples [M]. [E] the same recipe beat the Stratego champion for under $8,000 | Far above B0 at tables it recognises, about 0 among strong players if gated, unknown elsewhere | $0; 2 to 15 ms of one core a hand in the prototype, 2.54 core-seconds for S | Bots of another form, with the gate rule fixed beforehand |
| 3 | **Split the exam in two and add outside opponents** (method, not algorithm) | [E] table averages depend on how many near copies are in the set; [U] an open six-max agent with weights is free to spar against | Not strength: stops the project from optimising one table in seven | $0; 28 GB download | none needed |
| 4 | **Switch between S and B0 by table type** | [M] arithmetic on the judged run | +5.0 ± 0.4 over B0, +10.9 over S, at the seven training tables, if types are recognised at once | $0 | 100 hands of type detection |
| 5 | **Regularised self-play with a network, on rented GPUs** | [E] VRPO +33 ± 19 mbb/hand over Slumbot; [U] MMPO +13.5 ± 36.7 | Unknown in six-max | $180 to $420 a run at heads-up scale, plus tuning | 3-player Leduc, then a small 3-player hold'em |
| 6 | Cheap repairs of today's search (range rule, solver schedules, safety certificate) | [U] all three; section 3.6 | 0 to 3 bb/100 [I] | $0 | One setting, one rerun of the spot bank |
| 7 | Learned values at the leaves (DeepStack, ReBeL, Student of Games, Supremus) | [E] heads-up only | Unknown | GPU farm, not CPU | Not worth one now |
| 8 | More iterations, buckets, bet sizes, or another CFR variant for the blueprint | [M] 4 times the training: +1.5 to +1.9; [U] 9 times: +0.5 | Under 2 bb/100 | $11 and up | Already measured: stop |

Ranks 1 and 2 are complements: the robust file is the best base for the rollout layer. Rank 2 has the
larger ceiling. If only the simulator's own family of bots counts, swap them. Rank 4 is the bar both must
clear: exploitation work that does not beat a simple switch is not worth its complexity.

## 3. The alternatives in detail

### 3.1 Robust response in training (rank 1)

**What it is.** Train as now, but in a share p of the hands every other seat is a weak bot. The output is an
ordinary strategy file, played with no extra time. (The published method fills the other seats with an
adversary that has its own strategy. In my toy that is as safe and wins a little more from unfamiliar weak
players, but it needs a second strategy table or more: a later refinement.)

| Point | Finding |
| --- | --- |
| Theoretical advantage | [Restricted Nash response](https://proceedings.neurips.cc/paper/2007/file/6e7b33fdea3adc80ebd648fffb665bb8-Paper.pdf) gives the best trade between winning from a model and staying safe, in two-player games [E]. [Data biased response](http://proceedings.mlr.press/v5/johanson09a/johanson09a.pdf) trusts the model only where it has data [E]. No theorem for more than two players |
| Evidence with more than two players | [Bard 2016](https://poker.cs.ualberta.ca/publications/bard.phd.pdf), chapter 6, 3-player limit, one static file, no online learning: won 2013 (296 against 161 mbb/g for the runner-up) and 2014 (194 against 138); +33.8% and +35.2% over the same team's much larger equilibrium agent; lost only 10 ± 2 mbb/g to it head to head [E] |
| Evidence with this trainer | [Sampled version](https://arxiv.org/abs/1401.4591) (external sampling, p 0.75, model from 20,000 hands) against a rule-based bot: 0.059 to 0.369 small bets a hand with 10 buckets, 0.191 to 0.482 with 100; no loss against a near-equilibrium bot [E, two players, limit] |
| Price in no-limit | Heads-up no-limit, same thesis: 2 to 3 times the equilibrium agent's uncapped win rate, but 105 to 229 mbb/g (10 to 23 bb/100) lost to the strongest agents, even at p 0.25 [E] |
| Effort in this codebase | Low to medium. The coordinator's scratch patch already does it (about 500 lines with the bots). `ResponseGame` in `engine/crates/blueprint/src/respond.rs` shows the same idea in the main code. Missing: spec fields, tests, a style generator that shares nothing with the held-out bots |
| Compute | Lab: $0. Full scale: 4,096M iterations of self-play on the merged-limp tree cost $10.57. The scratch bots slowed training 2.8 times at the start of a run, so $11 to $30 [I] |
| Combine with | The merged-limp tree, with only the bots allowed to limp first. Route L gained +7.5 ± 0.7 bb/100 but failed the exploiter conditions, and its own diagnosis blames the agent's own limping. This keeps the answers to limps and drops the limping [I, untested] |
| Risks | Section 5.1 |
| Cheapest kill test ($0) | Lab, k10, equal iterations: self-play against whole bot tables at p 0.25 and 0.5. Read the seven tables, bots of another form, one seat among self-play copies, LBR6-fcpa6. Kill if neither wins 10 bb/100 more at stations, or both lose over 2 among copies (my thresholds, the owner's to set) |

### 3.2 Rollout layer at the table (rank 2)

**What it is.** At each decision, for each action (the menu plus overbets): deal the opponents hands
that fit what they have done under the model, play the hand out many times with everyone following
fixed strategies, and average. Then either play the best action, or play the blueprint's probability
times exp(value / heat): low heat trusts the rollouts, high heat keeps the blueprint (the "pull" below).
The model is a weighted list of player types, and the blueprint itself must be one of the types.

| Point | Finding |
| --- | --- |
| Theoretical advantage | For one player against fixed, known others, acting on rollouts of a base strategy cannot lose value against that base beyond sampling error: [SPARTA](https://arxiv.org/abs/1912.02318) proves it for cooperative games [E]; the same argument covers one seat against fixed opponents [I]. One small step on the rollout values matches it with about 100 times less search ([update equivalence](https://arxiv.org/abs/2304.13138), 10,000 samples, 2 s) [E]. A pull towards the blueprint bounds what a bad search can cost, even in unsafe subgames ([test-time RL](https://arxiv.org/abs/2608.30635), two players) [U] |
| Why it fits here | It uses exact cards and any bet size, and its cost grows in step with the number of players. The loss at stations sits in limped, multiway and preflop play; the adaptation layer already built (L3) acts only in searched two-player pots after the flop. The search lane's oracle, allowed to act only there, wins +117 ± 7 at stations against +1,085 ± 65 with every street and pot open [M] |
| Effort in this codebase | Medium. Exists: the search lane's prototype, range tracking in `search6`, opponent types in `oppmodel`. Missing: an arena seat, the pull, a wider list of types, a "none of these" answer, tests. No retraining, no file format change. Rollouts appear in the roadmap only as leaf values, never as a way to decide |
| Compute | Prototype: 40 s of one thread for 2,700 to 20,000 hands, so 2 to 15 ms a hand [M]. Slower with the blueprint file as the rollout strategy; not measured |
| Published gains | Rollouts with opponent models gave [Loki](https://cdn.aaai.org/AAAI/1999/AAAI99-099.pdf) "at least" 5 bb/100 in 10-player limit [E, old, the authors call it hard to quantify]. Four robust responses mixed online nearly doubled the equilibrium agent's win rate ([Bard et al. 2013](https://poker.cs.ualberta.ca/publications/AAMAS13-modelling.pdf)) [E, two players]. [Ataraxos](https://arxiv.org/abs/2511.07312) (Nature, Sep 2026) used 1,000 rollouts and one step held near its policy, and beat the Stratego champion 15-1-4 [E, not poker] |
| Risks | Section 5.2 |
| Kill tests ($0) | (a) Among strong copies: **passed in the lab today** with a gate that opens only when every live opponent looks weak with 95% belief: 0 of 14,425 decisions against copies and two other lab files, loss 0.0 (search lane) [M]. (b) Bots of another form: **open.** With the narrow list of types and no gate the prototype lost to hand-category bots (-182 ± 157 and -56 ± 126 bb/100); a broader list (300 soft types) won +221 ± 137 at one such table (coordinator, small samples) [M]. Next, gate and pull fixed beforehand: kill if it does not beat the file alone. (c) A bait bot: station for 200 hands, then a best response. Kill if one session loses more than it won |

### 3.3 Two exams instead of one, and outside opponents (rank 3)

- The pooled figure depends on how many station tables are in the set. From the judged run: S minus B0 is
  +1.6 with none, -2.1 at one in fourteen, **-5.9 at one in seven (today)**, -11.6 at one in four [M].
  [Nash averaging](https://arxiv.org/abs/1806.02643) [E] and
  [deviation ratings](https://arxiv.org/abs/2502.11645) [U] exist because plain averages move with
  near copies. Simplest fix: report strength (strong opponents, exploiters) and exploitation (weak
  tables) as two numbers, with table weights fixed in advance.
- **Report the ceiling** beside every agent: what a rollout oracle wins at that table. Today S and B0 take
  under a tenth of the best figure measured at stations, fish247, tags and lags, and under a sixth
  anywhere [M, section 4.1].
- **An outside six-max opponent is free**: [Poker Sharingan](https://github.com/markokraemer/poker-sharingan)
  (Apache-2.0, weights on [Hugging Face](https://huggingface.co/markokraemer/sharingan-1), smallest set
  28.3 GB, local server). Same recipe as here, so it is a check on bugs and on the abstraction, not a
  stronger target [U]. Run as a black box, offline.
- **Attack off the menu.** Its largest measured hole is bets its menu does not have: a trained attacker
  wins 231 to 247 bb/100 against it, where the strong LBR finds 84 and a same-menu trained response
  finds nothing. Nine times more training did not shrink it [U].

### 3.4 Switch between S and B0 (rank 4)

S at nits and tags, B0 elsewhere: **+5.0 ± 0.4 over B0** at the seven training tables [M, from the judged
run's per-table figures, picked after seeing them]. How often opponents enter pots separates nits and
tags from the rest within about 100 hands [I]. This is no progress in poker. It is the bar an
exploitation method must clear, and it shows the pooled exam can be passed by routing.

### 3.5 Regularised self-play with a network, rented GPUs (rank 5)

| Point | Finding |
| --- | --- |
| Evidence | [VRPO](https://arxiv.org/abs/2605.19235) (NeurIPS 2026): 63 h on four RTX 5090, small Transformer, +33 ± 19 mbb/hand over Slumbot; also best published 3-player dou dizhu, 55 h [E]. [MMPO](https://arxiv.org/abs/2609.36787): one H200 for four days, no abstraction, no search, +13.5 ± 36.7 over Slumbot [U]. [Solly](https://arxiv.org/abs/2612.09196) (NeurIPS 2026): level with elite humans at 3- and 5-player Liar's Poker, about $10 a run [E]. [Rudolph et al.](https://arxiv.org/abs/2502.08938) (ICLR 2026): tuned policy gradients beat NFSP, PSRO, ESCHER and R-NaD [E] |
| Cost | 252 GPU-hours at a median $0.72 is about $180; four days of an H200 $210 to $420. Tuning runs come on top |
| Against | No six-max no-limit result. This project's own ladder fails 3-player Leduc. Slumbot is an old, beatable bot. It does not address weak opponents by itself |
| Kill test | Fix 3-player Leduc with softmax policy gradient plus entropy (what Solly found to scale), then 3-player short-stack hold'em against a table blueprint. Kill if it is behind the table blueprint at equal dollars |

### 3.6 Cheap repairs of today's search (rank 6)

| Repair | Evidence | Test |
| --- | --- | --- |
| Read opponents' hands with the blueprint, not with the searcher's own last solve, in multiway pots | Sharingan's search **lost** 12 to 15 bb/100 until this and more iterations fixed it, then won 8.7 ± 2.7 among copies [U]. Here multiway rounds still read every seat by the searcher's last solve (`engine/crates/search/src/six.rs`, `compute_ranges`) [M, code read] | One setting, $0, among copies and at the training tables |
| Changing discount schedules inside subgame solves ([paper](https://arxiv.org/abs/2404.09097)) | 3.1 orders of magnitude over learned discounting on ten two-player benchmarks, full-width CFR only [U] | Rerun the spot bank |
| After-the-fact safety certificate for multiway solves ([Nov 2026](https://arxiv.org/abs/2611.25981)) | First safety theorem for more than two players. Uncertified solves did harm in 12% (3-player Leduc) to 80% (3-player Kuhn) of updates; the certificate caught all of them. Toy games only [U] | Offline, on river solves |

### 3.7 Not now (ranks 7 and 8)

- **Learned leaf values.** ReBeL used 90 DGX-1 machines for +45 ± 5 mbb over Slumbot; Student of Games
  3,500 TPU actors for +7 ± 3; Supremus needed 75 million solved subgames and its copy of DeepStack lost
  63 ± 40 to Slumbot. All heads-up. CPU-only at this budget is not realistic.
- **More of the same blueprint.** Section 6, B and D.

## 4. Small checks, run today [M]

One low-priority thread, my own folder, about an hour in all.

### 4.1 How much is there to win at the training tables

Raw bb/100, different deals in each column. The rollout player is the search lane's prototype: it copies
the simulator's bots exactly (0 of 9,600 checks differ), sees only public actions and shown cards, and
draws its guesses from 200 random styles, none of them the true one. The no-learning column is mine; the
learning and known-style columns are the search lane's.

| Table | B0 (judged run) | S (judged run) | Rollouts, no learning between hands | Rollouts, learning over 300 hands | Rollouts, true style known |
| --- | ---: | ---: | ---: | ---: | ---: |
| stations | +78 ± 7 | +37 ± 15 | **+614 ± 94** | +923 ± 115 | +1,085 ± 65 |
| fish247 | +40 ± 4 | +27 | **+592 ± 30** | +952 ± 49 | +1,057 ± 22 |
| mixed | +33 ± 6 | +46 | **+418 ± 32** | +453 ± 57 | +404 ± 17 |
| nits | +31 ± 3 | +52 | **+279 ± 6** | +335 ± 13 | |
| tags | +28 ± 4 | +40 | **+335 ± 11** | +476 ± 21 | |
| lags | +27 ± 5 | +37 | **+443 ± 20** | +373 ± 34 | |
| maniacs | +66 ± 9 | +49 | **+426 ± 32** | +331 ± 50 | |
| new random styles | | | **+521 ± 31** | +865 ± 55 | |
| new styles, other hand strength formula | | | **+531 ± 33** | +560 ± 60 | |

What it says:

- More than half of the best figure at every table needs **no learning about the individual opponent**.
  It is enough to expect weak players. L3 waits for data on each opponent (hundreds of hands), which is the
  smaller part of the win.
- On this scale the 5.9 bb/100 between S and B0 is small change. Neither agent is close to what the table
  offers.
- The bots are a poor stand-in for people: a station calls any bet size with any hand above a fixed line.
- With a gate (3.2) the search lane's prototype adds +850 ± 111 at stations, +447 ± 51 at the mixed table and
  +279 ± 16 at nits to a lab blueprint, and nothing among copies.
- **Warning.** The prototype's styles are drawn from almost the same ranges as the held-out `wildcard`
  bots (`tools/simulate.py`, `wildcard`). An agent meant for promotion must use another generator, or the
  held-out tables are spent.

### 4.2 Robust training with more than two players: does it matter how the bots are mixed in?

Three-player Leduc, 8 cards, every number exact, chips a hand averaged over the seats. Weak players are six
styles shaped like the simulator's. Main runs 2 million iterations; in brackets a smaller repeat with
another seed.

- **E**: the equilibrium file, plain self-play.
- **Whole tables**: in a share p of the hands every other seat is a bot, else self-play (the running
  test's T arms).
- **Seat by seat**: each other seat is a bot with chance p, else a copy of the learner (its S arm).
- **Published method**: each other seat is a bot with chance p, else an adversary with its own strategy that
  knows which seat the agent has.

The toy's average strategy is collected in the self-play hands only; the running test also collects it at bot
tables, so the two are close but not identical.

| Training | Win at weak tables | Win from new weak styles | One seat among two E | A best responder wins |
| --- | ---: | ---: | ---: | ---: |
| E, plain self-play | +0.14 (+0.14) | +0.24 (+0.24) | +0.000 (+0.000) | 0.03 (0.04) |
| **Whole tables**, p 0.1 | +0.26 (+0.24) | +0.36 (+0.34) | -0.004 (-0.002) | 0.04 (0.05) |
| Seat by seat, p 0.1 | +0.27 (+0.26) | +0.38 (+0.38) | -0.005 (-0.005) | 0.09 (0.10) |
| Published method, p 0.1 | +0.27 (+0.23) | +0.39 (+0.35) | -0.003 (-0.005) | 0.08 (0.10) |
| **Whole tables**, p 0.25 | +0.31 (+0.30) | +0.43 (+0.42) | -0.005 (-0.005) | 0.08 (0.10) |
| Seat by seat, p 0.25 | +0.34 (+0.33) | +0.48 (+0.47) | -0.022 (-0.022) | 0.34 (0.34) |
| Published method, p 0.25 | +0.33 (+0.31) | +0.47 (+0.44) | -0.011 (-0.012) | 0.10 (0.12) |
| **Whole tables**, p 0.5 | +0.39 (+0.38) | +0.52 (+0.52) | -0.022 (-0.022) | 0.30 (0.29) |
| Seat by seat, p 0.5 | +0.44 (+0.44) | +0.61 (+0.61) | -0.059 (-0.062) | 1.22 (1.17) |
| Published method, p 0.5 | +0.42 (+0.41) | +0.57 (+0.57) | -0.035 (-0.032) | 0.28 (0.31) |
| **Whole tables**, p 0.75 | (+0.51) | (+0.63) | (-0.065) | (0.89) |
| Seat by seat, p 0.75 | (+0.58) | (+0.73) | (-0.132) | (2.63) |
| Published method, p 0.75 | (+0.53) | (+0.69) | (-0.062) | (0.78) |
| Pure best response to the weak mix | +0.71 (+0.71) | +0.84 (+0.84) | -0.324 (-0.314) | 6.97 (6.97) |

What it says:

- **Whole tables are the best buy**: at p 0.25 they double the file's win from weak players, lose 0.005
  among strong ones and stay close to the file's safety, with no extra storage.
- **Seat by seat is the one to avoid**: a little more win, 2 to 4 times as much for a best responder, and 2 to
  4 times the loss among strong players from p 0.25 up. When bots and copies share a table, the copies
  learn to milk the bots too, and nobody is paid to punish it.
- The last column is what the project's exploiter conditions measure. This is a toy with 8 cards: trust the
  direction, not the size.

### 4.3 Does it carry over to weak players built another way?

Same toy. Everything above was trained or modelled on six threshold styles. Here the weak players are 12
random hand-class tables: no thresholds, no price rule. Main run 1 million iterations; in brackets a repeat
with another seed and 12 other players.

| Player | Win, mean of the 12 | Worst of the 12 |
| --- | ---: | ---: |
| E, plain self-play | +0.70 (+0.71) | +0.48 (+0.53) |
| **Whole tables**, p 0.25 | +0.80 (+0.83) | +0.55 (+0.67) |
| **Whole tables**, p 0.5 | +0.84 (+0.87) | +0.58 (+0.70) |
| Seat by seat, p 0.5 | +0.92 (+0.95) | +0.60 (+0.76) |
| Published method, p 0.25 | +0.90 (+0.93) | +0.62 (+0.76) |
| Published method, p 0.5 | +1.01 (+1.02) | +0.67 (+0.83) |
| One rollout step, mix of the six styles, no pull | +0.73 (+0.76) | +0.48 (+0.52) |
| the same, light pull | +0.83 (+0.87) | +0.55 (+0.64) |
| the same, strong pull | +0.81 (+0.84) | +0.54 (+0.67) |
| Pure best response to the mix of the six | +0.26 (+0.27) | -0.47 (-0.27) |
| One rollout step, only one of the six styles, no pull | +0.59 (+0.58) | +0.17 (+0.10) (worst style) |
| the same, strong pull | +0.72 (+0.75) | +0.58 (+0.58) (worst style) |
| Best possible | +1.87 (+1.81) | |

What it says:

- **Robust training carries over.** The file itself already wins a lot from these players; whole tables of the
  six wrong styles add 13% to 22% to that. The published method adds more (43% to 44% at p 0.5) for the
  same openness to a best responder.
- **A rollout step carries over only with a pull towards the file.** Without it, a model of the wrong form
  gives about the file's own win on average, and one wrong style can cost most of it.
- The pure best response to the assumed styles loses more than half of the file's win. This is the oldest
  result in the field, and it is what the coordinator saw today when the prototype, with a narrow list of
  types and neither gate nor pull, met hand-category bots.

**One step over E with a model of one of the six styles, against the six** (small run, mean):

| Pull towards the file | Right model | Wrong model, weak table | Among two E |
| --- | ---: | ---: | ---: |
| The file itself (no step) | +0.13 | +0.13 | 0 |
| none | +0.88 | +0.13 | -0.089 |
| light | +0.77 | +0.24 | -0.048 |
| strong | +0.55 | +0.23 | -0.011 |
| Best possible | +1.00 | | |

With the right model one step takes 88% of the best possible win, 77% with a light pull, 55% with a strong
one. The wrong model costs 0.09 among strong players without a pull and 0.01 with a strong one. With the
model set to E itself, the step still wins +0.02 to +0.05 among two E: a possible stand-in for multiway
search.

## 5. Against my own top two

### 5.1 Against the robust response

1. The multiplayer evidence is limit poker. In no-limit the same authors paid 10 to 23 bb/100 against the
   strongest agents.
2. Route L already failed the exploiter conditions by a few bb/100. A file bent towards weak players
   starts further from them.
3. It can only do what the menu and the 200 buckets allow. Part of what the rollouts win comes from bets
   the menu does not have.
4. Search sits on top and assumes everyone continues like the file. It could wash out the gain. Nobody has
   published that combination.
5. In the one published toy that separates the two, training against weak bots without a memory of past hands
   gained nothing over ordinary self-play (AlphaExploitem) [U].
6. My carry-over result is a toy whose "other" players are very weak. It says nothing about good regulars.
7. If the rollout layer works, the robust file adds little at weak tables and costs something at strong ones.

### 5.2 Against the rollout layer

1. **The big numbers describe the bots, not the method.** The bots play one formula with seven numbers, and
   the prototype's list of styles uses the same formula. Its first meeting with another form went badly; a
   broader list did better, on few hands.
2. **The guarantee needs opponents who play the model.** The nearest public example, SvanBot, wins 1.3 to 4
   times as much as a Pluribus-style blueprint from weak six-max bots and loses 4.7 to 6.6 bb/100 to that
   blueprint head to head [U]. In the first exploitation paper the pure best responses to the two weak bots
   lost to every other bot in the table [E].
3. **A gate is only as good as its question.** Asking "weak style or blueprint?" makes a good but different
   player look like one of the two. B0 itself is such a player.
4. **It is open to someone who knows it.** In the toy a best responder wins 0.97 chips a hand from it with a
   strong pull and 2.6 with none, against 0.06 from the plain file. The project's exploiter conditions
   would see that. It can also be baited.
5. **Noise.** A hand swings by 8 to 66 bb in the prototype. Its budgets suit edges of several bb, not the
   0.1 bb decisions that separate strong players, and picking the best of several noisy averages leans
   towards the lucky one.
6. **Search with the wrong model is not free**: Sharingan's search did worse than its own blueprint against
   three rule bots (+59, +108, +66 against +97, +124, +125 mbb) [U].
7. **It is harder to judge.** Hands inside a session are no longer independent, and AIVAT is validated here
   for blueprints only.

### 5.3 Against both

Neither makes the engine stronger among strong players. If that is the goal, the honest move is to change
the exam (3.3) rather than train for it. That is the owner's decision.

## 6. Evidence by area

### A. Exploiting weak opponents

| Work | Game | Result | Mark |
| --- | --- | --- | --- |
| [Restricted Nash response](https://proceedings.neurips.cc/paper/2007/file/6e7b33fdea3adc80ebd648fffb665bb8-Paper.pdf), 2007 | Heads-up limit | +582 and +293 mb/h against two targets at about 100 mb/h of exploitability; near-equilibrium +93 and +41; pure best response +2,170 and +1,048 but loses to the rest | [E] |
| [Implicit modelling](https://poker.cs.ualberta.ca/publications/AAMAS13-modelling.pdf), 2013 | Heads-up limit | 4 robust responses mixed online: nearly twice the equilibrium rate against its own 4 targets, +65% against a field of 13; 4 responses as good as 13 | [E] |
| [Bard thesis](https://poker.cs.ualberta.ca/publications/bard.phd.pdf), 2016 | **3-player limit**, heads-up no-limit | See 3.1 | [E] |
| [CDBR/CDRNR](https://arxiv.org/abs/2112.12594), AAMAS 2024 | Heads-up no-limit (four actions), Leduc | Depth-limited best response wins 1,774 ± 137 mbb/h from Slumbot, LBR 1,388 ± 150; in Leduc over twice the best equilibrium's gain at near zero exploitability | [E] |
| [Modelled play after the leaves](https://arxiv.org/abs/2501.10464), 2025 | Leduc | Leaves that assume a rational opponent miss later mistakes; modelling them raises the gain from 1 to 2.3 and 1 to 4.2. L3 has this blind spot | [U] |
| [OX-Search](https://proceedings.mlr.press/v235/ge24b.html), ICML 2024 | Leduc, flop hold'em | "Safe" means no worse than the blueprint, two players only | [E] |
| [Diplodocus](https://arxiv.org/abs/2210.05492), 2022 | **7-player Diplomacy**, par 14% | Self-play from scratch 13%, best response to a human model 18%, search held near the human model 28 to 29% (±1). In the human event the last two were not clearly apart (27 ± 4 and 23 ± 4) | [E] |
| [AlphaExploitem](https://arxiv.org/abs/2605.09150), 2026 | Two-player Leduc | Trained against weak bots, with memory of past hands: +1.10 to +1.16 bb a hand. Memory masked: +0.54, the level of ordinary league training. There the gain came from adapting, not from the training mix | [U] |
| [Ganzfried et al.](https://arxiv.org/abs/2212.06027) | **3-player Kuhn** | Bayesian response beats exact equilibrium players against a class of student agents | [U] |
| PSRO family | Small games, Stratego variants | No no-limit hold'em result; tuned policy gradients beat it ([ICLR 2026](https://arxiv.org/abs/2502.08938)) | [E] |

More than two players: yes for static robust responses (limit poker) and for anchored search
(Diplomacy). No safety theorem covers exploitation there.

### B. Equilibrium computation

| Method | Against linear external sampling in large poker | Mark |
| --- | --- | --- |
| Linear and discounted weights ([DCFR](https://arxiv.org/abs/1809.04040)) | Already used here. Helps sampled CFR in two no-limit subgames; the CFR+ tricks do not | [E] |
| Average strategy sampling ([thesis](https://poker.cs.ualberta.ca/publications/gibson.phd.pdf), 5.6) | 54% better in a toy, equal with 8 actions or fewer | [E] |
| Public chance sampling | Worse in no-limit and with 3 players | [E] |
| Variance-reduced sampling ([VR-MCCFR](https://arxiv.org/abs/1809.03057)) | 250 times in Leduc; later work finds less; never shown in large hold'em | [E] |
| Keep the current strategy, not the average | 3-player limit: peaks about 10 times sooner than the *uniform* average, half the memory [E]. Tried here: far more exploitable [M] | |
| [MCCFVFP](https://arxiv.org/abs/2309.03084), NeurIPS 2024 | Claims 20 to 50% faster; a one-board 6-player test gives +0.93 bb/100. No replication found | [E], small |
| Predictive and scheduled CFR | Large gains, full-width and two-player only: useful in subgame solves | [E], [U] |
| Deep CFR, DREAM, ESCHER | Small games; behind tuned policy gradients | [E] |
| **More iterations** | Here 4 times: +1.93 ± 0.39 and +1.55 ± 0.39 bb/100, 79% and 95% of it at stations [M]. Sharingan 9 times: +0.51 ± 0.12 [U] | |

### C. Search and learned values

| System | Compute | Strength, mbb a hand |
| --- | --- | --- |
| Pluribus 2019 | 12,400 core-hours, about $144; plays on 2 CPUs | +48 (SE 25) against five professionals [E] |
| [Modicum](https://arxiv.org/abs/1805.08195) 2018 | 700 core-hours, 4 cores | +11 ± 9 over Slumbot [E] |
| [ReBeL](https://arxiv.org/abs/2007.13544) 2020 | up to 90 DGX-1 | +45 ± 5 over Slumbot [E] |
| [Supremus](https://arxiv.org/abs/2007.10442) 2020 | 75M solved subgames, GPU | +176 ± 44 over Slumbot [U] |
| [Student of Games](https://arxiv.org/abs/2112.03178) 2023 | 3,500 TPU actors | +7 ± 3 over Slumbot [E] |
| [GTO Wizard AI](https://arxiv.org/abs/2603.23660) 2026 | not stated | +194 ± 41 over Slumbot [U] |

All but Pluribus are heads-up. I found no reviewed six-max no-limit result since Pluribus.

### D. Abstraction

- Better buckets are worth tenths of a bb: potential-aware earth mover's distance +0.2 to +0.3 bb/100
  heads-up no-limit ([2014](https://cdn.aaai.org/ojs/8816/8816-13-12344-1-2-20201228.pdf)) [E]. Imperfect
  recall with distribution-based buckets: up to 2.6 bb/100 at equal memory over the older kind, heads-up
  limit ([2013](https://poker.cs.ualberta.ca/publications/AAMAS13-abstraction.pdf)) [E]; this project
  already uses that kind.
- Bet sizes in the blueprint: Sharingan's 12.2-billion-set menu beat its small one by +0.16 ± 0.13 bb/100;
  a larger one lost 0.40 ± 0.13 at equal iterations [U].
- Bet sizes chosen by a network ([RL-CFR](https://arxiv.org/abs/2403.04344), ICML 2024): +6.4 ± 1.1 bb/100
  over fixed sizes, heads-up, 8 GPUs [E]. Sizes seem to matter more at the table than in
  the file [I].

### E. Evaluation

- AIVAT cuts the standard deviation by 68% heads-up [E]. Its value function must be fixed before the data
  ([2026](https://arxiv.org/abs/2605.14261)) [U]: the project's frozen estimator does this.
- [Anytime-valid AIVAT](https://arxiv.org/abs/2608.06362): the exact test stops only 1.37 times sooner;
  naive peeking gives 61% false positives [U]. The project's fixed looks are the better choice.
- [LBR 2017](https://arxiv.org/abs/1612.07547): every 2016 competition bot lost over 3,180 mbb/h to it while
  they were within 24 of each other, and its figure for one bot ran from 763 to 4,020 with its menu [E].
  So an LBR bar only compares like with like.
- Ranking methods (alpha-rank, VasE, Nash averaging, deviation ratings) pay off with many agents and many
  tables. With two agents a stated weighting does the same job [I].
- Learned best responses started from the agent's own weights are much stronger exploiters (Solly) [E];
  started from nothing they can fail to find anything (Sharingan, 12M iterations) [U].

### F. Public six-max agents (all self-reported)

| Project | Size | Result |
| --- | --- | --- |
| [Poker Sharingan](https://github.com/markokraemer/poker-sharingan) | 14.5 billion sets, 200 buckets, 1.8e11 iterations, about EUR 480 | Search +8.7 ± 2.7 bb/100 over five copies; strong LBR wins 84 ± 16; off-menu attacker 247 ± 8 |
| [NexusGTO](https://github.com/ZHANGV25/nexusgto) | 8.05 billion iterations, 200 buckets | Search +5.7 bb/100 over five copies (2.7 to 8.7); LBR wins 115 from the blueprint, 9 ± 19 from search |
| GTO Wizard multiway preflop | commercial, Feb 2026 | No accuracy published |
| [PokerSkill](https://arxiv.org/abs/2605.30094) | rules, no training | Loses 13 ± 2 bb/100 to GTO Wizard's AI, heads-up; Slumbot loses 19 ± 4 |

Both open agents use the design already in place here, and sit where this project sits.

## 7. Order I would run things

1. **Today, $0.** Population training test: judge the idea on the whole-table arms, add p 0.25, and read bots
   of another form beside the seven tables. Expect the seat-by-seat arm to do worst against exploiters.
2. **$0.** Rollout layer against bots of another form, with gate and pull fixed beforehand, and styles from a
   generator that is *not* the simulator's `wildcard` ranges.
3. **$0.** One setting: opponents' hands read by the blueprint in multiway search.
4. **Owner's decision.** Two exams or one (3.3).
5. **About $11 to $30.** Full-scale robust file on the merged-limp tree, only if step 1 passes. Then the
   rollout layer on top of it, if step 2 passes.
6. **$180 and up.** Network self-play, only after 3-player Leduc passes.

## 8. Limits of this work

- Not reachable from here, so not used: Havoc (AAMAS 2026, a six-max agent built from human experts),
  Van den Broeck 2009, Targeted CFR 2017, ASHE 2018, DBBR 2011, AlphaHoldem.
- Sharingan and NexusGTO are self-reported; I read their logs and did not rerun them.
- My checks are small. The prototype is the search lane's and has not been reviewed; the toy game has
  8 cards. Neither shows what happens at full scale.
- Two downloads turned out to be unrelated papers (warm starting CFR, and SES), so I say nothing about
  warm starts.
- The cost of a full robust run is my estimate from recorded runs.
- To repeat my checks: `proto/prior.sh` (output `proto/prior.out`), and in `toy3/`: `toy3_v2 2000000 1`,
  `toy3_v2 500000 2`, `toy3_v3 2000000 3`, `toy3_v4 1000000 4`, `toy3_v5 1000000 5`, `toy3_v6 1000000 6`
  (sources `main_v*.rs` and `src/main.rs`, outputs `run_*.out`). `fill.py build` rebuilds this file from its parts.
