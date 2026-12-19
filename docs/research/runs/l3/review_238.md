# L3 design: independent review of PR #238 (safeguard 4)

Reviewed 10 Dec 2026 by a fresh session given the design and the code, as quality safeguard 4 in
`CLAUDE.md` asks. Subject: `docs/research/runs/l3/DESIGN.md` on branch `claude/l3-design` (commit
`7b0515a`), read against `main` at `6f6d4cc`: `engine/crates/search`, `subgame`, `oppmodel`,
`lbr6`, `arena` (latency guard), `blueprint` (table reading), `py`, `tools/compare.py`,
`tools/simulate.py`, Phase 10's plan (`../phase10/README.md`, section 1), ROADMAP 2.1, 2.2, 2.6,
2.12, 5.8, 8 and 9, and `AUTHORIZATION.md`. Nothing was built or run; $0. The PR branch was not
edited.

## Verdict

The design's skeleton is right and should be kept: X equals S bit for bit with an empty book and
outside searched pots of two; adaptation is off by default and named explicitly; the session mode
removes the duplicate-deal leakage that Phase 10's O4 forbids; the gate keeps ROADMAP 5.8's shape
and the held-out rule; decision speed is reported, not gated, with a guarded app path. The
per-round mixture bound in 5.4 (step 4, convexity of the best response) is sound as stated.

Six findings should be fixed in the design before the prototype's first commit. The first is a
mathematical error that would leave the safety budget unfunded by evidence (it credits gifts to an
opponent who plays exactly as S's solve), so the measured-budget layer would not bind in practice.
Findings 2 to 4 are underspecified interfaces or internal inconsistencies whose natural
implementation is wrong. Findings 5 and 6 are measurement gaps: as written, no condition measures
the exploitability of X's exploiting policy with LBR's power, and "no worse against equilibrium
agents" is only tested against agents identical to σ*.

Severity: **Critical** breaks a stated guarantee; **High** a likely wrong result or a gate that
cannot detect the risk it is for; **Medium** a real flaw with a contained effect, or a gap a test
should close; **Low** wording, completeness, or a cheap safeguard.

## Findings, most severe first

### 1. Critical: the gift formula credits gifts to an opponent who gives nothing (design 5.4, "After each hand, the gifts")

The design measures a gift at each of j's decisions as

g = Σ_h r_j(h) · [v_j(I, h) - v_j(I, a, h)] / Σ_h r_j(h),

with r_j j's range at I, not weighted by the action j took. It then states "An opponent that plays
as S's solve expects to give nothing (g averages 0)". That is false. If j plays S's solve strategy
σ, each hand h plays only actions that are best for it, so v_j(I, h) = max_a v_j(I, a, h), and

E[g] = Σ_h r̄(h) · [max_a v(a, h) - Σ_a P(a) v(a, h)] ≥ 0, with P(a) = Σ_h r̄(h) σ(a | h),

zero only when every hand is indifferent between all the actions j takes. In poker, value hands
and bluffs separate, so the term is large.

Worked example (a river decision, j's range half nuts and half air, j's values in chips): nuts bet
10, check 5; air bet -3, check 0. j plays S's solve: nuts bet, air check. The formula gives
g(bet) = ½(10 - 10) + ½(0 + 3) = 1.5 and g(check) = ½(10 - 5) + ½(0 - 0) = 2.5, so
**E[g] = 2.0 chips a decision from an opponent who made no mistake**. Against ε0 = 0.05 bb a pot,
this credit dominates the ledger within a few hands. B_j then grows with every searched pot
against anyone, λ is almost always 1 once m(I) = 1, and the "measured budget" stops limiting
anything. Only p_max · w · m would remain, which is Phase 10's unbudgeted form.

**Fix.** Weight by the posterior given the action, under S's solve with a small floor:
g = Σ_h r_j(h) σ̃_S(a | h) [v_j(I, h) - v_j(I, a, h)] / Σ_h r_j(h) σ̃_S(a | h). For an
opponent playing σ_S this is zero in expectation (exactly zero at an exact equilibrium). For an
action outside S's support the floor makes the posterior the range average, which keeps the
design's intent ("an action S's solve never takes gives a positive g"). If the free check shows
the budget still growing against R, the conservative option is the minimum regret over j's live
range for out-of-support actions and zero credit otherwise (this is question 2's alternative).
The design's own test, "gifts against S's own solve's strategy average 0 within tolerance"
(section 10, Adapt), would catch the current formula: keep it, give it a tight tolerance, and add
the pure-strategy example above as a unit test (expected g exactly 0 under the fix, 2.0 under the
current formula).

A related point for question 1: on rounds where X played X's branch, the gift is still read from
S's solve. Ganzfried and Sandholm's accounting reads what the opponent gave against the strategy
actually played. Reading it from S's solve is a reasonable approximation, but say so, and report
the gifts both ways in the free check.

### 2. High: the round commit is drawn "from that decision's seed", but no seed reaches X, and the ledger must not change during a query (5.4 steps 4 to 6)

- **No seed in the interface.** `lbr::Strategy::action_probs(&self, public, hole, out)`
  (`engine/crates/lbr/src/strategy.rs:81`) and the binding's `Strategy.probabilities(state)`
  (`engine/crates/py/src/strategy.rs:146`) take no seed. The host draws the move itself from the
  returned probabilities (`tools/simulate.py:716` to `717`, keyed by `agent_spec`). So X cannot
  "draw once from that decision's seed". The implementer will have to invent the draw, and two of
  the natural choices are wrong:
  - keyed on the hole cards: our range is split into hands on X's branch and hands on S's. LBR6,
    which reads X's probabilities for every hand (`action_prob_for_range`), then best-responds to
    a fixed partition, whose exploitability is not bounded by λ·BR(X) + (1 - λ)·BR(S) (only the
    mixture's is);
  - keyed on anything that changes between the first play and the replays in `compare.py`, or
    between threads: the match no longer repeats.
- **Fix.** Return the behavioural form of the mixture (Kuhn): at each of our decisions in the
  round, P(a) = q·P_X(a) + (1 - q)·P_S(a), q the posterior of X's branch given our own actions
  so far in the round (q = λ at the first decision). No hidden draw, the match repeats, LBR6 and
  the latency harness see the strategy the bound is about, and our range after the round is the
  mixture's (see finding 3). The second-best option is a draw keyed only on (round root public
  state, seat, book generation), never on hole cards.
- **The ledger must be pure at query time.** Step 5 charges R_j when λ is set. `action_probs` is
  also called by LBR6's queries at hypothetical states (in parallel), by the resample plays in
  `compare.py` (same public states, same object: `_STRATEGIES` caches one `Strategy` per name,
  `tools/simulate.py:577` to `583`). Charging there drains the budget at
  states never played, double-charges the replays, and makes the ledger depend on query order and
  thread timing. Make every query a pure function of (book snapshot, public history); keep the
  hand's provisional charges as a function of the real history; commit them only in
  `observe_hand`. Test: 10,000 random queries in random order from several threads leave the book
  bytes and the ledger unchanged and give the same answers.

### 3. High: which range is "ours" in X's solve, S's reference solve and the two best-response passes is inconsistent (5.4 steps 1 to 3, 5.7 (5))

Step 2 says X's solve uses "ours as in S's solve", step 3 says both best-response passes use "our
same range", and 5.7 (5) says "X's own range follows the branch it played". These cannot all hold
after a round in which X played its own branch. S reads the searcher's own actions "by the
strategy of the solve it played them from" (`engine/crates/search/src/six.rs:26`), so S's
reconstruction of our range after an X-branch flop is what S's solve would have held with those
actions, not what X held. Consequences:

- If X's turn solve uses S's own-range, X misplays the turn with a range it does not have.
- If the best-response passes use S's own-range, D measures exploitability of a range nobody
  holds; an opponent facing X's real (for example bluff-free after exploiting a station) range can
  take more than D says.
- S's solves are cached by public state and seat only ("Every solve depends only on the public
  state and the searcher's seat, so it is cached by them", `six.rs:60`). An S reference solve
  computed with one own-range would be served later for another.

**Fix.** Define our range at each round root as the range actually implied by X's play (with
finding 2's behavioural form, the mixture's range), and use it in X's solve, in the S reference
solve and in both best-response passes. The reference is then "S from here", which is what D is
meant to compare. 5.7 (1) and (3) then hold only for rounds with no earlier X-branch round in the
hand; say so, and test the property as stated. Key the reference solve's cache by the own-range's
origin (the hand's branch history or the book generation plus the earlier rounds' λ), not by
public state alone.

### 4. High: model ranges cannot bring back hands that σ* never plays that way (5.2)

5.2 multiplies S's weights by factor(h) = w·r(h) + (1 - w). S's weights come from
`TableRanges::update`, which multiplies by the blueprint's probability and drops a combo for good
once its weight is 0 (`engine/crates/search/src/table.rs:282` to `297`: `live` keeps `w > 0`, then
`w[c] *= x`), and the solve prunes combos under 0.1% of the largest weight
(`engine/crates/search/src/solve.rs:311`). So a station's calls with air, or a maniac's raises
with trash, that σ* never makes, keep weight 0 in X's range whatever the model has learned. This
contradicts two statements in the design: that the corrected likelihood is "exactly
w π_θ̂ + (1 - w) σ̃* in F2's floored form" (only true where σ* has no zeros), and step 2's "j's
combos those live under the model's range or S's" (the model range is a subset of S's support).
It also leaves open the gap Phase 10's 1.4 item 1 meant to close ("a hand the blueprint would never
play that way gets weight 0"). Against the bots, those are exactly the hands that matter.

**Fix.** Rebuild j's range by replaying j's actions from the hand's start with F2's mixed
likelihood w·π_θ̂ + (1 - w)·σ̃* (as `oppmodel`'s `adjust_range` does), applying S's own reading
for our actions and card removal as today, and prune afterwards. Then the w = 0 property becomes
"equal to S's range with σ̃* in place of σ*", so keep `ranges=sigma` as the bit-for-bit mode for
5.7 (3). Test: a hand where σ*(a | b) = 0 for some bucket keeps weight w·π_θ̂ there.

### 5. High: no condition measures the exploitability of X's exploiting policy with LBR's power; LBR6 hosting is underspecified (G3, G4, FC-E, section 9)

- **G3 conflates robustness with counter-adaptation.** In G3 and FC-E, X profiles the LBR6 seat
  while LBR6 plays. LBR6 plays far from σ* (pot and all in, wide grids), so X quickly finds
  material classes and exploits LBR6 itself, which lowers Δe. A low Δe then says X counters LBR6,
  not that X's adapted policy is hard to exploit. The risk the safety layer exists for is the
  other one: X has learned a profile of a weak player and something else takes advantage of the
  resulting policy. Only G4 aims at that, and the design says G4 "can only catch a large loss".
- **Fix (recommendation; Kevin decides whether it is judged).** Add a frozen-book exploiter
  measurement: LBR6 and LBR6-wide against X with `frozen=1` and a book built from each bait style
  (station, nit, maniac, from the training tables), with the ledger frozen (a) at its end-of-bait
  value and (b) unlimited, paired by deal with LBR6 against S. Run (a) and (b) in the free check
  (LBR6-wide-T) and propose (a) for the gate (LBR6-wide-H). (b) measures how exploitable the
  restriction alone makes X (what T3's κ would need); (a) measures what the budget actually buys.
  Both have LBR's usual paired power and need no new adversary.
- **One object at five seats.** LBR6 seats a single strategy at every non-LBR place ("one stands
  for every place", `engine/crates/lbr6/src/runner.rs:171` to `200`). The design does not say
  whether X keeps one book for the table or one per seat. One book updated once per seat per hand
  counts each hand five times; one book updated once a hand must ignore each seat's private cards.
  Specify one of: five independent X instances (one book each), or one book updated once a hand
  from public information and showdowns only. Also say how X's five copies model each other.
- **Duplicate replays.** LBR6 plays each deal at every rotation and stores the sum over the
  deal's replays (`DealScore`, `engine/crates/lbr6/src/a6.rs:31` to `45`; S_pf's E: "12,000 deals
  of 6 hands"). "Each shard as one session in deal order" therefore replays the same board to an
  X that has just learned from it: O4's leakage, through the board-texture classes (L5). Use the
  arena's six fixed-rotation streams for LBR6 too. Pairing then still works: the six streams' sum
  for a deal is comparable to S's per-deal sum over six replays, which is the only form S_pf's rows
  have. FC-E as written cannot be both leak-free and paired.
- **Equivalence test** (the analogue of the compare.py reordering check): X with `adapt=on` and
  an empty frozen book, run in LBR6's six-stream session mode, reproduces S's LBR6 rows bit for bit
  on a shard.

### 6. High: "no worse against equilibrium agents" is only tested against σ* itself while PIR is blocked (G2a, G2b, FC-A)

At the gate σ* is the incumbent's blueprint, and G2a's field is that same blueprint. In FC-A, σ* is
R and the field is R. The model therefore compares the opponents with themselves, θ̂ stays near
0, materiality keeps p at 0, and X equals S: the condition passes by construction. The case it is
meant to cover, an equilibrium-quality opponent that differs from σ* (whose different but sound
choices look like deviations), is G2b's, and G2b is blocked until PIR-1 exists. Until then nothing
tests false materiality against a strong non-σ* agent.

**Fix.** In the free check, add X among five of a different lab blueprint (another seed, bucket
count or menu; any equilibrium-trained file that is not σ*), with FC-A's two stop rules (the
no-worse reading and the material-class share). For the gate, propose an interim stand-in for G2b
(Mark 3's field or the R0 blueprint, both in the training set under ROADMAP 2.6, so a stated
exception like the equilibrium board's) and take the choice to Kevin, since R7 says G2b stays as
written.

### 7. Medium: the session mode turns the held-out switcher into a 5-hand switcher, or breaks the equivalence test (section 9)

The switcher's style is `phases[((h.number + 7j) // 30) % 2]` (`tools/simulate.py:779`), and
`compare.py` passes `number = k + 1` with k the hand's index in duplicate order, 6d + r
(`tools/compare.py:163`, `171`, `183`, `206`). A stream plays rotation r of decks d, d + 1, ..., so
its consecutive hands have numbers 6 apart and the switcher changes style every 5 hands of the
stream instead of every 30. If the session mode renumbers hands by stream position instead, the
switcher plays a different style in a given hand than the duplicate method does, and the
promised check ("with two stateless variants, the session mode's results equal the duplicate
method's exactly, hand for hand") fails on the switcher tables. Choose one, write it in the design,
and note which switcher G1 meets. Keeping k + 1 preserves the equivalence but changes the
opponent; renumbering keeps the opponent and needs the equivalence check restricted to the other
tables. The same applies to any later bot whose behaviour depends on the hand number (the
`drifter` and `counter` of Phase 10's O3).

### 8. Medium: two more leakage paths inside a hand and across streams (question 4)

- **When `observe_hand` runs.** In `paired()` the base plays the hand, then the other variant
  replays it, then both play `resample - 1` more times from the split
  (`tools/compare.py:171` to `226`). X must observe the hand only after all of those plays.
  Otherwise the resample plays of X, which deal fresh cards from the split, use a book that has
  already seen the first play's showdown.
- **Cache keys across streams.** X keys its caches by the book's generation. If the generation
  restarts at each `new_stream`, a solve cached in stream r at generation g is served in stream
  r + 1 at generation g at the same public state, and across rotations of a deck the board and
  often the betting are the same. Make the generation a process-wide monotone counter (or put the
  stream id in the key) and clear the caches at `new_stream`. Also clear or re-key X's internal S
  reference cache (finding 3).
- **Process cache.** `_STRATEGIES` keeps one object per name per process, and with `--jobs` split
  by session a worker plays several sessions with one object. Test that after `new_stream` the
  object is indistinguishable from a fresh one (book bytes, ledger, caches, counters).
- Do not share solve caches between the X variant and the S variant to save time: it is safe only
  if the key covers everything a solve depends on, and the saving is not worth the risk.
- Pre-existing, outside this PR: `compare.py --profiles` plays a deck's six rotations back to back
  with one profile store (`tools/compare.py:163`), the leakage O4 forbids. The session mode should
  not reuse that ordering.

### 9. Medium: Observer6 reads σ* at one translation-seeded reading (4.2)

The design names `TableBlueprint::decision_point` and handles the mapping only for j's own
off-menu action. `decision_point` is "the one reading the draws pick"
(`engine/crates/blueprint/src/table_play.rs:306`); `decision_points_mapped` (`:659`) gives every
reading with its probability. After any earlier off-tree action in the hand (a bot's overbet, an
action a re-solve added, our own off-menu size) the opponent's σ* is a mixture over readings. Read
at one reading, a blueprint opponent's correct play looks like a deviation, which produces false
materiality in exactly the equilibrium conditions (G2a, FC-A, finding 6). Use the mapped readings
for σ* and for the "solid range" behind s(h), as S's `ActionModel` averages over the mapping's
draw. Test: R's decisions after an off-tree bet of ours leave θ̂ near 0 and no class material.

### 10. Medium: two implementation traps in the restricted solve (5.3, 5.4 step 3)

- **Best response must ignore the restriction.** `subgame::exploit` follows a frozen node even for
  the best-responding player ("A frozen node is part of the game: a best response follows it too",
  `engine/crates/subgame/src/exploit.rs:149` to `152`), and `best_response_root_values_for` refuses
  a game with frozen nodes of that player (`:326` to `336`). If the restriction is implemented
  "beside the frozen nodes" and the best-response walk treats it the same way, BR(X's strategy) is
  computed against an opponent partly held to the model and D is understated. The passes must take
  j's restricted nodes as free. Test on a river spot with p = 1: BR(X) without the restriction is
  strictly above X's value against the model.
- **The regret baseline.** The design states it correctly (regrets are v(a) minus σ_free's value),
  but the solver walks compute node values with the strategy in use, and with σ' in that role the
  baseline becomes p·v_π + (1 - p)·v_free. That shifts every action's regret at I by the same
  amount, and regret matching (DCFR here, `engine/crates/subgame/src/cfr.rs:1`) is not
  shift-invariant. Test the restricted solver against the explicit construction (a chance node
  before each restricted opponent node, p to a fixed copy) on Leduc in `toygames`, both values and
  our strategy within a written tolerance, before the river, turn and flop versions.

### 11. Medium: the latency guard drops `end_hand` while a late decision is running (section 8)

`Guarded::end_hand` calls `with_agent`, which returns without calling the agent when a timed-out
decision is still pending (`engine/crates/arena/src/latency/guard.rs:243` to `252`, `272` to
`275`). Under the app's deadline X would miss exactly the slow hands, which are the big searched
pots where it exploited. Its book would be biased, and if charges are committed in `observe_hand`
(finding 2) their charges would be lost too, which is not conservative. Queue the hand and deliver
it once the agent is free (never drop it). Test with a slow X: every hand is observed exactly once,
in order.

### 12. Medium: what the budget promises is not what G4 tests (5.4, G4)

Following Ganzfried and Sandholm, X may risk what j has given. S collects those same gifts without
risking anything. So against a bait-and-switch adversary the budget allows X to finish below S by
up to G_j + ε0·n_j, and G4 (X - S, z > -2.5) can fail with the budget working as designed (or
pass only because it is underpowered). Either state this and read G4 accordingly, or fund the
budget from X's measured excess over S in exploited rounds instead of j's gifts. That makes X never
risk more than it has gained over S, which matches G4's reading and Kevin's priority on resistance
to exploitation. This is a choice for the manager and Kevin; the design should make it explicitly.
Also say that the per-round bounds do not add up to a whole-hand bound (each round's D uses leaf
values and our later rounds may exploit too); the design notes that it "holds within each round's
solve", but the summary in section 0 and the guarantee paragraph read stronger than that.

### 13. Medium: statistical design (question 5; sections 9, 11, 12)

- **Few clusters.** The session is the right unit (a session's six streams share decks). But
  FC-T has 6 sessions a table (5 degrees of freedom), and a sequential look early in G1 may see
  only a handful of sessions. A normal z on a session-unit SE with few clusters is
  anti-conservative. Pre-register a t reference (or a cluster bootstrap) for any reading on fewer
  than about 30 sessions, put the first sequential look after at least 30 sessions, and take looks
  only at session boundaries (whole chunks are sessions). The Lan-DeMets bars assume a known
  variance, so say how the SE at each look is formed.
- **Session length defines what is measured.** X's edge grows with hands seen, so G1's result is
  specific to the session length. Pre-register it with a reason (Phase 10 used 500 hands; FC-T
  uses streams of 300), and list it under safeguard 1: shorter sessions give more units for the
  same hands but understate the gain.
- **Pairing with old rows.** FC-E and FC-A pair X's new runs with S_pf's and (b)'s rows produced
  by an earlier build. Before pairing, reproduce one shard of each with the current build and
  require bit-for-bit equality (the L-0 run only shows X equals today's S, not that today's S
  equals the rows).
- **Seeds.** 1,311,001 to 1,312,000 is free in `seeds.json` ("later" starts at 1,310,001; final
  validation holds 1,310,001 to 1,310,100). Reusing 1,301,536 and 1,301,537 (S1a's block) on
  purpose is fine; list it in the pre-registration as the design says.
- FC-T's per-table stop on the deck-unit SE is anti-conservative, which only makes stopping more
  likely; acceptable for a stop rule, and the design flags it.

### 14. Medium: decision speed and the 10 s app deadline (section 8, R4)

The plan reports what CLAUDE.md asks (p50, p95, p99, worst, fallbacks by cause, deadline
violations, by street and pot type, the layer's own time apart) and keeps speed out of the gate.
Points to add:

- S_pf on this container is 378 ms at p50, 16.0 s at p95, 28.9 s at p99 and 51.7 s worst, single
  thread (`../s1b/b_lab/results_pf/README.md:104`). Under a 10 s guard S already falls back on
  more than 5% of decisions, and X's second solve fits only where S's took under half the time.
  So L-Wc on one thread says little about the app. Run L-Wc also at the thread count the app will
  have (and on Kevin's Mac when convenient), and report the share of exploitable rounds where X's
  branch actually ran (`l3_skipped_clock` over rounds with p > 0): that is the share of the gain
  the deadline keeps.
- Say what happens when the clock lets X's first solve run but not a re-solve after an off-tree
  action: a mid-round switch from X's branch to S's re-solve is a strategy neither D measured.
  Either freeze the round to the branch's earlier solve (mapping the new action) or count it and
  measure its D.
- Levers if the share is low, for the deployment track (none needed for research): run S's and X's
  solves concurrently on half the threads each; warm-start X's solve from S's (same tree); start
  S's solve at the street's card when the opponent acts first.

### 15. Low to Medium: rule 4 guards a careless change could slip past (question 6; 7.1)

The guards are the right shape and correctly described as tripwires. Tighten them:

1. **Fail closed.** The test that compares `AUTHORIZED_LIVE_ENVIRONMENTS` with `AUTHORIZATION.md`
   must fail if the table or its heading is missing or unparsable. A parser that returns an empty
   list when the table is gone passes against the empty constant.
2. **Scan the import closure, not only `app/`.** The app can reach `tools/` modules or the
   binding through a helper. Scan every module reachable from the app's entry point for the
   adaptive names and calls. Also have the binding refuse `adapt=on` names at run time when the
   app's reader, capture or interact modules are loaded in the process.
3. **The environment is self-declared.** Nothing stops a host from passing `Simulator` while
   reading a live table, and ids are host strings (`sim:<anything>` passes the namespace check).
   Say so in 7.1. Where it is cheap, construct `Simulator` and `Arena` only inside the simulator
   and arena host paths.
4. **Option parsing.** Refuse unknown options and malformed values in X's name (so `adapt=onn` is
   an error, not a silent S), and normalise `Live(name)` matching.
5. **Book files.** Add a `.gitignore` pattern and a repository test that no committed file starts
   with `PSOPBK1`.
6. **What the table means.** The current GGPoker record authorizes capture, OCR, the decision
   engine and their measurement on designated testing accounts (`AUTHORIZATION.md`, "Authorized
   activities" and "Scope and restrictions"). Opponent profiling is not listed, and "material
   expansions of scope require additional written authorization". The new table's header should
   say that an environment is listed only on written authorization that covers opponent notes
   specifically, so nobody lists the Testing Hub on the strength of the capture authorization.

### 16. Low: trade-offs missing from the safeguard 1 table (section 14)

Each saves time or complexity at a cost to the gain that is currently unknown. Most are bounded
against S by the budget, but the gain is what G1 judges. List them with how each is measured:
s(h) read once at the round root and not updated down the tree (wrong exactly after raises, where
bluffing and trapping features matter); the restriction only at the solve's own street; the
materiality threshold; clearing X's caches at every hand; the session length (finding 13); and the
Observer6 reading (finding 9) if it is not fixed.

### 17. Low: materiality (question 3; 5.3)

m(I) drops the notes' effective-sample condition (the "some evidence" bar is P(sign) at least 0.80
**and** an effective sample of at least 10, `engine/crates/oppmodel/README.md`, "Notes"); say
whether it is meant to. With about 2,197 dense classes times six features, a 0.80 bar will produce
some noise materiality; measure its rate against R and against the non-σ* field of finding 6, as a
function of hands. Keep m as the switch for running the second solve (a compute decision), but
consider a p that rises smoothly with the evidence above the bar rather than jumping from 0 to
p_max·w. A jump lets a few hands flip X's play in a class, which an adversary can trigger cheaply;
the budget bounds the cost, but smoothness costs nothing.

### 18. Low: completeness

- ROADMAP section 8 asks six-max free checks to report against B0 on the tuning tables as well.
  Add X and S against B0 at the training tables as reported lines in section 11.
- FC-T is about two days on four cores. Containers are reclaimed when idle, so write down how a
  session resumes: either from scratch (simplest, deterministic) or from a saved book plus every
  random state, with a test that a resumed session reproduces the uninterrupted one.
- Pin the units: D in big blinds per hand reaching the round root, a gift in big blinds per hand
  reaching I, both conditional on the realized history (as Ganzfried and Sandholm charge per
  hand). Test the ledger against a hand computation on a river spot.
- B_j can go negative (unclipped gifts); λ = 0 then. Fine; say it.

## Answers to the design's six questions

1. **Reference and commit.** S as the reference is the right six-max reading: there is no
   two-player game value to anchor to. The mixture bound in step 4 is sound. Three conditions:
   implement the commit as the behavioural mixture or a public-state-keyed draw (finding 2); use
   our actual range in all solves and passes (finding 3); and recognise that the guarantee
   relative to S is "S minus gifts", which G4 does not check as written (finding 12). Re-solves:
   charging λ'·D' after a redraw on X's branch overcharges (the branch was reached with
   probability λ), which is conservative and acceptable; staying on S's branch is correct.
2. **Gifts in expectation.** As written they are biased upward even against an opponent who plays
   S's solve exactly (finding 1). With posterior weights the estimator is unbiased for a σ_S
   player; S's limited iterations add a small two-sided error that unclipped summing averages out.
   Counting only actions outside S's support is the conservative variant; keep it as the fallback.
3. **Materiality.** Right as a compute switch, but on its own it is not evidence that X equals S
   against equilibrium agents, because the only such field tested is σ* itself (finding 6).
   Add the effective-sample condition and a smooth p (finding 17).
4. **Leakage.** Yes, several: LBR6's duplicate replays and one object at five seats (finding 5);
   `observe_hand` before the resample plays, generation counters restarting across streams, and
   the per-name process cache (finding 8); the switcher's hand numbering changes the opponent
   (finding 7). Cross-variant cache sharing: avoid. The resampled replays are handled if finding 8's
   ordering holds.
5. **Session-unit SE.** Right unit. Use a t reference or cluster bootstrap below about 30
   sessions, look only at session boundaries, and pre-register the session length as part of the
   estimand (finding 13). A session-level model with shorter sessions trades measured gain for
   units; decide it in the pre-registration, not after the free check.
6. **Guards.** Fail-closed parsing, import-closure scan and a runtime tripwire, explicit note that
   the environment is self-declared, strict option parsing, a repository scan for book files, and a
   table header that requires authorization specific to opponent notes (finding 15).

## Additions to the test list (section 10), before the first commit

1. Gift estimator: the pure-strategy example of finding 1 (g exactly 0 under the fix); the
   existing zero-mean test with a written tolerance.
2. Restricted CFR equals the explicit chance-node construction on Leduc (finding 10).
3. Best-response passes treat restricted nodes as free (finding 10).
4. Queries are pure: book, ledger and answers unchanged by any number, order or thread of queries
   (finding 2).
5. X's probabilities are the behavioural mixture (or a public-state-keyed draw) and never depend
   on hole cards for the branch (finding 2).
6. Our range at a round root after an X-branch round is X's actual range, in X's solve, S's
   reference and both passes; the reference cache cannot serve a solve made with another own-range
   (finding 3).
7. Model ranges keep weight where σ* is 0 (finding 4).
8. `observe_hand` is called once per hand after all of that hand's plays; generation is monotone
   across `new_stream`; a fresh-object equivalence after `new_stream` (finding 8).
9. The switcher's numbering in session mode, whichever is chosen (finding 7).
10. LBR6 six-stream session mode with an empty frozen book reproduces S's rows (finding 5).
11. Observer6 against R after our off-tree bet finds nothing material (finding 9).
12. `Guarded` delivers every `end_hand` exactly once, in order, with a slow agent (finding 11).
13. The rule 4 tests fail closed and scan the import closure (finding 15).
14. A resumed free-check session reproduces the uninterrupted one, if resuming is supported
    (finding 18).

## Checked and found sound

- 5.3's reduction: with p(I) fixed in a solve, scaling the free part's regrets by 1 - p(I) leaves
  regret matching unchanged under DCFR (a per-information-set constant), so the restricted game's
  equilibrium is what the solver reaches, given the baseline of finding 10.
- 5.4 step 4: the best-response value is convex in our strategy, so a mixture drawn independently
  of our hand is exploitable by at most λ·BR(X) + (1 - λ)·BR(S).
- The scope (version 1 differs from S only in searched pots of two after the flop) and the
  bit-for-bit properties 5.7 (1), (2) and (4) are well chosen and testable.
- The session mode's construction (each stream one rotation, fresh book, session as the unit)
  removes the duplicate-deal leakage in `compare.py`; the arena's fixed-rotation runs pair with
  duplicate rows as described.
- Seeds: the proposed sub-block is unallocated.
- Requirement tracking follows the governance rules; G2b is recorded as blocked with the reason,
  and the free check stays on the training set only.

## Not checked

The design's compute estimates (FC-T 150 to 200 CPU-hours, the gate's $50 to $150) were not
recomputed; the free check's timing pilot will replace them. F2's internals (the update, the change
detector) were taken as documented in `oppmodel`'s README.
