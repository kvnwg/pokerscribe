# Limp review, item 5: the targeted remedies screen (pre-registration, 19 Dec 2026)

Written and pushed before any reading. Training of the three baselines (S_1, then M_1 and L2_1)
started before this file was committed: training reads nothing, and no reading of any kind has
run. Pilots and dry runs are never read. $0: everything runs in this container (4 cores, 15 GB).
No gate, rule, B0, promotion criterion or LBR6 gate changes; every sensitivity reading is a
diagnostic.

## 1. The question

Can we keep M's strength from limping, or most of it, while closing the exploitable hole, instead
of restricting limps (L2 or S)? The options to screen (the manager's brief): A isolation-raise
sizes; B more postflop sizes in multiway pots; C more buckets on limped multiway flops; D better
handling of excluded limp sequences; E understanding opponents' limps apart from our own; F
adaptive or selectively expanded abstraction; G anything better found in the code or the
literature.

## 2. What the code says before any run (read on 19 Dec 2026)

These facts decide which options get a test; each is from the code, not a measurement.

1. **Isolation raises do not grow with the limpers.** `six-lean`'s first preflop level is
   `Times(2.5)`, 2.5 times the bet faced (`abstract_game::menu::offer`). Over any number of
   limpers the bet faced is the big blind, so M's raise over one, two or four limpers is to
   2.5 big blinds. With `never-all-in` (the readings' play-time rules), M reads any bigger real
   isolation raise as that 2.5bb raise.
2. **A raise in a pot of three or more is read as all in.** `six-lean`'s multiway lists after
   the flop are: bet half the pot (two thirds on the turn and river) or all in; raise all in
   only; no re-raise. `TableBlueprint::read` maps a raise onto the menu's raises; with one raise
   on the menu (all in), `never-all-in` does not apply (it needs another raise), so any real
   raise, LBR6-fcpa6's pot-sized raise included, is read as all in. If the blueprint calls,
   its abstract hand is over (everyone all in) while the real one goes on, so it checks and
   calls to the end. A pot-sized first bet is read as the half-pot bet (above the largest
   non-all-in size).
3. **M's excess is a frequency effect** (diagnosis): limped multiway pots are worth less to
   LBR6 a hand than raised ones, but M meets four times as many multiway flops as S. Point 2
   applies to every multiway pot, S's included, so it is a candidate cause of the per-hand
   figure and so of the excess.
4. **The router exists.** `route:BASE;PATCH;all` (S1a, `blueprint::route`, in LBR6 and the
   tables) plays PATCH where a seat other than the small blind limped before the agent's first
   action, else BASE. With BASE = S and PATCH = M it understands opponents' limps with M's tree
   and never limps first itself (option E, with no training).
5. **Sizes counted** (`blueprint size`, k10 slots, times S's 0.354 billion):

| Tree | S rule | merged (M) | L2 rule |
| --- | ---: | ---: | ---: |
| `six-lean` | 1.00 | 2.48 | 1.05 |
| A1: isolation `2.5x+1.5l` (replaces 2.5x over limpers) | 1.00 | 2.13 | 1.03 |
| A2: 2.5x and `2.5x+3l` over limpers | 1.00 | 3.17 | 1.06 |
| B2: multiway raise of one pot (every street) | 1.36 | 3.94 | 1.42 |
| B2 on the flop only | 1.24 | 3.38 | 1.30 |
| B1: multiway bet of one pot added | 1.83 | 4.90 | 1.91 |
| B1 and B2 | 2.37 | 7.70 | 2.47 |

A1 leaves S's tree exactly as it is (S has no limper other than the small blind).

## 3. Arms

Every arm is the diagnosis's recipe: 6 players, 100bb, k10 (`abstraction-build build --buckets
10`), index layout, no pruning, linear averaging [437,500, 17,500,000], regret floor
−3,100,000, compact scale 100, 4 threads, trained to 32M then 64M with `train.py`. Only the 64M
files are read. Specs in `specs/`.

Trained (two trainings each):

| Arm | Menu | Limp rule | Option |
| --- | --- | --- | --- |
| S | `six-lean` | small blind | baseline (R+'s and Mark 3's rule) |
| M | `six-lean` | merged | baseline (Route L's) |
| L2 | `six-lean` | `limited:co+btn+sb:2` | baseline (the remedies' pass) |
| MW | B2: `spec:flop_mw=0.5,a/1,a/- turn_mw=0.66,a/1,a/- river_mw=0.66,a/1,a/-` | merged | B |
| MI | A1: `spec:pre_hu=2.5x+1.5l,a/3x,a/2.25x,a/a pre_mw=2.5x+1.5l,a/3x,a/2.25x,a/a open_sb=3x+1.5l,a` | merged | A |
| SW | B2 | small blind | B's effect without limps |
| L2W | B2 | `limited:co+btn+sb:2` | B with L2 |

`2.5x+1.5l` is the new `Size::Iso(2.5, 1.5)`: 2.5 times the bet faced, plus 1.5 times it for each
limper other than the blinds, before the flop with no raise; everywhere else exactly `2.5x`. So
the open is 2.5bb as before and the raise over one, two or three limpers is to 4, 5.5 or 7bb. The
small blind's own open (3x) gets the same per-limper step. Unit tests:
`abstract_game` `isolation_raises_grow_with_the_limpers`, `isolation_sizes_read_and_write`.

Why these choices:

- **A1, not A2.** A1 costs no memory (M's tree shrinks to 2.13). Its risk is the opposite gap:
  an isolation smaller than A1's is read as A1's (the smallest raise). wide-T's 2bb and 3.5bb
  opens and min-raises probe it.
- **B2, not B1.** Point 2's misread (a raise read as all in, then calling down) is the larger
  distortion; B2's raise of one pot puts fcpa6's pot raise on the tree, so wide-T (0.2, 0.5,
  1.1 and 2 pots, min-raises) is the honest check of B2. B1 is 1.24 times B2's tree on M.
- **SW** separates "B2 closes the limp hole" from "B2 makes every multiway pot harder to exploit".
- **L2W** is the obvious combination if both L2 and B2 work.

Not trained (play-time):

| Arm | Agent | Option |
| --- | --- | --- |
| R | `route:S;M;all` (same seed) | E |
| M_ln, S_ln | M or S with the play-time rule `last-node` added to the readings' `never-all-in+near-all-in` | G: after a misread the seat plays its last node instead of checking and calling |

Not tested, with the reason (the README gives each its estimate and its cheapest test):

- **C (more buckets on limped multiway flops).** Per-line bucket counts need a new abstraction
  lookup. The evidence against it is already in the repository: the excess at k10 and 64M
  (+7.51 ± 1.00 fcpa6, M minus S) is the size of Route L's at k200 and 4,096M (+9.27 ± 3.38),
  and E's 2.6 times larger tree shows the same excess as M.
- **D (excluded sequences).** Its only use is to make F or L1 viable, and neither shows any
  strength (remedies: −0.32 and −0.39). In L2, LBR6's residual sits in the big blind at about
  2 bb a hand, not in the 40 to 54 bb a hand of an off-tree over-limp.
- **F (selective expansion).** Depends on B: if B2 helps every multiway pot (SW), restricting
  it to limped lines would remove most of its benefit; if it helps only limped pots, a
  line-dependent menu is the follow-up (new code in the tree builder).
- **Search on M's file (Ms).** LBR6 against a searching agent does not fit in this container
  (remedies, section 6).

## 4. Readings

Seed s is a training's replicate (1 or 2); every reading pairs an arm with S, M and the others of
the same s. Play-time rules for every blueprint: `never-all-in+near-all-in` (as the remedies),
plus `last-node` for M_ln and S_ln.

1. **Tables** (strength, 4.1). Each arm against S of the same s at the seven tuning tables,
   12,006 hands a table, table i of `TUNING_TABLES` on 1,316,261 + i, replayed 6 times:
   `limp_tables.py` (`phase8b/s1a/limp_alternatives/`, unchanged); R with `approx_tables.py`
   (`phase8b/s1a/limps_approx/`, unchanged), which reads route names. Never the held-out tables.
2. **LBR6-fcpa6 by line** (4.2). 100,000 deals on 1,316,268, the exploiter's preflop S of the
   same s, all-in equity, `--by-line on`: S, M, L2, MW, MI, SW, L2W, M_ln and S_ln, both s.
3. **The router's exploiter** (4.3). With S's preflop LBR6 never limps first, so R is S against
   it by construction (reported, not read). R is read by LBR6-fcpa6 with the exploiter's preflop
   M of the same s (`--play`), beside S and M with that same preflop, on the deals of 4.2.
4. **fc6, the diagnostic** (4.4). The new `--settings fc6` (fcpa6's preflop, then only fold or
   check and call; unit-tested) against S, M, MW and SW, both s, on the deals of 4.2. fcpa6
   minus fc6 is what LBR6's own bets and raises win.
5. **LBR6-wide-T** (4.5). 6,000 deals on 1,316,269, against every s = 1 agent: S, M, L2, MW,
   MI, SW, L2W, R.
6. **Self-play** (4.6). `examples/preflop_lines`, 50,000 deals on 1,316,270, every trained file:
   limp rates by seat, lines, the share of flops with three or more players.

## 5. Figures

All in bb/100 over all hands; pooled over s = 1 and 2 as the mean of the two, its SE from the two
SEs (LBR6: paired by deal within s; tables: deck by deck within s).

- **T(Y)**: Y minus S at the tables, the mean of the seven tables. **T(Y) − T(M)**: deck by deck.
- **De(Y)**: LBR6-fcpa6's result against Y minus against S. **X3(Y)**: its part in hands with
  three or more players at the flop. **D3(Y) = X3(Y) − X3(M)**, paired by deal.
- **De_w(Y)**, **X3_w(Y)**: the same for wide-T, s = 1 only.
- For R (4.3): De_m(Y), X3_m(Y), the same with the exploiter's preflop M.
- For fc6 (4.4): X3_fc(Y) and the share X3_fc(M) / X3(M).

## 6. Rules, fixed now

For each remedy Y in {MW, MI, R, M_ln, L2W}:

- **Closes the hole**: X3(Y) ≤ 0.5 X3(M) and D3(Y) < 0 at z ≤ −2.5, pooled, with D3(Y) negative
  in both s. For R, read X3_m and D3_m = X3_m(R) − X3_m(M) instead (by construction X3(R) is
  S's). For L2W, against L2 as well: X3(L2W) < X3(L2) at z ≤ −2.5 is "adds to L2".
- **Keeps M's strength**: T(Y) − T(M) not below zero at z ≤ −2 (the remedies' rule). For L2W,
  against L2 as well. For M_ln no table run is planned; if M_ln closes the hole, its tables run
  after everything else (4.1, same seeds) and this rule is read then.
- **No new hole off the menu**: X3_w(Y) ≤ X3_w(M) + 2 SE(X3_w(Y) − X3_w(M)) and De_w(Y) ≤
  De_w(M) + 2 SE. A flag, not a pass condition (s = 1, wide-T's SE is about 4 in 3+ and 9 in
  total).
- **Answers the question at lab scale**: closes the hole and keeps M's strength, with no flag.

For B's mechanism (reported, not a pass): **B is a general multiway fix** if De(SW) < 0 at
z ≤ −2.5 (SW less exploitable than S). **B is limp-specific** if D3(MW) is
negative at z ≤ −2.5 and De(SW) is not. **fc6**: if X3_fc(M) ≥ 0.75 X3(M), LBR6's own bets and
raises are not where the excess comes from, and B's case (which rests on reading them) is
falsified whatever MW shows; if X3_fc(M) ≤ 0.25 X3(M), they are.

**Strength at 64M.** At 64M M shows no strength over S in the lab (remedies: −0.00 ± 1.28;
crossover: +0.28 ± 0.63; +2.08 ± 0.36 at 256M). So "keeps M's strength" here only rules out a
large loss. A remedy that answers the question here goes to the full-scale design with a
planned longer rung: seed 1's M and that remedy continued to 256M from their 64M checkpoints
(kept for this) and read at the tables against S continued the same way, if the container
allows after everything above; otherwise the README gives its plan and cost.

## 7. Seeds (`docs/research/seeds.json`, `s1b-limp-review-remedies`, 1,316,241 to 1,316,320)

| Seeds | Use |
| --- | --- |
| 1,316,241 / 242 / 243 | training S_1, M_1, L2_1 |
| 1,316,244 / 245 / 246 | training S_2, M_2, L2_2 |
| 1,316,247 / 248 / 249 / 250 | training MW_1, MI_1, SW_1, L2W_1 |
| 1,316,251 / 252 / 253 / 254 | training MW_2, MI_2, SW_2, L2W_2 |
| 1,316,255 to 260 | held for continuations and repeats of trainings |
| 1,316,261 to 267 | the seven tuning tables, table i on 1,316,261 + i |
| 1,316,268 | LBR6-fcpa6, its router reading and fc6 (the same deals for all) |
| 1,316,269 | LBR6-wide-T |
| 1,316,270 | self-play |
| 1,316,271 to 275 | pilots and dry runs, never read |
| 1,316,276 to 320 | held for fresh-seed repeats and reruns |

## 8. Order and stopping

Training queue (one at a time, four threads): S_1, M_1, L2_1, MW_1, MI_1, SW_1, L2W_1, then
S_2, M_2, MW_2, MI_2, L2_2, SW_2, L2W_2. Seed 1's readings start once its files exist and share
the cores with seed 2's trainings. The seed-1 runs' checkpoints are kept (`train.py`). If the
container ends before everything has run, the README reports what ran and reads the rules only
where both s are in (single-s figures are reported as such, never read as a rule).

Changes after this commit, if any, are listed in the README with their reason and marked as not
pre-registered.
