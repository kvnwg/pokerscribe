# S0.4, keep-or-revert on small games: pre-registration (18 Dec 2026, $0)

Written and committed before any run that counts. Roadmap: `docs/research/ROADMAP.md`, S0.4
("Does search worsen robustness?"), the line on Li and Huang in section 1, and 4.5. Kevin's
clarification 1: implement the certificate from the paper (never its code), run it as
keep-or-revert on Kuhn and 3-player Leduc, and count false accepts (kept although exact NashConv
rose) and false rejects, for full-depth and for our depth-limited resolving. It goes onto real
hands only if it can be shown valid for our search.

Everything here runs in this container at $0. No B0, gate or rule changes. No held-out table is
used (none of this touches hold'em). The code is written from the paper (Li and Huang, "Safe
Subgame Resolving in Multiplayer Games", arXiv 2611.25981v1, 19 Nov 2026), never from the
authors' repository or any AGPL solver.

## 1. The question

After a subgame is re-solved for one player (the resolver) and only that player's strategy
inside the subgame changes, the paper's certificate bounds how much the profile's best-response
gap (Theorem 1) and its NashConv (Corollary 4) can rise. The paper proves it for full-depth
public subgames, uncorrelated play, one resolver at a time; it calls depth-limited resolving
with leaf values the main open problem. Two questions:

1. **Full depth.** Implemented here, does the certificate hold on every update (no bound
   violated), so that a keep-or-revert rule built on it has no false accepts, and how many
   harmless updates does it reject (false rejects)?
2. **Depth-limited, as our search does it.** Our search cuts a round at the next card (and, in a
   multiway pot, right after the round's second raise) and values the leaves by continuation
   strategies. Computed the only way such a search could compute it at run time, in the
   depth-limited game with the leaf values, is the certificate still a bound, and does
   keep-or-revert on it have false accepts?

## 2. Games

The `toygames` crate's games with OpenSpiel's rules (exact NashConv by the `cfr` crate's walks):

| Game | Role | Notes |
| --- | --- | --- |
| `kuhn3` | primary | 3-player Kuhn, 4 cards, 48 information sets |
| `leduc3` | primary | 3-player Leduc, 8 cards (4 ranks), two raises a round, 25,800 information sets |
| `kuhn2` | control | 2-player Kuhn |
| `leduc2` | control | 2-player Leduc, 936 information sets |

All four are zero-sum (no rake), so the paper's structural tax and the realized leak are 0 up to
rounding; both are still computed (section 5). This Leduc is larger than the paper's (6 cards,
one raise a round, 1,134 information sets), so the paper's rates are not expected to repeat.
Payoffs are in chips; the ante is 1 chip in every game.

## 3. Blueprints (eight a game, trained here)

| Name | How |
| --- | --- |
| `cfr10`, `cfr100`, `cfr1000` | vanilla CFR (`cfr::Cfr`, `Variant::Vanilla`), the average strategy after 10, 100 and 1,000 iterations |
| `es1e4`, `es1e6` | external-sampling MCCFR (`cfr::Mccfr`, one thread) with linear weighting (`linear(N / 100, N)`), the average after N = 10^4 and 10^6 iterations; seeds in section 8 |
| `abs1000` | vanilla CFR, 1,000 iterations, on an abstraction of the game, lifted to the full game: Kuhn with its two lowest cards merged; Leduc with its two highest ranks merged (private and public card) |
| `mix5`, `mix20` | `cfr1000` mixed with 5% and 20% of the uniform strategy at every information set |

An information set an MCCFR run never visited plays uniform (the `cfr` crate's rule).

## 4. Subgames, resolvers and updates

A public state is the betting so far and, in Leduc, the public card; it is defined only after the
private cards are dealt. The subgame S of a public state is every history below it; its entries
are the first histories with that public state. A public state is used only if the blueprint
reaches it (rho_S > 0).

**Roots.**

- **Kuhn** (both): every public state with a decision to come.
- **Leduc R2** (both): every start of round 2 (round 1 over with two or more players in, the
  public card dealt). Our search, and the paper, root a round's search at its start.
- **Leduc R1** (both): every public state of round 1 with a decision to come, and in `leduc3`
  fewer than two raises so far (past the second raise our multiway rule has no searched decision,
  `search::six`, `Decide::PastLeaf`). The empty history is round 1's start, where our search
  roots; the other R1 roots are the paper's kind (a re-solve at the current public state) and add
  updates. Results are reported for the round start alone as well as for all R1 roots.

**Resolvers.** At each root, each player with an information set in the searched part (the whole
subgame at full depth; the part before the leaves for the depth-limited arms) is the resolver in
turn. The R1 arms use the same (root, resolver) pairs at full depth and depth-limited (those of
the depth-limited searched part), so the two are paired.

**Arms** (an update changes only the resolver's strategy at its information sets inside S):

| Arm | Where | What is delivered |
| --- | --- | --- |
| FD-BR | Kuhn, Leduc R2, Leduc R1 | the paper's "best response" resolver: the resolver's best response inside S to the blueprint, at its information sets with positive counterfactual weight (blueprint elsewhere) |
| FD-U | Kuhn, Leduc R2, Leduc R1 | **our unsafe re-solve, full depth**: the subgame solved for every player (below) and the resolver's average strategy delivered |
| DL-U | Leduc R1 | **our depth-limited re-solve** (below): the resolver's average strategy at its decisions before the leaves; the blueprint past the leaves |
| DL-BR | Leduc R1 | a stress arm: the resolver's best response in the depth-limited game, its own continuation fixed to the blueprint; the blueprint past the leaves |

**The unsafe re-solve (FD-U, DL-U), as our search does it.** A root chance node deals the
entries with probability proportional to chance times every player's blueprint reach (the
players' ranges at the public state, as our search's Bayesian ranges give them; Pluribus's and
our search's root, the paper's "belief-corrected" measure without a gadget). A player's private
card whose range weight (its own reach) is under 0.1% of that player's largest is left out (our
solve's prune). Every player learns in the solve (no player is fixed to the blueprint; no
Terminate option). Solver: full-width Linear CFR (`cfr::Cfr`, `Variant::Linear`), 1,000
iterations on Kuhn, 500 on Leduc, its average strategy. At a resolver information set whose
strategy sum stayed 0 (a hand left out, or never reached in the solve) the blueprint is kept (our
search: the blueprint plays a hand the solve never dealt). The solve depends only on the root
(the toy games have no off-tree actions, so our search's re-solves with frozen decisions do not
arise), and one solve serves every resolver at a root.

**The depth-limited game (DL-U, DL-BR, and the local certificate).** From the root to the
leaves: the next card (Leduc's public card) and, in `leduc3`, right after the round's second raise
(`search::multi::DepthRule::for_round` on the flop: the turn's card or right after the second
raise). At a leaf, in `leduc3` every player still in picks one of four continuations (our
multiway leaves, `search::multi::rollout`); in `leduc2` only the resolver's opponent picks and
the resolver plays the blueprint (Phase 7's leaves, `--leaf-choice opponent`, the default). The
continuations are the blueprint and the blueprint biased toward folding, toward checking or
calling, and toward betting or raising (that kind's probabilities times 5, `search::leaf::BIAS`,
renormalized). Each pick is made from the leaf's public state and the player's own card only
(simultaneous picks). The leaf's payoff is the exact expectation of the rest of the hand with
each player playing its continuation (non-choosers the blueprint): what our rollouts estimate
(`search::multi::exact_limited` computes the same expectation for hold'em). Exact expectations
mean no rollout noise here.

## 5. The certificate as implemented (paper, sections 3 and 4)

For an update sigma1 of blueprint sigma0 by resolver i in S, with opponents q:

- W_q(iota) = sum over entries e in iota of c_e times the others' blueprint reach of e; CFV_q(iota)
  the blueprint's counterfactual value; SBV_q(iota) = the value of q's best response inside S,
  against sigma1_i and the blueprint of the others, weighted by c_e and the others' blueprint
  reach; the BR-certified margin m_q(iota) = CFV_q(iota) - SBV_q(iota) / W_q(iota) (Definition
  1); the deficit M_q = sum over iota of W_q(iota) times max(-m_q(iota), 0) (Definition 2),
  over entry sets with W_q > 0.
- A_S_i = the resolver's best gain from changing its strategy inside S only, against the
  blueprint; g_p = u_p(sigma1) - u_p(sigma0); eps_i = A_S_i - g_i; Lambda = sum_p u_p(sigma0) -
  sum_p u_p(sigma1); Theta_S = 2 rho_S zeta_S, zeta_S half the range of the players' total payoff
  over S's terminals (an upper bound on the paper's Theta, so every bound using it stays valid).
- **B_NC = sum_q M_q + Lambda** (Corollary 4: Delta NashConv <= B_NC). **The primary
  certificate.**
- B_thm = max(eps_i, A_S_i - eps_i + sum_q M_q + Theta_S) (Theorem 1 (iii)); B_dir = max(-g_i,
  max_j (M_j - g_j)) (Corollary 2); B_cache = max(A0_i - g_i, max_j (A0_j + M_j - g_j)) - max_p
  A0_p, with A0_p the blueprint's full-game best-response gains (Corollary 3). These bound
  Delta Gap (Gap = max_p A_p).

**Exact certificate**: every quantity on the full-depth subgame, down to its terminals.
Computed for every update, the depth-limited arms' included (Theorem 1 covers any update
confined to S, whatever produced it).

**Local certificate** (depth-limited arms only): the same formulas with every quantity inside S
computed in the depth-limited game, the only way a depth-limited search could compute it at run
time: an opponent's best response chooses its decisions before the leaves and its continuation
at each leaf where it picks, nothing past the leaves; the resolver's own continuation is the
blueprint (what DL-U and DL-BR deliver past the leaves); A_S_i lets the resolver change its
decisions before the leaves and, where it picks, its continuation. Since the blueprint's own
continuation is one of the four, CFV, W and g are exact; only the margins (and A_S_i) can differ,
which is the paper's stated worry.

## 6. Measures, decisions and counts

For every update: exact NashConv and Gap before and after (`cfr::eval`-style full-game best
responses for every player), Delta NC, Delta Gap, each player's A_p before and after, g_p, Lambda,
Theta_S, A_S_i, eps_i, each M_q and the smallest margin, every certificate form (exact, and local
for DL arms), and the time of the solve and of the certificate.

- **Tolerance** tau = 0.02 chips (the paper's). Sensitivity at tau = 0, 0.005 and 0.05,
  reported without verdicts.
- **Harmful**: Delta > tau + 1e-9. **Kept (accepted)**: B <= tau + 1e-9. **Violation**: Delta >
  B + 1e-9 (the bound fails). **False accept**: kept and harmful. **False reject**: not kept and
  not harmful.
- **Pairings.** Primary P: B_NC against Delta NashConv (Kevin's measure). Secondary S1: B_cache
  against Delta Gap (the paper's protocol). Secondary S2: B_cache against Delta NashConv (the
  paper's rule judged on Kevin's measure; B_cache is not a NashConv bound, so S2's false accepts
  are not violations). Violations are also counted for B_thm and B_dir against Delta Gap.
- **Counts**, per game, arm and pairing (and for the R1 round start alone): updates, harmful,
  kept, false accepts, false rejects, violations; false-accept rate among harmful updates and
  among all, false-reject rate among harmless ones, each with an exact (Clopper-Pearson) 95%
  interval. The updates are treated as independent for these intervals; updates on one
  blueprint are correlated, so counts per blueprint are also given. Also: the largest Delta among
  kept updates, and the resolver's mean gain g_i over all updates and over the kept ones.

## 7. What counts

- **"Valid for full-depth"**: no violation of B_NC (against Delta NC) and none of B_thm, B_dir
  and B_cache (against Delta Gap), by the exact certificate, on every update of every arm in all
  four games (the depth-limited arms' updates included), and so no false accept at tau.
  Otherwise **"not valid as implemented"**: the violating updates are investigated (a bug here,
  or a counterexample to the paper) and reported before anything else is concluded.
- **Depth-limited**, the local B_NC on every DL-U and DL-BR update of `leduc3` and `leduc2`:
  - **"Valid for our depth-limited search (on these games)"**: no violation, with at least 20
    harmful updates (Delta NC > tau) among them, so false accepts had room to show.
  - **"Not valid for our depth-limited search"**: one violation or more. Reported: how many, the
    largest excess Delta NC - B_NC, and the false accepts at tau (a violation below tau is not a
    false accept but the certificate is still not a bound).
  - **"Not tested"**: no violation and fewer than 20 harmful updates.
  The local B_cache against Delta Gap is reported beside it, without a verdict.
- **What even "valid" would not show.** These are toy games with exact leaf values (no rollout
  noise), no rake (Theta = 0) and no card abstraction in the search, and our real searches cut
  deeper trees. A "valid" here is necessary, not sufficient: whether the check then goes onto
  real hands is Kevin's decision, with those gaps named. "Not valid" is enough to keep the local
  check off real hands. Section 1's rule stands either way: we never call our search "safe".

## 8. Seeds

`seeds.json`, allocation `s0-4-keep-or-revert`, 1,300,831 to 1,300,860 (S0's part): the ES-MCCFR
blueprints, `es1e4` and `es1e6` of `kuhn3` 1,300,831 and 1,300,832, of `leduc3` 1,300,833 and
1,300,834, of `kuhn2` 1,300,835 and 1,300,836, of `leduc2` 1,300,837 and 1,300,838. 1,300,839 to
1,300,860 held for a rerun of a step that could not complete. Nothing else here draws a random
number: CFR, the solves, the best responses and the leaf values are exact and deterministic.

## 9. Order and smoke run

1. This file and the seed allocation, committed.
2. The code and its tests (CI), committed: the certificate checked on the paper's hand-worked
   Examples 1, 2 and 3 (activation, cross-opponent transfer, leak and self-harm, each to its stated
   values), Theorem 1 and Corollaries 1 to 4 on random small three-player games, and the exact
   walks against `cfr::eval`.
3. A smoke run on `kuhn3` with a blueprint outside section 3 (vanilla CFR, 50 iterations), for
   completion and timing only; its counts are not read and its output is deleted.
4. The registered run: `kuhn2`, `kuhn3`, `leduc2`, `leduc3`, every blueprint, every arm, written
   to `results/` (one line an update), then `analyze.py` once. The README reports it.

## 10. Exploratory, no verdict

- **The search agent at lab scale** (`leduc3`, `leduc2`): one seat plays a search agent (round 1
  by DL-U from the round's start, every round-2 start re-solved by FD-U with the ranges round 1
  as played gives), the others the blueprint. Reported: exact NashConv and each opponent's
  best-response gain against the agent profile and against the blueprint (the toy version of the
  roadmap's "every exploiter against the search agent and against its own blueprint"), the
  certificates of each step (local for round 1, exact for round 2) and their sum (Corollary 4
  telescopes), and the same agent with each step kept only if its certificate is at most tau.
- **The six-max part** of S0.4 is out of scope: LBR6 against the multiway searcher needs a solve
  for each hand asked at each searched decision (`runs/s1b/multiway_fix/DESIGN.md`, section 4),
  not lab-scale at $0.
- **Not run**: the paper's gadget resolvers (CFR-D's Terminate/Follow gadget); a raked game.
