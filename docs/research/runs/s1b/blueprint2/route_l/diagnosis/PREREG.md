# Route L's limped pots: the diagnosis, pre-registered (17 Dec 2026)

A diagnosis at $0 in one cloud session's container (4 cores, 15 GB), for the manager's brief of
17 Dec 2026. **Not a gate**: it changes no agent, no B0, no gate and no rule, and no figure here
promotes or stops anything. Written and committed before any training, LBR6 run or analysis
below; only the timing pilot of section 3 ran before it (never read as a result).

## 1. The question

Route L's L4096 (`six-lean`, `limp: merged`, k200, 4,096M iterations) beats Mark 3's 4,096M file
at the tuning tables, but both LBR6 exploiters gain more against it than against R+ (fcpa6 De
+9.27 ± 3.38, wide-T De +11.89 ± 8.64; `experiments.md`, "S1b Route L: A0 and the training run").
The manager's first look at the paired shards (L4096 minus R+, and Mark 3's 4,096M minus R+, in
bb/100 of the exploiter's winnings, SE over shards), the starting point here:

| fcpa6, 40 shards of 500 deals | L4096 minus R+ | M4096 minus R+ | Hands, L vs R+ |
| --- | ---: | ---: | --- |
| Total | +10.57 ± 3.38 | +2.34 ± 3.72 | |
| Hand over before the flop | +1.74 ± 0.19 | -0.04 ± 0.18 | 42,955 vs 55,750 |
| 2 at the flop | -2.37 ± 3.09 | -0.37 ± 3.22 | 62,221 vs 58,938 |
| 3 at the flop | +8.59 ± 1.40 | +1.82 ± 1.25 | 13,596 vs 5,151 |
| 4 at the flop | +1.04 ± 0.54 | | 1,204 vs 160 |
| Exploiter in the big blind | +58.2 ± 11.1 | +2.6 ± 9.3 | |

Other seats within noise (HJ +10.1 ± 6.3). LBR6's postflop decisions with 1, 2, 3 opponents
left: L4096 44,867 / 8,156 / 804, R+ 44,240 / 3,973 / 125. wide-T (60 shards of 100 deals):
total +5.66 ± 9.92 (M4096 +9.00 ± 6.59); 3 at the flop +15.84 ± 3.73 (M4096 +3.66 ± 2.68); hand
over before the flop -11.44 ± 2.33; 2 at the flop +6.46 ± 8.06; UTG +34.9 ± 16.0, BB +21.2 ±
21.5.

The extra exploitability sits in flops of three or more, which L4096 reaches about 2.6 times as
often as R+, most of all with the exploiter in the big blind. The candidate explanations:

- **Merging**: limp lines share one postflop tree per flop start, so their postflop play can't
  depend on the preflop order, though the ranges differ.
- **(a) Limping itself**: limps make many cheap multiway pots whose postflop nodes are thin; an
  unmerged tree with every limp (`limp: everyone`) would show it too.
- **(b) LBR6's multiway approximation**: in pots of three or more LBR6 treats the opponents'
  hands as independent given the public actions. This only affects LBR6's choices: it still
  plays legally and sees no hidden card, so what it wins is a lower bound on a best response's
  win. **It cannot create a gain**; it can only make LBR6 find less. It is stated, not tested.
- **(c) Training length**, or the sampling of rare multiway nodes.

## 2. A fact of the tree, counted before any run

`engine/crates/abstract_game/examples/limp_merge_lines.rs` (new, counts only; `six-lean`, 6
players, 100bb) walks every preflop line with every seat allowed to limp and keys each limp line
at its flop start as `Limp::Merged` does: who has folded and what each seat has put in.

| Limp lines | Flop starts | Lines | Starts reached by 2+ lines | Lines that share |
| --- | ---: | ---: | ---: | ---: |
| `limped` (nobody raised before the flop) | 30 | 30 | **0** | **0** |
| `limp-raised` (a raise after the limp) | 8,523 | 33,904 | 6,296 | 31,677 |

In an unraised pot each seat acts once (fold or limp) and every seat still in has put in one big
blind, so the folds fix the whole line: **`Limp::Merged` never merges an unraised limped pot.**
Its tree there is `limp: everyone`'s, with perfect recall. It merges only lines where somebody
raised after a limp (three-way limp-raised pots: 12,955 lines into 2,498 starts, up to 22 lines at
one start). The same count gives the layouts' sizes (section 7). So:

- an excess in **unraised limped pots** cannot come from the merge directly (only through
  training, for example a preflop strategy that changes how those pots are reached);
- the merge can act directly only in **limp-raised** pots.

## 3. Arms and training

Three trees, `six-lean`, 6 players, 100bb, differing only in the spec's `limp`:

| Arm | `limp` | What it is | Information sets at k10 |
| --- | --- | --- | ---: |
| S | (the menu's own: the small blind only) | R+'s and Mark 3's rule | 75,470,624 |
| M | `merged` | Route L's rule | 213,125,784 |
| E | `everyone` | every limp, every line its own postflop tree | 549,821,544 |

- **Abstraction**: the lab's k10 tables (`abstraction-build build --buckets 10`), built here:
  sha256 flop `222620ba...2c2565`, turn `3e4caf69...74e333`, river `db7e6243...ce36`, the
  same as the crossover's and Route L's free check's.
- **Trainer settings**: the S1b lab spec of the crossover and the free check (compact scale 100,
  regret floor -3,100,000, linear weighting `[437500, 17500000]`, **no pruning**, as Route L),
  4 threads, **except the memory layout**: all three arms use the index layout (the default,
  allocated on first visit), because E's dense layout needs 15.3 GB (`blueprint size`), more
  than this container has. One layout for all three, so the layout is not a difference
  between arms.
- **Scale**: **64M iterations** each, the strategy file at **32M** kept as well (one session to
  32M, a second to 64M). Equal iterations, not equal seconds. **Two trainings an arm** on fresh
  training seeds, so a difference between arms can be checked for repeating across trainings.
  The specs are `specs/{S,M,E}_{1,2}.json` (`$K10` the tables' folder).
- **Why this scale**: k10 is where all three trees were trained on 4 cores before (S1a's lab),
  and where Route L's free check already showed the signature at 1,024M (section 5, A2). 64M is
  what this container can train for three trees twice: the timing pilot (E, 3M iterations on a
  throwaway seed, deleted) ran 14,800 iterations a second, peak 6.0 GB, so about 1.5 hours for
  E to 64M, less for M and S, about 8 hours for all six. 1,024M is out of reach here (E alone
  would take about a day).
- **Training noise**: two trainings an arm give a check (do both agree in sign and size) but
  not a good estimate of its size. Every SE below is evaluation noise only unless it says so.

## 4. Measures (all at $0, here)

### 4.1 LBR6-fcpa6 by line (the main measure)

`lbr6` gains `--by-line on` and `--line-rows FILE` (section 6): LBR6's result by the line the
hand took before the flop, alone, with the players at the flop and with LBR6's position. The
lines (`engine/crates/lbr6/src/lines.rs`; a limp is a call of the big blind before any raise):

- `no-flop`: over before the flop;
- `sb-limped`: unraised, the small blind's complete the only limp (blinds alone at the flop);
- `limped`: unraised, a seat other than the small blind limped (on M's and E's trees, off S's;
  never merged);
- `limp-raised`: a raise after a limp by a seat other than the small blind (the only lines M
  merges);
- `raised`: a raise with no limp before it but the small blind's.

For every training seed s (1, 2), stage N (32M, 64M) and arm Y (S, M, E):

```
lbr6 --against "blueprint:Y_s-N?read=never-all-in+near-all-in" --settings fcpa6
     --play "blueprint:S_s-N?read=never-all-in+near-all-in" --players 6 --deals 100000
     --seed 1316047 --threads 4 --tables K10 --by-line on --out ... --deal-rows ...
     --line-rows ...
```

As Route L: one exploiter whose preflop is the small-blind tree's file (S of the same seed and
stage, as Route L's was R+), all-in equity the main figure, the read `never-all-in+near-all-in`.
The same 100,000 deals for every file, so every comparison pairs by deal.

**Figures.** For an arm Y and a cell (a line, players at the flop, a position, or a combination),
**De(Y)** = LBR6's contribution in that cell against Y minus against S of the same seed and
stage, all-in equity, bb/100 over all hands, SE over deals (each deal's hands summed, as the
report's `by_players_at_flop`); **D(M-E)** the same with M against E. Pooled over the two seeds:
the mean of the two seeds' figures, SE = sqrt(SE1^2 + SE2^2) / 2 (evaluation only); each seed's
own figure is shown beside it.

**The figures the rules read**, at 64M:

- **X3(Y)**: De(Y) in hands with three or more players at the flop (Route L's signature);
- **X3L(Y)**, **X3R(Y)**: the parts of X3(Y) in `limped` and in `limp-raised` hands;
- **D3** = D(M-E) in hands with three or more at the flop, and its `limp-raised` part **D3R**.

### 4.2 The rules, fixed now

"z" is a pooled figure over its pooled SE. "Holds in both" means each seed's own figure has the
same sign as the pooled one.

1. **Reproduced at lab scale**: X3(M) > 0 with z >= 2.5, holding in both. If not, the cause is
   **inconclusive at this scale**: every figure is still reported, and section 5's A1 and A2
   (more training) carry the description.
2. If reproduced:
   - **"Merging is the cause"** if D3 > 0 with z >= 2.5, holding in both, **and** D3R >= 0.5 x
     D3 (most of M's extra over E is in the lines the merge touches), **and** X3(E) <= 0.5 x
     X3(M) (E keeps at most half the excess).
   - **"Limping itself is the cause"** if X3(E) > 0 with z >= 2.5, holding in both, **and**
     X3(E) >= 0.5 x X3(M), **and** D3 is not above 0 at z >= 2.5.
   - **"Both"** if X3(E) > 0 at z >= 2.5 holding in both, and D3 > 0 at z >= 2.5 holding in
     both: limping accounts for X3(E), merging for D3; the split is reported.
   - Otherwise **inconclusive** (with every figure reported).
3. **Where the excess sits, reported beside the verdict**: the shares of X3(M) in `limped` and
   `limp-raised` hands (X3L(M) / X3(M) and X3R(M) / X3(M)), and the same for X3(E). By
   section 2, X3L can't come from the merge directly.
4. **Training length (c), reported, not a rule**: each figure at 32M beside 64M; whether X3(M),
   X3(E) and D3 grow from 32M to 64M (the difference, paired by deal, with its SE).
5. **The big blind, reported**: De(Y) with LBR6 in the big blind, alone and by line.

A note on E: at equal iterations E's tree is 2.6 times M's, so its limp-raised postflop nodes are
visited less than M's, which pushes E's figures up (more exploitable) where the trees differ.
That works against finding "merging is the cause", not for it.

### 4.3 LBR6-wide-T (secondary, reported only)

wide-T (its own local preflop, limps included) against S_1, M_1 and E_1 at 64M, 6,000 deals,
seed 1,316,048, `--by-line on`. De by players, line and position as above, seed 1 only (no
pooling, no rule): wide-T's SE at this size is large.

### 4.4 The strategies themselves (the brief's item 3)

`engine/crates/lbr6/examples/preflop_lines.rs` (new): each file at all six seats against itself
in the arena (`blueprint:FILE?read=never-all-in+near-all-in`, k10), 50,000 deals (300,000 hands),
seed 1,316,049, the same deals for every file. By position: how often the seat limps first in
(everyone before it folded; the small blind's complete), limps behind a limper, open-raises,
and raises after a limp; the share of hands by line and by players at the flop (three or more).
Every 64M and 32M file. Reported, no rule.

## 5. Data already in the repository (re-read, reported only)

- **A1, the crossover's LBR6-wide-T** (`../../crossover/results/{C,Vlm}_{a,b,c}/E-*.json`, three
  trainings an arm, 64M to 2,048M, 6,000 deals on seed 1,302,898 for every file): Vlm minus C
  by players at the flop and by LBR6's position at each rung, the mean of the three trainings'
  differences with the SE from those three (training and evaluation noise, 2 degrees of
  freedom). Whether the three-or-more part grows with training ((c)).
- **A2, Route L's free check's LBR6-fcpa6** (`../free_check/results/readings/E-{C,Vlm}.json`,
  1,024M, one training an arm, 20,000 deals, C's preflop): by players and by position, unpaired
  (the deal rows have only the totals).

Neither has the line breakdown (the files are not here to run again).

## 6. The new code

- `engine/crates/lbr6`: `src/lines.rs` (the line of a hand, LBR6's hands kept by line, the
  breakdown), `--by-line on|off` (default off) and `--line-rows FILE`. With the flag off the
  report and the deal rows are as before, byte for byte (tested). Unit tests: each line on
  constructed hands, positions, the cells adding up to the total.
- `engine/crates/lbr6/examples/preflop_lines.rs`: section 4.4.
- `engine/crates/abstract_game/examples/limp_merge_lines.rs`: section 2 and section 7.

## 7. If merging is the cause: the fix options and their size

From `limp_merge_lines` at k200 (169 preflop buckets, 200 after the flop), the whole tree's
regret slots, the full average (12 bytes a slot) and the strategy file (2 bytes a slot), against
`six-lean`'s 2.94B slots:

| Layout of the limp lines' postflop trees | Limp postflop trees | Slots, k200 | vs `six-lean` | Full average; file |
| --- | ---: | ---: | ---: | --- |
| `merged` (Route L) | 8,553 | 7.33B | 2.49 | 88.0 GB; 14.7 GB |
| `merged+limpers` (the seats that limped in the key) | 12,514 | 9.87B | 3.35 | 118.4 GB; 19.7 GB |
| `merged+raiser` (the seat of the last raise in the key) | 17,666 | 12.34B | 4.19 | 148.0 GB; 24.7 GB |
| `merged+raiser+limpers` | 24,906 | 15.98B | 5.43 | 191.7 GB; 32.0 GB |
| `everyone` (no sharing) | 33,934 | 21.52B | 7.32 | 258.3 GB; 43.0 GB |

Adding every seat that raised as well as the limpers and the last raiser separates every line
(33,934 trees, `everyone`'s size). These are counts; the write-up recommends one only if the
verdict is "merging is the cause" (or "both").

## 8. Seeds

`docs/research/seeds.json`, `s1b-route-l-limp-diagnosis`, 1,316,041 to 1,316,060, registered
with this file: training S_1 1,316,041, M_1 1,316,042, E_1 1,316,043, S_2 1,316,044, M_2
1,316,045, E_2 1,316,046; LBR6-fcpa6 1,316,047; LBR6-wide-T 1,316,048; the self-play counts
1,316,049; the timing pilot 1,316,059 (deleted, never read); 1,316,050 to 058 and 060 held for
reruns. No table is played, so no held-out table is touched.

## 9. Trade-offs (quality safeguard 1)

None of these changes an agent; each could change what the diagnosis concludes.

| Choice | Saves | Possible cost to the conclusion | How it is seen |
| --- | --- | --- | --- |
| k10 and 64M, not k200 and 4,096M | everything (the full scale is a paid run) | the lab may not show Route L's signature, or show it for another reason | rule 1 (inconclusive if not reproduced); A1 and A2 at 1,024M and up |
| Two trainings an arm | about 4 hours a third training | training noise only checked by agreement, not measured | "holds in both" in every rule |
| Index layout, not dense | E fits in 15 GB | none expected (same algorithm); not tested here | the same layout in all arms |
| 100,000 fcpa6 deals | time | SE about 0.7 bb/100 on a three-way cell an arm | stated SEs |
| wide-T on seed 1 only, 6,000 deals | about 1.5 hours | wide-T read only roughly | reported only |
