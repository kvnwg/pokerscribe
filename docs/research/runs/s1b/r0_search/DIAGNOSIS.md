# Why Mark 3 loses to B0: a diagnosis from the judged run's hands (14 Dec 2026)

For the manager session, on its brief of 14 Dec 2026. $0: this container's 4 cores, no paid or
cloud run, nothing trained for play, nothing promoted or tuned. The evidence is the r0_search
judged run (`judged_results/`, `experiments.md` entry of 13 Dec 2026), unpacked into its own
directory and read with `python -I`; the results, the reader and `judged.json` are unchanged.
R+ is Mark 3 as the run played it (`blueprint:strategy-1024000000.bps?tables=k200&read=never-all-in+near-all-in&map=1`).
Scripts: `diagnosis/`. Figures are bb/100 over the table's 30,000 hands, with deck-clustered SEs
as `tools/s1b_r0s/read.py` computes them, unless a line says otherwise.

## In short

- **Method.** The judged run kept results, not actions, so R+'s actions were recovered: B0
  replays exactly (210,000 of 210,000 hands, all seven tables), and a search over R+'s menu at
  each decision keeps the lines that reproduce R+'s recorded result, its nine luck features and
  its own flags. Each hand's recorded figure goes to the first decision where R+ parts from B0.
  The parts add up to the reader's totals: stations -57.61 ± 4.65 to the cent, pooled
  -14.63 ± 1.12 (read.json -14.63 ± 1.13; the SEs differ in the rounding of the tables' own).
- **Q1, pooled (-14.6).** 88% of the loss starts **before the flop** (-12.87 ± 0.95): in pots a
  bot limped (-6.63 ± 0.48, stations and fish247), pots a bot raised (-3.67 ± 0.68, maniacs
  -18.8 of it) and pots folded to R+ (-2.56 ± 0.43, spread over the tables). After the flop R+ loses in one
  place only, weak-hand bets into four or more players (-2.87 ± 0.27, stations and fish247); the
  rest of its play after the flop is ahead of B0 (+1.10 ± 0.48). Ranked by kind: preflop folds
  where B0 plays on -5.68 ± 0.35 (negative at every table), smaller preflop raises -3.40 ± 0.41, the
  multiway weak-hand bets -2.87 ± 0.27, preflop calls where B0 raises -2.13 ± 0.44, preflop
  raises where B0 calls -1.83 ± 0.34, larger preflop raises -1.63 ± 0.25. R+ beats B0 at nits
  (+9.3) and tags (+6.7). Section 1b.
- **Q1, stations (-57.6).** Two thirds of the loss (-38.6 ± 3.9) is in pots a bot limped before
  R+ acted, which the tree reads as a 2.5bb open. Ranked by kind:
  1. bets and raises after the flop with weak hands and draws where B0 checks, **-18.7 ± 1.9**,
     and all of it in pots of **four or more players** (-18.6 ± 1.8; heads-up +0.1, three-way
     -0.2). R+ bets weak hands into three or more opponents as often as into one (15% of the
     spots against 23%), a fifth of the time all in (about 98bb into 5bb), and loses 11bb a bet;
     raised pots of four lose as much a bet as limped ones. A lab file of Mark 3's tree moves
     all in with a weak hand at these spots with probability 0.093 in pots of four or more at
     16M iterations and 0.052 at 64M, and never heads-up or three-way: what rarely visited
     information sets look like;
  2. preflop folds where B0 plays on, **-15.0 ± 1.2** (-12.1 after limps, -7.9 from the small
     blind);
  3. preflop raise sizes and raise-or-call choices against B0's: -6.9, -6.4, -5.3;
  4. preflop calls and raises where B0 folds, -4.9 (mostly against the bots' 3-4bb opens, read as
     2.5bb).

  Value bets too small or too rare cost only -3.5, and R+'s bigger value bets win +5.4. By
  street: preflop -40.1, flop -8.7, turn -5.2, river -3.6. By seat: big blind -23.5, small blind
  -15.3, the rest -2.6 to -7.3.
- **Q2, the all-ins.** 583 flagged all-ins in 210,000 hands; 331 are AKo, which misses the
  flag's top-5% cut by 0.004. They are **not a bug**. Every one is the all-in action of the node
  the tree read, with no chip-translation or read-rule fault, and each had positive probability
  in Mark 3.
  - Half come from the limp read, which moves R+ up a raise level: an all-in over limpers is a
    3-bet jam to the tree. These are the odd ones (98o, Q7s and T7s squeezing from the blinds),
    nearly all of stations' and fish247's.
  - The other half are the menu's all-in at the 3-bet, 4-bet and 5-bet levels, mostly AKo.

  Together they cost -2.06 ± 0.28 bb/100 pooled (-4.95 ± 1.07 at stations), and the all-ins
  with hands inside the top 5%, which aren't flagged, another -0.64 ± 0.19. The folded AA
  (lags) is a five-way 4-bet line that self-play rarely reaches: a property of training, -0.17.
  The lab file moves all in at these spots too (AKo 40% of the time at 16M, 31% at 64M) and
  doesn't reach the AA spot in 64M iterations. Mark 3's own frequencies at all these spots are one $0 Mac command away
  (section 2).
- **Q3, blueprint 2.** Section 3's table has each leak, the choice that reaches it and an
  estimate. Pooled, blueprint 2 has to gain before the flop: -12.9 of the -14.6 is there.
  - Raised pots before the flop (-3.67 pooled, maniacs -18.8) are design B's (#241) target: its
    3-bets of 1.1 and 2 pots and its 2x, 2.5x and 5x opens reach the small re-raises and the
    bots' 3-4bb opens read as 2.5bb. At most +3.7 pooled if they closed all of it, less in
    practice; the menu all-ins (at most +1.2 pooled) are inside it.
  - Limped pots before the flop (-6.63 pooled) stay with the limp read, which B keeps. C's
    limps were measured in the lab at +0 to +4 pooled at equal training, while more training of
    today's tree gained +3.3 ± 0.7 pooled in limped hands (+15.2 ± 4.0 at stations).
  - Weak-hand bets into four or more players (-2.87 pooled, -18.6 at stations) are the
    blueprint's to fix, not opponent modelling's: self-play trains the same all-in away heads-up
    and three-way. The cause is training coverage: these flops are rare in self-play, and in the
    lab four times the iterations (16M to 64M) halves the all-in there but doesn't remove it.
    None of A, B and C adds visits there by itself; B's postflop sharing keeps its extra preflop
    sizes from making it worse. More iterations, or a coarser key in pots of four or more, would
    add visits; the multiway all-in is a menu question for Kevin (safeguard 1). Ceiling +2.9
    pooled (+18.6 at stations); four times the training is worth roughly +0.7 of it, if Mark 3
    moves as the lab does.
  - Unopened pots (-2.56 pooled, spread over the tables) are opening and small-blind ranges unlike B0's,
    whose options were chosen on these tables: B's 2x open reaches the part where R+ opens
    larger (-0.92 ± 0.17); the rest is opponent modelling's.
  - The risk to plan for is coverage: rare lines, preflop and in pots of four or more, left
    near uniform. Bigger trees multiply them.

## How the hands were recovered

The shards keep each hand's results and luck features but not its actions, so R+'s play was
reconstructed, hand by hand, from what the run recorded. Everything in the run is deterministic
(`tools/compare.py`: duplicate deals, keyed bot randomness, keyed agent draws), so:

1. **B0 replays exactly.** B0 is the base of the b row (B0 against R+). Replaying it reproduced
   the recorded base result in 30,000 of 30,000 hands at each of the seven tables.
2. **R+'s lines are found by search, not by playing Mark 3.** Mark 3's 5.9 GB file is only in
   Kevin's bucket and on his Mac. Where R+'s result differs from B0's, a depth-first search tries
   every action on R+'s menu at each of its decisions (B0's own move first) and keeps the lines
   that reproduce R+'s recorded result and all nine of its recorded luck features. The menus come
   from a file with Mark 3's tree, read rules, translation seed and every probability equal
   (`mk_uniform`, a lab file whose strategy is set uniform), so the real-chip actions are the ones
   R+ could take.
3. **R+'s own flags prune the lines.** The t row (R+ against S) records R+'s preflop flags over
   every hand (120 a shard). A line whose flags don't fit its shard's counts is struck
   (`analyze.py`, `reconcile`): 753 lines struck at stations, 440 to 2,015 at the others. Four
   flags in 1,750 shards fit no line (one at maniacs, one at fish247, two at mixed), and each
   is the same case: R+ moved all in, B0 raised, everyone folded to both, so R+'s result and
   features equal B0's and the search reads the hand as B0's line. R+'s line there is unknown
   but costs nothing (the hand's figure is 0).
4. **Each hand's figure is the run's own**: the replayed-six-times, luck-adjusted difference
   R+ minus B0 the reader sums (`resampled`). It is put on the first decision where R+'s line
   parts from B0's; a hand with several surviving lines is split evenly between them. The parts
   add up to the run's total exactly: **R+ minus B0 at stations is -57.61 ± 4.65**, read.json's
   figure to the cent, and every table's total is read.json's.

What this attribution can and can't say:
- It says where R+'s hand first went another way than B0's and how much the whole hand cost,
  not which later decision cost it. A preflop fold costs exactly what the fold gave up; a flop
  bet carries the rest of the hand with it.
- Every differing hand at every table has at least one line. Half of them (3,780 of 7,425 at
  stations, 18,728 of 38,489 over the seven tables) have a single surviving line; the rest
  have two or more (1,934 five or more at stations), mostly differing in a bet size that everyone folded to,
  or check-then-bet against bet. The ambiguity mostly stays inside a class: of the hands a class
  touches, all its lines fall in it for 100% of the preflop folds, 78% of the smaller preflop
  raises and 72% of the weak-hand bets after the flop (`hands_unique` against `hands` in
  `results/stations.json`). A stricter pass on 13 of the 50 shards (`--check-replays`: each line's
  five replays recomputed where R+ has no later decision, and matched to the recorded replayed
  result) made 60 more hands single-line and moved no class of the action table below by more than
  0.16 bb/100 (the 13 shards' classes sum to -12.7; `results/replay_check.json`).
- Hand strength after the flop ("strong": top pair or better, "weak": a weaker pair, a draw or
  nothing) is the hand at the parting decision.

## 1. Where R+ loses its money at stations

R+ minus B0: **-57.61 ± 4.65**. Half of all hands (14,865 of 30,000), and two in three of the
hands where R+ and B0 differ (4,851 of 7,425), had a bot limp before R+ acted.

**By the pot before R+'s first decision:**

| Before R+ acted | R+ minus B0 | Share |
| --- | --- | --- |
| A bot limped (called the big blind), nobody raised | **-38.57 ± 3.88** | 67% |
| A bot raised | -11.96 ± 2.01 | 21% |
| Everyone folded to R+ | -7.08 ± 1.63 | 12% |

**By the street where R+ first parts from B0:**

| Street | R+ minus B0 | of which limped before R+ |
| --- | --- | --- |
| Before the flop | **-40.08 ± 3.40** | -27.15 ± 2.73 |
| Flop | -8.74 ± 2.04 | -3.97 ± 1.55 |
| Turn | -5.22 ± 1.43 | -4.32 ± 1.36 |
| River | -3.58 ± 0.76 | -3.14 ± 0.72 |

**By what R+ did instead of B0** (the brief's kinds; ranked):

| Rank | Leak | R+ minus B0 | In limped pots |
| --- | --- | --- | --- |
| 1 | After the flop, R+ bets or raises a weak hand or a draw where B0 checks or calls: bluffs and thin bets into calling stations | **-18.74 ± 1.85** | -15.48 ± 1.65 |
| 2 | Before the flop, R+ folds where B0 plays on (completes, limps behind, calls or raises) | **-15.04 ± 1.22** | -12.06 ± 1.00 |
| 3 | Before the flop, both raise and R+ raises smaller | -6.93 ± 1.52 | -4.70 ± 1.30 |
| 4 | Before the flop, R+ raises where B0 checks or calls | -6.38 ± 1.41 | -5.03 ± 1.11 |
| 5 | Before the flop, R+ checks or calls where B0 raises | -5.31 ± 1.53 | -4.28 ± 1.42 |
| 6 | Before the flop, R+ calls or raises where B0 folds | -4.90 ± 1.48 | -0.13 ± 0.76 (raised pots: -4.01 ± 1.12) |
| 7 | After the flop, R+ checks or calls a strong hand where B0 bets: value missed | -2.20 ± 0.96 | -0.08 ± 0.67 |
| 8 | Before the flop, both raise and R+ raises larger | -1.53 ± 0.71 | -0.94 ± 0.60 |
| 9 | After the flop, both bet and R+ bets smaller with a strong hand: value too small | -1.26 ± 0.62 | +0.67 ± 0.39 |
| 10 | After the flop, R+ calls or raises where B0 folds | -0.59 ± 0.20 | -0.54 ± 0.18 |
| | After the flop, R+ bets a strong hand where B0 checks or calls | +2.61 ± 1.38 | +1.67 ± 1.16 |
| | After the flop, both bet and R+ bets larger | +2.78 ± 0.88 | +2.25 ± 0.78 |

**Rank 1 is a leak of pots of four or more players.** Split by the players still in at R+'s
parting decision:

| Rank 1, players in | R+ minus B0 | Hands |
| --- | --- | ---: |
| Four or more | **-18.63 ± 1.77** | 580 |
| Three | -0.22 ± 0.38 | 520 |
| Two | +0.10 ± 0.32 | 475 |

How often R+ bets there can be counted, because B0's spots are known: each decision after the
flop with no bet to face where B0 checks a hand weaker than top pair, while R+ is still on B0's
line (`analyze.py`, `weak_bets`):

| Players in | Spots | R+ bets | R+ moves all in | R+ minus B0 in those hands | A bet |
| --- | ---: | ---: | ---: | --- | ---: |
| Two | 1,715 | 22.6% | 3.1% | +0.11 ± 0.32 | +0.08bb |
| Three | 3,332 | 13.9% | 2.0% | -0.18 ± 0.38 | -0.12bb |
| Four or more | 3,241 | 15.4% | 3.2% | **-18.55 ± 1.76** | **-11.13bb** |

- R+ bets a weak hand into three or more opponents about as often as into one or two. Sound
  multiway play bets these hands far less as players are added, because the bet has to get
  past every one of them; at stations, with three or more callers, it nearly never does.
- It is not the limp read. Over all of rank 1, a bet in a raised pot of four or more loses
  11.5bb, as in a limped one (11.1bb); in pots of three, limped or raised, between +0.2 and
  -0.6bb.
- After the flop, `six-lean` gives pots of three or more one size or all in (half the pot on the
  flop, two thirds on the turn and river, then all in only; `table.rs`). The all-in there is about
  98bb into a pot of about 5bb, and R+ took it at 3.2% of these spots, a fifth of its bets. For
  example (stations, hand 146), R+ in the big blind with Tc4c, fours on a board of 9 4 Q 6 Q,
  checked to on the river five ways, moves 99bb into 5bb and is called. Those all-ins cost
  -6.59 ± 1.04 (18.9bb each) and the smaller bets -11.96 ± 1.19 (9.1bb each, the rest of the
  hand included). Heads-up and three-way the same all-ins win (+0.8 and +1.5bb each): one or two
  stations fold to them, three or more don't.
- Four- and five-way flops are rare in self-play (they need an open and two cold calls or more),
  so their information sets get few visits. Section 2's lab stand-in (Mark 3's tree and
  schedule with 10 buckets, at 16M and 64M iterations) shows what that does here, at the spots
  of these bets (`bet_spots.py`: the 364 hands with a single line in the bets-where-B0-checks
  classes; `untrained.py`, the all-in being the menu's largest raise, about 97bb). The spots
  are ones where Mark 3 bet, but the probabilities are the lab file's own.

| Hand, players in | Spots | Lab's all-in probability, 100k / 16M / 64M | Its probability of Mark 3's bet, 16M / 64M | Played uniformly, 100k / 16M / 64M |
| --- | ---: | --- | --- | --- |
| Weak, two | 46 | 0.13 / 0.000 / 0.000 | 0.28 / 0.26 | 2% / 0% / 0% |
| Weak, three | 123 | 0.26 / 0.001 / 0.000 | 0.30 / 0.31 | 12% / 0% / 0% |
| **Weak, four or more** | 134 | 0.35 / **0.093 / 0.052** | 0.24 / 0.19 | 64% / 11% / 3% |
| Strong, two | 3 | 0.31 / 0.001 / 0.000 | 0.29 / 0.31 | 0% / 0% / 0% |
| Strong, three | 18 | 0.44 / 0.005 / 0.001 | 0.55 / 0.44 | 17% / 0% / 0% |
| Strong, four or more | 40 | 0.45 / 0.262 / 0.137 | 0.35 / 0.31 | 58% / 8% / 3% |

(Uniform play moves all in with probability 0.20 heads-up and 0.33 multiway.) Heads-up and
three-way, training takes the all-in at these spots to zero by 16M. In pots of four or more it
is still 0.093 at 16M and 0.052 at 64M with a weak hand (0.262 and 0.137 with a strong one),
falling with training but slowly, and the lab's probability of the weak-hand bets Mark 3 made
there falls too (0.24 to 0.19) while heads-up and three-way it holds. That is what rarely
visited information sets look like: the 64M file has about 1.25 times Mark 3's visits per
postflop information set on average, but its four-way sets are still on their way.

So, in the brief's terms:
- **Bluffing into calling stations** is the largest leak (-18.7), and nearly all of it is in
  pots of four or more players (most of them limped). R+ bets into one or two stations without
  losing.
- **Folding** before the flop is second (-15.0), four fifths of it after limps.
- **Calling** too much is small: -4.9 before the flop (mostly against raises) and -0.6 after.
- **Value bets too small or too rare** cost -3.5 together (ranks 7 and 9), and R+'s bets with
  strong hands where B0 checks and its bets larger than B0's win +5.4 back: value betting is
  not where R+ loses.

**By position:**

| Seat | R+ minus B0 | Limped before R+ | Its largest leak |
| --- | --- | --- | --- |
| BB | **-23.53 ± 2.96** | -16.80 ± 2.71 | After the flop, betting weak hands where B0 checks: -13.47 ± 1.53 |
| SB | **-15.34 ± 1.62** | -11.94 ± 1.32 | Folding before the flop where B0 completes or plays: -7.89 ± 0.76 |
| BTN | -7.32 ± 1.68 | -6.09 ± 1.48 | Folding before the flop: -3.70 ± 0.69 |
| UTG | -5.75 ± 1.31 | (first to act) | Betting weak hands after the flop: -2.32 ± 0.59 |
| CO | -3.07 ± 1.69 | -2.99 ± 1.40 | Folding before the flop: -2.12 ± 0.51 |
| HJ | -2.60 ± 1.34 | -0.75 ± 0.94 | |

**The ten most expensive parting spots** (street, the situation, B0's move against R+'s):

| Spot | R+ minus B0 | Hands (single line) |
| --- | --- | --- |
| Flop, no bet yet: B0 checks, R+ bets | -7.13 ± 1.52 | 1,087 (507) |
| Before the flop, facing limpers: B0 raises, R+ folds | -6.47 ± 0.85 | 360 (360) |
| Before the flop, facing limpers: B0 calls, R+ folds | -5.41 ± 0.50 | 1,156 (1,156) |
| Turn, no bet yet: B0 checks, R+ bets | -5.11 ± 1.30 | 951 (197) |
| Before the flop, facing limpers: both raise, R+ smaller | -4.70 ± 1.30 | 697 (536) |
| River, no bet yet: B0 checks, R+ bets | -3.75 ± 0.59 | 705 (93) |
| Before the flop, facing limpers: B0 raises, R+ calls | -3.22 ± 1.35 | 623 (495) |
| Before the flop, facing limpers (big blind): B0 checks, R+ raises | -2.94 ± 0.89 | 313 (96) |
| Before the flop, facing a raise: B0 calls, R+ folds | -2.30 ± 0.60 | 250 (250) |
| Before the flop, facing a raise: B0 folds, R+ moves all in | -2.04 ± 0.54 | 19 (19) |

**What the limped pots are, for R+.** Mark 3's tree has no limp except the small blind's, so the
read rule reads any other limp as the smallest open, 2.5bb (`TableBlueprint`, `table_play.rs`).
R+ then plays a raised pot that isn't there: the pot it reads is 2.2 to 2.4 times the real one,
the stack-to-pot ratio under half the real one, and the limpers' ranges those of open-raisers
(`phase8b/s1a/LIMP_APPROX.md`, section 2). The leaks above follow that reading:
- the small blind and the late seats fold hands against "an open and calls" that could see a
  flop for half a big blind or one (rank 2), and flat where B0 isolates (rank 5);
- every limper is "a caller", so R+, mostly the big blind, sees many flops four or five ways,
  where rank 1 sits (the big blind's -13.5). The misread itself isn't what costs there: per bet,
  raised pots of four lose as much as limped ones (above);
- isolation raises are sized as 3-bets of a 2.5bb open, translated back into a share of the real
  pot: about 3.7bb over one limper, smaller than B0's (rank 3).

The bots at stations open to 3.0 to 4.0bb (`tools/simulate.py`; all 5,312 first raises before
R+ acted), which the tree also reads as its 2.5bb open, so R+ defends against them with a range
meant for a cheaper price (rank 6, raised pots: -4.01 ± 1.12).

## 1b. Pooled over the seven tables

R+ minus B0 pooled: **-14.63 ± 1.12** (the mean of the tables, as the run pools them;
`pooled.py`, `results/pooled.json`). By table, split by where R+ first parts from B0:

| Table | R+ minus B0 | Before the flop | After the flop: weak-hand bets into four or more | After the flop: the rest |
| --- | --- | --- | --- | --- |
| stations | -57.61 ± 4.65 | -40.08 ± 3.40 | -18.63 ± 1.77 | +1.10 ± 2.15 |
| maniacs | -25.56 ± 3.86 | -23.91 ± 3.48 | -0.01 ± 0.04 | -1.64 ± 1.60 |
| fish247 | -16.36 ± 2.22 | -14.90 ± 1.79 | -1.98 ± 0.64 | +0.52 ± 0.95 |
| mixed | -10.83 ± 2.87 | -11.27 ± 2.59 | +0.09 ± 0.13 | +0.35 ± 1.25 |
| lags | -8.06 ± 2.53 | -9.08 ± 2.32 | -0.01 ± 0.08 | +1.03 ± 0.93 |
| tags | +6.73 ± 1.90 | +4.02 ± 1.76 | +0.23 ± 0.17 | +2.47 ± 0.65 |
| nits | +9.25 ± 1.52 | +5.15 ± 1.36 | +0.23 ± 0.22 | +3.87 ± 0.55 |
| **Pooled** | **-14.63 ± 1.12** | **-12.87 ± 0.95** | **-2.87 ± 0.27** | **+1.10 ± 0.48** |

Before the flop, by the pot R+ found:

| Before R+ acted | Pooled | stations | maniacs | fish247 | mixed | lags | tags | nits |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A bot limped | **-6.63 ± 0.48** | -27.15 | -0.99 | -12.28 | -3.76 | -1.35 | -0.36 | -0.52 |
| A bot raised | **-3.67 ± 0.68** | -10.62 | -18.83 | -2.50 | -4.06 | -3.67 | +7.38 | +6.58 |
| Folded to R+ | **-2.56 ± 0.43** | -2.31 | -4.10 | -0.13 | -3.45 | -4.06 | -2.99 | -0.91 |

Ranked by kind, pooled (the classes of section 1's action table):

| Rank | Leak | Pooled | Where |
| --- | --- | --- | --- |
| 1 | Before the flop, R+ folds where B0 plays on | **-5.68 ± 0.35** | negative at all seven: stations -15.0, fish247 -7.8, maniacs -7.6, mixed -4.7; -4.00 ± 0.30 of it with four or more players in |
| 2 | Before the flop, both raise and R+ raises smaller | **-3.40 ± 0.41** | maniacs -7.4, stations -6.9, lags -4.7 |
| 3 | After the flop, weak-hand bets into four or more players | **-2.87 ± 0.27** | stations -18.6, fish247 -2.0 |
| 4 | Before the flop, R+ checks or calls where B0 raises | -2.13 ± 0.44 | fish247 -6.8, stations -5.3, mostly in limped pots |
| 5 | Before the flop, R+ raises where B0 checks or calls | -1.83 ± 0.34 | stations -6.4, maniacs -3.3 |
| 6 | Before the flop, both raise and R+ raises larger | -1.63 ± 0.25 | negative at six of seven, maniacs -3.8 |
| 7 | After the flop, R+ checks or calls a weak hand where B0 bets | -0.93 ± 0.10 | every table, -0.2 to -1.5, nearly all heads-up |
| 8 | After the flop, R+ folds where B0 plays on | -0.82 ± 0.19 | maniacs -3.6 |
| 9 | After the flop, R+ checks or calls a strong hand where B0 bets (value missed) | -0.79 ± 0.22 | fish247 -2.5, stations -2.2 |
| 10 | After the flop, both bet and R+ bets smaller with a strong hand (value too small) | -0.37 ± 0.11 | stations -1.3 |
| | After the flop, weak-hand bets with one or two opponents | +2.59 ± 0.13 heads-up, +0.70 ± 0.10 three-way | heads-up, positive at every table |
| | Before the flop, R+ calls or raises where B0 folds | +1.81 ± 0.41 | nits +8.4, tags +7.0; stations -4.9, maniacs -3.2 |

- **Before the flop is where R+ loses**, at every table but nits and tags. Pooled, the limped
  pots are half of it (stations and fish247, whose bots limp), raised pots under a third
  (maniacs most), and pots folded to R+ a fifth, spread over every table.
- **Maniacs (-25.6) is raised pots before the flop** (-18.8): R+'s re-raises smaller than B0's
  (-6.9), R+ calling or raising where B0 folds (-4.6), folding where B0 plays on (-4.2),
  raising where B0 calls (-3.0), raising larger (-2.9), against +2.8 where R+ calls and B0
  raises. After the flop R+ folds where B0 plays on (-3.6). This is the case DESIGN.md (#241)
  makes for B's 3-bet sizes against maniacs.
- **Nits and tags (+9.3, +6.7) are where R+ wins**: it defends and re-raises against their
  raises where B0 folds (+3.5 and +3.9 in raised pots), and its weak-hand bets after the flop
  win (+4.9 and +3.7 heads-up).
- **Pots folded to R+ (-2.56)** are ranges and sizes unlike B0's: R+ folds hands B0 opens
  (-1.13 ± 0.17) and opens hands B0 folds (+1.93 ± 0.20); its small blind completes where B0
  raises (-1.05 ± 0.23) and raises where B0 completes (-0.82 ± 0.14); its opens are larger than
  B0's (-0.92 ± 0.17) or smaller (-0.58 ± 0.11). B0's options were chosen on these seven tables
  (`TUNING_TABLES`, `tools/simulate.py`), so some of this is B0 fitted to these bots.
- **After the flop, outside pots of four or more, R+ is ahead of B0** (+1.10 ± 0.48): its
  weak-hand bets with one or two opponents win (+2.59 ± 0.13 heads-up, +0.70 ± 0.10 three-way),
  more than its checks where B0 bets lose (-0.91 ± 0.10 heads-up). Stations' leak after the flop is the multiway one alone.
- **By seat** every seat loses: big blind -4.17 ± 0.57, small blind -2.95 ± 0.41, button
  -2.69 ± 0.48, UTG -2.26 ± 0.37, CO -1.32 ± 0.45, HJ -1.23 ± 0.39.

## 2. The preflop all-ins and the folded AA

**What the reader counted.** R+'s flags over every hand of the t row (R+ against S, 30,000 hands
a table; `compare.py`'s label: all in, 100bb deep, before the flop, with a hand outside the top
5%), and the one AA folded:

| Table | All-ins flagged | Placed on a hand | AKo | Next most | R+ minus B0 in those hands |
| --- | ---: | ---: | ---: | --- | --- |
| stations | 160 | 159 | 55 | AQo 11, KQs 6, KQo 4 | -4.95 ± 1.07 |
| maniacs | 171 | 164 | 94 | ATs 5, AQo 3, A4s 3 | -3.02 ± 0.99 |
| mixed | 63 | 59 | 47 | KQs 3, AQo 2 | -1.78 ± 0.61 |
| fish247 | 78 | 77 | 45 | AQo 3, 65s 2, ATo 2 | -1.59 ± 0.73 |
| tags | 36 | 36 | 31 | one each | -1.33 ± 0.49 |
| lags | 63 | 60 | 47 | 55 3, KQs 2, QTs 2 | -1.03 ± 0.61 |
| nits | 12 | 12 | 12 | | -0.69 ± 0.26 |
| **All** | **583** | **567** | **331** | | **-2.06 ± 0.28 pooled** |

"Placed" means the reconstruction found the hand and the line (`spots.py`: in each flagged t
shard, the hands of the flagged class whose surviving lines carry the flag, kept when their
number equals the count); 16 of 583 were left unplaced because a shard had more candidate hands
than flags. The last column is the run's own R+ minus B0 summed over the placed hands, per 100
hands of the table (pooled: the mean of the tables, as the run's -14.6). B0 never made the same
move in any of them.

**The flag is mostly AKo, and AKo just misses the flag's cut.** 331 of the 583 are AKo, whose
`preflop_percentile` is 0.054 against the label's 0.05. Moving all in with AKo over a 4-bet, or as
a 3-bet or 4-bet at 100bb on a menu whose only other raise there is 3x or 2.25x, is a normal
poker play, not by itself a sign of a broken strategy. The flags that are odd poker are the
weak hands (98o, Q7s, T7s, J9s, A9o and the like), and they come almost all from the first
mechanism below.

**How the tree read each spot.** Every placed all-in was replayed to R+'s decision and read by a
file with Mark 3's tree and read rules (`spots.py`, `allins.py`). Counting the raises on the
abstract line before R+'s decision against the real ones:

| R+'s all-in, as the tree read it | Really | Spots | Where |
| --- | --- | ---: | --- |
| A 3-bet | **An open over limpers** (the limps read as an open) | 164.8 | stations 99, fish247 53, mixed 8.5 |
| A 4-bet | **A 3-bet over an isolation raise** (limps read as the open, the raise as a 3-bet) | 75.3 | stations 33, maniacs 18, fish247 13.5 |
| A 5-bet, all-in the only raise on the menu | **A 4-bet**, after limps read as an open | 43.8 | maniacs 30, stations 4, mixed 4 |
| A 3-bet | A 3-bet | 86.2 | maniacs 21, lags 20.5, stations 13, tags 12, mixed 11 |
| A 4-bet | A 4-bet | 78.7 | maniacs 35, lags 14, mixed 11 |
| A 5-bet or later, all-in the only raise | The same | 117.7 | maniacs 57, lags 20.5, mixed 17, tags 17 |
| An open | An open | 0.5 | |

(Spots are hands, a hand with several surviving lines split between them.) So:
- **Half (284 of 567) come from the limp read.** A limp read as the 2.5bb open moves every later
  raise up a level: R+ over limpers is "facing an open", over an isolation raise "facing a
  3-bet". At those levels the menu's raises are 3x and all-in, or 2.25x and all-in, and R+ took
  the all-in. This is nearly all of stations (136 of 159) and fish247 (70 of 77), and it is where
  the weak hands are: from the blinds, 98o, Q7s and T7s moving 100bb into a pot of about 5bb
  after three or four limps, which the tree reads as an open and two or three calls (a squeeze
  spot). Cost: -0.90 ± 0.17 pooled, -3.44 ± 0.82 at stations.
- **The other half are on the tree as it is**: 3-bets and 4-bets of all in, and all-ins over a
  4-bet where the menu has no other raise, in real raised pots, mostly AKo, mostly at maniacs,
  lags, mixed and tags. Cost: -1.15 ± 0.22 pooled.

**Not a bug: every all-in is the node's own all-in.** Three things could have made a real all-in
out of something else, and none did:
- *The chip translation.* A menu raise is turned into the same share of the real pot and clamped
  to the stack (`real_actions`, `table_play.rs`), so a smaller menu raise could land on the
  all-in. Reading every spot with the uniform file shows the all-in carrying exactly one menu
  action's share in all 606 spot-lines (no smaller raise merged into it).
- *The read rules.* `never-all-in` and `near-all-in` change only how an opponent's raise near a
  whole stack is read; the opponents' raises before these all-ins were 2.5 to 36bb, nowhere near
  100bb. (They also don't make R+'s own move: R+ calling a bot's all-in is not flagged.)
- *The abstract node.* The replay reaches the node the run's file would: the node recorded by
  the search and the one the reread reaches agree in 606 of 606.

The agent draws its move from Mark 3's stored probabilities (`map=1`, keyed draws), so each
flagged all-in had a positive probability in Mark 3 at that node, for that hand. How large a
probability is the one thing this container can't say: Mark 3's file is only in Kevin's bucket
and on his Mac.

**Mark 3's own frequencies, $0 on Kevin's Mac.** `results/spots.json` holds every placed spot.
On the Mac, `spots.py --from` replays each spot and reads Mark 3 there (no reconstruction; a
minute or two; Mark 3 is mapped, 0.8 GB of play memory as in `MAC_LIMPS.md`):

```
python -I docs/research/runs/s1b/r0_search/diagnosis/spots.py \
    docs/research/runs/s1b/r0_search/diagnosis/results/spots.json - - mark3_spots.json --from \
    --strategy 'blueprint:<strategy-1024000000.bps>?tables=<k200 tables>&read=never-all-in+near-all-in&map=1'
python -I docs/research/runs/s1b/r0_search/diagnosis/allins.py \
    docs/research/runs/s1b/r0_search/diagnosis/results/spots.json mark3_spots.json
python -I docs/research/runs/s1b/r0_search/diagnosis/spots.py \
    docs/research/runs/s1b/r0_search/diagnosis/results/bet_spots.json - - mark3_bets.json --from \
    --strategy 'blueprint:<strategy-1024000000.bps>?tables=<k200 tables>&read=never-all-in+near-all-in&map=1'
python -I docs/research/runs/s1b/r0_search/diagnosis/untrained.py \
    docs/research/runs/s1b/r0_search/diagnosis/results/bet_spots.json \
    docs/research/runs/s1b/r0_search/diagnosis/results/bets_uniform.json mark3_bets.json
```

It gives Mark 3's probability of the all-in at each spot (and of the fold at the AA spot), checks
every node against the recorded one, and, since a line Mark 3 gives probability 0 can't be its
line, also removes the remaining line ambiguity. The second pair does the same for section 1's
bets after the flop at stations (`bet_spots.py`: the single-line hands, up to 200 a group, by
hand strength and players in): Mark 3's probability of the bet it made, and how many of those
spots it plays exactly as the uniform file does. The alternative in the cloud (copy Mark 3 to a
small VM and run the same) would cost under $1, but the Mac does it for nothing.

**The lab stand-in.** Mark 3's numbers need the Mac, but a lab file can show how training treats
these spots. `lab_spec.json` is Mark 3's game, menu, read rules and training schedule on the k10
tables (10 buckets after the flop, the 169 classes before it), trained here to 16M iterations
(17 minutes on 4 threads; 8.5M information sets visited) and on to 64M (112 minutes more, the
cores shared with the reconstructions; 11.5M). At 16M it has about a third of Mark 3's visits
per postflop information set (16M over 10 buckets against 1,024M over 200) and a 64th per
preflop one; at 64M about 1.25 times and a 16th. So it is a guide to which spots training
reaches and which way it moves them, not to Mark 3's frequencies. Read at the same 606
spot-lines (`untrained.py`; "uniform": exactly the uniform file's probabilities, an information
set training never moved):

| Spots | Spot-lines | All-in probability, 100k / 16M / 64M | Played uniformly, 100k / 16M / 64M |
| --- | ---: | --- | --- |
| AKo, every level | 345 | 0.42 / 0.40 / 0.31 | 17% / 0.3% / 0.3% |
| Other hands, read as a 3-bet | 91 | 0.28 / 0.25 / 0.18 | 53% / 2% / 2% |
| Other hands, read as a 4-bet | 69 | 0.26 / 0.26 / 0.20 | 80% / 17% / 13% |
| Other hands, read as a 5-bet or later | 100 | 0.34 / 0.36 / 0.33 | 83% / 29% / 14% |
| The folded AA (the fold's probability) | 1 | 0.33 / 0.33 / 0.33 | uniform at all three |

- AKo's all-ins are what training makes of these spots: the lab moves all in there 40% of the
  time at 16M and 31% at 64M, at spots it has trained.
- The weak hands' squeezes over limpers (read as 3-bets) are trained too, and the lab moves all
  in with them a quarter of the time at 16M and a sixth at 64M: falling with training, not gone.
  Where Mark 3 stands, its numbers would show.
- Deeper (read as 4-bets and 5-bets), a fifth to a third of the weak hands' spots are still
  untouched at 16M, an eighth at 64M.
- The AA spot isn't reached in 64M iterations: the lab plays it uniformly, folding a third of the
  time. Mark 3 has 16 times the 64M file's preflop visits and may have reached it. Its fold, a
  keyed draw, says only that the fold had a positive probability.

**The folded AA (lags, hand 5,399).** R+ on the button with AhAc:

| | Real | As the tree read it |
| --- | --- | --- |
| UTG | raises to 3.11bb | opens to 2.5 |
| HJ, CO | call | call, call |
| BTN (R+) | raises to 9.17bb | 3-bets to 7.5 |
| SB | calls | calls |
| BB | folds | folds |
| UTG | raises to 27.51bb | 4-bets to 16.88 |
| HJ, CO | fold | fold |
| BTN (R+), facing 18.34 into 53.07 | **folds AA** | menu: fold, call, all-in |

No limp was misread and every size is near the menu's; the spot is on the tree. What is unusual
is the line: an open, two cold calls, a 3-bet, a cold call of the 3-bet from the small blind and
a 4-bet from the opener, a five-way 4-bet pot that self-play reaches rarely. Folding AA there is
not a play any trained strategy makes often; it is what an information set looks like when
training has visited it little or not at all (one with no strategy sums plays its current
regret-matching strategy, and one never reached plays uniformly, a third each here; README of
`blueprint`, "The strategy file"). It cost this hand -52.5bb (the run's replayed, luck-adjusted
figure), -0.17 at lags. It is one hand in 210,000: a symptom, not a leak by its size. Mark 3's
fold probability there comes out of the same Mac command.

**So, the answer to question 2**:
- The all-ins are Mark 3's own strategy at the nodes it read, not a translation or read-rule bug:
  no fix or regression test is called for, and no separate PR is opened.
- Half of them are a consequence of the limp read (an abstraction property: the tree has no limps,
  so a limp moves the spot one raise level up), and those are the odd ones (weak hands from the
  blinds).
- The other half are the menu's all-in at the 3-bet, 4-bet and 5-bet levels, mostly AKo, at 100bb
  where the menu's other raise is 3x or 2.25x or nothing (a property of the abstraction, possibly
  of training; Mark 3's frequencies settle how much).
- The folded AA is a rarely trained line (a property of training).
- Together they cost **-2.06 ± 0.28 bb/100 pooled**, -4.95 ± 1.07 at stations: real, but a
  small part of -14.6 pooled and of -57.6 at stations.

## 3. What this says for blueprint 2

The designs are those of #241 (`s1b/DESIGN.md` on its branch): A (re-raises on today's exact
tree), B (recommended there: opens 2x, 2.5x, 5x; 3-bets of the min, 3x, 1.1 and 2 pots; 4-bets
of the min, 2.25x and 1.1 pots; all-in at every level; postflop shared by stack-to-pot band;
only the small blind limps) and C (B with limps for every seat and a multiway flop raise). Each
leak, with the choice that would reach it and what the evidence says it is worth (the first five
rows add up to R+ minus B0; the all-ins sit inside the first three):

| Leak (where R+ first parts from B0) | Stations | Pooled | What reaches it | Estimate for blueprint 2 | Evidence |
| --- | --- | --- | --- | --- | --- |
| Before the flop, limped pots | -27.15 ± 2.73 | **-6.63 ± 0.48** | Training, on any tree; C's limps. Not A or B: they keep the limp read | C: +0 to +4 pooled at equal training. Training 2.8 times longer: +3.3 ± 0.7 pooled in limped hands (+15.2 ± 4.0 at stations) | Point 1; `LIMP_APPROX.md` |
| Before the flop, raised pots | -10.62 ± 1.81 | **-3.67 ± 0.68** (maniacs -18.8) | B's opens and 3-bet sizes; A's re-raises in part | At most +3.7 pooled; less, since part is B0 folding well | Point 3; DESIGN.md's maniacs case |
| Before the flop, pots folded to R+ | -2.31 ± 0.88 | **-2.56 ± 0.43** | B's 2x open, for R+'s larger opens; the ranges are opponent modelling's | At most +0.9 pooled | Point 4 |
| After the flop, weak-hand bets into four or more players | -18.63 ± 1.77 | **-2.87 ± 0.27** | Training in pots of four or more (iterations, a coarser key there); the multiway all-in (a menu trade-off, Kevin's) | Ceiling +2.9 pooled, +18.6 at stations; four times the training, roughly +0.7 pooled (+4 to +5 at stations) | Point 2; section 1 |
| After the flop, everything else | +1.10 ± 2.15 | +1.10 ± 0.48 | Nothing to close | | Section 1b |
| The flagged preflop all-ins (inside the first three rows) | -4.95 ± 1.07 | -2.06 ± 0.28, and -0.64 ± 0.19 with top-5% hands | The limp-read half with the first row; the menu half with B's big re-raises | At most +1.2 pooled for the menu half | Point 5; section 2 |
| Rarely trained lines (the AA fold) | | -0.02 (-0.17 at lags) | Nothing in the designs; coverage measured in the lab | Small in bb/100; a quality risk | Point 6 |

**1. Limped pots are the largest leak before the flop, and only training, limps on the tree (C)
or a better limp read reach them.** At stations they carry -38.6 ± 3.9 of -57.6; pooled
-8.52 ± 0.64 of -14.6, -6.63 ± 0.48 of it before the flop (stations -27.2, fish247 -12.3, mixed
-3.8, the others under 1.4). Design B keeps today's read (a limp is the 2.5bb open), so B leaves
the limped-pot preflop leaks where they are: the folds of cheap hands (-12.1 ± 1.0 at stations,
-3.03 ± 0.18 pooled), flatting where B0 isolates (-4.3 ± 1.4, -1.88 ± 0.26 pooled), the
isolation sizes (-4.7 ± 1.3, -1.07 ± 0.23 pooled), half of the flagged all-ins
(-0.90 ± 0.17 pooled). (The bets after the flop in limped pots are point 2's: they cost as much
a bet in raised pots of four.) But the lab has measured what a limp tree buys, and it is small
at equal training (`phase8b/s1a/LIMP_APPROX.md`):
- the merged limp tree against S's tree at equal iterations, in limped hands: stations
  +3.10 ± 4.39, pooled -0.16 ± 0.84 (P2); the ceiling at lab scale +4.4 pooled (rule 4);
- S's own tree trained 2.8 times longer, in limped hands: stations **+15.19 ± 4.03**, pooled
  +3.28 ± 0.71; Mark 3 over the lab's S64 at stations +12.43 ± 10.44 (Kevin's Mac).

So what moves the limped-pot loss is training, on either tree, more than the tree. That fits
what the limp read does to R+ here: it sends R+ into lines self-play rarely reaches (an open
with two or three cold calls, a squeeze, a cold call of a 3-bet), where the strategy is least
trained (the folded AA and the deep all-ins of section 2 are the visible cases; the lab
stand-in still plays an eighth of the weak hands' 4-bet and 5-bet spots uniformly at 64M, a
fifth to a third at 16M, and hasn't reached the AA spot). Estimate for blueprint 2: C's limps, +0 to +4
pooled at equal training (the lab's ceiling), most of it at stations and fish247; whatever C
adds, its 8.2M preflop decision points sit mostly on rare limp-raise lines, the same
undertraining in a bigger tree (DESIGN.md's own caveat). The rest of the limped-pot loss to B0
is B0 exploiting these bots (isolating bigger, limping behind cheaply, checking weak hands
down): the lab's cross-fitted best first decision against limps gains +8.84 ± 0.91 pooled
(+43.8 at fish247), and that is opponent modelling (L3), not an abstraction choice.

**2. Weak-hand bets in pots of four or more players are the largest single leak at stations,
and blueprint 2 can reach them.** -18.6 ± 1.8 at stations, -2.0 ± 0.6 at fish247 (1.95bb a
bet against stations' 11.1: fish247's bots fold more), nothing elsewhere: the other tables
rarely see a four-way flop (78 such spots at mixed, 33 at lags, 27 at maniacs, 11 at nits and 7
at tags, against 3,241 at stations and 2,213 at fish247). Pooled -2.87 ± 0.27. Against one or
two stations R+'s weak-hand bets cost nothing (+0.1, -0.2), and against one or two opponents
they win (+2.59 ± 0.13 heads-up, positive at every table; +0.70 ± 0.10 three-way), so the leak
isn't bluffing into calling stations as such, which would be an exploitation problem; it is R+
betting weak hands into three or more opponents as often as into one, a fifth of the time all
in at a stack-to-pot ratio near 20. Self-play trains that all-in away heads-up and three-way
(section 1: the lab's all-in there is 0.000 by 16M), so it is a blueprint problem, of coverage:
- **Training coverage after the flop in pots of four or more.** These flops are rare in
  self-play (they need an open and two cold calls or more), so their information sets get few
  visits: the lab stand-in moves all in with a weak hand at these spots with probability 0.093
  at 16M and 0.052 at 64M, and plays 11% and then 3% of them uniformly. Four times the
  iterations halves the all-in and lowers the other bets (0.24 to 0.19) but doesn't close it.
  None of A, B and C adds visits there by itself. B's sharing
  by players in, last raiser and stack-to-pot band (DESIGN.md, section 3.3) keeps B's extra
  preflop sizes from splitting these flops further, which matters (without it, B's three opens
  and four 3-bets would divide the same visits among more trees), but it doesn't pool different
  seats or raisers, and in `six-lean` each such flop is close to one preflop line already. What
  would add visits: more iterations, or a coarser key in pots of four or more only (shared
  across seats or last raiser, or fewer buckets there; the engine has no buckets by players in
  yet, DESIGN.md 3.1). Each is a trade-off to measure in the lab before it is adopted.
- **The multiway menu.** A, B and C keep `six-lean`'s menus after the flop: in pots of three or
  more, one size or all in, then all in only. The all-in is where a fifth of these bets go and a
  third of the cost (-6.59 ± 1.04 at stations). Taking it out at a high stack-to-pot ratio, or
  adding a smaller size, is a menu trade-off that the training choice above may make
  unnecessary. It is also one with a translation cost (an opponent's all-in there would be read
  as the two-thirds bet), so by safeguard 1 it goes to Kevin with a measured cost, not adopted
  here.
- **Estimate.** If R+ checked these hands as B0 does, it would gain the leak's +18.6 at stations
  and +2.9 pooled: a ceiling, since a sound strategy still bets some weak hands multiway. If it
  bet them at the three-way cost (-0.1bb a bet), the gain is nearly the same. What four times
  the training buys, if Mark 3's bets there fell as the lab's did from 16M to 64M (its all-ins
  by 0.56 to 0.69 times, its smaller bets by 0.82): the all-ins' -6.59 and the smaller bets'
  -11.96 at stations become about -13.5 to -14.4, +4 to +5 at stations, roughly +0.7 pooled. A
  rough guide only: the lab's buckets are 10, Mark 3's 200.
- **A $0 check before the paid run.** `bet_spots.py`, `spots.py --from` and `untrained.py` read
  any lab file at these spots (as here at 16M and 64M); once E4a exists, the same with sharing
  says whether B's sharing moves it, and a lab file with a coarser key in pots of four or more
  what that buys. On Kevin's Mac the same commands give Mark 3's own frequencies there
  (`results/bet_spots.json`).
- Search recovered +6.4 ± 6.2 of R+'s loss at stations (G, read.json), but S still loses
  -51.3 ± 7.1 to B0 there.

**3. Raised pots before the flop, -3.67 ± 0.68 pooled, are B's target.** Maniacs carries most
of it (-18.8 ± 2.9): re-raises smaller than B0's (-6.9), playing on where B0 folds (-4.6),
folding where B0 plays on (-4.2), raising where B0 calls (-3.0), raising larger (-2.9). That is
DESIGN.md's "unlimped preflop, facing raises" line (maniacs -26.9 there, 3-bet sizes), and B's
3-bets of 1.1 and 2 pots are its answer. At stations (-10.6 ± 1.8) every bot open is 3.0 to
4.0bb, read as the menu's 2.5bb, so R+ defends at a price better than the real one (-4.0 ± 1.1
where R+ plays and B0 folds); B's opens of 2x, 2.5x and 5x put a 3-4bb open between 2.5 and 5bb,
read as one or the other by the pseudo-harmonic draw, closer to its real price on average. At
nits and tags the same defence wins (+3.5 and +3.9 where R+ plays and B0 folds), so B0's folds
are fitted to these bots, not right in general. Estimate: at most +3.7 pooled if B closed all
of it, and less, since part of it is B0 folding well against strong raising ranges.

**4. Pots folded to R+, -2.56 ± 0.43 pooled, spread over the tables.** R+'s opening ranges and sizes
differ from B0's: it folds hands B0 opens (-1.13 ± 0.17) and opens hands B0 folds
(+1.93 ± 0.20); its small blind completes where B0 raises (-1.05 ± 0.23) and raises where B0
completes (-0.82 ± 0.14); its opens are larger than B0's (-0.92 ± 0.17) or smaller
(-0.58 ± 0.11). B's 2x open reaches the larger opens (at most +0.9 pooled). The rest is ranges,
and B0's options were chosen on these seven tables (`TUNING_TABLES`, `tools/simulate.py`):
adapting ranges to these bots is opponent modelling's, not the blueprint's.

**5. The flagged all-ins, -2.06 ± 0.28 pooled.** Not a bug (section 2). The half from the limp
read (-0.90 ± 0.17) goes with point 1. The other half (-1.15 ± 0.22) is the menu's all-in at the
3-bet, 4-bet and 5-bet levels where the menu's only other raise is 3x or 2.25x or none; B's 3-bets
of 1.1 and 2 pots and 4-bets of 1.1 pots give big raises that aren't all in. If B's added sizes
replaced every one of those all-ins with something B0-like, the gain would be at most about +1.2
pooled; since much of it is AKo, whose all-in is often right, expect less. The all-ins with
hands inside the top 5% (pairs 77 and up, AKs, AQs, AJs; not flagged) cost another
-0.64 ± 0.19 pooled, the same menu question from the other side: of the 182 such hands with a
single line, the 138 where R+ was called come out level with B0 (-0.1bb a hand), and the 44
where everyone folded to the all-in lose 8.5bb a hand, the chips B0's smaller raise won from
the hands that called it. Mark 3's frequencies (the Mac command above) say how much of the
menu's all-in Mark 3 actually plays with each hand.

**6. Rarely trained lines.** The folded AA and the weak-hand squeezes are information sets that
self-play seldom visits. In bb/100 they are small (the AA fold -0.17 at lags), but they are the
kind of error no gate in the plan measures directly, and B and C both add preflop lines (B 15.9M
shared decision points, C 40.6M), most of them rare. Two things would bound it at $0 before
blueprint 2 is paid for: in the lab, the share of the decision points the tables reach that
training left unvisited or near uniform (the stand-in above does it for these 606 spots); and
in the design, iterations counted per information set the tables reach, not per set of the tree
(Route 1's r = 12 is per set of the tree).

**What this doesn't change in #241.** B's case rests on robustness to off-menu sizes (LBR6-wide-T)
and on 3-bet sizes against maniacs; nothing here argues against it, and the raised pots before
the flop (-3.7 pooled, maniacs most) are where it should gain. What this diagnosis adds:
- pooled, the loss is before the flop (-12.9 of -14.6), and the largest part of it, limped pots
  (-6.6), is out of A's and B's reach; C's limps are worth at most a few bb/100 pooled by the
  lab's measurement, and training moved limped pots more than the tree did;
- the largest single leak at stations, weak-hand bets into four or more players, is reachable
  only through training coverage there or the multiway menu, which no design changes;
- training coverage of rare lines, preflop and in pots of four or more, is a quality risk the
  larger trees make bigger.

## Files, and how to run it again

Everything here ran in a cloud session's container (4 cores, 15 GB), $0 (times below).
`diagnosis/`:

| File | What |
| --- | --- |
| `reconstruct.py` | B0 replayed and R+'s lines found, one JSON line a hand (section "How the hands were recovered") |
| `analyze.py` | The checks, the label reconciliation and every split of section 1, for one table |
| `pooled.py` | The seven tables' splits pooled as the run pools them (section 1b) |
| `spots.py` | The flagged spots placed and read; `--from` rereads them with any strategy (Mark 3 on the Mac) |
| `allins.py` | Section 2's tables: the flags by how the tree read them, and their cost |
| `bet_spots.py` | Section 1's bets after the flop where B0 checks, as spots `spots.py --from` can reread |
| `untrained.py` | A strategy's play at a spots file (all-in spots or bet spots): its probability of R+'s move and of the all-in, and where it is still the uniform file's |
| `mk_uniform.py` | The uniform file: a lab file's header with every probability 0 |
| `lab_spec.json` | The lab spec (Mark 3's game and training schedule, k10 tables, 4 threads) |
| `results/` | The outputs: `TABLE.json` for each of the seven tables (analyze), `pooled.json`, `spots.json` and `bet_spots.json` with their rereads by the uniform file and the lab files at 100k, 16M and 64M (`spots_*`, `bets_*`) and `untrained.py`'s reading of each (`untrained_*`), `allins.json`, `replay_check.json` |

The reconstructions themselves (63 MB of JSON lines a table) are not kept; they come back with:

```
mkdir -p /tmp/r0s && tar -xJf docs/research/runs/s1b/r0_search/judged_results/results.tar.xz -C /tmp/r0s
engine/target/release/abstraction-build build --out k10 --buckets 10          # about a minute
engine/target/release/blueprint train --spec diagnosis/lab_spec.json --dir lab --until 100000
python -I diagnosis/mk_uniform.py lab/strategy-100000.bps uniform.bps   # pip install xxhash
for t in stations mixed nits tags lags maniacs fish247; do
  python -I diagnosis/reconstruct.py $t /tmp/r0s/s1b-r0s-judged/results uniform.bps k10 rec --jobs 4
  python -I diagnosis/analyze.py /tmp/r0s/s1b-r0s-judged/results rec $t > $t.json
done
python -I diagnosis/pooled.py stations.json mixed.json nits.json tags.json lags.json maniacs.json fish247.json > pooled.json
python -I diagnosis/spots.py /tmp/r0s/s1b-r0s-judged/results uniform.bps k10 spots.json --jobs 4
python -I diagnosis/bet_spots.py /tmp/r0s/s1b-r0s-judged/results rec stations bet_spots.json
engine/target/release/blueprint train --spec diagnosis/lab_spec.json --dir lab16 --until 16000000
engine/target/release/blueprint train --spec diagnosis/lab_spec.json --dir lab16 --until 64000000  # resumes
U='blueprint:uniform.bps?tables=k10&read=never-all-in+near-all-in&map=1'
python -I diagnosis/spots.py spots.json uniform.bps k10 spots_uniform.json --from --strategy "$U"
for n in 16 64; do
  L="blueprint:lab16/strategy-${n}000000.bps?tables=k10&read=never-all-in+near-all-in&map=1"
  python -I diagnosis/spots.py spots.json uniform.bps k10 spots_lab${n}m.json --from --strategy "$L"
  python -I diagnosis/untrained.py spots.json spots_uniform.json spots_lab${n}m.json > untrained_spots_${n}m.json
done
```

(paths under `docs/research/runs/s1b/r0_search/` shortened; `lab_spec.json`'s `abstraction` is
the k10 folder; the bet spots are reread the same way). A table takes 13 minutes to
reconstruct on 4 cores (13 to 23 while sharing them with the lab training), the analysis of
all seven 20 seconds, the spots 5 minutes, the 16M lab file 17 and the 64M one an estimated
50 more on 4 free cores (112 here, sharing them).
