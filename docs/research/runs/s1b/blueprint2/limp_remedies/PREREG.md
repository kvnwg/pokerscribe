# S1b limps: remedies at lab scale, pre-registered (18 Dec 2026)

A $0 follow-up to the Route L diagnosis (`../route_l/diagnosis/`), asked for by the manager on
18 Dec 2026. It runs in one cloud session's container (4 cores, 15 GB), with no cloud spend.
This file is committed before any training, table run or reading. It is not a gate: nothing
here promotes, stops or changes an agent, B0, a gate or a rule. The held-out tables are not used
anywhere.

## 1. The question

Is there a limp rule, or a play-time remedy, that keeps the strength limps give while removing
the extra exploitability in limped multiway pots?

The diagnosis answered the first half, at lab scale (k10, 64M, two trainings an arm):

- **Limping itself is the cause, not merging.**
- LBR6-fcpa6 wins +7.25 ± 0.58 bb/100 more against M (merged limps) than against S (the small
  blind only) in flops of three or more players. It wins +7.43 ± 0.57 more against E (every
  limp its own tree), and M minus E is −0.18 ± 0.59.
- 98% of the excess is in unraised limped pots, mostly with LBR6 in the big blind.

It did not measure strength. At full scale, Route L's L4096 beat Mark 3's 4,096M by +4.61 ±
0.45 at the seven tuning tables. In S1a's lab, at equal compute, M lost to S by −8.6 ± 1.5
(`../../../phase8b/s1a/LIMP_ALTERNATIVES.md`). So this study measures both halves on the same
files:

- **strength**: each arm against S at the seven tuning tables;
- **exploitability**: LBR6-fcpa6 by preflop line.

## 2. What is reused, and the determinism check

**Reused from the diagnosis**:

- the k10 tables;
- the files S, M and E (two trainings each, at 64M; `../route_l/diagnosis/results/train.jsonl`
  has their sha256s);
- their LBR6-fcpa6 per-hand rows: 100,000 deals on seed 1,316,047, with `--play` S of the same
  seed and stage;
- the wide-T rows against S_1, M_1 and E_1: 6,000 deals on 1,316,048.

The rows and files are in this container's scratch space. Every new LBR6 reading uses the same
seeds and the same `--play` file, so it pairs with these rows deal by deal.

**The determinism check, before any new reading.** The lbr6 binary is rebuilt from `main` with
this study's switch (section 6). Its first step reads S_1 at 64M again on the diagnosis's
command (100,000 deals on 1,316,047). Its per-hand rows must equal the diagnosis's exactly
(`--line-rows` and `--deal-rows`, compared after decompression). It also reads S_1 on the first
200 deals of the same seed, and those rows must equal the first 200 deals of the 100,000. That is
what lets a shorter run pair with the long one (section 4.5).

If either check fails, nothing is compared across binaries: S, M and E are read again with the
new binary first, and the failure is reported.

## 3. The arms

All arms are on the diagnosis's menu and recipe: `six-lean`, 6 players, 100bb, k10, index
layout, no pruning, linear averaging [437,500, 17,500,000], regret floor −3,100,000, compact
scale 100, 4 threads. Sizes are at k200 (`LIMP_ALTERNATIVES.md`, section 1, measured with
`blueprint size`), against `six-lean`'s 2.94 billion slots:

| Arm | Who may limp | How | k200 slots | Size |
| --- | --- | --- | ---: | ---: |
| **S** | the small blind only (R+'s and Mark 3's rule) | diagnosis, reused | 2.94 B | 1.00 |
| **M** | everyone, limp lines merged after the flop (Route L's rule) | diagnosis, reused | 7.33 B | 2.49 |
| **E** | everyone, every line its own tree | diagnosis, reused | 21.52 B | 7.32 |
| **F** | `first_in`: any seat, but only the first player in | trained here | 6.36 B | 2.16 |
| **L2** | `limited:co+btn+sb:2`: the cutoff, the button and the small blind; two limpers at most | trained here | 3.09 B | 1.05 |
| **L1** | `limited:co+btn+sb:1`: the same seats; one limper | trained here | 3.02 B | 1.03 |
| **M_nl** | M's file, never limping itself (the small blind's complete kept) | play-time switch, no training | 7.33 B | 2.49 |
| **Ms** | M_1's file, searched (the multiway fix's S_fix) | play-time search, no training | 7.33 B + leaf tables | 2.49 |

For F, L2 and L1, the small blind's complete counts as a limp
(`abstract_game::Limp::Limited`).

**Why these.** The excess sits in unraised limped pots with three or more players, mostly
against LBR6 in the big blind.

- **F** removes those pots by construction. After one limp nobody may limp, the small blind
  included, so an unraised limped pot reaches the flop with two players. It still lets every
  seat limp and reads a bot's first limp on the tree. Its known cost: a second limp is off the
  tree and read as the raise above it (S1a's arena loss from the big blind).
- **L2** keeps the tree near S's size (1.05 times). It keeps the limps where M makes them most
  (first-in limp rates in the diagnosis: CO 17%, BTN 15%, SB 38%; UTG and HJ 11 and 14%) and
  caps a limped flop at three players. It tests whether dropping early limps and capping at two
  is enough.
- **L1** is the same seats with one limper: no limped multiway flop, at 1.03 times. F against
  L1 separates the seats; L2 against L1 separates the count.
- **M_nl** keeps M's whole tree, so every bot's limp is read on it, and only stops M's own limps.
  It is alternative (i) of `LIMP_ALTERNATIVES.md` (`limp_tables.py --no-own-limp` at the
  tables; the same rule in Rust for LBR6, section 6). If M's strength at the tables comes from
  reading the bots' limps rather than from limping, M_nl keeps it at no memory cost.
- **Ms** is the play-time remedy the manager asked for: depth-limited search on M's file.
  - Pots of two are searched with the leaf tables, and pots of three or more by the multiway
    search with the fix of #276, `mfocus=on&mkeys=bucket`.
  - The name: `search6:M_1?tables=K10&read=never-all-in+near-all-in&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&mcache=32&leaf=M_1.leaf&map=1&mfocus=on&mkeys=bucket`.
    That is S_fix's name in `../../multiway_fix/PREREG.md`, with M_1 as the file and this
    study's read rules.
  - M_1's leaf tables are built with that study's command:
    `search leaf --strategy M_1 --tables K10 --deals 20000 --lanes 16 --threads 4`, on seed
    1,316,077.
  - It searches every postflop decision, not only limped multiway pots; the by-line breakdown
    reads the limped multiway cells.

**Training.** F, L2 and L1, two trainings each. Training seeds:

| Training | Seed |
| --- | --- |
| F_1 | 1,316,061 |
| L2_1 | 1,316,062 |
| L1_1 | 1,316,063 |
| F_2 | 1,316,064 |
| L2_2 | 1,316,065 |
| L1_2 | 1,316,066 |

Each goes to 32M, then 64M, with the diagnosis's `train.py` (copied here, with these runs).
Only the 64M files are read; the 32M files are kept and not read. Equal iterations, as in the
diagnosis, not equal compute (section 9).

## 4. Measures (all at $0, here)

### 4.1 Strength: the seven tuning tables

`../../../phase8b/s1a/limp_alternatives/limp_tables.py` is run unchanged:
`tools/compare.py`'s paired duplicate comparison at the seven `TUNING_TABLES`, replayed 6
times, 100bb. The script refuses any other table.

- **The comparisons**: Y against S of the same training seed, for Y = M, E, F, L2, L1 and
  M_nl, and for both seeds.
- **The names**:
  - Y is `blueprint:Y_s-64M?tables=K10&read=never-all-in+near-all-in`, the read rules of
    LBR6's readings.
  - M_nl is M_s's name with `--no-own-limp`.
- **Size**: 12,006 hands a table (2,001 decks).
- **Seeds**: `--seed 1316067`, so table i of `TUNING_TABLES` is played on 1,316,067 + i. These
  are the same decks for every comparison.

**The figures:**

- **T(Y)**: Y minus S, the script's pooled "replayed 6" figure (the mean of the seven tables'),
  in bb/100.
- **Pooled over the two seeds**: the mean, with SE sqrt(SE1^2 + SE2^2) / 2. "Holds in both"
  means each seed's figure has the pooled figure's sign.
- **T(Y) − T(M)**: within a seed, taken deck by deck from the two comparisons' per-hand values
  (the same decks, the same S), with the SE over decks. Then pooled as above.

Each comparison also reports its class-A share (a bot limped before the agent's first action)
and its own limps.

The search arm is not played at the tables: one searched seat costs about 2.4 s a deal here
(`../../multiway_fix`), far beyond this budget.

### 4.2 Exploitability: LBR6-fcpa6 by line

For each new arm Y and seed s, at 64M, the diagnosis's command (`../route_l/diagnosis/PREREG.md`,
4.1):

```
lbr6 --against "Y" --settings fcpa6 --play "blueprint:S_s-64M?read=never-all-in+near-all-in"
     --players 6 --deals 100000 --seed 1316047 --threads 4 --tables K10 --by-line on
     --out ... --deal-rows ... --line-rows ...
```

- Y is `blueprint:Y_s-64M?read=never-all-in+near-all-in` for F, L2 and L1.
- For M_nl it is `no-own-limp:blueprint:M_s-64M?read=never-all-in+near-all-in`.

**The figures**, as the diagnosis's: De(Y) is LBR6's contribution against Y minus against S of
the same seed, all-in equity, bb/100 over all hands, paired by deal. Then:

- **X3(Y)**: De(Y) in hands with three or more at the flop;
- **X3L(Y)**: its part in `limped` hands;
- **XBB(Y)**: De(Y) with LBR6 in the big blind;
- **D3(Y)**: X3(Y) − X3(M), paired by deal;
- **De(Y) total**.

Seeds are pooled as in 4.1.

**A limit, stated now.** fcpa6's exploiter plays S's preflop, which never limps except from
the small blind. Against M_nl, then, no unraised limped pot arises except the small blind's
complete, so M_nl's X3 falls by construction. Section 4.3 is the only reading of M_nl against
an exploiter that limps.

### 4.3 LBR6-wide-T against M_nl (reported, no rule)

wide-T has its own local preflop, limps included. It is run against
`no-own-limp:blueprint:M_1-64M?read=never-all-in+near-all-in`, 6,000 deals on 1,316,048,
`--by-line on`. That pairs it with the diagnosis's wide-T rows for S_1 and M_1. Seed 1 only.

### 4.4 Self-play counts (reported, no rule)

`lbr6 --example preflop_lines` on F, L2 and L1 at 64M, both seeds: 50,000 deals on 1,316,049,
the diagnosis's command. It gives limp rates by seat, hands by line, and hands with three or
more at the flop. M_nl's own limps are counted at the tables (4.1).

### 4.5 The search arm (reported, no rule)

`search lbr6` (`engine/crates/search`, the lbr6 command with `search6:` opponents), against Ms.
It is otherwise 4.2's command for seed 1: `--play` S_1-64M, seed 1,316,047, `--by-line on`.

It reads the first N deals of that seed. It pairs deal by deal with M_1's and S_1's rows from
the diagnosis (section 2's check is what makes those the same deals). The figures are those of
4.2 on those N deals: X3(Ms), X3L(Ms) and De(Ms), with D3(Ms) = X3(Ms) − X3(M_1) on the same
deals.

**N comes from a pilot** of 10 deals on the pilot seed 1,316,074 (never read), timed alone on
the four cores. N is the largest multiple of 100, at most 2,000, whose projected wall time fits
in 6 hours. Below 200, the arm is not run, and the report says so with the pilot's time. The
searcher's counts (decisions, solves and fallbacks) go into the report.

## 5. The readings (descriptive, not a gate)

All are at 64M, pooled over the two seeds unless said.

**R1, the manager's item 2: does M beat S at lab scale?**

- "M beats S" if T(M) > 0 with z >= 2.5, holding in both seeds. The same rule, reported, for E.
- If M does not, the lab does not reproduce the strength limps gave at full scale. The remedies'
  strength is then read only against M and S, as figures.

**R2, for each remedy Y in F, L2, L1 and M_nl:**

- **"Removes the excess"**: X3(Y) <= 0.5 x X3(M), and D3(Y) < 0 with z <= −2.5.
- **"Keeps M's strength"**: T(Y) − T(M) has z > −2.
- **"Beats S"**: T(Y) > 0 with z >= 2.5, holding in both seeds.
- Y **answers the question** at lab scale if it removes the excess and keeps M's strength, and
  also beats S where M beats S (R1).
- For M_nl, the excess part is by construction (4.2), so its answer is reported with wide-T's
  figures beside it.

**R3, reported:**

- Each arm's T(Y) by table and its class-A share;
- XBB(Y), X3L(Y) and the total De(Y);
- the self-play counts;
- the k200 size;
- the search arm's figures, if run.

**The write-up** ends with the options for Kevin and their trade-offs: strength gained,
exploitability added and tree size.

## 6. The new code

`lbr6`'s opponent `no-own-limp:SPEC` (`engine/crates/lbr6/src/no_own_limp.rs`):

- It is SPEC's strategy with its own limps removed. A limp is calling the big blind before the
  flop, before any raise, from a seat that has put nothing in. At such a spot the call's
  probability is dropped and the rest renormalized.
- A hand with everything on the call keeps it, as `limp_tables.py --no-own-limp` does.
- It is off unless named, and every other opponent is unchanged.
- It has unit tests in the module and in `opponents.rs`.

The analysis scripts in this folder are written after this file and follow it.

## 7. Order and time

Training runs in the background, one run after another (F_1, L2_1, L1_1, F_2, L2_2, L1_2), about
7 to 8 hours alone. The readings run beside it, in this order:

1. the determinism check (section 2);
2. the tables for M, E and M_nl against S, both seeds;
3. LBR6-fcpa6 against M_nl, both seeds;
4. wide-T against M_nl_1;
5. M_1's leaf tables, the search pilot, and the search arm, the search arm alone on the cores
   once the training is done;
6. each trained arm's tables, LBR6-fcpa6 and self-play, as its 64M file appears.

The two queues share four cores, so each runs about half as fast. The whole takes about 15 to 20
hours.

## 8. Seeds

`docs/research/seeds.json`, `s1b-limp-remedies`, 1,316,061 to 1,316,100, registered with this
file:

| Use | Seed |
| --- | --- |
| Training: F_1, L2_1, L1_1, F_2, L2_2, L1_2 | 1,316,061 to 1,316,066 |
| The seven tables | 1,316,067 to 1,316,073 |
| The search pilot (never read) | 1,316,074 |
| The table timing pilot (one table, 1,002 hands, M_1 against S_1; run before this file and never read) | 1,316,075 |
| A spec check of F's, L2's and L1's limp rules (20,000 iterations each, run before this file, deleted, never read) | 1,316,076 |
| M_1's leaf tables | 1,316,077 |
| Held for reruns | 1,316,078 to 1,316,100 |

The LBR6 and self-play readings use the diagnosis's seeds on purpose, so that they pair deal by
deal with its rows: LBR6-fcpa6 1,316,047, wide-T 1,316,048, self-play 1,316,049.

## 9. Trade-offs (quality safeguard 1)

| Choice | Saves | Possible cost | How it shows |
| --- | --- | --- | --- |
| Lab scale (k10, 64M) | all the money | effects at full scale differ: S1a's lab and Route L disagree in sign on strength | stated; R1 says whether the lab reproduces full scale |
| Equal iterations, not equal compute | time | the bigger trees get more compute an iteration, and at equal iterations are thinner a node | stated; sizes beside every figure |
| Two trainings an arm | time | training noise only partly seen | "holds in both" |
| 12,006 hands a table | time | SE about 1.7 bb/100 a comparison, 1.2 pooled | stated SEs |
| One exploiter preflop (S's), as Route L's | comparability with the diagnosis | M_nl's fcpa6 figure is by construction | wide-T against M_nl, stated |
| The search arm on one file and few deals, not at the tables | time | its SE is large; no strength figure | stated |
| The 32M files not read | time | no training-length figure for the new arms | the diagnosis's 32M to 64M change stands for it |

This study promotes nothing, so no bb/100 cost is borne by any agent.
