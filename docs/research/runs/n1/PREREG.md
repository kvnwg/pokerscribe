# N1 pre-registration: arm (a) on heads-up short stacks

Written 18 Dec 2026 by the N1 worker session, before any N1 training, before the tabular
references were trained and before any harness code for N1 existed. Roadmap:
`docs/research/ROADMAP.md`, sections 5.0 (rules for the whole ladder), 5.2 (N1), 2.1 and 2.2
(statistics, the exploiter condition), 2.3 (screens), 2.4 (seeds), 2.8 (undertrained and
stalled). N0, whose arm this carries: `docs/research/runs/n0/PREREG.md` (with Addenda 1 to 7) and
`RESULTS.md`. Cost: $0, this 4-core container only; nothing here may spend cloud money (5.0: no
neural spending until an arm clears N3 and Kevin approves). Arms (b) and (c) are out of scope.

Values the roadmap gives as "proposed" are used as written and marked "(5.2, proposed)". The
few values that can only be known after a measurement on development seeds (speeds, the
advantage scale that sets the temperature, the exploiter hand counts, Te) are fixed by rules
written here and filled in by addenda, each written before the runs it governs.

## 1. Why N1 starts now: Kevin's decision (18 Dec 2026), as the brief gave it

Recorded verbatim from the manager's brief to this session:

> N0 is read with three of its four games passed (Kuhn 2p by Addendum 7, Kuhn 3p and Leduc 2p
> by Addendum 6; docs/research/runs/n0/RESULTS.md). 3-player Leduc still fails, with no bug
> found (sampled self-play learns rarely reached sets too slowly); a separate worker is
> developing a sampling fix for it in parallel (branch claude/n0-leduc3p-sampling). Kevin
> approved moving the ladder on to N1 now, because N1 is two-player, where the method passes.

**If the parallel fix later changes arm (a)** (its sampling, its estimator, or any setting
section 3 carries) in a way that applies to two-player games, N1's result is run again with the
changed arm before anything relies on it. Until then N1's result stands for arm (a) as carried
here, and any later rung or decision that cites it cites this condition with it.

## 2. What N1 decides

- **A correctness gate** (5.0: N0 to N2 are correctness gates, never used to drop an arm for
  inefficiency) for arm (a) on heads-up No-Limit Hold'em with short stacks and a small bet menu:
  does self-play policy gradient, carried from N0, train a network that plays the restricted
  push-or-fold game close to its equilibrium and the full short-stack game close to a tabular
  blueprint of the same game and menu, without being much more exploitable than it?
- **The architecture comparison** (5.0, 5.2; Kevin): a plain feed-forward network and a small
  transformer at equal training cost (core-hours), read as a screen (2.3: it never promotes; the
  loser stays an option). The winner runs the gate here and goes on to N1b and N2.
- **What it never decides**: N1 never drops arm (a) for inefficiency, never changes B0, a
  promotion gate or any rule outside this pre-registration. A failure is recorded as (a),
  implementation failure, by default (5.0), with section 2.8's diagnosis.

## 3. The games

All heads-up, blinds 50 and 100 chips, both stacks equal at the start of every hand, the rules
of `nlhe`, the menus of `abstract_game` (`engine/crates/abstract_game/README.md`), showdowns by
`eval`. One "bb" is 100 chips.

| Key | Game | Stack | Menu | Role |
| --- | --- | ---: | --- | --- |
| PF20 | push-or-fold | 20bb (2,000 chips) | `Menus::push_fold()`: the small blind goes all in or folds, the big blind calls or folds | gated: exact exploitability |
| PF10 | push-or-fold | 10bb (1,000 chips) | the same | gated: exact exploitability |
| HU20 | the full game | 20bb | `Menus::small()` (Phase 5's small menu): preflop open 2.5x or all in, 3-bet 3x or all in, then all in, the small blind may limp; after the flop a first bet of half the pot, the pot or all in, then the pot or all in | gated: head to head and the exploiter condition; the architecture comparison |
| HU10 | the full game | 10bb | `Menus::small()` | gated as HU20, **only if the session's time allows** after HU20's gate (5.2: "and 10bb"); otherwise left unimplemented and said so |

The push-or-fold games are the restricted game 5.2 names, the one where the equilibrium is
known (`app/solver/pushfold.py`); short stacks with a full menu are a different game
strategically (Kevin), so HU20 is judged against a tabular blueprint instead.

## 4. Arm (a), as carried from N0

N0 passed three games with MMD (Sokota et al., arXiv 2206.05825) as M2 registered it, scored on
the **linear reach-weighted average** of the run's policies (N0 Addendum 6, 6.1): Leduc 2p with
D0 (M2 unchanged), Kuhn 3p and Kuhn 2p with D1 (M2 with the learning rate decayed late as 1/t).
N1 carries that arm.

**Fixed settings, every game and both forms** (N0 PREREG section 4, M2's column; unchanged
unless the row says so):

| Setting | Value |
| --- | --- |
| Algorithm | MMD: PPO's clipped surrogate (ε 0.2) on advantages normalized per minibatch, minus α(t) times the exact entropy of the masked policy, plus β(t) times the exact reverse KL to the rollout's policy |
| Schedules | α(t) = α_end sqrt(A / t'), β(t) = 20 sqrt(t' / A), t' = max(t, A / 1024); t counts decisions (both seats); A is the run's planned length (A = R, the read length, as N0's screens) |
| Learning rate | Adam, eps 1e-5, 2.5e-4; **D1** (PF20, PF10): constant to A / 16, then 2.5e-4 x (A / 16) / t; **D0** (HU20, HU10): constant |
| Self-play | one policy network and one value network shared by both seats; every seat's decisions train them |
| Batch | 1,024 complete episodes an update; 4 epochs of 4 minibatches |
| Returns | γ = 1, λ = 1: the advantage is the player's return minus the value baseline |
| Value | separate network, same form as the policy, scalar output; target the player's return divided by M, the game's largest payoff (the stack: 2,000 chips at 20bb, 1,000 at 10bb); squared error, coefficient 0.5 |
| Gradient clipping | global norm 0.5, policy and value separately |
| Initialisation | orthogonal, gain sqrt(2) hidden, 0.01 policy head, 1 value head, zero biases (feed-forward); the transformer as section 5 says |
| Illegal actions | masked before the softmax |
| Threads | one PyTorch thread a run |

**Why D1 on push-or-fold and D0 on the full game.** N0 chose one arm a game from its own
screen. Push-or-fold is a game of Kuhn's size (338 information sets) where the target is tight
(5 mbb), and D1 is the arm that passed on both Kuhn games: its falling step shrinks the
iterates' noise late. The full game is far larger and its runs are compute-starved here (section
13): D1's decay spends about three quarters of the run's cumulative learning rate (D1's
integrated rate is 0.24 of D0's at t = A), and D0 is the arm that passed on N0's largest game,
2-player Leduc. Trade-off T11.

**Tuned on development seeds only, by rules fixed here** (nothing else is tuned):

1. **α_end, push-or-fold.** M2's α_end 0.05 would leave the push-or-fold network at a logit
   equilibrium far above the 5 mbb target (N0 Addendum 5: a uniform-magnet run settles at the
   logit agent quantal response equilibrium, AQRE, at temperature τ = α σ M chips, σ the
   standard deviation of a minibatch's normalized advantages). The rule of N0 Addendum 6, 6.3
   is applied with the read length fixed and α_end chosen instead (no new schedule):
   - B(τ): the exact exploitability of the AQRE at τ on the push-or-fold game, solved on the
     169-class game with card removal (`tools/n1/pushfold.py`, Newton steps along a homotopy
     from a large τ, the method of N0's `tools/n0/aqre.py`; residual at most 1e-9), on the
     grid τ in {2, 1, 0.5, 0.3, 0.2, 0.15, 0.1, 0.07, 0.05, 0.035, 0.025, 0.017, 0.012,
     0.008, 0.005} big blinds, interpolated log-log.
   - σM: the advantage scale in chips, measured on one development run of the game at
     α_end 0.05 (its mean over the last A / 16 decisions, as N0's 5.6 measures τ / α).
   - **α_end is the largest value of the ladder 0.05, 0.035, 0.025, 0.018, 0.0125, 0.009,
     0.006, 0.0045, 0.003 with B(1.1 x α_end x σM) at most half the target (2.5 mbb).** The
     factor 1.1 is Addendum 6's margin for fresh seeds' σ. If none qualifies, 0.003.
2. **α_end, full game: the same temperature in chips.** HU20 trains at the temperature PF20's
   gate trains at: α_end(HU20) = α_end(PF20) x σM(PF20) / σM(HU20), with σM(HU20) measured on a
   development run of HU20 at α_end 0.05, rounded down onto the ladder above, never above 0.05.
   **Safety valve fixed now:** if a development run of HU20 at that α_end raises a NaN or
   section 9's collapse flag before A / 4, HU20 uses 0.05 instead. HU10 likewise from PF10.
   Recorded in an addendum before the screen.
3. **Speeds and lengths**: decisions per core-hour of each game and form, measured on
   development runs, set each run's A (section 13).

Every development run uses `n1-development` seeds and is never read as a result.

## 5. The networks: inputs and the two forms

**One observation, both forms.** The environment encodes the acting player's information state
as one vector of 388 numbers (`engine/crates/policynet`, the same code in training and in play,
so the network is scored on exactly the inputs it trained on):

- **Cards**, 7 slots (2 hole cards, 3 flop, turn, river), each 18 numbers: the rank (13
  one-hot), the suit (4 one-hot) and a present flag (0 for a card not yet dealt). **Suits are
  renamed to a standard form** first: of the 24 renamings of the four suits, the one that
  gives the smallest code for (hole cards, flop, turn, river), each group sorted. Every
  renaming of an information state gives the same vector, so the network's policy is exactly
  the same for hands that differ only by suits (and push-or-fold's policy is exactly a
  function of the 169 starting-hand classes).
- **Hand features**, 10 numbers (computed exactly from the cards, no abstraction): the hand's
  strength, before the flop its chance of beating a random hand all in
  (`abstract_game::PREFLOP_STRENGTH`, from `app/solver/data/preflop_equity.npz`) and from the
  flop on the share of the other player's possible hands it beats on the board as it stands,
  ties half (`abstract_game`'s `hand_strength`); and the made hand's category on the current
  board (9 one-hot, high card to straight flush). Trade-off T7.
- **Betting**, 24 action slots (4 streets x 6 actions, in order), each 10 numbers: present,
  the actor is me, fold, check, call, raise, all in, the raise's total bet over the starting
  stack, its size as a share of the pot after calling mapped to f / (1 + f), and the chips it
  added over the starting stack. Raises are encoded by their real size, so a bet off the menu
  (LBR's) is seen as the size it is, never translated.
- **State**, 12 numbers: the street (4 one-hot), whether I have the button, the pot over twice
  the stack, my and the other player's chips behind over the stack (**stack behind is an input
  to every network**, 5.0), the amount to call over the stack and over the pot after calling,
  raises so far on this street over 4, and my and the other player's chips committed over the
  stack.

**The action head**: 5 columns, illegal ones masked: fold, check or call, the menu's first
raise size, its second raise size, all in. Each raise `Menus::actions` offers takes the column of
the first menu size that lands on its amount, or the all-in column when its amount is the
actor's whole stack. Sizes that land on one amount are one action (`abstract_game`'s rule).

**The two forms** (each a policy network and a separate value network of the same form):

- **FF**: N0's multilayer perceptron, 2 hidden layers of 256, tanh (N0's form; N0's trade-off
  T1 noted the smaller size). About 166,000 parameters a network.
- **TF, a small transformer**: one token for each present card (the 18 numbers through a linear
  map, plus a learned embedding of its slot), one for each present action (the 10 numbers
  through a linear map, plus a learned embedding of its slot of 24), one state token (the 12 state
  numbers and the 10 hand features through a linear map) and a learned summary token; width 64,
  2 pre-LayerNorm blocks, each multi-head self-attention (4 heads of 16) over the present tokens
  and a feed-forward layer of 128 with GELU; the head reads the summary token after a final
  LayerNorm. About 75,000 parameters a network. Its weights are initialised as PyTorch's layers
  do by default, except the output head (orthogonal, gain 0.01 for the policy, 1 for the
  value), as in the feed-forward form.

Both forms are written from the papers (Vaswani et al. 2017, arXiv 1706.03762, with the
pre-LayerNorm placement of Xiong et al. 2020, arXiv 2002.04745), PyTorch for training and a
plain Rust forward pass for play (`matrixmultiply`'s sgemm, as `valuenet` does), the two
checked equal on fixed inputs to 1e-5 in CI.

## 6. The environment and its returns

- `pokerscribe_engine.HuEnv` plays 1,024 hands side by side on the engine (`engine/crates/policynet`),
  the button alternating by hand, every deal from the run's seed. Legal actions are exactly
  `Menus::actions` at the real state (tested against `abstract_game` on random hands).
- **Returns**: the hand's chips won or lost, in units of M. When both players are all in before
  the river, the return is the equity of the hands over the rest of the board instead of one
  dealt board: every runout on the flop and turn, 128 boards drawn without replacement from the
  run's generator before the flop. This is the conditional expectation (exactly, or by an
  unbiased sample before the flop) of the dealt board's payoff given the cards, so it changes
  no expected return; it removes most of the all-in's variance (trade-off T13 notes it as a
  choice, not a cost).

## 7. The candidate agent: the late linear mixture

N0's measure was the linear reach-weighted average of about a thousand snapshots, a table over
information sets. The full game has no table to average in, so N1's agent is the
realization-equivalent form of that average:

- **The late linear mixture** of a run read at A: the policy networks saved at its last 8 scored
  checkpoints (t_k = kA/16 for k = 9 to 16), mixed with weights proportional to t_k. Played as a
  mixture: at the start of each hand one network is drawn with those weights and plays the whole
  hand. By Kuhn's theorem this is the same strategy, hand for hand in distribution, as the
  reach-weighted average π̄(a | I) = Σ_k t_k x_k(I) π_k(a | I) / Σ_k t_k x_k(I) (x_k(I) the
  player's own reach under network k), against any opponent.
- Where the probabilities are needed (LBR's range, the exact push-or-fold score), they are the
  reach-weighted average computed exactly from the 8 networks along the hand's own history.
- It weighs the second half of the run only (T4): N0's linear average gave the first half a
  quarter of its weight, and the early policies are the weakest.
- Beside it, reported and never judged: the last iterate (the network at A) and, on
  push-or-fold, N0's linear average of snapshots every A / 1024 decisions (exact, tabular).

## 8. The references

- **Tabular blueprints** (5.2: Phase 5's machinery): `blueprint train` on `abstract_game`'s game
  of the same stack and menu (`small`), 200 buckets a postflop street (`abstraction-build`,
  OCHS on the river), Phase 5's training settings exactly (seed 1, 4 threads, compact scale 100,
  regret floor -3.1M big blinds, linear weighting every 200,000 iterations up to 20M, no
  pruning), trained to **64M iterations** (Phase 5's small-k200 converged there by its stop
  rule; `docs/research/runs/phase5_gate/results.md`). One for HU20 and, if HU10 runs, one for
  HU10. Played in the arena as `blueprint:<file>` (bets off its menu by the pseudo-harmonic
  mapping, Phase 5's default reading of small bets). Its LBR on the gate's LBR deals is
  measured once and reported (fcpa14, b56_14; Phase 5's small-k200 had +11.5 and +128.9 bb/100).
- **LBR** (`engine/crates/lbr`): `fcpa14` (fold, call, pot and all in, thinking from the
  preflop) and `b56_14` (the 56 bet sizes, thinking from the preflop), as `blueprint lbr`
  names them, the exact preflop win probabilities.
- **The push-or-fold equilibrium** (`app/solver/pushfold.py`): its exploitability scorer
  (`_Game.exploitability`, big blinds a hand, the mean of the two seats' best-response gains:
  NashConv / 2) scores the candidate exactly; the equilibrium's own figures are reported beside.

## 9. Checkpoints, the measure at each, and the instability flags (5.0's stopping rules)

Scored checkpoints at t = 0 and every A / 16 decisions (16 up to A; an extension continues every
A / 16). At each, the network's policy weights are saved, and:

- **Push-or-fold**: E_k is the exact exploitability (big blinds a hand) of the rolling late
  mixture, the linear mixture of the checkpoints k - 7 to k (of 1 to k while k < 8), computed
  from the policy table over the 169 classes of each seat. H_k is that mixture's mean entropy
  over the 338 information sets, H_0 the network's at t = 0. Also logged: the last iterate's
  exploitability and entropy, N0's linear average.
- **Full game**: E_k is the rolling late mixture's loss to the tabular blueprint in bb/100 (the
  negative of its result), duplicate, on the fixed checkpoint deals (20,000 deals, each played in
  both seats, all-in equity as the arena scores it; allocation `n1-checkpoint`), with its
  standard error. H_k is the last iterate's mean entropy over the rollout's decisions, H_0 at
  t = 0. Also logged: the last iterate's result on the same deals.
- Training statistics every update (N0's: on-policy entropy, policy and value losses, the KL
  between old and new policies, clip fraction, each network's gradient norm before clipping,
  α(t), β(t), the learning rate, σ, any NaN), averaged over windows of A / 128 decisions.

**Flags** (5.0's numbers; N0 PREREG section 7). On push-or-fold, exactly N0's, on E_k and H_k
above, with T the target. On the full game E_k is a loss in bb/100 that can be near 0 or below
it, so the relative tests are taken against max(·, T) with T = 10 bb/100 (the gate's
tolerance), which keeps their numbers and only stops a tiny denominator from deciding:

- **Divergence**: at two scored checkpoints in a row, E_k > m + 0.5 x max(m, T), m the best E so
  far (push-or-fold: E_k > 1.5 m); raised when it happens in 2 of the 3 gate seeds, or when any
  seed produces a NaN.
- **Collapse**: at any checkpoint of any seed, H_k < 0.05 x H_0 while E_k > 3T.
- **Cycling**: at the final checkpoint of any seed, over its last four scored checkpoints,
  max - min of E > 0.30 x max(mean, T) (push-or-fold: 0.30 x mean) and the least-squares slope
  of E against the index is not negative.
- **Stalled** (2.8): at A, short of the target, and E improved by under 5% of max(E, T) over each
  of A / 4 to A / 2 and A / 2 to A (push-or-fold: 5% of E). **Undertrained**: improved by at
  least 10% of max(E, T) from A / 2 to A (push-or-fold: 10% of E).

Runs are not stopped early except on a NaN; every flag is recorded. A flagged or stalled game
gets section 2.8's diagnosis (capacity, data, algorithm or compute), and the stop is recorded as
(a) unless the diagnosis supports (b) (5.0).

## 10. The architecture comparison (a screen; 2.3)

- On HU20, after the development runs of section 4: **FF and TF, 2 screen seeds each, each run
  given the same CPU budget C_s = 6 core-hours** (A for each form = its measured decisions per
  core-hour x C_s, section 13). Same arm, same α_end (section 4's rule), same everything but the
  network.
- **Read** (fixed now): each run's late linear mixture at A plays 100,000 deals (200,000 hands)
  duplicate against the tabular blueprint on the screen's deal seed. A form whose two runs
  both raise a NaN or a collapse flag ranks below the other. Otherwise **the form with the
  higher mean result over its two seeds goes to the gate** ("the lower exploitability at the
  budget", 5.2, with the head-to-head as the measure the full game has, T3). If both forms'
  means are above -10 bb/100 the same rule applies (the one that reaches the target with fewer
  core-hours can't be told apart at one budget).
- Reported beside: each run's curve of E_k against core-hours, the last iterate, decisions
  trained, training statistics. The comparison's figures are never quoted as the gate's result;
  the gate runs on fresh seeds. The loser stays an option for N1b and N2 (5.0).
- The push-or-fold games run the FF form (N0's form). They are a check of the environment and
  the method on real cards; the comparison is made where the forms could differ, the full game.

## 11. The gates

### 11.1 Push-or-fold (PF20, PF10), each on its own

- 3 gate seeds, the FF form, read at A (section 13).
- **Pass** (5.2, proposed): the median of the 3 seeds' exact exploitability of the late linear
  mixture is at most **5 mbb a hand** (0.005 big blinds), and no instability flag is raised
  (section 9, read on the mixture's series).
- Reported: each seed's last iterate and N0's linear average, the AQRE's floor at the measured
  τ, the equilibrium's own figures, CPU hours.

### 11.2 The full game (HU20; HU10 if it runs)

The winning form of section 10, 3 fresh gate seeds, each run read at A. Each seed's candidate
(its late linear mixture) is tested on two conditions:

1. **Head to head** (5.2, proposed): 200,000 hands (100,000 deals, each in both seats) duplicate
   against the tabular blueprint on the gate's deal seed, the arena's plain duplicate figure
   (no AIVAT: 2.1 allows it only for blueprint agents in validated configurations), all-in
   equity as the arena scores it. **Passes when the lower 97.5% bound, x - 1.96 SE, is above
   -10 bb/100**, x the candidate's result.
2. **The exploiter condition** (2.2) against the tabular blueprint as the incumbent, for each
   exploiter e in {LBR fcpa14, LBR b56_14}: Δe = (what e wins against the candidate) - (what e
   wins against the blueprint) in bb/100, both on the same LBR deal seed and hand count N_e,
   paired deal by deal. **Passes when Δe + 1.96 SE(Δe) < Te for both.** Te comes from the pilot
   (section 12) and is written in an addendum before any gate hand.

- **A seed passes when it passes both conditions. The gate passes when at least 2 of the 3
  seeds pass** (the median rule of N0, read per seed because two conditions are judged) **and
  no instability flag is raised** (section 9, on the mixture's checkpoint series).
- The head-to-head is read first. The exploiter condition is run for each seed that passed it
  (a seed that failed it has failed the gate), in seed order; if two seeds have failed, the gate
  has failed and the remaining LBR runs are made only if time allows, reported, never judged.
- Each condition is read once (2.1: the exploiter condition is never read sequentially; no
  second tries, no more hands for a miss).
- Reported beside: each seed's last iterate against the blueprint on the same deals, LBR against
  the blueprint, the share of the candidate's decisions LBR led off its menu, and the
  candidate's **decision speed** (CLAUDE.md, ROADMAP 2.12: p50, p95, p99 and worst case of a
  decision, measured in Rust on one thread over every decision it made in one seed's
  head-to-head match; reported, never a gate).
- **Extension** (2.8): if the gate fails and at least 2 of the 3 seeds are undertrained at A
  (section 9), all three continue to 2A (schedules unchanged) if the session's time allows a
  doubling (each run's cap 2.5 C_g), and the gate is read there once instead.

## 12. The exploiter pilot and Te (2.2)

- **Pilot** (2.2's A/A test, $0): each exploiter plays the HU20 tabular blueprint twice, on two
  disjoint pilot deal seeds, N_e hands each (`blueprint lbr`). SE_AA,e = sqrt(SE_1^2 + SE_2^2),
  the standard error of the difference of two independent matches of the same agent at the
  gate's hand count. Its per-hand sd, its hands a second and its core-hours are reported.
- **Te_e = 2.97 x SE_AA,e.** 2.2 sets each Te from one family-wise false-fail rate (proposed
  20%) over every exploiter condition: here 2 conditions a seed and the gate read as 2 of 3
  seeds, so a candidate exactly as robust as the blueprint should fail the exploiter part of the
  gate with chance 0.20. That needs a seed to fail with chance f, 3f² - 2f³ = 0.20, f = 0.2871,
  and each condition with chance p = 1 - sqrt(1 - f) = 0.1557, so Te / SE = 1.96 + z(1 - p) =
  1.96 + 1.012 = 2.97.
- **N_e**, fixed in Addendum 1 before the pilot from the measured speed of LBR against a
  development candidate of the gate's form: for each setting the largest of 200,000, 100,000,
  50,000 and 20,000 hands whose LBR run against one candidate is projected to take at most 4
  core-hours. The gate's paired SE(Δe) is reported beside SE_AA,e.
- 2.2 leaves Te to Kevin in the main path; this brief fixes it from the pilot by 2.2's own
  derivation. The figure is written in an addendum before any gate hand and said in this
  session's final report, so Kevin can set another before the gate is read if he wishes.

## 13. Lengths, budgets and caps

The roadmap proposes about 300 core-hours an arm, form and seed (5.2, proposed), about 1,800
for N1's two forms and 3 seeds. This container has 4 cores and one session; what fits, stated
plainly:

| Runs | Budget each | Count | Core-hours |
| --- | ---: | ---: | ---: |
| Development (speeds, σ, the resume test) | under 1 | about 6 | about 5 |
| PF20 and PF10 gates (FF) | at most 1.5 (A from the measured speed, a power of 2) | 6 | at most 9 |
| HU20 screen: FF and TF | C_s = 6 | 4 | 24 |
| HU20 gate (the winning form) | C_g = 16 | 3 | 48 |
| Tabular blueprints, the pilot, head-to-head, LBR | | | about 15 to 30 |
| **In all** | | | **about 100 to 115** |

- **A** for each run = the measured decisions per core-hour of its game and form (on development
  runs, evaluation included) x its budget, rounded down to a multiple of 2^20 decisions
  (push-or-fold: the largest power of 2 that fits 1.5 core-hours, at most 2^27). Recorded in
  Addendum 1 before the runs.
- **Cap**: each run stops at 1.25 times its budget in process CPU time (user plus system,
  evaluation included) if it has not reached A, and is read where it stopped (N0's rule).
- Against 5.2's proposal this is a cut of about 50 times for the screen and 19 times for the
  gate (trade-off T1). A failure that 2.8's undertrained test attributes to compute is recorded
  as such, and the arm stays eligible.
- HU10 (and its blueprint) runs only if, when HU20's gate has been read, the session can give it
  the same budgets; otherwise it is reported unimplemented.
- **Time box**: this session.

## 14. Checkpoints and resume (5.0)

As N0 (`tools/n0/README.md`): each run writes `manifest.json` (game, form, configuration, seed,
A, cap, git commit, versions), `metrics.jsonl` (checkpoints and windows), `log.txt`, `done.json`
when it ends, the policy weights at each checkpoint (`ckpt-<k>.pt`, and the Rust network file
the agent plays) and `state.pt` (networks, optimizer, every generator, counters, the averages),
written atomically at every checkpoint, every 10 minutes and on SIGTERM (exit 75). A run started
again resumes from its state; a test in CI checks that a stopped and resumed run ends bit for
bit where an uninterrupted one does. **Each game's first gate run, and the first screen run, is
stopped by SIGTERM 60 s in and resumed once on purpose.** State files and checkpoint weights stay
out of git (results keep the metrics, manifests and reports).

## 15. Seeds (2.4; registered in `docs/research/seeds.json` before any run)

The roadmap reserved 1,305,001 to 1,305,100 for N1, N1b and N2 (`roadmap-n1-n1b-n2`, "the gate's
pre-registration fixes its seeds inside this span and renames it gate-... then"). This
pre-registration takes the first 40 as `gate-n1` and leaves 1,305,041 to 1,305,100 reserved
for N1b and N2 (`roadmap-n1b-n2`).

| Use | Seeds | Allocation |
| --- | --- | --- |
| Gate training, PF20 | 1,305,001 to 1,305,003 | `gate-n1` |
| Gate training, PF10 | 1,305,004 to 1,305,006 | `gate-n1` |
| Gate training, HU20 | 1,305,007 to 1,305,009 | `gate-n1` |
| Gate training, HU10 (if it runs) | 1,305,010 to 1,305,012 | `gate-n1` |
| Gate head-to-head deals, HU20 and HU10 | 1,305,021 and 1,305,022 | `gate-n1` |
| Gate LBR deals, HU20 and HU10 | 1,305,023 and 1,305,024 | `gate-n1` |
| Pilot deals (the two A/A matches), HU20 and HU10 | 1,305,025 to 1,305,026, 1,305,027 to 1,305,028 | `gate-n1` |
| A repeat on fresh seeds, if a later pre-registration asks | 1,305,029 to 1,305,040 | `gate-n1` |
| Screen training: FF 1,305,201 and 1,305,202, TF 1,305,203 and 1,305,204 | 1,305,201 to 1,305,204 | `n1-screen` |
| Screen head-to-head deals | 1,305,211 | `n1-screen` |
| Checkpoint deals (section 9's E_k), HU20 and HU10 | 1,305,301 and 1,305,302 | `n1-checkpoint` |
| Development (harness tests, smoke runs, speeds, σ, the uninterrupted resume check) | 1,305,901 to 1,305,999 | `n1-development` |

A run's one seed sets PyTorch's generator, the environment's deals and draws, and the order of
minibatches. The tabular blueprints use training seed 1, as Phase 5 did (the registry's
"training seed 1, as before"). Tests in CI use small seeds outside the block.

## 16. Trade-offs (safeguard 1)

N1 is $0 and a correctness rung: none of these is a cost in bb/100 to a played agent. Each is
listed with what it saves, what it could cost and how it is seen.

| # | Trade-off | What it saves | Possible cost | How it is seen |
| --- | --- | --- | --- | --- |
| T1 | 6 core-hours a screen run and 16 a gate run, against 5.2's proposed 300 an arm, form and seed | about 1,700 core-hours (about 18 days of the container) | the network undertrained: a fail that more compute would pass; on the full game the effect could be tens of bb/100 against the blueprint | 2.8's undertrained test at A and the curve of E_k against core-hours; a failure is recorded as (a), the arm eligible |
| T2 | the comparison on 2 seeds a form, not 3 | a third of the screen | a form chosen by one lucky or unlucky seed | the screen never promotes; the loser stays an option (5.0) |
| T3 | the comparison and the full-game flags read the head-to-head against the blueprint, not an exploitability (none can be computed in the full game) | an approximate best response at every checkpoint | a form that beats the blueprint but is more exploitable is preferred | the gate's exploiter condition on the winning form |
| T4 | the candidate is a mixture of 8 checkpoint networks from the run's second half, not N0's average of about 1,000 snapshots | 125 times fewer networks to hold and evaluate (LBR asks the candidate for every hand at every state it considers) | a noisier average than N0's | on push-or-fold N0's linear average is reported beside it |
| T5 | small networks: FF 2 x 256 (N0's), TF width 64 and 2 blocks | CPU a decision, more decisions in the budget | too little capacity for the full game | a stall with the training loss flat; the diagnosis would try larger |
| T6 | plain self-play: no league of past checkpoints and exploiters (5.0's description of arm (a)) | the league's machinery and compute | cycling a league would damp | the cycling flag; N0's T4 |
| T7 | two exact hand features (strength now, made-hand category) beside the raw cards | the samples a network needs to learn hand strength from cards alone | none to play (exact functions of the cards); the network's features are partly hand-made | the comparison and gate use the same inputs for both forms |
| T8 | the exploiter hand counts set by a CPU budget (at most 4 core-hours a setting and seed) | LBR's cost against a mixture of 8 networks | a larger Te (a looser condition) when N_e is small | SE(Δe) and Te reported; N_e fixed before the pilot |
| T9 | HU10 only if time allows | about 75 core-hours | 5.2's 10bb game untested here | reported unimplemented if not run |
| T10 | α_end below M2's 0.05 where the floor rule asks, the full game at push-or-fold's temperature | a run long enough for M2's annealing to reach the floor (hundreds of times A) | a low temperature destabilises the full game | the safety valve of section 4; the collapse and cycling flags |
| T11 | D1 on push-or-fold, D0 on the full game, by argument (section 4), not by a screen | a screen of the two | the other arm would do better | the gate; a failure is (a) |
| T12 | the network meets bets off its menu (LBR's) as the sizes they are, never trained on them | an off-menu training scheme (N3's business) | the network answers off-menu bets badly | the exploiter condition with b56_14 |
| T13 | all-in equity as the return when both are all in before the river (128 sampled boards preflop) | variance, so more learning a sample | none (an unbiased expectation) | a test checks the expectation |
| T14 | no independent replication (5.0 asks one before a strong claim) | a second session | an error shared by the code and its tests | N1 is a correctness gate, not a strong claim |

## 17. Status of the requirements (governance rule 6)

| Requirement | Status at writing |
| --- | --- |
| Kevin's 18 Dec decision recorded verbatim, the rerun condition | completed (section 1) |
| This pre-registration, committed before any training or measurement that is read | completed when committed |
| Seeds registered in `seeds.json` | completed in the same commit |
| Environment wrapper for heads-up short stacks on the engine, the networks (FF, TF), the training loop with checkpoint and resume, tests in CI | unimplemented at writing |
| Tabular blueprints (HU20; HU10 if it runs) | unimplemented at writing |
| Development runs: speeds, σ, α_end, the deliberate stop and resume | unimplemented at writing |
| PF20 and PF10 gates | unimplemented at writing |
| The architecture comparison on HU20 | unimplemented at writing |
| The exploiter pilot and Te | unimplemented at writing |
| HU20 gate: head to head and the exploiter condition, 3 seeds | unimplemented at writing |
| Decision speed of the candidate | unimplemented at writing |
| HU10 | only if time allows |
| The full 300 core-hours an arm, form and seed (5.2, proposed) | blocked: not available at $0 in one 4-core session (T1); more would need Kevin |
| Arms (b) and (c), the league, independent replication | out of scope |

## 18. Order and reproducibility

1. Harness and tests (CI green); tabular blueprints; development runs; Addendum 1 (speeds, A for
   every run, σ and α_end for each game, N_e), committed before any read run.
2. PF20 and PF10 gates (their first seeds stopped and resumed once).
3. The HU20 screen (its first run stopped and resumed once), its read, Addendum 2 (the winning
   form) before the gate.
4. The pilot, Addendum 3 (Te) before any gate hand; the HU20 gate (first seed stopped and
   resumed once), its head-to-head, then its exploiter condition, as section 11 orders.
5. HU10 if time allows, by the same steps.

Results: `docs/research/runs/n1/results/` (metrics, manifests, reports; not the saved states or
weights), `docs/research/runs/n1/RESULTS.md` and an entry in `docs/research/experiments.md`.
Every run of a gate uses one commit of the harness, recorded in its manifest.

## Addenda

Each addendum is written before the runs it governs.

### Addendum 1 (18 Dec 2026): development measurements, lengths, temperatures, exploiter hand counts; corrections to the text

Written after the development runs below and before any run it governs (the push-or-fold gates,
the screen, the pilot, the gate). Every figure here comes from runs on `n1-development` seeds,
none of them read as a result. The numbers are in `docs/research/runs/n1/plan.json`, which the
queue and the reads take every length, α_end and budget from (`tools/n1/plan.py` computes them
from the development runs in `results/development/`).

**A1.1 Corrections to the text (what runs is what sections 5 and 6 describe; the counts in the
text were wrong).**

- The observation is **389** numbers, not 388: section 5 lists 13 state numbers (the street 4,
  the button 1, the pot 1, the two stacks behind 2, the amount to call over the stack and over
  the pot after calling 2, raises this street 1, the two players' chips committed 2), not 12.
  The transformer's state token reads those 13 and the 10 hand features (23 numbers).
- Parameters: FF 166,917 (policy) and 165,889 (value); TF 72,901 and 72,641 ("about 75,000").
- The transformer's GELU is the tanh form (PyTorch's `approximate="tanh"`), which the Rust pass
  computes exactly.
- All in before the flop: the 128 boards are each drawn without repeated cards, independently
  of each other (`arena::all_in_equity`, from a per-hand generator seeded from the run's
  generator), not 128 distinct boards. Each board is uniform on the remaining cards, so the
  return is still an unbiased estimate of the equity (T13 unchanged).
- A street with more than 6 actions keeps its last 6 in the observation. On the small menu no
  street of self-play has more than 5; only an opponent off the menu (LBR) can reach it.
- Implementation, not a change of function: training runs the transformer packed (rows grouped
  by their number of present tokens, only present tokens embedded, the last block computing the
  summary token alone), tested equal to the plain masked form (outputs to 1.4e-6, gradients to
  a relative 2e-5) and about 5 times faster; the Rust pass also skips absent tokens.

**A1.2 Development runs** (all at 4 runs side by side on this container, as the read runs will
be; one container restart stopped the first four 9 minutes in, and each resumed from its saved
state):

| Run | Seed | Game, form | α_end | A | Purpose | CPU hours | E at A |
| --- | --- | --- | ---: | ---: | --- | ---: | ---: |
| pf20-sigma | 1,305,903 | PF20, FF, D1 | 0.05 | 2^25 | speed, σM | 0.849 | 0.0097 bb |
| pf10-sigma | 1,305,904 | PF10, FF, D1 | 0.05 | 2^25 | speed, σM | 0.843 | 0.0062 bb |
| hu20-ff-sigma | 1,305,905 | HU20, FF, D0 | 0.05 | 2^25 | speed, σM | 0.825 | 16.8 bb/100 |
| hu20-tf-sigma | 1,305,906 | HU20, TF, D0 | 0.05 | 2^22 | speed, σ (reported) | 0.925 | 18.8 bb/100 |
| hu20-ff-valve, hu20-tf-valve | 1,305,907, 1,305,908 | HU20, FF and TF, D0 | 0.006 | the screen's A | the safety valve, to A / 4 | 1.53 (FF), 1.52 (TF), each to A / 4 | A1.4 |
| LBR timing | 1,305,909 (deals) | the two sigma runs' mixtures at A | | 600 (FF), 300 (TF) hands a setting | N_e | 0.45 (FF), 0.99 (TF) | A1.5 |

Smoke runs on 1,305,901 and 1,305,902 checked the harness only.

**A1.3 Speeds and lengths (section 13).**

- Push-or-fold: 39.5 million (PF20) and 39.8 million (PF10) decisions per CPU hour over the
  whole development run (the table score at each checkpoint is negligible). 1.5 core-hours fit
  5.9 x 10^7, so **A = 2^25 = 33,554,432 for both**, cap 1.875 CPU hours.
- The full game, per form: r is the training speed (decisions per CPU second, the run's CPU
  less its checkpoint matches) and e the CPU seconds of one checkpoint's two matches (20,000
  deals each). A run of budget C fits A = r (C - 17 e), its 17 scored checkpoints included: the
  speed "evaluation included" at the run's own size (a 1-hour development run spends a larger
  share on its 17 checkpoints than a 6-hour run does). Rounded down to a multiple of 2^20:

| Form | r (decisions a second) | e (seconds) | Screen A (C_s = 6) | Gate A (C_g = 16) |
| --- | ---: | ---: | ---: | ---: |
| FF | 13,007 | 23.2 | 275,775,488 (263 x 2^20) | 743,440,384 (709 x 2^20) |
| TF | 1,391 | 18.8 | 29,360,128 (28 x 2^20) | 78,643,200 (75 x 2^20) |

  Caps: 7.5 CPU hours a screen run, 20 a gate run.

**A1.4 Temperatures (section 4).**

- σM, the mean advantage scale in chips over the last A / 16 decisions at α_end 0.05: PF20
  222.5, PF10 158.0, HU20 642.7 (the FF run; fixed before the development runs were read as the
  one σM(HU20) is taken from, FF being the form the push-or-fold games train; the TF run's 644.1
  is reported beside).
- The floor B(τ) on section 4's grid (`plan.json`, `floor_table`; every solve's residual at
  most 1e-9): at τ = 0.07, 0.05 and 0.035 bb, PF20 2.67, 1.39 and 0.70 mbb, PF10 3.49, 1.91 and
  0.99 mbb.
- **PF20: α_end 0.025** (B(1.1 x 0.025 x 2.225 bb = 0.061 bb) = 2.06 mbb; 0.035 gives 3.91 mbb,
  over 2.5). **PF10: α_end 0.025** (B(0.043 bb) = 1.47 mbb; 0.035 gives 2.71 mbb).
- **HU20: α_end 0.006**: 0.025 x 222.5 / 642.7 = 0.0087, rounded down onto the ladder.
- **The safety valve** (section 4): two development runs at 0.006, FF and TF, each at its own
  screen length, stopped once checkpoint 4 (A / 4) was scored. Neither raised a NaN or
  section 9's collapse flag (H_k < 0.05 H_0 while E_k > 30 bb/100) at checkpoints 0 to 4: E_k
  (bb/100) went 59.3, 10.6, 8.6, 9.3, 8.1 (FF) and 59.1, 12.8, 10.4, 11.6, 12.8 (TF), and H_k
  from 1.18 to 0.52 (FF) and 1.19 to 0.62 (TF), about half of H_0, nowhere near 0.05 x H_0.
  **The valve does not apply: HU20 trains at α_end 0.006.** Not read as results.

**A1.5 Exploiter hand counts N_e (section 12, T8).** LBR played each form's development
candidate (the late mixture at A of hu20-ff-sigma and hu20-tf-sigma, at α_end 0.05) on the
deal seed 1,305,909: fcpa14 twice and then b56_14, in one process on 2 threads, 600 hands a
setting for FF and 300 for TF, with the CPU time each setting took measured by the program
(user and system time of the process, `cpu_seconds`). W is LBR's one-time set-up (its preflop
equity tables, filled on first use), the first fcpa14 pass less the second; c is the CPU a hand
once set up. Every gate and pilot LBR run is its own process, so a run of N hands is projected
at (W + N c) / 3,600 core-hours. Section 12 picks the largest of 200,000, 100,000, 50,000 and
20,000 projected at most 4 core-hours; it did not say what happens when 20,000 is over, which
the transformer's costs make happen. **Fixed now: then N_e is the largest multiple of 100
projected at most 4 core-hours** (T8's budget kept; the price is the larger Te that T8 names,
reported). The counts of the form that wins the screen apply (Addendum 2); both are fixed here,
before the screen.

| Form | W (CPU seconds) | c, fcpa14 (CPU seconds a hand) | c, b56_14 | N_e fcpa14 (projected core-hours) | N_e b56_14 (projected core-hours) |
| --- | ---: | ---: | ---: | ---: | ---: |
| FF | 625 | 0.148 | 1.389 | **50,000** (2.23) | **9,900** (3.99) |
| TF | 497 | 1.075 | 8.073 | **12,900** (3.99) | **1,700** (3.95) |

The per-hand standard deviations of these runs (bb a hand) give the gate's expected standard
error of one LBR match, 100 s / sqrt(N_e) bb/100: FF 6.69 (fcpa14) and 6.41 (b56_14), so about 3.0 and 6.4 bb/100 at
these N_e; TF 7.12 and 7.51, so about 6.3 and 18.2 bb/100. If the blueprint's spread under LBR is
like these, Te (2.97 x SE_AA, SE_AA about 1.41 x one match's SE) would be about 13 and 27 bb/100
for FF and 26 and 77 bb/100 for TF: **on the transformer the b56_14 condition would catch only a
large loss of robustness.** That is T8's stated cost, larger than section 16 foresaw; it matters
only if the transformer wins the screen, and it is said in the final report. LBR against the blueprint (the
pilot and the incumbent's side of Δe) plays the same N_e. From these timing runs, reported and
not read: LBR won -46.9 ± 27.3 (fcpa14) and +6.6 ± 26.2 bb/100 (b56_14) against the FF
candidate, -87.5 ± 41.1 and +12.0 ± 43.4 against the TF one, with 39% and 67% (FF), 36% and 74%
(TF) of the candidate's decisions after a bet off its menu.

**A1.6 Run order (section 18).** The screen runs first, on all 4 cores; the push-or-fold gates
run after it, on the core the HU20 gate's 3 runs leave free (with the pilot). Section 18 listed
them before the screen. Nothing about any run or read changes (the runs are independent and
each has its own seed); this only takes the push-or-fold gates off the path to the HU20 gate,
about 3 hours.

### Addendum 2 (22 Dec 2026): the screen's read; the gate's form

Written after the screen's read (section 10) and before any gate run. The four screen runs each
reached their A within the 6 core-hour budget (FF 5.84 and 5.84 CPU hours for 275.8 million
decisions; TF 6.00 and 6.03 for 29.4 million), the first stopped and resumed once on purpose
(section 14), all four stopped once more by a container restart and resumed from their saved
states. Each run's late mixture at A played 100,000 deals duplicate against the HU20 blueprint
on the screen's deal seed 1,305,211 (`results/screen/hu20/screen_read.json`):

| Form | Seed | Mixture (bb/100) | Last iterate (bb/100) | Flags | 2.8 at A |
| --- | --- | ---: | ---: | --- | --- |
| FF | 1,305,201 | -7.06 ± 0.84 | -8.26 | none | undertrained |
| FF | 1,305,202 | -8.35 ± 0.85 | -5.81 | none | |
| TF | 1,305,203 | -11.00 ± 0.88 | -11.44 | none | |
| TF | 1,305,204 | -7.81 ± 0.85 | -7.28 | none | undertrained |

Neither form's two runs both raised a NaN or a collapse; the means are -7.71 (FF) and -9.41
(TF). **The FF form goes to the gate** (section 10's rule). A screen, never quoted as the gate's
result; the transformer stays an option for N1b and N2 (5.0). With FF, Addendum 1's exploiter
hand counts are **N_e = 50,000 (fcpa14) and 9,900 (b56_14)**; the transformer's small b56_14
count (A1.5) does not arise.

Schedule (A1.6): the gate's 3 runs on 3 cores (FF, A = 743,440,384, cap 20 CPU hours, the first
seed stopped and resumed once); on the fourth core the pilot (section 12, one thread) and then
the push-or-fold gates. The gate's head-to-head and exploiter reads start only after Addendum 3
(Te from the pilot) is committed.

### Addendum 3 (22 Dec 2026): the exploiter pilot and Te

Written after the pilot (section 12) and before any gate hand (the gate's runs were training,
their first checkpoints not yet scored past t = 0). LBR played the HU20 blueprint twice per
setting on the disjoint pilot seeds 1,305,025 and 1,305,026, N_e hands each, 0.79 CPU hours in
all (`results/pilot/hu20/pilot.json`):

| Setting | Hands (each) | LBR wins, seed 025 (bb/100) | LBR wins, seed 026 (bb/100) | sd a hand (bb) | SE_AA | **Te = 2.97 x SE_AA** |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| fcpa14 | 50,000 | 14.14 ± 2.83 | 12.45 ± 2.82 | 6.33, 6.31 | 4.00 | **11.88 bb/100** |
| b56_14 | 9,900 | 137.39 ± 5.89 | 137.66 ± 5.79 | 5.86, 5.76 | 8.26 | **24.54 bb/100** |

So a seed passes the exploiter condition when Δe + 1.96 SE(Δe) < 11.88 (fcpa14) and < 24.54
(b56_14), both read once.

**What this condition can and cannot show.** The figures repeat Phase 5's for the same game, menu
and buckets (`small-k200`, 100,000 hands: 11.5 ± 2.0 and 128.9 ± 1.9; `experiments.md`, Phase 5).
The blueprint is badly exploitable off its own menu: where its abstract game can't follow a bet it
checks or calls. The condition is relative to it (2.2: "not materially worse than the incumbent"),
so on b56_14 a candidate could lose about 160 bb/100 to LBR and still pass. **A pass there says
"no worse than a weak incumbent", not "robust".** This was knowable from Phase 5 and should have
been in section 16's trade-offs; the pre-registration missed it. The rule stays as registered,
since it is fixed before the gate and the gate is a correctness gate. What LBR wins against each
candidate in absolute terms is reported beside every Δe, and no claim of robustness rests on the
b56_14 pass alone.
