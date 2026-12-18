# ABR6 pre-registration: a learned best response, checked at $0

Written 18 Dec 2026 by the ABR6 worker session, before any counted run (sections 4 to 6) and
after the pilots of section 7, which used only pilot strategies, pilot seeds and the pilot lab
file. Roadmap: `docs/research/ROADMAP.md`, S0.2 (the exploiter table), section 3 (the gates
table's row "S0.2 Exploiters"), sections 2.2 and 2.6, and 5.0. Cost: $0, this 4-core container
only. Nothing here runs LBR6-wide-H's grid, and nothing here trains or certifies an agent.

## 1. What this decides, and what it doesn't

ABR6 is a learned best response (Timbers et al., IJCAI 2022, "Approximate exploitability:
learning a best response", arXiv 2004.09677): a policy trained by reinforcement learning against
a frozen target, in the real game, the target playing every other seat. Its value against the
target is a lower bound on the target's exploitability, as LBR6's is.

Two checks:

- **The Leduc check** (the roadmap's own condition, section 3, "S0.2 Exploiters"): on 3-player
  Leduc, ABR reaches at least 80% of the exact best response's value against 5 fixed
  strategies. Its rule and strategies are fixed in sections 4 and 5. Whether this reading
  counts as the Leduc half of the S0.2 gate's ABR6 condition is the manager's call; the other
  half (ranking Mark 3's 16M and 1,024M files as BR6 does) is a paid run, sized in section 9
  and not launched.
- **The lab ranking check** (a $0 stand-in for the Mark 3 ranking, not a gate condition): two
  lab files of clearly different strength, ranked by ABR6, by LBR6 and by BR6; the agreement is
  reported against a rule fixed in section 6.

**A wording conflict in the roadmap, noted and not resolved here.** The S0.2 row defines ABR6 on
LBR6-wide-H's sizes and asks it to rank Mark 3's files, while section 2.6 forbids running
LBR6-wide-H's grid against our agents before a gate. ABR6 is built with the grid as a parameter
(`wide-t`, `fcpa`, `menu`; `wide-h` refused unless a `gate-...` allocation of the seed registry
is named, in the engine and in the trainer, both tested). Here LBR6-wide-T's grid stands in for
LBR6-wide-H's, following 2.2's pilot precedent and the brief. The manager and Kevin decide
whether the Mark 3 ranking may use H, or uses T as here.

**Not decided here.** Whether ABR6's paid training may run before N3 (ROADMAP question 36);
whether the Leduc reading below is the gate's; the T-for-H stand-in. No B0, gate or rule changes.

## 2. The learner (the method)

- **Algorithm**: PPO with the clipped objective (Schulman et al., arXiv 1707.06347), single
  agent, the target's seats played inside the environment. N0's networks and objective
  (`tools/n0/train.py`: `Nets`, `losses` with no reverse KL, `masked_log_probs`, `entropy`),
  ABR6's loop (`tools/abr6/train.py`).
- **Networks**: separate policy and value networks, each 2 hidden layers of 256 with tanh,
  orthogonal initialisation (N0's). The policy's last layer gives one logit a column; illegal
  columns are masked.
- **Settings** (`tools/abr6/spec.py`, `LEDUC` "L2" and `TABLE` "T2", the same values): Adam,
  learning rate 1e-3 falling linearly to a floor of 1% at the run's length; entropy bonus 0.03
  falling linearly to 0 (so the policy may end deterministic, as a best response may); 4,096
  complete hands an update, 4 epochs of 4 minibatches; clip 0.2; value coefficient 0.5;
  gradient norm 0.5 a network; advantages normalised in each minibatch.
- **Advantages**: GAE (Schulman et al., arXiv 1506.02438) with gamma 1 and lambda 0.9 over each
  hand's learner decisions; the hand's reward is the learner's payoff, divided by the game's
  scale (Leduc's largest payoff; the table's starting stack).
- **Exploring decisions**: at each learner decision, with chance 0.1 (at most once a hand) the
  learner plays a uniformly random legal action; that decision and the hand's earlier ones are
  left out of the update, the later ones kept. In a game of perfect recall the chances of the
  histories in an information set don't depend on the learner's own strategy, so the kept
  decisions are unbiased samples of their sets. (Section 7: the pilots' diagnosis found the
  learner's remaining regret at sets its own policy had stopped reaching.)
- **Observation**: Leduc: the engine's information-state tensor (`ToyGame`/`ToyEnv`, N0's).
  The table: `abr6-features/1`, 704 values from the learner's own cards and the public state
  only (`engine/crates/abr6/src/features.rs`; a test swaps every hidden card and checks every
  value bit for bit).
- **Actions**: Leduc: fold, call, raise. The table: a grid's columns
  (`engine/crates/abr6/src/grid.rs`): fold, check or call, then one column a raise. `wide-t`:
  LBR6-wide-T's sizes made legal as LBR6 makes them (12 columns); `menu`: the target's own
  menu at the decision, smallest raise first (8 columns).
- **The environment**: Leduc: `ToyEnv`, the learner's seat rotating over the hands, the fixed
  strategy drawn by numpy's PCG64 from the run's seed and 1. The table: `abr6::TableEnv`, six
  players, 100 big blinds at 50/100, the learner's seat rotating, the target's actions drawn
  inside the engine from the environment's generator; the reward is the learner's real chips.
- **Length**: Leduc 2^24 learner decisions (16,777,216), 16 checkpoints; the table 2^25
  (33,554,432), 16 checkpoints.
- **Saved and resumed** as N0's runs: `state.pt` at every checkpoint and every 10 minutes
  (networks, optimiser, every generator, the environment's generator, counters); SIGTERM saves
  and exits with 75; a resumed run truncates `metrics.jsonl` to the saved step. A test checks a
  run stopped and resumed ends bit for bit where an uninterrupted one does. **One counted run is
  stopped on purpose and resumed** (section 4), recorded in its `interrupted.json`.

## 3. How the value is read

- **Leduc**: exactly. At each checkpoint the policy network is read at every information set
  and the table scored by the engine's exact walk (`ToyGame.score`): `a_p`, the learner's value
  in seat p with the fixed strategy in the other two seats; `v_p`, the fixed strategy's own
  value in seat p; `b_p = v_p + gain_p`, the exact best response's value. **ratio =
  sum_p (a_p - v_p) / sum_p (b_p - v_p)**, the share of the best response's gain reached (in a
  zero-sum game with every seat playing the fixed strategy, sum_p v_p = 0, so it is also
  sum_p a_p / sum_p b_p: "80% of the exact best response's value"). The sampled policy decides;
  the greedy one (the most likely action at each set) is reported. No SE: the values are exact.
- **The table**: the final policy in an evaluation match (`abr6 eval`): the policy in one seat,
  the target in the other five, every deal replayed from every seat (the arena's duplicate
  play), 100,000 deals (600,000 hands), the policy sampled with `View::pick`. **The main figure is
  all-in equity**, in bb/100 with its SE over deals (the arena's main figure, unbiased whatever
  the players). Reported beside it: the real chips, A6 (LBR6's all-hands averaging, unbiased for
  a player acting on its own cards and the public state) and A6 minus all-in equity, and the
  greedy policy's match.

## 4. The Leduc check: strategies, seeds, runs

The five strategies (`spec.LEDUC_STRATEGIES`), fixed before any counted run, with their exact
exploitability (NashConv / 3) and the best response's total gain sum_p (b_p - v_p), computed by
the engine before any ABR run on them:

| Strategy | What | Exploitability | Best response's gain (3 seats) |
| --- | --- | ---: | ---: |
| uniform | every legal action alike | 4.2037 | 12.611 |
| call | check or call | 2.2857 | 6.857 |
| raise | raise when allowed, else call | 3.0857 | 9.257 |
| dirichlet | each set's probabilities from Dirichlet(1, ..., 1), PCG64 seed 1,300,554 | 4.4659 | 13.398 |
| es-mccfr | plain ES-MCCFR's average policy after 10^4 iterations, seed 1,300,555 | 0.9518 | 2.855 |

The fifth is a partly trained CFR strategy, the kind of target ABR6 is for (a blueprint); its
exploitability is 23% of uniform's.

**Reported, never deciding**: `es-mccfr-1e6`, ES-MCCFR after 10^6 iterations, seed 1,300,556:
exploitability 0.0463, the best response's gain 0.139 over the three seats. Near equilibrium the
gain is so small that the ratio says little; the learner's shortfall b_p - a_p is reported in
chips. One run, seed 1,300,551.

**Runs**: each of the five with the training seeds 1,300,551, 1,300,552 and 1,300,553 (15 runs),
plus the reported one: 16 runs of L2 for 2^24 decisions. **The run uniform, seed 1,300,551 is
stopped on purpose** (SIGTERM) after its fourth checkpoint and resumed.

## 5. The Leduc check's pass rule

- For each of the five strategies: the **median over its 3 seeds of the ratio at the final
  checkpoint is at least 0.80**.
- **The check passes if all five do.** No other reading changes the verdict: not the greedy
  ratio, an earlier checkpoint or the reported strategy.
- Reported: every run's ratio at every checkpoint, the greedy ratio, the values by seat, the
  shortfall in chips, CPU hours.
- What the pilots predict (section 7): on pilot strategies of the same kinds, at 2^22 decisions
  L2 reached 0.906 against a Dirichlet strategy (B4, without exploring, 0.945 at 2^24) and
  0.491 against an ES-MCCFR 10^4 strategy. **The check is expected to fail on es-mccfr.** The strategies were chosen for what
  ABR6 will face, not to pass; a fail is a finding about ABR6's reach at this budget, not a
  reason to change the strategies.

## 6. The lab ranking check

**Files**: six-max, 100 big blinds, the `six-lean` menu, coarse buckets (169 preflop classes,
then the hand category: 9 a street), trained in this container by `blueprint`'s `six_max_lab`
example (`train --stages 1000000,4000000,16000000 --threads 3`, seed 1; 32 s, 156 s and 789
s). Multithreaded MCCFR isn't deterministic, so these files are this run's own; they are not
committed (292 MB each) and are identified by their sha256:

| File | sha256 |
| --- | --- |
| 1M (`strategy-1000000.bps`), the less trained | `7b17ca5a97023a7903c31699e71f0a991ff2627f4ab07155f15ea6242797da4a` |
| 16M (`strategy-16000000.bps`) | `d3270dd486ca8afcf92fdd481d5e158d9cb8bb691805d264fbcc3da811a75ba4` |
| 4M (`strategy-4000000.bps`), pilots only | `64e7a888e5c881c0d886bd9533d8caaa515b78cb2dce0e35d9796a06bd346612` |
| `lab.json` | `eb16b6dee258ab6892ddf26b27c678e9dfff5eee1f98c979e3a4600adf6b3e2c` |

**The exploiters**, each against the 1M file and the 16M file:

| Exploiter | Settings | Seeds |
| --- | --- | --- |
| ABR6-wide-T (**decides**) | T2, grid `wide-t`, 2^25 decisions; evaluation 100,000 deals, sampled, A6 on, 4 threads | training 1,300,561, evaluation 1,300,571 |
| ABR6-menu (reported) | T2, grid `menu`, otherwise the same | the same |
| LBR6 fcpa6 | the lbr6 program, `--settings fcpa6`, 48,000 deals, A6 on | 1,300,572 |
| LBR6-wide-T | `--settings wide-t`, 4,800 deals, A6 on | 1,300,572 |
| BR6 | `six_max_lab respond`, 64M iterations, 4 threads, valued on 1M hands | MCCFR 1,300,573, valuation 1,300,574 |

The same evaluation seed on both files gives the same deals, so ABR6's and LBR6's differences are
paired by deal (the deal rows, `--deal-rows`); BR6's two values are independent, their SEs
combined in quadrature.

**The rule**: for each exploiter X, D_X = X(1M) - X(16M) in bb/100 (all-in equity for ABR6
and LBR6, BR6's own value for BR6) with its SE. X **ranks the files as BR6 does** when D_X has
BR6's sign and |D_X| >= 2.5 SE; X **reverses** them when D_X has the other sign at >= 2.5 SE;
otherwise X **does not separate** them. If BR6 itself doesn't separate them at 2.5 SE, the
check has no reference and is reported as such.

**The lab check passes if ABR6-wide-T ranks the files as BR6 does.** ABR6-menu, LBR6 fcpa6 and
LBR6-wide-T are reported against the same rule. Reported beside: A6, the greedy policies, the
learning curves (training bb/100 at each checkpoint), and fcpa6's winnings by street and
players, as `runs/s0/lbr6.md` proposed for the Mark 3 check.

What earlier lab files suggest (`runs/s0/lbr6.md`, other files of the same recipe): BR6 read
the 1M file far more exploitable (262 against 59 bb/100 at 512M iterations), LBR6 fcpa6 read it
the other way (47 against 59) and LBR6-wide-T read both the same (354 against 340), its
winnings coming mostly from the files' answers off their tree. ABR6-wide-T may read them alike
for the same reason; that would be a finding about the wide grids, reported as such.

## 7. The pilots (before this document; never counted)

All on 3-player Leduc's pilot strategies (`spec.LEDUC_PILOT`: Dirichlet seed 1,300,584,
ES-MCCFR 10^6 seed 1,300,585, ES-MCCFR 10^4 seed 1,300,586) with training seed 1,300,581, and on
the pilot lab file (4M) with training seed 1,300,582; 2^22 decisions unless said. Ratios at the
last checkpoint:

| Settings | pilot Dirichlet | pilot ES-MCCFR 10^4 | pilot ES-MCCFR 10^6 |
| --- | ---: | ---: | ---: |
| L1: PPO defaults (lr 2.5e-4, entropy 0.01, 1,024 hands an update) | 0.795 | | -0.45 |
| entropy 0.03 / 0.1; lr 1e-3 | 0.901 / 0.895 / 0.902 | | |
| B4: lr 1e-3, entropy 0.03, 4,096 hands | 0.905 (0.945 at 2^24) | 0.371 | -0.42 |
| B4 with 1,024 hands | 0.928 | | |
| B4 with entropy 0 | | 0.363 (at 2^21) | |
| B4, GAE 0.5 / 0.9 | | 0.379 / 0.409 (at 2^21) | |
| **L2**: B4, GAE 0.9, exploring 0.1 | 0.906 | **0.491** | |
| B4, GAE 0.9, exploring 0.3 | | 0.384 | |

The diagnosis (an exact best response from the learned policy by policy iteration over the
engine's counterfactual values, `ToyGame.walk`): against pilot ES-MCCFR 10^4 the learner's
immediate counterfactual regret summed to 5.8, 4.2 and 2.8 chips in the three seats, 87 to 94%
of it at sets the learner's own policy reaches with chance below 0.001; at the sets it plays, it
was close to the best response. Exploring decisions were added for that. The
table pilots (T2 on the 4M file, 2M decisions, wide-t and menu) checked the settings run at the
table, and an evaluation pilot found A6 minus all-in equity -13.8 ± 6.0 bb/100 over 12,000
deals (seed 1,300,583), which is why A6 is reported and all-in equity decides.

## 8. Seeds

The allocation `s0-2-abr6-correctness`, 1,300,551 to 1,300,600, taken from the S0.2 span
`roadmap-s0-2-exploiters` (now 1,300,501 to 1,300,550), in `docs/research/seeds.json`; checked
with `python tools/seeds.py check 1300551 1300600 --use s0-2-abr6-correctness`:

| Seeds | Use |
| --- | --- |
| 1,300,551 to 1,300,553 | the Leduc check's training seeds (the reported run uses the first) |
| 1,300,554 | the Dirichlet strategy |
| 1,300,555 | the ES-MCCFR 10^4 strategy |
| 1,300,556 | the reported ES-MCCFR 10^6 strategy |
| 1,300,561 | ABR6's training at the table (all four runs) |
| 1,300,571 | ABR6's evaluation matches |
| 1,300,572 | LBR6 fcpa6 and LBR6-wide-T |
| 1,300,573, 1,300,574 | BR6's MCCFR and its valuation |
| 1,300,581 to 1,300,590 | pilots, never counted: 1,300,581 and 1,300,582 training, 1,300,583 the evaluation pilot, 1,300,584 to 1,300,586 the pilot strategies |
| the rest | held for reruns |

It is not named `gate-...`: a gate allocation unlocks the held-out grid in ABR6's tools.

## 9. The Mark 3 ranking check (sized here, not launched)

Sized in the README from the lab check's measured speeds: machine, hours and dollars, against
ROADMAP's cost line for "ABR6 against Mark 3" ($2 to $10, central $5; 80 to 400 core-hours).
Whether it may run before N3 is ROADMAP question 36, Kevin's.

## 10. Trade-offs (safeguard 1) and coverage (safeguard 3)

ABR6 here measures; it trains and certifies no agent, and spends nothing. The choices that save
time at a possible cost to what it measures, each reported:

| Choice | Possible cost | How it shows |
| --- | --- | --- |
| Training lengths (2^24 Leduc, 2^25 table decisions) | ABR6's values are lower bounds that more training could raise | the learning curves at every checkpoint |
| Networks of 2 x 256 | the same | the Leduc diagnosis (where the regret sits) |
| LBR6-wide-T's grid for LBR6-wide-H's | H's ranking may differ | none here; the Mark 3 check, if Kevin allows H |
| Lab files for Mark 3's | lab values are not Mark 3's | the Mark 3 check |
| BR6 at 64M iterations (not 512M) | BR6's values still rising | earlier files: 166 / 226 / 262 at 16M / 64M / 512M (1M file), the ranking already clear at 16M |
| 100,000 evaluation deals | an SE of about 4 bb/100 | the SEs |

Coverage: the Leduc check meets fixed strategies only (no bet sizes in Leduc). The lab check's
target is a blueprint playing its own menu; ABR6-wide-T bets off that menu, ABR6-menu on it.
The held-out tables are not used.
