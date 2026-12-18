# keeprevert

S0.4 (`docs/research/ROADMAP.md`): Li and Huang's post-hoc certificate for multiplayer subgame
resolving ("Safe Subgame Resolving in Multiplayer Games", arXiv 2611.25981), implemented from the
paper and run as a keep-or-revert rule on Kuhn and Leduc against exact NashConv, for full-depth
re-solves and for depth-limited ones as our search makes them. Pre-registration:
`docs/research/runs/s0/s0_4/PREREG.md`; results: `docs/research/runs/s0/s0_4/README.md`.

Written from the paper's definitions only: no code from the authors' repository or from any
AGPL solver.

## What is in it

| Module | What |
| --- | --- |
| `toy` | What the study needs of a game beyond `cfr::Game`: public states (`PubSeq`), private cards, action kinds (fold, check or call, bet or raise), where a round's leaves are. Kuhn and Leduc implement it. |
| `walk` | Exact walks: values from a state, a public state's entries (chance probability and each player's own reach), and a best response confined to a subgame, valued from given roots with given weights. |
| `sub` | A public subgame as a `cfr::Game`: a root that deals its entries, then the game below them, full depth or cut at our search's leaves (the next card; in a multiway pot also right after the round's second raise), where the players pick one of four continuations (`search::leaf::BIAS` 5.0) and the leaf pays the exact expectation of the rest of the hand. |
| `cert` | The certificate: BR-certified margins (Definition 1), deficits (Definition 2), the activation term, the solve error, the realized gains, the leak, the structural tax (as 2 rho_S zeta_S, an upper bound of the paper's), and the bounds of Theorem 1 (iii) and Corollaries 1 to 4. |
| `exact` | The truth: every player's full-game best-response gain, NashConv and Gap, from `cfr::eval`. |
| `resolve` | The updates: the paper's best-response resolver and our unsafe re-solve (Linear CFR on the subgame, every player learning, root measure from the blueprint's ranges, 0.1% range prune). |
| `blueprint` | The eight blueprints of a game: vanilla CFR 10, 100, 1,000; ES-MCCFR 10^4, 10^6; CFR 1,000 on a card abstraction, lifted; CFR 1,000 mixed with 5% and 20% uniform. |
| `roots`, `run` | The registered roots and one root's updates, each judged by the truth, with its exact certificate and, for the depth-limited arms, its local one. |
| `agent` | The exploratory search agent (pre-registration, section 10; no verdict): one seat re-solves round 1 depth-limited from its start and every round-2 start at full depth on the ranges round 1 as played gives; each step's certificate, their sum (Corollary 4 telescopes), and the same agent gated step by step at tau. |
| `tree` | Explicit trees for the tests: the paper's Examples 1, 2 and 3, and random games with private types and public actions. |

The binary `s0_4` runs it: `s0_4 count` lists the roots, `s0_4 run --game leduc3 --out DIR`
trains the blueprints and writes one JSON line a root and one an update (`--resume` keeps the
roots already complete), `s0_4 agent --game leduc3 --out DIR` runs the exploratory agent.

## Tests

`cargo test --release -p keeprevert` (about 2 seconds):

- the paper's Examples 1 (activation), 2 (cross-opponent transfer) and 3 (leak and self-harm),
  each to the values the paper states;
- Theorem 1 (i) to (iii) and Corollaries 1 to 4 on random three-player games, zero-sum and
  general-sum, for random updates and for the best-response resolver (over 1,000 updates, with
  rises of Gap and nonzero taxes among them);
- the walks against `cfr::eval`; the depth-limited game's leaf values against a plain walk of
  each continuation, and its values with every pick on the blueprint against the real game's;
- one root of the run end to end on 2-player Leduc with a blueprint outside the registered ones.
- the agent's steps telescope: its whole rise of NashConv stays within the sum of its steps'
  exact certificates, on 2-player Leduc with a blueprint outside the registered ones.
