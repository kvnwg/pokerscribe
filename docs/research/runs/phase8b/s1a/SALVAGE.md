# S1a salvage review: N verified, L and P assessed

Kevin's instruction of 4 Dec 2026: before L (`last_node`) and P (purification) are discarded,
look for ideas in them worth keeping, verify that N (`never_all_in`) prevents wrong all-in
readings without losing real all-ins or the bot's own shoves, and pursue nothing without an
evidence-backed case. All work here cost $0: regression tests, existing data on main, and one
count of the training tables' raise sizes in a container (about 10 seconds).

| Fix | Verdict | Behind it |
| --- | --- | --- |
| N | **Verified**, with one defect at the edge (raises that commit the raiser), fixed as an opt-in rule `near-all-in`. N itself, R0, R0-P and the screen's figures are unchanged | Five new regression tests, mutation-checked; the count below |
| L | **Discard.** Its sound part (earlier decision points give beliefs, not a strategy to replay) is already search6's and pfsearch's job | Screen: tables -1.25 ± 0.31, LBR6-wide-T +14.6 ± 1.4; free check: L costs most where it fires (maniacs, with N: 76.67 against 89.50); with N the tree is left at 0.1% to 5.1% of decisions, mostly to call the last few chips of a committed pot |
| P | **Discard**, thresholding and noise-targeted variants included. No lab experiment proposed | BR6 +254.04 ± 1.23 at R0's scale and +348.24 ± 2.53 at lab scale; at lab scale LBR6 also wins more against P (fcpa6 +30.29 ± 1.32), and the tables net to about zero (+0.65 ± 0.68) by losing to tight tables and winning against loose ones; purification moved 65% of information sets by a mean of 0.197 (genuine mixing, not noise); thresholding would still raise BR6 credibly while its table gain is about zero |

## N: what was verified

N (`blueprint::ReadRules::never_all_in`, `engine/crates/blueprint/src/table_play.rs`) changes
only how `TableBlueprint::read` places an opponent's real raise on the abstract tree: a raise
that is not all in is never read as the menu's all-in where the menu has another raise; above
the largest other raise it is read as that raise. The bot's own actions come from
`real_actions`, which never consults the read rules: the abstract all-in is always
`RaiseTo(max_to)` (all in), any other raise the same share of the real pot, clamped to the legal
range. Tests, in `engine/crates/blueprint/tests/read_rules.rs`:

| Test | What it shows |
| --- | --- |
| `a_real_all_in_of_any_size_is_still_the_menus_all_in` | Six real all-ins read as the menu's all-in by every rule set (default, N, N with `near-all-in`), each reaching the same node with the same play for the seat facing it: 40bb deep; 60bb against 40bb (an all-in above the others' stacks); 2.5bb (under the menu's 3x open); 1.5bb (an all-in raise smaller than a full raise); a flop all-in of 4bb into 6.5bb (under the 0.75 pot bet); a small blind's 6bb flop shove into a 3bb limped pot |
| `never_all_in_leaves_the_blueprints_own_play_alone` | 300 self-play hands at 40bb and 60bb: at all 1,071 decisions (648 where a shove was legal, 234 shoves played) N and N with `near-all-in` give the same readings and the same probabilities as the default, bit for bit. So the bot's own shoves, including the strategic ones, are untouched. This matches the census (`runs/s1b/b_lab/CENSUS_MAC.md`: Mark 3 with N in every seat plays exactly as Mark 3) |
| `a_near_all_in_raise_is_the_largest_other_raise_with_never_all_in_and_all_in_with_near_all_in` | The near-all-in edge, below |
| `near_all_in_changes_the_reading_only_where_a_raise_commits_the_raiser` | 400 random hands with raises of any size: N and N with `near-all-in` read 1,767 decisions the same way, with the same play; at the 126 where they differ, the first difference is a raise that is not all in, commits the raiser, is above the menu's other raises, and is read as all in by `near-all-in` only. No raise that leaves its raiser uncommitted is read as all in where the menu has another raise |
| `rules_are_named_and_split_from_a_file_name` (extended) | `near-all-in` parses, names and splits from a file spec as the other rules |

Mutation checks (each reverted after): reading a real all-in as the largest other raise under
N fails four tests; letting N change the bot's own all-in fails two; dropping the "above the
menu's other raises" condition, the commit condition, or moving the threshold to half the pot
each fails the targeted tests. The full `cargo test --release -p blueprint` passes, and the
workspace builds its tests.

### The defect: a raise that commits the raiser

Without N the default reading mixes a large raise between the menu's largest other raise and the
all-in (pseudo-harmonic on pot shares). On the test table (40bb, menu 3x or all-in before the
flop) a raise to 39.6, 39.5 or 36bb is read as all in more than 98% of the time. With N every
one of them is read as the 3x open. The hand then goes on as if the raiser had about 37bb
behind; when the raiser puts in the last chips (a real all-in) the bot meets it at a node built
for a raiser with most of the stack left. At six-lean's 100bb the same holds: an open to 95bb
is read by N as the 2.5bb open, so the bot defends with its range against a 2.5bb open. That is
an exploit open to anyone who raises to just under all in; the default reading did not have it.

What each rule maps the edge to (`a_near_all_in_raise_...`):

| Raise | Default | N | N with `near-all-in` |
| --- | --- | --- | --- |
| 90% to 99% of the stack before the flop (39.6, 39.5, 36, 30bb of 40) | all in, at least 98% | the 3x open | all in |
| 50% of the stack (20bb), 10% (4bb): not committing | mixed, mostly all in / mostly the open | the 3x open | the 3x open (as N) |
| A flop bet above the menu's 0.75 pot that leaves under a quarter of the pot behind once called (35bb into 6.5bb, 2bb left) | mostly all in | the 0.75 pot bet | all in |
| A flop bet above 0.75 pot that doesn't commit (20bb into 6.5bb) | mixed | the 0.75 pot bet | the 0.75 pot bet |
| A committing bet under the menu's largest other bet (a 10bb stack's 4bb into 6.5bb, 3bb left) | the 0.75 pot bet | the 0.75 pot bet | the 0.75 pot bet: the abstract stacks follow the real ones closely enough there |

**The fix**: `near-all-in` (`ReadRules::near_all_in`, file spec `read=never-all-in+near-all-in`):
where the menu has the all-in and another raise, a raise above every other raise of the menu
(as pot shares) that leaves the raiser at most a quarter of the pot behind once one player calls
it (`blueprint::commits`, `NEAR_ALL_IN_BEHIND = 0.25`) is read as the menu's all-in, as a real
all-in is. With a quarter, calling the rest later needs at most a sixth of the pot's equity, and
every bet six-lean makes after the flop (a third of the pot or more) would be all in, so reading
the raise as all in loses little. Under the menu's largest other raise nothing changes: there
the abstract stacks follow the real ones.

It is opt-in because N is part of frozen anchors (R0, and R0-P of Amendment 2): changing N's
meaning in place would change them. **The screen's figures and the free check's cannot be
affected**: N is unchanged, and the new rule was in no run.

What it leaves:

- A raise left with between a quarter and a third of the pot behind is read by N as the largest
  other raise. A larger threshold starts to read real raises with play left as all in.
- A large raise that doesn't commit (an open to 20 to 60bb at 100bb) is still read by N as the
  2.5bb open, where the default read it mostly as all in. Neither is right; the remedy is to
  search the real size (pfsearch, `OFF_MENU.md` part c: Pluribus searches the first round when a
  bet is more than $100 off every blueprint size, about pages 15 to 16 of its supplement,
  unverified) or a menu with a large open.
- After a committing raise read as all in, if the bot calls, the abstract hand is over and the
  real one goes on: the bot checks or calls the raiser's last chips (it never bets them itself).
  That costs at most the last quarter pot's value now and then.

Where it matters: never at the training tables in practice (9 of 13,603 raises, all after the
flop, below), never in BR6 or the arena (only menu sizes, and a menu all-in is a real all-in).
Among the exploiters, LBR6-wide-T's two-pot bet can commit: on the flop of a 4-bet pot at
six-lean's sizes it is 70.5bb of 83.1bb, leaving 12.6bb into a 176bb pot once called: N reads it as the 1.5 pot bet, `near-all-in`
as all in. The preflop version (an open to just under all in) is the larger exploit, and no
exploiter of ours tries it.

**Recommendation (manager's and Kevin's call)**: a misread fix with its regression tests
(CLAUDE.md: plain bug fixes need a regression test, not a simulation). Use
`read=never-all-in+near-all-in` wherever an agent built after the frozen anchors plays with N,
for instance S1b's C if its runs have not started; R0 and R0-P keep N alone.

### How often N fires, and on what sizes

Exact frequencies, from the free check (lab file, k10, 1,200 hands a table; `screen/free_check/
results/offtree-built.txt` and `offtree-NL.txt`). NL reads as N (L changes only what is played
off the tree):

| Table | Raises (all seats) | Read as all in but not all in: as built | with N | Decisions off the tree: as built | with N |
| --- | ---: | ---: | ---: | ---: | ---: |
| fish247 | 1,073 | 4.38% | 0.18% | 4.71% | 0.22% |
| lags | 1,459 | 11.99% | 2.07% | 18.57% | 2.42% |
| maniacs | 1,953 | 20.17% | 4.45% | 45.65% | 5.10% |
| mixed | 1,793 | 10.04% | 3.14% | 13.17% | 2.90% |
| nits | 652 | 10.89% | 3.77% | 5.22% | 0.51% |
| stations | 1,514 | 2.64% | 0.39% | 2.54% | 0.09% |
| tags | 939 | 14.59% | 1.85% | 13.49% | 0.32% |

The files do not record raise sizes, so the sizes come from a count
(`salvage/raise_sizes.py`, output `salvage/raise_sizes.txt`): the bots of the seven training
tables, 2,000 hands a table, seeds 1,301,801 to 1,301,807 (allocation `s1a-salvage-raise-sizes`),
a tag bot standing in for the agent in seat 0, each bot raise placed on six-lean as N reads it.
Before the flop the menu's raise is taken on the abstract state, after it as the menu's pot share,
so the split near the boundary is approximate. Of 13,603 bot raises:

- **N fires on 70.1%**: every open (3 to 4bb, 1.4 to 1.9 times the 2.5x open's pot share; the
  default reads 21% of them as all in, median), every small blind open (3 to 4bb against 3x),
  96% of 3-bets (3x a 3 to 4bb open, 1.02 to 1.09 times the 3x size; default all-in share 3%),
  every 4-bet (3x the 3-bet, about 31bb, 1.6 times the 2.25x size; default 26%), and multiway
  bets of 0.5 to 0.9 pot (against 0.5 on the flop, 0.66 later; default 8 to 15%). Every such
  raise is 1.0 to 2.0 times the menu's largest other raise. The default would have read 11.2% of
  all raises as all in; N reads none of them so.
- **Committing raises above the largest other raise: 9 (0.07%)**, all after the flop (seven
  multiway bets, a river raise heads-up). `near-all-in` changes these and nothing else.
- N does not touch: real all-ins (3.3%), raises at all-in-only levels (2.9%: the 5-bet level,
  and the 5-bet level that six-lean's limp shift reaches after a limp, raise and re-raise),
  raises after a preflop all-in read (0.25%).

The raises at all-in-only levels are N's remaining misreads, and they cause nearly all of its
remaining off-tree decisions ("after a raise read as all in" in the free check). 284 of 389
commit the raiser (5-bets to about 95bb, median 12.4bb behind into a pot near 180bb): the
off-tree spots after them are calls of the last chips, where checking or calling is right. The
other 105 are almost all the limp shift's (104 raises after a limp read as the open reach the
5-bet level with about 70bb behind): a limp problem (`LIMPS.md`, `LIMP_APPROX.md`), not N's.

## L: the last decision point's strategy off the tree

**Mechanism.** Where the abstract game can't follow the hand, the bot plays the stored strategy
of the last decision point where it acted on the tree, for its bucket on that point's street,
each action carried over by kind (a raise as the same share of the real pot). Without L it
checks or calls.

**Evidence.**

- Screen on Mark 3 (`screen/README.md`): tables -1.25 ± 0.31, LBR6-wide-T wins 14.6 ± 1.4
  bb/100 more; beside N it still costs (NL +20.37 against N's +21.79; De -8.9 against -13.4).
- Free check (lab file): with N, L costs 1.77 ± 1.39 on the tables, most where it fires most
  (maniacs: NL +76.67 against N's +89.50).
- Why it loses: the strategy it replays was computed for another situation (a preflop range
  facing an open, replayed on the turn facing a raise), and a raise carried as a pot share
  becomes a bet the bot never trained for. LBR exploits exactly that: actions uncorrelated with
  the current spot.

**The idea worth keeping**: earlier decision points carry information about the hand, but as
beliefs (each player's range up to the point the tree was lost), not as a strategy. That idea is
already on the roadmap in a sound form:

- search6 (S1b.0 candidate (b), Mark 4): heads-up rounds after the flop are searched from the
  real state, with off-tree actions added and re-solved and the ranges from Mark 3's reading.
- pfsearch (`OFF_MENU.md` part c): preflop search in pots of two, Pluribus's first-round rule.
- Libratus's nested subgame solving re-solves after an off-tree action with the ranges reached
  before it (Brown and Sandholm, "Safe and Nested Subgame Solving for Imperfect-Information
  Games", NeurIPS 2017); Pluribus searches on every later round and on the first round when the
  bet is off every blueprint size (supplement, about pages 15 to 16, unverified). Neither replays
  an earlier node's strategy.

**A cheaper stop-gap, assessed and not proposed**: off the tree, fold or call by the hand's
equity against the ranges read at the last on-tree point (the reader already computes them for
search6), instead of always checking or calling.

- Domain: with N, 0.1% to 5.1% of decisions, by the count mostly the last chips of committed
  pots (where calling is right). Facing a bet off the tree, the free check's NL saw at most 47
  decisions in 1,200 hands (maniacs; lags 20, mixed 16, nits 1, the rest none). After Mark 4, heads-up postflop spots are searched, so
  only multiway and preflop spots in pots of three or more remain.
- Expected gain: 0 to +1 bb/100 pooled over the training tables (an upper bound: about one
  non-committed off-tree decision per 100 hands at maniacs, fewer elsewhere, each worth a few
  big blinds at most), nothing in BR6 or the arena. Among the free check's largest
  contributions with N (the NL arm), one off-tree category appears, at +0.0 bb/100.
- Effort and cost: one to two days, $0. Downsides: a new hand-built rule to keep, which no gate
  checks for exploitability unless LBR6 reaches those spots; it folds where the abstraction
  error, not the hand, made the spot.
- Verdict: not worth building now. Revisit only if Mark 4's census shows decisions off the tree
  outside committed pots above about 2% at the tables.

## P: purification, thresholding and noise-targeted variants

**Mechanism.** Purification plays the most likely action at every information set
(`blueprint post-process --how purify`); thresholding (`--how threshold:T`, already built) drops
actions under T and renormalizes. The hope (`IDEAS.md` A5) is that low-probability actions are
partly sampling noise from rarely reached sets.

**Evidence.**

- Screen on Mark 3: tables -0.41 ± 0.76 (95% lower bounds under -2 bb/100 at five tables),
  LBR6-wide-T De -11.0 ± 2.4 (it wins less against P), arena +2.49 ± 0.25 against five copies of
  Mark 3 only.
- BR6 at R0's scale (`runs/s1b/br6_mark3/`): Mark 3 about +5, purified about +259, difference
  +254.04 ± 1.23 (z +206).
- The lab P check (`runs/s1b/p_lab/results/README.md`, PR #191, the 64M lab file, $0): BR6
  +348.24 ± 2.53 (B +3.84, P +352.08). LBR6 fcpa6 wins more against P: R(P) -30.29 ± 1.32, and
  with N -33.68 ± 1.33. LBR6-wide-T: R(P) -4.46 ± 5.58, with N -26.31 ± 6.18. Tables (60,000
  hands a table): P against B +0.65 ± 0.68, NP against N +1.09 ± 0.74, made of losses at the
  tight tables (nits -5.67 ± 0.74, tags -4.82 ± 0.97) and wins at the loose ones (stations
  +7.60 ± 3.02, maniacs +9.38 ± 2.26). Arena +3.48 ± 0.41. The rehearsal of the amendment's
  first stage reads DROP (K1, K3 and K4 fail).
- So the screen's one robustness gain for P (LBR6-wide-T De -11.0 ± 2.4 on Mark 3) doesn't hold
  at lab scale, and P's table figure is a shift of style (worse against tight play, better
  against loose), not removed noise.
- Not noise: purification changed 94,107,380 of 144,732,879 of Mark 3's information sets, mean
  moved 0.197; on the lab file 7,973,859 of 11,801,411, mean 0.230, about the same on every
  street (`runs/s1b/p_lab/results/post.out`). Mixing that large and that uniform is the strategy
  itself, not a tail of rare noisy actions.

**Literature.** Ganzfried, Sandholm and Waugh, "Strategy Purification and Thresholding:
Effective Non-Equilibrium Approaches for Playing Large Games", AAMAS 2012, pp. 871 to 878 (page
of Table 4 unverified): in limit hold'em, full-game exploitability of a coarse abstraction fell
with thresholding (463.6 mbb/h untouched; 326.1, 318.5, 335.0 at thresholds 0.05, 0.15, 0.25;
349.9 purified), but for the finer Hyperborean it rose with every step (235.2; 243.7, 258.5,
277.8; 437.2 purified). Their head-to-head gains (Table 3) came against other agents, and they
expected the benefit to shrink as abstractions improve. Libratus post-processed its blueprint
(-8 ± 15 to +18 ± 21 mbb/g against Baby Tartanian8, cited in `IDEAS.md` A5). Our figures match
the paper's finer abstraction, not its coarse one: the in-abstraction exploiter (BR6) wins far
more against P, and at lab scale so does the local, full-game-like one (LBR6). Only the Mark 3
screen's LBR6-wide-T reading went the other way.

**Variants considered.**

| Variant | Expected tables | Exploitability | Effort, cost | Verdict |
| --- | --- | --- | --- | --- |
| Threshold 5 to 15% (`threshold:T`, built) | About 0 (P, the extreme, measured -0.41 ± 0.76) | BR6 rises with any T that removes mass: K5 reads "credibly more exploitable" (x - 1.96 SE > 0) with SEs near 1 bb/100, so a rise of 2 or 3 bb/100 already fails; GSW's finer abstraction rose by 3.6% at T = 0.05 | Lab check $0, a container-hour or two | Not compelling: no expected gain, likely K5 fail |
| Noise-targeted: drop rare actions only at rarely reached or undertrained sets | Bounded by the reach of those sets, small by construction; under +0.5 bb/100 | BR6 rises less, but not zero | Needs reach or visit counts the `.bps` doesn't store; Mark 3's checkpoint sums could give them, which is a Mark 3-scale cloud job (not $0) plus new code | Not compelling, and not $0 |
| Purification by street or spot (preflop only, say) | Preflop is the best-sampled part: least noise to remove | Same BR6 problem where applied | Small | Not compelling |

**Overlap.** search6 re-solves heads-up spots after the flop (Mark 4), so post-processing the
blueprint there would change only search's inputs, which A5's own plan forbids (post-processing
is for play, not the search's model, `runs/phase8/CHECKS.md`, Check 2). What the blueprint still
plays after Mark 4 is preflop and multiway spots.

**Verdict: discard P**, thresholding included, with no lab experiment. A5's Check 2 (thresholds
5, 10 and 15% and purification on Mark 3, under $3, pre-registered on 1 Dec 2026, not launched)
stays as written; given P's BR6 result, every variant would most likely fail its exploiter
condition, so it is worth launching only if Kevin wants the thresholds measured for the record.

## Files

- `engine/crates/blueprint/src/table_play.rs`: `ReadRules::near_all_in`, `commits`,
  `NEAR_ALL_IN_BEHIND`; `engine/crates/blueprint/tests/read_rules.rs`: the tests above.
- `salvage/raise_sizes.py` and `salvage/raise_sizes.txt`: the count (standard library and
  `tools/simulate.py` only; `python docs/research/runs/phase8b/s1a/salvage/raise_sizes.py 2000`
  reproduces the output byte for byte).
- `docs/research/seeds.json`: `s1a-salvage-raise-sizes`, 1,301,801 to 1,301,820.
