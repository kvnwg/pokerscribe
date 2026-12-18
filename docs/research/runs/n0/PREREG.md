# N0 pre-registration: arm (a) on Kuhn and Leduc, 2 and 3 players

Written 16 Dec 2026 by the N0 worker session, before any N0 training and before the tabular
reference of section 3 was measured. Roadmap: `docs/research/ROADMAP.md`, sections 5.0 (rules for
the whole ladder), 5.1 (N0), 2.3 (screens), 2.4 (seeds), 2.8 (checkpoints, undertrained and
stalled). Cost: $0, this 4-core container only. Arms (b) and (c) are not part of this
pre-registration.

Where the roadmap gives a value as "proposed", this document uses that value as written and says
so ("5.1, proposed"). Everything a run needs is fixed here or by a rule written here; the few
values that can only be known after a measurement (the 3-player Leduc target, the gate
configuration chosen by the screen) are filled in by addenda at the end of this file, each written
before the runs it governs start.

## 1. What N0 decides

- **A correctness gate** for arm (a), self-play policy gradient (PPO, Schulman et al., arXiv
  1707.06347; MMD, Sokota et al., ICLR 2023, arXiv 2206.05825), on four games from the `toygames`
  crate: Kuhn 2 players, Kuhn 3 players, Leduc 2 players, Leduc 3 players.
- **The measure**: the exact exploitability of the network's **current** policy (the last
  iterate, the policy the network would play), NashConv divided by the number of players
  (OpenSpiel's definition), computed by `cfr::exploitability` over the full game tree. No
  average policy is formed; the network is read at every information set and the table of its
  action probabilities is scored.
- **The gate, per game** (5.1, proposed): the median of 3 gate seeds' exploitability at the end
  of the run's budget (section 5) is under the target, and no instability flag is raised
  (section 7).
- **What it never decides** (5.0): N0 is a correctness gate. It never drops an arm for
  inefficiency, and a failure is recorded as (a) implementation failure unless a diagnosis shows
  the limit persists across reasonable implementations and budgets.

## 2. Targets (5.1, proposed; used as written)

| Game | Target exploitability | Basis |
| --- | ---: | --- |
| Kuhn, 2 players | 0.005 | 5.1; tabular ES-MCCFR 5.4e-4 at 2M iterations |
| Kuhn, 3 players | 0.01 | 5.1; tabular ES-MCCFR 8.6e-3 at 10^4, 5.3e-4 at 10^7 |
| Leduc, 2 players | 0.10 | 5.1; tabular ES-MCCFR 8.2e-2 at 10^5, 2.0e-2 at 10^6; the uniform policy 2.37 |
| Leduc, 3 players | 5 times tabular ES-MCCFR at 10^7 iterations: **0.0688** | measured by section 3 before any training (Addendum 1): median 1.377e-2 at 10^7 |

Units: chips a game, NashConv / players, as `engine/crates/cfr/README.md` reports them.

## 3. The 3-player Leduc tabular reference (measured at $0 before any training)

5.1 says the 3-player Leduc basis is not in the repository yet and is measured at $0 first.

- **Solver**: the `cfr` crate's `Mccfr` with `MccfrConfig::new(Sampling::External, seed)` and no
  other option: no linear weighting, no pruning, float regrets, one thread. This is the
  configuration of the "ES-MCCFR" rows of `engine/crates/cfr/README.md`.
- **Game**: `toygames::Leduc::new(3)`.
- **Seeds**: 1,304,101, 1,304,102 and 1,304,103 (allocation `n0-tabular-reference`).
- **Length**: 10^7 iterations each; the exploitability of the average policy is read at 10^4,
  10^5, 10^6 and 10^7 iterations, with the iterations per second.
- **Basis**: the median of the three seeds' exploitability at 10^7. **Target = 5 times the
  basis**, kept to three significant figures. The uniform policy's exploitability is reported
  beside it for scale.
- **Tool**: `engine/crates/cfr/examples/n0_reference.rs` (written for this, the crate's own
  solver and evaluation, nothing else). Output kept in `docs/research/runs/n0/reference/`.
- The result goes into Addendum 1 of this file and `experiments.md` before any N0 training.

## 4. Arm (a): the two forms and their fixed settings

Implemented from the papers, not from any other code (no AGPL code; OpenSpiel, Apache 2.0, only
as a black-box numeric cross-check). The harness: `tools/n0/` (Python, PyTorch) on the games and
the exact evaluation in Rust through the bindings (`pokerscribe_engine`), the split the roadmap
proposes for RL (section 11, question 11: games in Rust, PyTorch only for learning).

**Self-play.** One policy network and one value network are shared by every seat (as Rudolph et
al. 2026 and Sokota et al. 2023 ran it). Every seat's decisions train the same networks.

**Inputs.** The information-state tensor of the acting player: one-hot seat, one-hot private
card, one-hot public card (Leduc; zeros before it is dealt), and the betting so far as one-hot
action slots (Kuhn: one slot per possible action, pass or bet; Leduc: per round a slot per
possible action, fold, call or raise, 3n - 2 slots a round for n players). A test checks that the
tensor is a function of the information set and tells every pair of information sets apart.
Stack behind (5.0, "Inputs"): Kuhn and Leduc have fixed bet sizes and no stacks or all-ins, so
there is no stack input to carry at N0.

**Fixed settings, both forms** (Rudolph et al.'s PPO defaults where they exist; each departure
is marked and its reason given):

| Setting | Value | Note |
| --- | --- | --- |
| Policy network | MLP, 2 hidden layers of 256, tanh | Rudolph et al. used 3 x 512 for larger games; trade-off T1 (section 10) |
| Value network | separate MLP, same shape, scalar output | |
| Initialisation | orthogonal: gain sqrt(2) hidden, 0.01 policy head, 1 value head; zero biases | standard PPO practice |
| Illegal actions | masked (logit minus infinity) before the softmax | Rudolph et al. masked; Sokota et al.'s RLlib wrapper penalised instead |
| Optimizer | Adam, eps 1e-5, constant learning rate (grid) | no linear decay to 0: a run must be able to continue past its planned length (section 5) |
| Batch | 1,024 complete episodes an update (every seat's decisions in them) | whole episodes only, so no episode is cut and none is length-biased |
| Epochs, minibatches | 4 epochs of 4 minibatches | Rudolph et al.'s defaults |
| Clip ε | 0.2 | Schulman et al.'s value (Rudolph et al.'s default 0.1) |
| Discount γ, GAE λ | γ = 1, λ = 1: the advantage is the player's return minus the value baseline | Rudolph et al. 0.99 and 0.95; a discount changes the game's payoffs and λ < 1 biases the advantage while the value is wrong; episodes are short |
| Advantage normalisation | per minibatch, mean 0, sd 1 | Rudolph et al.'s default |
| Value target | the player's return divided by the game's largest payoff (Kuhn 2p 2, Kuhn 3p 4, Leduc 2p 13, Leduc 3p 26); squared error, coefficient 0.5; no value clipping | scaling keeps the value loss on one scale across games |
| Gradient clipping | global norm 0.5, the policy network's and the value network's gradients clipped separately | Rudolph et al.'s 0.5; separately so the value's gradient cannot crowd out the policy's |
| Entropy | exact entropy of the masked policy at each decision | |
| Threads | one PyTorch thread a run | core-hours are counted per run |

**The two forms.**
- **PPO** (Schulman et al.): maximise E[min(r A, clip(r, 1 - ε, 1 + ε) A)] + α(t) H(π(s)), minus
  the value loss, where r = π(a|s) / π_old(a|s).
- **MMD** (Sokota et al., appendix L: the PPO objective with entropy and a **reverse** KL term to
  the previous policy; their deep experiments kept PPO's clipping and replaced its adaptive
  forward KL with a reverse one, appendix J; Rudolph et al. likewise "add a backward KL term in
  the PPO loss"): the PPO objective above minus β(t) KL(π(s), π_old(s)), the KL computed exactly
  over the legal actions from the logits stored at the rollout. With a uniform magnet, the
  entropy term is the magnet term (KL to uniform is log of the action count minus the entropy).

**Schedules.** t counts decisions (every seat's actions, the "time steps" of both papers); A is
the run's planned length (section 5). An annealed coefficient follows Sokota et al.'s square-root
schedule, horizon-free so a run can continue past A:
- entropy, annealed: α(t) = α_end sqrt(A / t'), with t' = max(t, A / 1024) (so at most 32
  times α_end at the start);
- reverse KL, annealed: β(t) = β_end sqrt(t' / A) (Sokota et al.'s η_t = 0.05 sqrt(10M / t) is
  β = 1 / η = 20 sqrt(t / 10M), here anchored at A);
- constant: the value throughout.

**The screen's grid** (12 configurations a game; section 8 picks one):

| Name | Form | Entropy α | Reverse KL β | Learning rate | Source |
| --- | --- | --- | --- | ---: | --- |
| P1 | PPO | constant 0.05 | none | 2.5e-4 | Rudolph et al.'s PPO defaults |
| P2 | PPO | constant 0.02 | none | 2.5e-4 | |
| P3 | PPO | annealed, α_end 0.01 | none | 2.5e-4 | |
| P4 | PPO | annealed, α_end 0.003 | none | 2.5e-4 | |
| P5 | PPO | annealed, α_end 0.01 | none | 1e-3 | |
| P6 | PPO | annealed, α_end 0.003 | none | 1e-3 | |
| M1 | MMD | constant 0.05 | constant 0.05 | 2.5e-4 | Rudolph et al.'s MMD defaults |
| M2 | MMD | annealed, α_end 0.05 | annealed, β_end 20 | 2.5e-4 | Sokota et al.'s schedule (appendix J) |
| M3 | MMD | annealed, α_end 0.01 | annealed, β_end 20 | 2.5e-4 | |
| M4 | MMD | annealed, α_end 0.003 | annealed, β_end 20 | 2.5e-4 | |
| M5 | MMD | annealed, α_end 0.01 | annealed, β_end 20 | 1e-3 | |
| M6 | MMD | annealed, α_end 0.003 | annealed, β_end 20 | 1e-3 | |

Rudolph et al. found the entropy coefficient the most important setting and the best constant
values far above library defaults (0.05 to 0.2 on their games); N0's targets are tighter than
the exploitabilities their games reached, so the grid adds annealed entropy (which removes the
regularisation's bias as it shrinks) and one larger learning rate. If the harness's development
runs (section 9's development seeds, never a screen or gate seed) show the grid cannot run at
all (every configuration diverging or producing NaN), a revised grid is written as an addendum,
with the reason, before the screen starts; otherwise it is frozen as above.

## 5. Run lengths, budgets and caps

- **Planned length L** (decisions, every seat counted): Kuhn 2p and 3p 2^24 (16,777,216);
  Leduc 2p 2^26 (67,108,864); Leduc 3p 2^27 (134,217,728). These are at or above Rudolph et
  al.'s 10M steps and below the caps at the speed estimated before the harness existed (about
  10M decisions in 15 to 35 minutes of one core). **If the measured speed (the first screen
  run of a game) says L would not fit in its cap, L halves until it does**, and the change is
  recorded before the gate runs.
- **Caps** (5.1, proposed; per arm and seed): Kuhn 4 core-hours, Leduc 2p 40, Leduc 3p 100. A
  core-hour is one hour of the run's process CPU time (user plus system), evaluation included.
  A run that reaches its cap stops there and is read there.
- **The budget a gate run is read at is its planned length L**, extended by the rule below; the
  cap is the most it may use. Reading at L, below the cap, can only make a pass harder (less
  training), never easier.
- **Extension** (2.8, "undertrained ... may continue if its cap allows"): if at L the median of
  the 3 gate seeds is above the target and at least 2 of the 3 are undertrained (exploitability
  improved by at least 10% from L/2 to L), all three continue to 2L, and again to 4L and so on,
  each doubling only if the measured CPU time projects every seed to stay within the cap. The
  gate is read at the last length reached. Schedules continue unchanged (they do not depend on
  the length).
- **Screen runs**: length L/4 (A = L/4 for their schedules), cap a quarter of the gate cap, no
  extension.
- **Time box** (5.1): three weeks of session time for N0 in all.

## 6. Checkpoints and what is logged

- **Scored checkpoints** at t = 0 and every L/16 decisions (16 after t = 0 up to L; extensions
  continue every L/16). Each is scored exactly: exploitability, NashConv, each player's best
  response gain, each player's expected value, and the mean policy entropy over all information
  sets (each set weighted equally; exact, from the network). The doubling subset used by 2.8's
  rules is L/4, L/2, L (and 2L, 4L if extended): at least 3 checkpoints, each twice the compute
  of the one before.
- **Training statistics** logged every update: mean on-policy entropy, policy loss, value loss,
  the KL between old and new policies (exact, on the batch), clip fraction, and each network's
  gradient norm before clipping, the coefficients α(t), β(t), and any NaN.
- **Saved state** (5.0, "Checkpoints and resume"): weights, optimizer state, every random
  generator's state (PyTorch, the environment's) and the counters, written atomically (temporary
  file, then rename) at every scored checkpoint, every 10 minutes and on SIGTERM; a run started
  again resumes from it. Each game's first screen run and first gate run are stopped by SIGTERM
  once on purpose and resumed. The first screen run of each game is also run again
  uninterrupted with the same configuration and seed, as a development check whose result is
  not used, to check that the resumed run ends exactly where the uninterrupted one does.

## 7. Instability flags (5.0's stopping rules; numbers proposed there, used as written)

E_k is the exploitability at scored checkpoint k; H_k the mean policy entropy over information
sets; H_0 the value at t = 0.

- **Divergence**: a run diverges when, at two scored checkpoints in a row, E_k > 1.5 x min over
  j < k of E_j (worse than its best checkpoint so far by over 50%). The flag is raised when this
  happens in 2 of the 3 gate seeds, or when any seed produces a NaN (a loss, a parameter or the
  exploitability).
- **Collapse**: at any scored checkpoint of any seed, H_k < 0.05 x H_0 while E_k > 3 x the
  target.
- **Cycling**: at the final checkpoint of any seed, over its last four scored checkpoints,
  (max - min) of E > 0.30 x their mean and the least-squares slope of E against the checkpoint
  index is not negative (no downward trend). Earlier windows are reported, not judged.
- **Stalled** (2.8): at L, short of the target, and improved by under 5% over each of the last
  two doublings (L/4 to L/2, and L/2 to L).
- **Undertrained** (2.8): improved by at least 10% from L/2 to L.

Runs are not stopped early except on a NaN: they are cheap, and a full curve is more useful
than an early stop. Every flag is recorded. A flagged or stalled game gets a diagnosis in
`experiments.md` (capacity, data, algorithm or compute, 2.8), and the stop is recorded as (a)
implementation failure unless the diagnosis supports (b) (5.0).

Two properties of these rules as written, noted once: divergence and cycling compare relative
changes, so a run already far under its target that fluctuates at its noise floor (say between
0.0015 and 0.0025 on Kuhn) can raise them; and collapse is not judged below three times the
target. They are applied as written.

## 8. The screen (2.3: never promotes)

- For each game, the 12 configurations of section 4, each on 2 screen seeds, each run L/4
  decisions.
- **Ranking**: the geometric mean of the two seeds' final exploitability. A configuration with
  a NaN, a collapse (in either seed) or a divergence in both seeds ranks below every
  configuration without one.
- **The gate configuration** of the game is the first-ranked one, PPO or MMD. It is written in
  an addendum with the screen's whole table before that game's gate runs start. Each game is
  screened on its own: settings found on one game are not assumed to carry to another (5.1's
  named risk).
- Every screened configuration is logged in `experiments.md`, failures included. The screen's
  figures are never quoted as the gate's result (2.3, no winner's curse); the gate runs on fresh
  seeds.

## 9. Seeds (2.4; registered in `docs/research/seeds.json` before any run)

| Use | Seeds | Allocation |
| --- | --- | --- |
| Gate, Kuhn 2p | 1,304,001 to 1,304,003 | `gate-n0` (was `roadmap-n0`, 1,304,001 to 1,304,100) |
| Gate, Kuhn 3p | 1,304,011 to 1,304,013 | `gate-n0` |
| Gate, Leduc 2p | 1,304,021 to 1,304,023 | `gate-n0` |
| Gate, Leduc 3p | 1,304,031 to 1,304,033 | `gate-n0` |
| Fresh seeds for a repeat, if a later pre-registration asks | 1,304,051 to 1,304,083 | `gate-n0` |
| Tabular reference, Leduc 3p | 1,304,101 to 1,304,103 | `n0-tabular-reference` |
| Screen, Kuhn 2p | 1,304,201 to 1,304,224 | `n0-screen` |
| Screen, Kuhn 3p | 1,304,251 to 1,304,274 | `n0-screen` |
| Screen, Leduc 2p | 1,304,301 to 1,304,324 | `n0-screen` |
| Screen, Leduc 3p | 1,304,351 to 1,304,374 | `n0-screen` |
| Development (harness tests, smoke runs, the resume check's uninterrupted runs) | 1,304,901 to 1,304,999 | `n0-development` |

Screen seeds: configuration i (P1 to P6 are 1 to 6, M1 to M6 are 7 to 12) uses the game's first
seed + 2(i - 1) and + 2(i - 1) + 1. A run's one seed sets PyTorch's generator, the environment's
generator and the order of minibatches. Tests in CI use small seeds outside the block.

## 10. Trade-offs (safeguard 1; N0 is $0 and a correctness gate, so none is in bb/100)

| # | Trade-off | What it saves | Possible cost | How it is seen |
| --- | --- | --- | --- | --- |
| T1 | Policy and value MLPs 2 x 256, not Rudolph et al.'s 3 x 512 | about 4 times the CPU a decision | too little capacity: none expected, the largest game here has 25,600 information sets a network of this size can tell apart | a stall; the diagnosis then tries 3 x 512 |
| T2 | 12 configurations on 2 seeds at a quarter length, not 50 on 3 at full length | about 20 times the tuning compute | a good setting missed, an arm failing for tuning | the screen table; a failure is recorded as (a), the arm stays eligible |
| T3 | Read at the planned length L, below the cap, with the doubling rule | hours of container time | a run that would pass with more training reads as failed | 2.8's undertrained rule extends such runs while the cap allows |
| T4 | Plain self-play: no league of past checkpoints and exploiters | the league's machinery and its compute | cycling a league would damp | the cycling flag and the curves |
| T5 | Only the current policy is scored; no average policy | an averaging network | last-iterate oscillation shows as failure | the curves; MMD's last iterate is the one its theory covers |

## 11. Status of the requirements (governance rule 6)

| Requirement | Status in this session |
| --- | --- |
| Pre-registration (this file) | completed when committed |
| Leduc 3p tabular reference (section 3) | completed: Addendum 1, target 0.0688 |
| Harness: PPO and MMD, exact scoring, checkpoints and resume, stability logging, tests in CI | in progress |
| Kuhn 2p, Kuhn 3p: screen and gate, 3 seeds | planned in this session |
| Leduc 2p: screen and gate | planned as time allows in this container |
| Leduc 3p: screen and gate | later session (unimplemented here) |
| The league (a pool of past checkpoints and exploiters, 5.0's description of arm (a)) | unimplemented: N0 runs arm (a) as plain self-play, the form Rudolph et al. and Sokota et al. tested; the league is not built in this session (T4) |
| Arms (b) and (c) | out of scope for this session |
| Independent replication (5.0) | not done; N0 is a correctness gate, not a strong claim |
| OpenSpiel numeric cross-check | optional, black box only |

## 12. Reproducibility

- Each run writes `manifest.json` (git commit, configuration, seed, game, PyTorch and Python
  versions, the planned length, the cap), `metrics.jsonl` (one line per scored checkpoint and
  per update) and its saved state. Results are kept under `docs/research/runs/n0/results/`
  (metrics and manifests; the saved states stay out of git when large).
- The gate runs of a game use one commit of the harness, recorded in their manifests.
- Results are written up in `docs/research/runs/n0/RESULTS.md` and logged in
  `docs/research/experiments.md`.

## Addenda

Addendum 1 records the 3-player Leduc reference and target; Addendum 2 onwards the measured
speeds, any change of L, and each game's screen table and gate configuration, each before the
runs it governs.

### Addendum 1: the 3-player Leduc reference and target (16 Dec 2026, before any training)

Run as section 3 fixes it: `cargo run --release -p cfr --example n0_reference -- leduc3
1304101 1304102 1304103`, this container, one thread, about 70 s a seed (125,000 to 149,000
iterations a second; the exact evaluation of 3-player Leduc takes 0.7 to 0.9 s). Output:
`reference/leduc3_es_mccfr.txt`.

| Iterations | Seed 1,304,101 | Seed 1,304,102 | Seed 1,304,103 | Median |
| ---: | ---: | ---: | ---: | ---: |
| 10^4 | 9.62e-1 | 1.02 | 9.64e-1 | 9.64e-1 |
| 10^5 | 2.62e-1 | 2.71e-1 | 2.73e-1 | 2.71e-1 |
| 10^6 | 5.22e-2 | 5.06e-2 | 5.00e-2 | 5.06e-2 |
| 10^7 | 1.511e-2 | 1.262e-2 | 1.377e-2 | **1.377e-2** |

The uniform policy's exploitability: 4.2037. **Basis: 1.376614e-2. Target for 3-player Leduc:
5 times the basis, 0.0688** (6.88307e-2 kept to three significant figures). It is tighter than
2-player Leduc's 0.10, against a uniform policy at 4.20 (2-player: 2.37).

### Addendum 2: 2-player Kuhn's speed, L and gate configuration (16 Dec 2026, before its gate)

**Speed and L.** The first screen run (P1, seed 1,304,201) ran about 20,000 decisions a second
on one core (2^22 decisions in 0.058 core-hours, scoring included); every screen run took 0.054
to 0.062 core-hours. L = 2^24 projects to about 0.23 core-hours against the cap of 4, so **L
stays 2^24**. The deliberate stop (SIGTERM at 60 s) and resume of P1 seed 1,304,201 worked
(exit 75, resumed from its saved state, ended at 2^22).

**The screen** (2^22 decisions a run, A = 2^22; `python -m tools.n0.report screen --game
kuhn2`). Every configuration carries a flag that ranks it last (a collapse in either seed, or a
divergence in both): the rule then orders them among themselves by the geometric mean, as for
unflagged ones.

| Rank | Config | Seeds | Final exploitability | Geometric mean | Flags |
| ---: | --- | --- | --- | ---: | --- |
| 1 | M2 | 1304215, 1304216 | 0.0465, 0.0353 | 0.0405 | cycles, diverges (both) |
| 2 | P1 | 1304201, 1304202 | 0.1532, 0.1443 | 0.1487 | collapses |
| 3 | M5 | 1304221, 1304222 | 0.1851, 0.1744 | 0.1797 | collapses, diverges |
| 4 | P5 | 1304209, 1304210 | 0.1755, 0.2096 | 0.1918 | collapses, diverges |
| 5 | M1 | 1304213, 1304214 | 0.1886, 0.6568 | 0.3519 | collapses, diverges |
| 6 | P4 | 1304207, 1304208 | 0.4167, 0.3190 | 0.3646 | collapses |
| 7 | M3 | 1304217, 1304218 | 0.4166, 0.3226 | 0.3666 | collapses, cycles, diverges |
| 8 | P2 | 1304203, 1304204 | 0.4167, 0.3234 | 0.3671 | collapses, diverges |
| 9 | M6 | 1304223, 1304224 | 0.4166, 0.4163 | 0.4165 | collapses, diverges |
| 10 | M4 | 1304219, 1304220 | 0.4166, 0.4165 | 0.4165 | collapses, diverges |
| 11 | P3 | 1304205, 1304206 | 0.4166, 0.4167 | 0.4166 | collapses, diverges |
| 12 | P6 | 1304211, 1304212 | 0.6617, 0.4167 | 0.5251 | collapses, diverges |

0.4167 (5/12) is a pure policy's exploitability: those runs ended deterministic. **Gate
configuration for 2-player Kuhn: M2** (MMD, Sokota et al.'s schedule: α_end 0.05, β_end 20,
learning rate 2.5e-4), on seeds 1,304,001 to 1,304,003 at L = 2^24, A = 2^24. M2's screen
runs reached 0.0118 and 0.0143 at their best checkpoints and rose to 0.0465 and 0.0353 by the
end; screen figures are not the gate's result (section 8).

### Addendum 3: 3-player Kuhn's speed, L and gate configuration (16 Dec 2026, before its gate)

**Speed and L.** Every 3-player Kuhn screen run (2^22 decisions) took 0.051 to 0.058
core-hours, about 20,000 decisions a second on one core. L = 2^24 projects to about 0.22
core-hours against the cap of 4, so **L stays 2^24**. The deliberate stop (SIGTERM at 60 s)
and resume of the first run (P1, seed 1,304,251) worked.

**2-player Kuhn's gate** (recorded here because it ended before this addendum): M2 at L = 2^24
gave a median of 0.0108 (seeds 0.0064, 0.0108, 0.0126), divergence in 2 of 3 seeds; 2 of 3
seeds were undertrained, so all three continued to 2L = 2^25 (section 5), where the median was
0.0253 (0.0192, 0.0253, 0.0253), no seed undertrained, divergence and cycling. **2-player Kuhn
fails** for arm (a) as registered.

**The screen** (2^22 decisions a run, A = 2^22). Again every configuration carries a flag that
ranks it last (M2: cycling and divergence in seed 1,304,265, divergence in 1,304,266, no
collapse), so the geometric mean orders them.

| Rank | Config | Seeds | Final exploitability | Geometric mean | Flags (either seed) |
| ---: | --- | --- | --- | ---: | --- |
| 1 | M2 | 1304265, 1304266 | 0.0239, 0.0160 | 0.0196 | cycles, diverges (both) |
| 2 | M1 | 1304263, 1304264 | 0.2745, 0.2108 | 0.2406 | collapses, diverges |
| 3 | P6 | 1304261, 1304262 | 0.2778, 0.2604 | 0.2690 | collapses |
| 4 | P3 | 1304255, 1304256 | 0.2751, 0.2647 | 0.2699 | collapses, diverges |
| 5 | P5 | 1304259, 1304260 | 0.2357, 0.3333 | 0.2803 | collapses, diverges |
| 6 | M6 | 1304273, 1304274 | 0.3476, 0.3043 | 0.3252 | collapses, diverges |
| 7 | M5 | 1304271, 1304272 | 0.2411, 0.5970 | 0.3794 | collapses, diverges |
| 8 | M4 | 1304269, 1304270 | 0.5949, 0.3843 | 0.4782 | collapses, diverges |
| 9 | P2 | 1304253, 1304254 | 0.3054, 0.9375 | 0.5351 | collapses, diverges |
| 10 | P1 | 1304251, 1304252 | 0.2303, 1.4490 | 0.5777 | collapses, diverges |
| 11 | P4 | 1304257, 1304258 | 0.2760, 1.2350 | 0.5838 | collapses, cycles, diverges |
| 12 | M3 | 1304267, 1304268 | 0.6747, 0.8314 | 0.7490 | collapses, cycles, diverges |

**Gate configuration for 3-player Kuhn: M2**, on seeds 1,304,011 to 1,304,013 at L = 2^24,
A = 2^24. M2's screen runs reached 0.0127 and 0.0145 at their best checkpoints (target 0.01).

### Addendum 4: 2-player Leduc's speed, L and gate configuration (16 Dec 2026, before its gate)

**Speed and L.** Every 2-player Leduc screen run (2^24 decisions) took 0.206 to 0.264
core-hours, 18,000 to 22,000 decisions a second on one core. L = 2^26 projects to about 1.0
core-hour against the cap of 40, so **L stays 2^26**. The deliberate stop and resume of the
first run (P1, seed 1,304,301) worked.

**3-player Kuhn's gate** (ended before this addendum): M2 at L gave a median of 0.0152,
divergence in 3 of 3 seeds, 2 of 3 undertrained, so all three continued to 2L, where the median
was 0.0207 (0.0119, 0.0242, 0.0207), 1 of 3 undertrained, divergence and cycling. **3-player
Kuhn fails** for arm (a) as registered.

**The screen** (2^24 decisions a run, A = 2^24). Here five configurations are not ranked last
(no collapse, no NaN, divergence in at most one seed).

| Rank | Config | Seeds | Final exploitability | Geometric mean | Flags (seed 1; seed 2) |
| ---: | --- | --- | --- | ---: | --- |
| 1 | M2 | 1304315, 1304316 | 0.2379, 0.4110 | 0.3127 | none; cycles, diverges |
| 2 | P6 | 1304311, 1304312 | 1.125, 0.7258 | 0.9035 | none; diverges |
| 3 | P1 | 1304301, 1304302 | 0.9740, 0.9151 | 0.9441 | none; none |
| 4 | P2 | 1304303, 1304304 | 1.149, 0.9231 | 1.030 | cycles, diverges; none |
| 5 | M4 | 1304319, 1304320 | 1.567, 1.907 | 1.728 | none; diverges |
| 6 | M3 | 1304317, 1304318 | 0.6664, 0.7457 | 0.7049 | diverges; diverges (ranked last) |
| 7 | M1 | 1304313, 1304314 | 1.111, 0.9653 | 1.036 | cycles, diverges; diverges (ranked last) |
| 8 | M5 | 1304321, 1304322 | 1.227, 1.248 | 1.238 | diverges; diverges (ranked last) |
| 9 | P5 | 1304309, 1304310 | 1.785, 0.9309 | 1.289 | diverges; cycles, diverges (ranked last) |
| 10 | P3 | 1304305, 1304306 | 1.137, 2.330 | 1.628 | diverges; cycles, diverges (ranked last) |
| 11 | P4 | 1304307, 1304308 | 1.617, 2.275 | 1.918 | cycles; collapses, diverges (ranked last) |
| 12 | M6 | 1304323, 1304324 | 1.259, 3.398 | 2.069 | diverges; diverges (ranked last) |

**Gate configuration for 2-player Leduc: M2**, on seeds 1,304,021 to 1,304,023 at L = 2^26,
A = 2^26. M2's screen runs reached 0.198 and 0.209 at their best checkpoints (target 0.10); the
uniform policy is 2.37.

### Addendum 5: section 2.8's diagnosis of arm (a) (16 Dec 2026, before any diagnosis run)

Written by the diagnosis worker session after the registered runs above failed (PR #272;
`RESULTS.md`: Kuhn 2p median 0.0253, Kuhn 3p 0.0207, Leduc 2p 0.326, each recorded as (a),
implementation failure, the arm eligible), before any code of this addendum existed or ran. It
does not reinterpret those runs: their results stand as recorded. **Targets unchanged**
(section 2). $0, this container only. Arms (b) and (c) are out of scope.

#### 5.1 What is measured, and why

`RESULTS.md` ruled out capacity on Kuhn and compute on all three games and named the last
iterate's movement as the likely cause, without separating its two possible parts. This
diagnosis separates them and tries the candidate fixes:

- **Bias of the uniform magnet.** M2's update is PPO's clipped surrogate on advantages
  normalized per minibatch, minus α(t) times the entropy at each sampled decision, plus β(t)
  times the reverse KL to the rollout's policy. The clip never bound in the registered runs
  (clip fraction 0.000 in every logged window) and the KL term is zero at a fixed point, so a
  stationary policy of the expected update satisfies, at every information set I,
  π(a | I) = softmax over a of q(I, a) / τ, where q(I, a) is the expected payoff in chips of
  action a at I (conditional on reaching I, the others and chance as they play, the policy
  itself afterwards) and **τ = α σ M chips**: σ is the standard deviation of a minibatch's
  advantages in the units the loss uses (returns divided by M), M the game's largest payoff. The
  sampling weight of I multiplies both terms and cancels. This fixed point is the logit agent
  quantal response equilibrium (AQRE; McKelvey and Palfrey 1998), the fixed point Sokota et
  al. show behavioral-form MMD converging to (arXiv 2206.05825, appendix G.4). It is not a Nash
  equilibrium: its exploitability is the floor M2's last iterate would settle at with exact
  gradients. From the registered runs' value losses (σ about the square root of twice the value
  loss: 0.42, 0.22 and 0.26), τ at L was about **0.04 chips on both Kuhn games and 0.17 on
  2-player Leduc**. Nobody has computed what exploitability those temperatures imply.
- **Noise.** The policy moved by a reverse KL of about 1e-5 an update at L on Kuhn (a step set
  by Adam's constant learning rate, not by β), and the exploitability changed by up to 9 times
  between neighbouring checkpoints. Averaging iterates, a smaller late step and larger batches
  each reduce noise; none reduces the bias.
- **The fixes** (the brief's candidates): scoring an average of iterates; Sokota et al.'s
  moving magnet (their appendix H.5: the magnet ρ trails the current policy, so the fixed point
  moves to a Nash equilibrium instead of an AQRE, with the temperature held instead of
  annealed further); learning-rate decay late; larger batches. Temperature annealing itself
  is already M2's (it is Sokota et al.'s deep schedule exactly: η_t = α_t = 0.05 sqrt(10M / t),
  10M read as A); annealing faster was tested in effect by M3 to M6 (smaller α throughout),
  which collapsed, so it is not an arm here.

#### 5.2 Part A: the exact floor (no training, no seeds)

For each game, the AQRE at a grid of temperatures, computed exactly on the full tree:
τ in {1, 0.5, 0.3, 0.2, 0.15, 0.1, 0.07, 0.05, 0.035, 0.025, 0.017, 0.012, 0.008, 0.005}
chips, and at each uniform-magnet run's measured τ at its read length (section 5.6 below).

- **Method** (`tools/n0/aqre.py`): logits z per information set; q(π) from one exact tree walk
  (the engine's counterfactual action values divided by the counterfactual reach); damped
  update z ← (1 - λ) z + λ q / τ with λ starting at 0.5 and halved whenever the residual grows;
  homotopy from τ = 10 (near uniform) down the grid, τ falling by at most a factor 1.1 a step,
  each step warm-started from the last. Residual: the largest total-variation distance over
  information sets between π(I) and softmax(q(I) / τ). Converged when it is at most 1e-7
  (Kuhn, Leduc 2p) or 1e-5 (Leduc 3p); the residual reached is reported either way.
- Exploitability of each AQRE by the gate's scorer (`ToyGame.score`). In the 3-player games an
  AQRE need not be unique; the homotopy follows the branch that starts near uniform, and the
  result is reported as that branch's.
- A check that holds by construction: in an AQRE, a best response gains at most τ ln k at each
  of its own decisions (k legal actions), so the exploitability is at most τ ln 3 times the
  most decisions a player can make in one game. The solver's tests assert it.

#### 5.3 Part B: the screen's five arms

Each arm is M2 (section 4: MMD, α(t) = 0.05 sqrt(A / t'), β(t) = 20 sqrt(t' / A),
learning rate 2.5e-4, 1,024 episodes an update, 4 epochs of 4 minibatches, network 2 x 256,
every other setting of section 4's table) with one or two changes:

| Arm | Change from M2 | What it tests |
| --- | --- | --- |
| D0 | none | the control on fresh seeds; its averages test averaging (section 5.4) |
| D1 | learning rate 2.5e-4 up to A / 16, then 2.5e-4 x (A / 16) / t (1/16 of it at A, 1/32 at 2A) | noise: the step size, decayed late as stochastic approximation requires |
| D2 | 4,096 episodes an update (4 minibatches of a quarter each) | noise: the gradient's variance (each step's gradient from 4 times the data) |
| D3 | moving magnet: the regularizer α(t) KL(π, ρ) in place of -α(t) H(π); ρ uniform until the first scored checkpoint, then a frozen copy of the policy network as scored at the latest checkpoint (replaced every A / 16 decisions) | bias: the fixed point moves toward a Nash equilibrium |
| D4 | D1 and D3 together | both |

D3's magnet is Sokota et al.'s moving magnet (their appendix H.5, ρ_{t+1} ∝ ρ_t^{1 - η'}
π_{t+1}^{η'}, ρ trailing π) in its simplest exact deep form, a periodic copy of the policy
(a geometric mixture of networks has no network of its own). With ρ uniform, α KL(π, ρ) is
M2's -α H(π) plus a constant, so D3 and M2 agree until the first copy.

#### 5.4 Averages read from every run (candidate 1, at no training cost)

Every A / 1024 decisions the run takes a snapshot: its policy at every information set and
each set's own reach x(I) (the product of the owner's own action probabilities on the path to
I, from the engine). Three reach-weighted averages are kept,
π̄(a | I) = Σ_k w_k x_k(I) π_k(a | I) / Σ_k w_k x_k(I), which is the behavioral form of mixing
the snapshots' sequence-form strategies with weights w_k (the average CFR reports; a plain
average of the probabilities at each set is not):

- **uniform**: w_k = 1;
- **linear**: w_k = t_k, the decisions at the snapshot (the early transient weighs little,
  as in CFR+'s averaging). **The primary average** for the readings below;
- **exponential**: weights halving every A / 16 decisions (a moving average of the last few
  checkpoints' span).

Each is scored exactly at every scored checkpoint, beside the last iterate. Training does not
read them. Scoring an average instead of the last iterate would change the gate's measure
(section 1, 5.1); this diagnosis only measures it.

#### 5.5 Lengths, caps, checkpoints, seeds

- **Length**: each game's L (Kuhn 2^24, Leduc 2p 2^26, Leduc 3p 2^27), A = L, scored
  checkpoints every L / 16 (section 6), the gate's cap per run (4, 40 and 100 core-hours; one
  thread).
- **Extension** (2.8), at most once: an arm whose two seeds' last-iterate geometric mean at L
  is above the target and whose two seeds are both undertrained (improved by at least 10% from
  L / 2 to L) continues to 2L, both seeds, schedules unchanged; it is read at 2L.
- **Seeds**, allocation `n0-diagnosis` in `seeds.json`: game g (Kuhn 2p 0, Kuhn 3p 1, Leduc 2p
  2, Leduc 3p 3) and arm i (D0 to D4 are 0 to 4) take 1,304,401 + 20 g + 2 i and the next.
  Kuhn 2p 1,304,401 to 1,304,410, Kuhn 3p 1,304,421 to 1,304,430, Leduc 2p 1,304,441 to
  1,304,450, Leduc 3p 1,304,461 to 1,304,470. Smoke runs of the changed harness use
  `n0-development` seeds (1,304,910 on) and are never read as results.
- **Resume** (5.0): the harness changes the saved state, so the first diagnosis job (D0, Kuhn
  2p, seed 1,304,401) is stopped by SIGTERM 60 s in and resumed once on purpose; the tests check
  bit-for-bit resume with every new part (averages, magnet, decay).

#### 5.6 How it is read (fixed before any run)

Per game and arm, at the read length: each seed's last-iterate exploitability, their
geometric mean, section 7's per-seed flags (NaN, divergence, collapse, cycling, undertrained,
stalled); each average's exploitability and geometric mean; for D0 to D2, τ at the read
length, **τ = α(t) x the mean σ over the updates of the last L / 16 decisions x M** (σ logged
at every update), the mean of the two seeds, and the AQRE's exploitability there (the floor
B).

- **Reaches the target** (an arm on a game): both seeds' final exploitability under the
  target, no NaN, collapse or cycling in either seed, divergence in at most one: the gate's
  conditions with 2 seeds (the median of two is their mean, so both under is required). An
  average reaches it on the same conditions, its flags read on its own checkpoint series
  (collapse does not apply).
- **Ranking**: by the last iterate's geometric mean; a NaN or a collapse in either seed, or a
  divergence in both, ranks last (section 8's rule).
- **Findings, per game:**
  - F1, bias: B at least the target means M2's own fixed point at L is above the target, so
    nothing that only reduces noise (D1, D2, averaging D0) can bring it under at L; B at most
    half the target means the bias does not hold M2 up; between, a material part.
  - F2, noise: D0's linear average at most half D0's last iterate (geometric means) means
    the last iterate's noise is a material cause; D1 or D2 at most half D0 (last iterate) means
    that fix reduces it.
  - F3, the magnet: D3 at most half D0 (last iterate) means the uniform magnet's bias is a
    material cause that moving the magnet removes; D4 against D1 and D3 shows whether both
    are needed.
- **The diagnosis (2.8; 5.0's (a) or (b)), per game, the first that applies:**
  1. An arm reaches the target with its last iterate: **(a), implementation failure,
     confirmed**: the registered configuration, not the method, was the limit. The arm is the
     candidate for a re-registered gate on 3 fresh seeds (`gate-n0`'s repeat span, 1,304,051
     on), a later addendum; this screen never passes the gate (2.3: screens never promote).
  2. Else an arm reaches it with an average (any of the three, the primary named first):
     **(a)**; the last iterate needs further tuning, or the gate would score an average, which
     changes 5.1's measure and is the project owner's decision.
  3. Else an arm improves on D0 by at least 2 times (last iterate or linear average), or is
     undertrained at its read length: **(a), undertrained or mistuned**, with the direction
     named.
  4. Else: **(a)** still, with the limit recorded as having persisted across this screen's
     five arms; (b) needs the limit to persist across reasonable implementations and budgets
     (5.0), more than one screen of 2 seeds shows. The evidence goes to the project owner.

#### 5.7 Harness changes, each with tests in CI (`tools/n0/tests`)

1. `toygames::rl` and `ToyGame.walk`: for a policy table, each information set's own reach,
   counterfactual reach (chance and the other players) and counterfactual action values, in one
   exact tree walk. Tested against the expected values and against closed forms on Kuhn.
2. `tools/n0/average.py`: the reach-weighted averages. Tested: averaging policies that differ
   only in one player's part gives that player the mean of their values (sequence-form
   linearity); a constant sequence averages to itself; saved and resumed exactly.
3. `tools/n0/aqre.py`: Part A. Tested: the fixed-point residual, the bound of section 5.2,
   near uniform at a large τ.
4. `tools/n0/train.py` and `spec.py`: the configuration gains a late learning-rate decay and a
   moving magnet (both off by default), the batch size is already a setting; σ is logged at
   every update; the averages are kept and scored. **M2 and the twelve registered
   configurations train exactly as before**: a test runs a short M2 run and compares its
   checkpoints with figures recorded from the harness on main before the change.
5. `queue.py` and `report.py`: the diagnosis's jobs (results under
   `results/diagnosis/<game>/<arm>-<seed>/`) and its readings.

#### 5.8 Order, budget and time

- Part A for Kuhn 2p, Kuhn 3p and Leduc 2p first; then the screen, Kuhn 2p and 3p, then Leduc
  2p (30 runs, 4 at a time); then any extension due; then, **if time allows**, Leduc 3p: D0 and
  the first-ranked arm on Leduc 2p other than D0, 2 seeds each, at L = 2^27 (section 5's
  halving rule if the first run's speed says it would not fit the cap), and Part A for Leduc 3p.
- CPU, estimated from the registered runs: about 0.25 core-hours a Kuhn run and 1.1 a Leduc 2p
  run, about 17 core-hours for the 30 runs, under 30 with extensions; Leduc 3p's measured
  before it is read. Every run far inside its cap. $0.
- Time box: this session, inside 5.1's three weeks for N0.

#### 5.9 Trade-offs (safeguard 1; $0 and a correctness rung, so none is in bb/100)

| # | Trade-off | What it saves | Possible cost | How it is seen |
| --- | --- | --- | --- | --- |
| T6 | 2 seeds an arm, not 3 | a third of the runs | a lucky or unlucky pair misleads | screens never promote; any pass is re-run as a gate on 3 fresh seeds |
| T7 | one setting for each fix (decay from A / 16 as 1/t; 4 times the batch; a copy every A / 16) | a grid per fix | a fix that needs another setting reads as not working | recorded as (a), never as evidence for (b) |
| T8 | at most one extension (2L) | container time | an arm that needed 4L reads short | 2.8's undertrained flag at 2L is reported |
| T9 | no full-length uninterrupted rerun for the resume check | one run | a resume fault at scale | the bit-for-bit test covers every new part; the first job is stopped and resumed on purpose |
| T10 | averages from snapshots every A / 1024 decisions, not every update | the cost of a tree walk an update | a coarser average than every iterate | about 1,000 snapshots a run; the exponential average spans 64 |

#### 5.10 Status of this addendum's requirements (governance rule 6)

| Requirement | Status at writing |
| --- | --- |
| This plan, committed before any diagnosis run | completed when committed |
| Harness changes with tests (5.7) | unimplemented at writing |
| Part A, Kuhn 2p, Kuhn 3p, Leduc 2p | unimplemented at writing |
| Screen D0 to D4 on Kuhn 2p, Kuhn 3p, Leduc 2p, extensions by the rule | unimplemented at writing |
| Leduc 3p (two arms, Part A) | if time allows |
| A re-registered gate for an arm that reaches a target | out of scope: a later addendum |
| Arms (b) and (c), the league, OpenSpiel cross-check | out of scope |

#### 5.11 Deviations, recorded as they happened

- **Part A's solver (16 Dec 2026, in the harness commit, before any Part A or screen result).**
  5.2 registered a damped fixed-point iteration z ← (1 - λ) z + λ q / τ. On these zero-sum
  games the iteration rotates around the fixed point instead of contracting unless λ is of
  order τ squared, which at the low end of the grid means millions of walks a temperature. The
  harness solves the same equation, z = q(softmax(z)) / τ, by Newton's method with a
  forward-difference Jacobian and a backtracking line search, along the same homotopy (from τ
  = 10, at most a factor 1.1 a step, warm starts). What is computed is unchanged: the AQRE at
  each τ, accepted only at the registered residual (largest total-variation distance at most
  1e-7 for Kuhn and Leduc 2p, 1e-5 for Leduc 3p), with the residual reported. The dense
  Jacobian is out of reach for Leduc 3p; if Part A for Leduc 3p runs, it uses the same Newton
  equation with the linear solve done matrix-free (GMRES on Jacobian-vector products by finite
  differences), at the same tolerance.
- **Part A for Leduc 3p (16 Dec 2026, after its runs).** The floors at the two Leduc 3p arms'
  measured τ were solved to the registered tolerance (residuals 4.7e-6 and 4.4e-7, under
  1e-5). The 14-point grid was computed down to τ 0.2 only and stopped there, unfinished,
  after 2 core-hours (below 0.2 each matrix-free step takes tens of Newton steps); the floors
  the reading uses do not depend on it.
- **Order (16 Dec 2026).** 5.8 puts the extensions after the 30 runs; they ran beside Leduc 2p's
  last runs, on cores those runs left idle, and Leduc 3p D0 started before Leduc 2p's last D4
  run ended (D0 does not depend on the ranking; the second Leduc 3p arm, D1, was chosen after
  it). Runs are deterministic given their seeds, so only the wall time changed.
- **Status after the runs**: `RESULTS.md`, "Status of the requirements".

### Addendum 6: a gate on the linear average (16 Dec 2026, before any of its runs)

Written by the gate worker session after section 2.8's diagnosis (Addendum 5; PR #274, merged),
before any code of this addendum existed and before any of its runs. It registers a new gate run
of arm (a), 3 fresh seeds a game. It reinterprets nothing: the gate runs of Addenda 2 to 4 stay
failed as recorded, and the diagnosis stays a screen (2.3: a screen of 2 seeds never promotes).
$0, this container only. Arms (b) and (c) are out of scope.

#### 6.1 What changes, and what does not

- **The policy scored**: the run's **linear reach-weighted average**, `avg_linear` in
  `metrics.jsonl` (Addendum 5, 5.4): π̄(a | I) = Σ_k t_k x_k(I) π_k(a | I) / Σ_k t_k x_k(I) over
  the run's snapshots k (one at the first update boundary at or after each multiple of A / 1024
  decisions), t_k the decisions at snapshot k, x_k(I) the owner's own reach under π_k; a set no
  snapshot reached plays uniformly. It is scored exactly at every scored checkpoint by the
  gate's scorer (`ToyGame.score`, NashConv / players). It is the average the diagnosis's screen
  chose: Addendum 5's primary, and the one that reached the target on both Kuhn games (Kuhn 2p
  D3, Kuhn 3p D1). The network's own policy (the last iterate) is scored beside it at every
  checkpoint and reported, never judged.
- This changes the measure of section 1 and 5.1 (the current policy) for this gate. Addendum 5
  left that change to the project owner; this session's brief sets it, and it is recorded here
  as a change of measure, not as a reading of earlier runs.
- **Unchanged**: the targets (section 2: 0.005, 0.01, 0.10, 0.0688); the gate (the median of 3
  seeds under the target at the read length, and no instability flag); section 7's flags and
  2.8's rules with their numbers; section 5's extension rule; the caps (4, 40 and 100
  core-hours a run); section 4's fixed settings except where the arm below changes one; one
  PyTorch thread a run; scored checkpoints every L / 16; saved state and resume (section 6).

#### 6.2 The configuration of each game, from the diagnosis's screen

Rule, applied to the screen's runs at their read lengths before any run here: the arm whose
linear average reached the target by 5.6's conditions (both seeds under it, flags read on the
average's own series); if none did, the arm with the lowest geometric mean of its two seeds'
linear averages.

| Game | Arm | Change from M2 | Screen's linear averages (geo. mean) | Why this arm |
| --- | --- | --- | --- | --- |
| Kuhn 2p | D3 | moving magnet: α(t) KL(π, ρ) in place of -α(t) H(π), ρ a frozen copy of the policy as scored at the latest checkpoint, replaced every A / 16 | 0.0011, 0.0020 at L (0.0015) | the only arm whose linear average reached 0.005 (D4's, 0.0016 and 0.0013 at 2L, cycled in one seed) |
| Kuhn 3p | D1 | learning rate 2.5e-4 up to A / 16, then 2.5e-4 x (A / 16) / t | 0.0076, 0.0073 at 2L (0.0074) | the only arm whose linear average reached 0.01 |
| Leduc 2p | D0 | none: M2 | 0.124, 0.119 at L (0.121) | none reached 0.10; the lowest (D1 0.149, D2 0.169, D4 0.266, D3 0.350) |
| Leduc 3p | D1 | as on Kuhn 3p | 0.198, 0.200 at L (0.199) | none reached 0.0688; the lower of the two arms run (D0 0.291) |

Every other setting is M2's (section 4): MMD, α(t) = 0.05 sqrt(A / t'), β(t) = 20 sqrt(t' / A),
learning rate 2.5e-4, 1,024 episodes an update, 4 epochs of 4 minibatches, networks 2 x 256.
A = L, the game's planned length (section 5), on every game, as in the screen.

#### 6.3 The temperature: read where M2's annealing has put the floor under half the target

Part A showed that a uniform-magnet run's iterates scatter around the logit AQRE at τ = α σ M
chips, and the linear average carries that floor's history (it gives the second half of a run
three quarters of its weight): on the screen the uniform-magnet arms' linear averages ended
1.45 to 2.3 times the floor at their read lengths (Kuhn 3p D1 1.56, Leduc 2p D0 1.67; Leduc 3p
D1 3.1). M2's schedule anneals α as t^(-1/2) with no horizon, so the floor keeps falling as a run
goes on. No new schedule is introduced: **the read length R is set where M2's own annealing has
put the predicted floor at most half the target**, the line 5.6 (F1) drew for "the bias does not
hold it up".

- **Uniform magnet (Kuhn 3p, Leduc 2p, Leduc 3p).** R is the first of L, 2L, 4L, ... with
  B(1.1 τ̂(R)) ≤ target / 2, where τ̂(R) = α(R) x σM, σM the arm's value measured on the screen
  (τ / α over the last L / 16 decisions of its read length, the mean of its two seeds),
  α(R) = 0.05 sqrt(L / R), the factor 1.1 a margin for fresh seeds' σ, and B Part A's AQRE
  exploitability interpolated log-log on its grid (`diagnosis/aqre_<game>.json`).
- Leduc 3p's grid stops at τ 0.2 (below it each matrix-free point takes hours of one core); its
  B below τ 0.17 is predicted as Leduc 2p's at the same τ times 0.92, the ratio at the two Leduc
  3p points solved (0.927 at τ 0.1753, 0.921 at 0.1684). The ratio falls as τ falls (1.05 at
  0.5, 1.00 at 0.3, 0.95 at 0.2), so the prediction more likely overstates the floor than
  understates it.
- **Moving magnet (Kuhn 2p, D3).** Its regularizer pulls toward the last copy of its own policy,
  not toward the uniform policy, so Part A's AQRE is not its fixed point: once the magnet equals
  the policy, the stationary condition π ∝ ρ exp(q / τ) leaves equal action values on the
  support and no pull toward uniform (Addendum 5, 5.1 and 5.3). The screen measured it under
  that floor: linear averages 0.0011 and 0.0020 at L, where the uniform-magnet floor at its τ
  (0.0415) is 0.0056. R = L, the length its screen ran.

| Game | σM (screen) | R | α(R) | τ̂(R) | B(τ̂) | B(1.1 τ̂), share of the target | The same at R / 2 | Expected linear average (screen's ratio x B(τ̂)) |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Kuhn 2p | | L = 2^24 | 0.05 | 0.0415 (measured) | not its fixed point | | | screen: 0.0015 |
| Kuhn 3p | 0.859 | 4L = 2^26 | 0.025 | 0.0215 | 0.0030 | 0.0034, 0.34 | 2L: 0.54 | 0.0046 (target 0.01) |
| Leduc 2p | 3.50 | 4L = 2^28 | 0.025 | 0.0874 | 0.0315 | 0.0354, 0.35 | 2L: 0.54 | 0.053 (target 0.10) |
| Leduc 3p | 3.37 | 4L = 2^29 | 0.025 | 0.0842 | 0.028 (predicted) | 0.031, 0.46 (predicted) | 2L: 0.70 | 0.087 (target 0.0688) |

The last column is a prediction, not a condition. At the read length the measured τ (5.6's
formula) is reported with the floor at it, solved exactly by Part A's solver at its registered
tolerance for Kuhn and Leduc 2p, and for Leduc 3p if time allows; neither is a gate condition.

Runs past L continue M2's schedule unchanged: α keeps falling, β keeps growing as sqrt(t' / A),
and D1's learning rate keeps falling as 1/t (1/64 of 2.5e-4 at 4L). The screen ran D0, D1 and D4
to 2L on Kuhn with no flag on their averages; 4L is new (trade-off T14).

#### 6.4 Seeds, lengths and caps

| Game | Arm | Seeds (`gate-n0`, its repeat span) | A | R | Cap a run (5.1) | CPU a run, projected from the screen |
| --- | --- | --- | --- | --- | ---: | ---: |
| Kuhn 2p | D3 | 1,304,051 to 1,304,053 | 2^24 | 2^24 | 4 | 0.27 |
| Kuhn 3p | D1 | 1,304,061 to 1,304,063 | 2^24 | 2^26 | 4 | 1.0 |
| Leduc 2p | D0 | 1,304,071 to 1,304,073 | 2^26 | 2^28 | 40 | 3.9 |
| Leduc 3p | D1 | 1,304,081 to 1,304,083 | 2^27 | 2^29 | 100 | 7.5 |

- **Extension** (section 5, unchanged): if at R the median is above the target and at least 2
  of the 3 seeds are undertrained (the scored average improved by at least 10% from R / 2 to R),
  all three continue to 2R, then 4R, each doubling only if the measured CPU time projects every
  seed within its cap; the gate is read at the last length reached. A stays L.
- Each game's first run (its first seed) is stopped by SIGTERM 60 s in and resumed once on
  purpose (section 6).
- **Order**: Kuhn 2p, Kuhn 3p, Leduc 2p, then Leduc 3p as time allows, four runs at a time, one
  thread each (about 38 core-hours in all, 12 to 13 hours of the container). If the session
  ends before Leduc 3p's runs end, their saved states are kept for a later session to resume,
  and Leduc 3p is not read here.

#### 6.5 How it is read (fixed before any run; read once, at the read length)

For each seed, E_k is the scored average's exploitability at scored checkpoint k ≥ 1 (the
average exists from the first snapshot on).

- **Pass**: the median of the 3 seeds' E at the read length is under the target, and no
  instability flag is raised.
- **Flags** (section 7, numbers unchanged), each read on the scored average's own checkpoint
  series, as 5.6 read averages: **NaN** in any seed (a NaN loss, parameter or exploitability,
  of the network or the average; a NaN ends a run as before); **divergence** in 2 of the 3
  seeds; **cycling** at the final checkpoint of any seed; **collapse** in any seed, judged with
  the average's own mean entropy over information sets (logged by 6.6's change) against H_0, the
  network's at t = 0. **Stalled** and **undertrained** (2.8) on the same series at R / 4, R / 2
  and R.
- **Reported, not judged**: each seed's last iterate with its flags; the uniform and
  exponential averages; τ at the read length and the floor there; CPU hours.
- A failure is recorded as (a), under 5.0's rules. A pass is a pass of N0's gate for that game,
  arm (a), with the average as the measure (6.1).

#### 6.6 Harness changes, each with tests in CI, before any run

1. `train.py`: each checkpoint row adds each average's mean entropy over information sets
   (`avg_<kind>_entropy`), from the average's table. Nothing that trains changes; the
   registered configurations' regression test (figures from main) passes unchanged.
2. `spec.py`: this addendum's games, arms, seeds and read lengths (`GATE_AVG`).
3. `queue.py`: `gate-avg` jobs (results under `results/gate_avg/<game>/<arm>-<seed>/`), each
   game's first seed stopped once on purpose, `--extend` for section 5's doublings.
4. `report.py`: the reading of 6.5.

Smoke runs use `n0-development` seeds (1,304,930 on) and are never read as results.

#### 6.7 Trade-offs (safeguard 1; $0 and a correctness rung, so none is in bb/100)

| # | Trade-off | What it saves | Possible cost | How it is seen |
| --- | --- | --- | --- | --- |
| T11 | The gate scores an average of the run's policies, not the network | an averaging network, or more work on the last iterate | a passing policy that needs its snapshots (or a distilled average) to play; the network alone is not shown to pass | the last iterate is reported beside it at every checkpoint |
| T12 | One arm a game, chosen from a screen of 2 seeds | a new screen | an arm the screen chose by luck | a failure is recorded as (a) |
| T13 | R from a predicted τ (σ from the screen, a 10% margin) and, on Leduc 3p, an extrapolated floor | a solve of several core-hours a point on Leduc 3p before the runs | the floor at the measured τ above half the target | the measured τ and its floor, reported |
| T14 | 4L on three games: past the 2L the screen ran | a new schedule | an instability past 2L | the flags on the scored series |

#### 6.8 Status of this addendum's requirements (governance rule 6)

| Requirement | Status at writing |
| --- | --- |
| This addendum, committed before any of its runs | completed when committed |
| Harness changes with tests (6.6) | unimplemented at writing |
| Gate runs, Kuhn 2p, Kuhn 3p, Leduc 2p, 3 seeds each | unimplemented at writing |
| Gate runs, Leduc 3p | as time allows |
| Exact floor at each game's measured τ (Leduc 3p as time allows) | unimplemented at writing |
| Arms (b) and (c), the league, independent replication | out of scope |

### Addendum 7: the fix of 2-player Kuhn's cycling (18 Dec 2026, before any of its runs)

Written by the fix worker session after the gate on the linear average (Addendum 6; its
results in `RESULTS.md`), before any run of the gate it registers. It registers one new gate
run, 2-player Kuhn, 3 fresh seeds. It reinterprets and rescores nothing: Addendum 6's gate stays
as recorded (Kuhn 2p fails by cycling, Leduc 3p by divergence; Kuhn 3p and Leduc 2p pass).
$0, this container only. Arms (b) and (c) are out of scope. The development runs behind it use
the new allocation `n0-fix-development` (1,304,501 to 1,304,600), never read as results.

#### 7.1 Why 2-player Kuhn cycled: method (the magnet), not a bug

- **What failed**: Addendum 6 ran D3 (the moving magnet) on Kuhn 2p. All three linear averages
  ended under the target (0.00228, 0.00396, 0.00164), but seed 1,304,051's last four
  checkpoints (0.00161, 0.00258, 0.00226, 0.00228) span 0.44 of their mean with a rising slope:
  section 7's cycling flag.
- **The cause is the magnet.** D3's regularizer pulls toward a copy of the policy taken every
  A / 16, not toward the uniform policy. Once the copy equals the policy there is no pull left
  (6.3: π ∝ ρ exp(q / τ) leaves equal action values on the support), so the dynamics have no
  fixed point at the AQRE, and the network's own policy never settles: on the gate it stayed at
  0.018 to 0.030, 8 to 18 times the averages. The linear average fell to 0.0017 to 0.0035 by
  R / 2 and then flattened where the iterates' noise holds it. At that level a few ten
  thousandths of a chip are 30% of the average, so the series-based cycling test, read at the
  final checkpoint, can fail by chance; it did in one seed of three. Section 7 noted this
  property before any run ("a run already far under its target that fluctuates at its noise
  floor ... can raise them").
- **Not a bug.** The averages and flags are computed as registered (their tests), and the
  screen and the gate agree (screen 0.0011 and 0.0020 at L; gate 0.0016 to 0.0040).
- **The uniform-magnet arms do not have this problem.** Their fixed point is the AQRE, whose
  floor falls as α anneals, and their averages fall smoothly with it: on the screen D0 and D1
  went from 0.0088 to 0.0096 at L to 0.0056 to 0.0059 at 2L, no flag in any seed. They had not
  reached 0.005 at 2L because the floor there (0.0038 at the measured τ 0.0301) is too close to
  the target; Addendum 6's 6.3 rule, which places the read where the floor is at most half the
  target, was applied only to the uniform-magnet games.

#### 7.2 The change: Kuhn 2p runs D1, read where 6.3's rule puts it

- **Arm D1** (Addendum 5, 5.3): M2 with the learning rate 2.5e-4 up to A / 16, then
  2.5e-4 x (A / 16) / t; uniform magnet. Every other setting is M2's (section 4; A = L = 2^24).
  It is the arm that passed on 3-player Kuhn (Addendum 6: median 0.00460 against 0.01, the
  three seeds within 3% of each other and of 6.3's prediction).
- **Why D1 and not D0.** The screen does not separate them on Kuhn 2p (linear averages 0.0058
  and 0.0059 against 0.0056 and 0.0057 at 2L). The read below is 8L, four times longer than any
  run of this game so far. D0 keeps its learning rate at 2.5e-4 throughout; D1's falls as 1/t,
  128 times lower by 8L, so its iterates' noise shrinks as the floor falls, which is the
  condition 6.3's prediction assumes (the average follows the falling floor). D2 (4,096
  episodes) was run only to L, and D3 and D4 are the moving magnet of 7.1.
- **The read length, by 6.3's rule unchanged**: R is the first of L, 2L, 4L, ... with
  B(1.1 τ̂(R)) ≤ target / 2 = 0.0025, τ̂(R) = α(R) x σM, σM = 0.850 (D1's screen: τ / α over the
  last L / 16 of its 2L runs, 0.847 and 0.853), B Part A's AQRE exploitability for Kuhn 2p
  interpolated log-log on its grid (`diagnosis/aqre_kuhn2.json`).

| R | α(R) | τ̂(R) | B(τ̂) | B(1.1 τ̂) | Share of the target |
| --- | ---: | ---: | ---: | ---: | ---: |
| L = 2^24 | 0.05 | 0.0425 | 0.00581 | 0.00659 | 1.32 |
| 2L | 0.0354 | 0.0301 | 0.00383 | 0.00427 | 0.85 |
| 4L | 0.025 | 0.0213 | 0.00265 | 0.00292 | 0.58 |
| **8L = 2^27** | 0.0177 | 0.0150 | 0.00186 | 0.00205 | **0.41** |

So **R = 8L = 2^27 decisions**. The expected linear average, D1's screen ratio to the floor at
2L (0.00585 / 0.00383 = 1.53) times B(τ̂(8L)), is about 0.0028 (a prediction, not a condition).
Past 2L the run continues M2's schedule unchanged (α falls as t^(-1/2), β grows as t^(1/2), D1's
learning rate falls as 1/t), as Addendum 6 did to 4L on the other games.

- **Supporting development run** (not a result; seed 1,304,502 of `n0-fix-development`, D1,
  Kuhn 2p, run to 8L with the gate's code): linear average 0.0092 at L, 0.0058 at 2L, 0.0048 at
  3L and 0.0042 at 3.6L when this was written, falling at every checkpoint, no flag on its
  series.

#### 7.3 Why a change for one game is legitimate

Section 8 screens each game on its own ("settings found on one game are not assumed to carry to
another"), and Addendum 6 already chose one arm a game. This addendum changes only Kuhn 2p's
arm, for a cause found on that game (the moving magnet's missing fixed point), and keeps every
rule of the gate. It is not a retry of the same configuration on new seeds: D3 is not rerun,
and nothing from Addendum 6's Kuhn 2p seeds is reused or rescored. Kuhn 3p and Leduc 2p passed
and are not rerun. Leduc 3p's failure (divergence after L) has its own diagnosis, still running
on development seeds when this was written; no Leduc 3p configuration is registered here, and
one found later gets its own addendum before any of its runs.

#### 7.4 Seeds, length, cap

| Game | Arm | Seeds (`gate-n0`, its repeat span, unused so far) | A | R | Cap a run (5.1) | CPU a run, projected |
| --- | --- | --- | --- | --- | ---: | ---: |
| Kuhn 2p | D1 | 1,304,054 to 1,304,056 | 2^24 | 2^27 | 4 | 2.7 (the development run's speed) |

- Scored checkpoints every L / 16 = 2^20 decisions (128 to R), saved state and resume
  (section 6); the first seed is stopped by SIGTERM 60 s in and resumed once on purpose.
- **Extension** (section 5, unchanged): due only if the median is above the target and at
  least 2 of 3 seeds are undertrained at R; a doubling to 16L projects to about 5.4 core-hours,
  over the 4-hour cap, so it would not fit and the gate would be read at R.

#### 7.5 How it is read (fixed before any run; read once, at R)

Exactly as Addendum 6's 6.5: the scored policy is the linear average (6.1); pass if the median
of the 3 seeds' E at R is under 0.005 and no instability flag is raised; section 7's flags with
their numbers, read on the average's own series (cycling at the final checkpoint of any seed,
divergence in 2 of 3, collapse, NaN); 2.8's stalled and undertrained at R / 4, R / 2 and R. The
last iterate, the uniform and exponential averages, τ at R with the floor there and the CPU
hours are reported, not judged. A failure is recorded as (a). Report:
`python -m tools.n0.report gate-a7 --game kuhn2`, saved as `gate_a7/report_kuhn2.md`.

#### 7.6 Harness changes, each with tests in CI, before any run

1. `spec.py`: this addendum's gate (`GATE_A7`), and `GATE_SETS`, which maps each results folder
   (`gate_avg`, `gate_a7`) to its gate.
2. `queue.py`: `gate-a7` jobs (results under `results/gate_a7/<game>/<arm>-<seed>/`), built as
   Addendum 6's `gate-avg` jobs.
3. `report.py`: `gate-a7`, read by Addendum 6's code (`gate_avg`, now given the folder); the
   arm's magnet and τ looked up among every registered configuration.

Nothing that trains changes. Addendum 6's jobs, folders and readings are unchanged (tested).

#### 7.7 Trade-offs (safeguard 1; $0 and a correctness rung, so none is in bb/100)

| # | Trade-off | What it saves | Possible cost | How it is seen |
| --- | --- | --- | --- | --- |
| T15 | D1 chosen over D0 by an argument (its falling learning rate), the screen being level between them | a new screen at 8L | the other arm would have done better | the gate itself; a failure is (a) |
| T16 | Read at 8L, twice the longest read so far (4L) | a new schedule | an instability past 4L | the flags on the scored series; the development run to 8L |
| T11 | As in Addendum 6: the average is scored, not the network | | | the last iterate reported |

#### 7.8 Status of this addendum's requirements (governance rule 6)

| Requirement | Status at writing |
| --- | --- |
| This addendum, committed before any of its runs | completed when committed |
| Harness changes with tests (7.6) | completed in the same commit |
| Gate runs, Kuhn 2p, 3 seeds | unimplemented at writing |
| Leduc 3p: diagnosis | in progress (development seeds) |
| Leduc 3p: a fix and its gate | not registered here; needs its own addendum |
| Arms (b) and (c), the league, independent replication | out of scope |
