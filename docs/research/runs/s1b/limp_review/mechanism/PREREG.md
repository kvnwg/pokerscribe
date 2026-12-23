# S1b limp review, items 2 and 3: pre-registration (19 Dec 2026)

Committed and pushed before any reading. A diagnostic, not a gate: nothing here promotes, stops or
changes an agent, B0, a gate or a rule. Everything runs in this cloud session's container (4
cores, 15 GB): **$0**. The held-out tables are never used.

## 1. Questions

- **Q2 (item 2).** L2 reaches fewer multiway flops than M (9.5% against 16.1%) and has a smaller
  LBR6-fcpa6 excess over S (+3.23 against +7.25 bb/100 in 3+ flops), but its loss per hand in
  those pots looks no smaller (about 2.3 against 1.8 bb a hand, LBR6 in the big blind). Does L2
  fix the vulnerability, or only avoid it? Separate, for S, M and L2: how often each situation is
  reached; the loss per hand there; the entering ranges and who is in; preflop against postflop
  errors; errors of the bet-size menu against the rest; and off-tree translation.
- **Q3 (item 3, first priority).** For every limp line, above all those a tree leaves out, and
  for each of S, M and L2: how often it happens against realistic players, what it costs per
  occurrence, what it costs at worst (a best response restricted to the line), and what it costs
  in total in bb/100. And: does the translation of each off-tree line keep pot, contributions,
  stacks, players and legal actions consistent with the real game?

## 2. What the tool tests showed (dry run, before this registration)

The tools were tested on three 300,000-iteration files trained on seed 1,316,199 (deleted after
the run; never read for any figure). The translation audit (I1) depends only on the trees and on
the public history (the mapping's draws hash it), not on the trained numbers, so its dry run
already showed the trees' behaviour. These facts motivated hypotheses H1 to H3; the reported
figures come from I1's run on the real files.

- S reads an unraised limped pot as an open with callers: on its tree, but with an abstract pot
  2.2 to 2.5 times the real one.
- M reads every catalogued unraised limp line exactly.
- L2 loses its tree in one unraised line, CO and the button limping and the small blind
  completing (the third limper), as F and L1 did.
- With no read rules, about 37% of the catalogued raised lines (isolation raises and re-raises)
  leave the tree at the flop, each because a raise was read as `six-lean`'s all-in. With the
  readings' rules (`never-all-in+near-all-in`, section 4) every catalogued raised line stays on
  the tree in all three: a raise that isn't all in is read as the menu's other raise. After the
  flop those rules do not help in multiway pots: the first bet's menu is half the pot (two thirds
  on the turn and river) and all in, so a pot-size bet is read as half the pot, and the only
  raise is all in, so every raise is read as all in.
- (Amended before any reading, 19 Dec 2026: the first registration stated the 37% without naming
  the read rules; the audit tool gained `--read` to run with the readings' rules.)

Hypotheses (each is read by a rule in section 6):

- **H1** (frequency, not loss): L2 does not lower the loss per hand in limped multiway pots; it
  lowers how often they happen.
- **H2** (menu): a large part of the limped multiway excess comes from LBR6's bets and raises that
  `six-lean`'s multiway menu reads as all in or as half the pot.
- **H3** (excluded lines): lines a tree leaves out cost little against the tuning tables but some
  cost a lot per occurrence against an exploiter that takes them (as F and L1's did).

## 3. Files

| File | Rule | Training seed |
| --- | --- | --- |
| S_3 | `six-lean`, small blind only (R+'s, Mark 3's) | 1,316,161 |
| M_3 | merged limps (Route L's) | 1,316,162 |
| L2_3 | `limited:co+btn+sb:2` | 1,316,163 |

The diagnosis's and the remedies' recipe: 6 players, 100bb, k10 (the K10 tables, sha256 flop
222620ba..., turn 3e4caf69..., river db7e6243...), index layout, no pruning, linear averaging
[437,500, 17,500,000], regret floor -3,100,000, compact scale 100, 4 threads; to 32M and then 64M
(`train.py`, `specs/`). Only the 64M files are read. They are new replicates of S_1/S_2, M_1/M_2
(diagnosis) and L2_1/L2_2 (remedies). Those six files are not in this container; their
aggregated reports in the repository (`by_line`, `by_players`, `by_position`) are re-read for Q2.

## 4. Instruments

All LBR6 readings are lbr6 at 6 players, 100bb unless said, all-in equity, `--by-line on`,
`--line-rows` with `--row-detail on` (LBR6's cards and the preflop moves), 4 threads. Y is the arm
read; "S" in a `--play` is S_3. Every blueprint is read with `read=never-all-in+near-all-in`, as
in the diagnosis and the remedies (whose reports item 2 pools with these), in every seat it
plays, the tables' (I9, I10) included. I1 and I2 use the same rules; I1 is also run with `none`
as a contrast, reported only.

| Id | What | Against | `--play` / settings | Deals, seed |
| --- | --- | --- | --- | --- |
| I1 | Translation audit: a catalogue of 255 preflop sequences, and every distinct preflop sequence in I3's and I6's rows, walked through each tree (`examples/translation_audit.rs`) | S_3, M_3, L2_3 | | 100bb; the catalogue also at 50 and 200bb |
| I2 | Entering ranges: fold, call (limp, complete, check) and raise chances of each of the 169 hands at 14 limp spots (`--ranges on`) | S_3, M_3, L2_3 | | |
| I3 | Standard LBR6-fcpa6 | each Y | S, fcpa6 | 100,000 on 1,316,168 |
| I4 | Postflop-only exploiter: LBR6 plays Y's own preflop | each Y | Y, fcpa6 (for S, I4 is I3) | 100,000 on 1,316,168 |
| I5 | Within-menu exploiters | each Y | S, `fca6` and `menu6` | first 50,000 of 1,316,168 |
| I6 | Forced lines (section 5) | each Y | `force:L:Y`, fcpa6 and play6 | first 30,000 of 1,316,168 (environments 20,000) |
| I7 | LBR6-wide-T, reported only | each Y | wide-t | 3,000 on 1,316,169 |
| I8 | Self-play preflop counts (`examples/preflop_lines.rs`) | each Y | | 50,000 on 1,316,170 |
| I9 | Tuning tables, paired: L2_3 against S_3 and M_3 against S_3, replayed 6 times, every hand tagged with S_3's preflop sequence (`tables.py paired`) | | | 12,006 hands a table, table i on 1,316,171 + i |
| I10 | Tuning-table counts: each arm, and B0, at each table, no pairing (`tables.py count`) | | | 2,004 hands a table; arms on 1,316,181 + i, B0 on 1,316,188 + i |
| I11 | Stack depths: LBR6-fcpa6 at 50 and 200bb | each Y | S, fcpa6, `--stack-bb` | first 30,000 of 1,316,180 |

Every LBR6 reading on 1,316,168 plays the same deals, so they pair deal by deal (a run of N deals
plays the first N deals of a longer run: `--first-deal`'s property, `tests/arena.rs`). The
forced and unforced runs differ only from the forced spot on: each decision draws its own
random number (`arena`'s `View::rng`), so a hand without the spot is the same hand in both, bit
for bit (checked in the dry run, and checked again on every pair below).

## 5. The lines (I6)

`force:L:Y` (`engine/crates/lbr6/src/force.rs`) is Y's strategy for LBR6's own seat, except that
at line L's spot it takes L's action with every hand. With fcpa6, LBR6 then plays its local best
response after the flop (the worst case); with play6, Y's own strategy (a deviator that otherwise
plays like the agent). A limper is a seat other than the small blind that called the big blind
before any raise.

| Id | L | The deviation | On the tree of |
| --- | --- | --- | --- |
| L01 | `limp-utg` | open-limp from UTG | M |
| L02 | `limp-hj` | open-limp from HJ | M |
| L03 | `limp-co` | open-limp from CO | M, L2 |
| L04 | `limp-btn` | open-limp from the button | M, L2 |
| L05 | `overlimp-1` | limp behind one limper | M; L2 at the button behind CO |
| L06 | `overlimp-2` | the third limper or later | M |
| L07 | `complete-1` | the small blind completes behind one limper | M, L2 |
| L08 | `complete-2` | the small blind completes behind two or more | M |
| L09 | `bbcheck` | the big blind checks behind limpers | M, L2 (S has no such pot) |
| L10 | `iso-4` | an isolation raise to 4bb | read as the menu's raise that isn't all in by every tree |
| L11 | `iso-8` | an isolation raise to 8bb | as L10 |
| L12 | `limp-utg+call` | UTG limps, then calls a raise | M |
| L13 | `limp-utg+raise-3` | UTG limp-reraises to 3 times | M (the size is mapped) |
| L14 | `limp-co+call` | CO limps, then calls a raise | M, L2 |
| L15 | `limp-co+raise-3` | CO limp-reraises to 3 times | M, L2 (mapped) |

S never limps outside the small blind and L2 never from UTG or HJ, so lines L05 to L11 need a
limper Y does not make. Two environments supply them: **U**, the five opponents
`force:limp-utg:Y` (whoever sits UTG limps), with lines L05, L07, L09, L10 and its own base; and
**UH**, `force:limp-utg:force:overlimp-1:Y` (UTG limps and the next seat limps behind), with
L06, L08, L09, L10 and its own base. In the plain environment a line is run for an arm only if
Y's own play can reach its spot (S: L01 to L04 and L12 to L15; L2: all but L06; M: all).

## 6. Figures and rules

Units: bb/100 over all of LBR6's hands, the SE over deals (per-deal chips a hand, as the
diagnosis's `analyze.py`), all-in equity; A6 beside where it helps.

**Item 2.**

- X(Y, cell) = I3(Y) - I3(S) in a cell (line, players at the flop, LBR6's position), as the
  diagnosis's De. In unraised limped cells S has no hands, so X = f c: f the share of hands in
  the cell, c the mean bb a hand there.
- **Frequency against loss.** X(M) - X(L2) in `limped` with 3+ at the flop, overall and in the big
  blind, is split at the midpoint: frequency (f_M - f_L2)(c_M + c_L2)/2, loss (c_M - c_L2)(f_M +
  f_L2)/2. The swaps f_L2 c_M and f_M c_L2 are reported. c is also pooled over the three seeds
  (seeds 1 and 2 from the repository's reports, seed 3 from I3's rows; the mean of the files,
  the SE of the mean from the files' SEs).
- **Rule H1.** H1 holds if c_L2 - c_M in `limped` 3+ in the big blind is not below 0 at z <= -2.5
  (pooled) and the frequency part is more than half of X(M) - X(L2). L2 "fixes" if c_L2 is below
  c_M at z <= -2.5 and no line L2 leaves out is material (below).
- **Preflop against postflop.** X_post(Y) = I4(Y) - I3(S) (Y's preflop, LBR postflop). Share
  kept: X_post / X in `limped` and in the total. At least 2/3: "mostly postflop errors in Y's own
  limped pots"; at most 1/3: "mostly needs the exploiter's preflop deviation"; else mixed.
- **Menu (H2).** X under `fca6` and under `menu6` (I5) against X under fcpa6 on the same 50,000
  deals, in `limped` 3+. H2 holds if the `menu6` excess is at most 1/3 of fcpa6's; it fails if at
  least 2/3. `menu6` is exactly `six-lean`'s multiway menu (first bets of half or two thirds of
  the pot, raises all in only); in pots of two it is off that menu, so only 3+ cells are read.
- **Translation.** Each of I3's hands is classed by how its tree reads its preflop sequence (I1 on
  the rows' sequences): exact; on the tree with a limp read as a raise; on the tree with a raise
  resized; off the tree at the flop. X by class.
- **Entering ranges and who is in**: I2's chances by spot; from I3's rows, the limpers' seats and
  number in `limped` 3+ hands.
- **Card abstraction** is not separated at $0 here (no finer lab file); stated as a limit, with
  the diagnosis's lab-against-full-scale comparison.

**Item 3.**

- **Spot hands** of a forced run: hands whose base row's preflop sequence reaches L's spot at
  LBR6's first decision (the first step's spot for a two-step line). The rows of every other hand
  must equal the base's exactly; any difference stops the analysis of that line until explained.
- G_P(L, Y) = forced minus base over all hands, bb/100 (P is fcpa6 or play6); f = spot hands over
  all hands; c_P = G_P / f in bb a spot hand.
- **Worst case** W(L, Y), fcpa6: the 169 hand classes whose mean gain is above 0 on the even deals
  are scored on the odd deals, and the reverse; W is the mean of the two held-out halves, in
  bb/100 over all hands, and W / f per spot hand. A lower bound on a best response restricted to
  the line (LBR's postflop, chosen by hand class, cross-fitted).
- **Realized**: φ(L) = how often an opponent takes L, per 100 of the agent's hands (I10, the
  seven tables pooled and by table; B0 from its own decisions in I10; wide-T from its own hands in
  I7). The agent's loss per occurrence is c / 5 (the deviator's gain is paid by five Y seats; one
  seat's share is a fifth on average over positions). Realized cost = φ × c_play6 / 5 bb/100;
  with a best-responding taker, φ × (W / f) / 5. The deviator here takes L with every hand,
  while bots take it with their own ranges: an approximation, stated.
- **Rules (H3).** A line is **material** for Y if W(L, Y) >= 1.0 bb/100 at z >= 2.5, or its
  realized cost at the pooled tables is >= 0.5 bb/100. It is **catastrophic per occurrence** if W
  / f >= 20 bb a spot hand. H3 holds if some line a tree leaves out is catastrophic per
  occurrence and none is material at the tables.
- **The translation audit.** For every catalogued and observed sequence and every tree: on the
  tree at the flop or not; the same players; the same seat to act; abstract and real pot, each
  seat's contribution and stack; the menu turned into real actions. A walk that contradicts the
  documented reading (`engine/crates/blueprint/src/table_play.rs`, module notes) is a plain bug:
  it is fixed with a regression test, the affected readings are run again, and both are recorded.
  A documented reading that loses the tree is a finding, not changed here (play-time remedies are
  item 5's).
- I11: X(Y) at 50 and 200bb by line, against X at 100bb on the same deals' first 30,000 (I3).

## 7. Seeds

`s1b-limp-review-mechanism`, 1,316,161 to 1,316,200 (`docs/research/seeds.json`): training
1,316,161 to 1,316,163; 1,316,164 to 1,316,166 held for second replicates; 1,316,167 held; I3 to
I6 1,316,168; I7 1,316,169; I8 1,316,170; I9 1,316,171 to 1,316,177; I11 1,316,180; I10's arms
1,316,181 to 1,316,187 and B0 1,316,188 to 1,316,194; dry runs 1,316,199 and 1,316,200 (never
read). The rest held for reruns.

## 8. Order, limits and what is not done

- Order: I1 and I2; I6 (item 3 first) with its bases; I3, I4, I5; I10, I9; I7, I11, I8. A
  restart resumes at the first step without its report.
- One training an arm here; seeds 1 and 2 enter item 2 through the repository's reports only.
  The second replicates are trained only if every reading above is done by 21 Dec 12:00 UTC;
  that is decided by the clock, not by any result.
- Lab scale (k10, 64M) only. The crossover shows limps gain strength only after 256M; the
  exploitability figures here may not carry to full scale.
- No new gate, rule, B0 or LBR6 gate changes; fca6, menu6, play6 and force are diagnostics.

## 9. Addition, 22 Dec 2026: which part of the menu carries the edge (`potbet6`)

Committed and pushed before any `potbet6` hand is played. Asked for by the manager session after an
outside review: `menu6` takes two things from fcpa6 at once, the pot-size **first bet** (half or two
thirds of the pot instead) and the pot-size **raise** (all in only instead), while the remedies
screen's B2 trains only a pot-size raise. A diagnostic like the rest: H1 to H3, their verdicts and
every reading above stand as registered.

**What is already known.** Replicate 3's I3 and I5 were read on 20 Dec (`limped` 3+, first 50,000
deals, over S: L2 fcpa6 +2.72, `menu6` +0.80; M +7.53, +3.13). Replicate 4's I3 and I5 haven't been
run. `potbet6` hasn't been played on either.

**Setting.** `potbet6` (`engine/crates/lbr6/src/config.rs`): the given strategy before the flop, as
fcpa6 and `menu6`; on every later street a first bet of one pot or all in, and a raise only all in.
Its first bets are fcpa6's and its raises are `menu6`'s (unit test
`potbet6_has_fcpa6s_first_bets_and_menu6s_raises`).

**Reading I5b.** As I5: each Y, `--play` S, the first 50,000 deals of 1,316,168, by line, for
replicate 3 and for replicate 4 (each with its own S). Its binary is built apart, so that replicate
4's other readings keep the one they started with; on the dry seed 1,316,199 the two binaries must
give the same rows for fcpa6 and `menu6` before `potbet6` is run.

**Figures** (`menu_split.py`), in `limped` 3+ and in all pots of 3+, for M and L2, raw (against Y)
and over S (against Y minus against S of the same replicate), paired deal by deal, all-in equity:

- first bet = `potbet6` - `menu6`: what the pot-size first bet is worth, with all-in raises only;
- raise = fcpa6 - `potbet6`: what the pot-size raise is worth, with the pot-size first bet there;
- their sum, fcpa6 - `menu6`, and each one's share of it;
- for every setting side by side: hands reached per 100 dealt to LBR6, loss a reached hand (bb) and
  the contribution in bb per 100 starting hands (their product).

All settings play the same preflop strategy, so every hand has the same line and number of players
in all of them; the script checks that and stops if not. Replicates are reported apart and pooled
as the mean of the two per deal (they share the deals, so the SE is over deals of that mean; it
doesn't cover the spread between training seeds).

**Reading rule**, pooled, over S, in `limped` 3+, for each of M and L2: the part "carries the edge"
if its share of the sum is at least 2/3; otherwise "both". A part with z below 2.5 is called not
shown, whatever its share.

**Limits known now.** The split is taken in one order: the fourth cell (`menu6`'s first bets with a
pot-size raise) isn't read, so an interaction between the two sizes goes to the raise. All of these
settings change the attacker's sizes only. They say which sizes hurt these blueprints, not what
adding a size to our own menu would repair; that takes a training run.
