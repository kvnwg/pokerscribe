# Route L's limped pots: the diagnosis, at $0 (17 and 18 Dec 2026)

This asks why both LBR6 exploiters gain more against L4096 than against R+, most of all in flops
of three or more players. L4096 is Route L: `six-lean` with merged limps, k200, 4,096M. The
candidate causes were:

- merging;
- limping itself;
- LBR6's multiway approximation;
- training length.

It is a diagnosis, not a gate: nothing here promotes, stops or changes an agent, B0, a gate or a
rule. It was pre-registered in `PREREG.md`, committed before any training or reading, and the
rules below are read as written there.

Everything ran in one cloud session's container (4 cores, 15 GB): **no cloud spend ($0)**.

## The answer

**Limping itself, not merging.** The pre-registered rules are read at 64M, pooled over two
trainings an arm:

- **Route L's signature reproduces at lab scale.** X3(M) is LBR6's extra against M over S in
  flops of three or more players: +7.25 ± 0.58 bb/100, z +12.6, positive in both seeds.
- **E shows the same excess.** In E, every limp line has its own tree. X3(E) is +7.43 ± 0.57,
  z +13.0, positive in both seeds: 1.02 times M's.
- **M has no extra over E in those flops.** D3 is −0.18 ± 0.59, z −0.3.

So by the rules as written, **limping itself is the cause** (`results/fcpa6.txt`).

**Where it sits.** 98% of X3(M) is in unraised `limped` pots. `Limp::Merged` never merges those
(section 2), so the merge cannot cause it directly. 22% is in `limp-raised` pots, and −20% in
raised pots, which become fewer.

**It is a frequency effect.**

- M and E limp first in 11 to 17% of the time from UTG to the button.
- In self-play they see a flop with three or more players in 16% of hands; S does in 4%.
- LBR6 wins less per hand in those limped multiway pots (74 to 86 bb/100 in those hands) than in
  raised multiway pots (167 to 201). But it meets them three times as often.

**The big blind takes most of it.** Against limpers, LBR6 in the big blind gains +4.79 ± 0.45
bb/100 over all hands, about +29 in its own hands. Route L's free check measured +24.2 ± 10.6 in
the same place.

**More training does not remove it.**

- From 32M to 64M, X3(M) moves +0.66 ± 0.69 and X3(E) +1.09 ± 0.70.
- In the crossover's wide-T (A1), the three-or-more part grows from +6.5 at 64M to +17.2 at
  2,048M.

**The fix options do not apply.** Merging is ruled out at this scale. Section 7's options unmerge
some or all limp lines, at 1.35 to 2.94 times the merged tree's slots; they would not address
this.

**LBR6's multiway approximation (cause b) cannot create a gain.** Every figure here is what a
real strategy won against the file, so it is a lower bound on what a best response would win.
Cause (b) is stated, not tested.

## What was run

**Three lab trees** on R+'s menu: `six-lean`, 6 players, 100bb, k10, index layout, no pruning.
They differ only in who may limp:

- **S**: the small blind only (R+'s and Mark 3's rule);
- **M**: `limp: merged` (Route L's rule);
- **E**: `limp: everyone` (every limp allowed, every line its own postflop tree).

Each arm was trained twice (training seeds 1,316,041 to 1,316,046), each training to 32M and then
64M iterations.

**The readings:**

- **LBR6-fcpa6**, against each of the 12 files:
  - 100,000 deals on seed 1,316,047, the same deals for every file, so every comparison pairs by
    deal;
  - the exploiter's preflop is S of the same seed and stage, as Route L's was R+;
  - all-in equity;
  - broken down by players at the flop, LBR6's position and the preflop line, with the new
    `lbr6 --by-line`.
- **LBR6-wide-T**, against S_1, M_1 and E_1 at 64M: 6,000 deals on 1,316,048, reported only.
- **Self-play**, every file: 50,000 deals on 1,316,049, for limp rates by seat and the share of
  flops with three or more players.

**A fact counted before any run** (`PREREG.md`, section 2): **`Limp::Merged` never merges an
unraised limped pot**. Its 30 limped flop starts are 30 lines. It merges only `limp-raised`
lines: 33,904 lines into 8,523 flop starts. So an excess in unraised limped pots cannot come from
the merge directly.

**The preflop lines** (`engine/crates/lbr6/src/lines.rs`):

- `no-flop`: over before the flop;
- `sb-limped`: the small blind's complete is the only limp;
- `limped`: unraised, and a seat other than the small blind limped; never merged;
- `limp-raised`: a raise after such a limp; the only lines M merges;
- `raised`: a raise with no limp before it except the small blind's.

**The figures.** De(Y) is LBR6's contribution against Y minus its contribution against S of the
same seed and stage, in bb/100 over all hands. It is paired by deal, in all-in equity.

## The rules (fcpa6, 64M, two seeds pooled)

| Figure | Pooled | z | Seed 1 | Seed 2 |
| --- | --- | --- | --- | --- |
| X3(M): M minus S, 3+ players at the flop | +7.25 ± 0.58 | +12.6 | +7.03 ± 0.82 | +7.47 ± 0.81 |
| X3(E): E minus S, 3+ at the flop | +7.43 ± 0.57 | +13.0 | +6.28 ± 0.81 | +8.57 ± 0.80 |
| D3: M minus E, 3+ at the flop | −0.18 ± 0.59 | −0.3 | +0.74 ± 0.84 | −1.10 ± 0.83 |
| D3R: its `limp-raised` part | +0.11 ± 0.26 | +0.4 | +0.33 ± 0.37 | −0.11 ± 0.36 |
| X3L(M): X3(M)'s `limped` part | +7.09 ± 0.29 | | +6.74 ± 0.40 | +7.44 ± 0.41 |
| X3R(M): X3(M)'s `limp-raised` part | +1.61 ± 0.19 | | +1.73 ± 0.27 | +1.49 ± 0.28 |
| X3L(E) | +7.73 ± 0.29 | | +7.38 ± 0.40 | +8.08 ± 0.41 |
| X3R(E) | +1.49 ± 0.20 | | +1.39 ± 0.29 | +1.59 ± 0.27 |

| Rule (`PREREG.md`, 4.2) | Holds |
| --- | --- |
| Reproduced: X3(M) > 0 at z >= 2.5, in both seeds | yes |
| X3(E) > 0 at z >= 2.5, in both seeds | yes |
| D3 > 0 at z >= 2.5, in both seeds | no |
| D3R >= 0.5 D3 | yes (D3 is negative) |
| X3(E) <= 0.5 X3(M) | no |
| X3(E) >= 0.5 X3(M) | yes |
| D3 not above 0 at z >= 2.5 | yes |
| **Verdict** | **limping itself is the cause** |

"Merging" needs D3 above 0, and "both" needs it too, so both fail. "Limping itself" holds on all
three of its conditions.

Shares of the excess in flops of three or more:

| Arm | In `limped` hands | In `limp-raised` hands |
| --- | --- | --- |
| M | X3L(M)/X3(M) 0.98 | X3R(M)/X3(M) 0.22 |
| E | X3L(E)/X3(E) 1.04 | X3R(E)/X3(E) 0.20 |

The rest, about −0.2, is in raised pots.

## Where LBR6's extra comes from (fcpa6, 64M, pooled)

bb/100 over all hands, paired by deal.

| Cell | M minus S | E minus S | M minus E |
| --- | --- | --- | --- |
| total | +7.51 ± 1.00 | +6.75 ± 1.00 | +0.76 ± 0.97 |
| no flop | +2.28 ± 0.08 | +2.10 ± 0.08 | +0.19 ± 0.08 |
| 2 at the flop | −2.02 ± 0.88 | −2.77 ± 0.88 | +0.76 ± 0.83 |
| 3+ at the flop | +7.25 ± 0.58 | +7.43 ± 0.57 | −0.18 ± 0.59 |
| line `sb-limped` | −0.11 ± 0.13 | −0.19 ± 0.14 | +0.08 ± 0.12 |
| line `limped` | +7.07 ± 0.34 | +7.64 ± 0.34 | −0.57 ± 0.39 |
| line `limp-raised` | +4.90 ± 0.35 | +4.99 ± 0.34 | −0.08 ± 0.40 |
| line `raised` | −6.63 ± 0.94 | −7.78 ± 0.94 | +1.15 ± 0.84 |
| `limped` and 3+ | +7.09 ± 0.29 | +7.73 ± 0.29 | −0.64 ± 0.33 |
| `limp-raised` and 3+ | +1.61 ± 0.19 | +1.49 ± 0.20 | +0.11 ± 0.26 |
| `raised` and 3+ | −1.45 ± 0.49 | −1.79 ± 0.48 | +0.34 ± 0.44 |
| LBR6 in the BB | +4.90 ± 0.56 | +6.14 ± 0.56 | −1.24 ± 0.55 |
| BB, no flop | +2.09 ± 0.04 | +2.09 ± 0.04 | 0.00 ± 0.04 |
| BB, `limped` | +5.56 ± 0.29 | +6.09 ± 0.29 | −0.53 ± 0.33 |
| BB, `limp-raised` | −0.21 ± 0.18 | 0.00 ± 0.18 | −0.21 ± 0.21 |
| BB, `raised` | −2.42 ± 0.50 | −1.90 ± 0.49 | −0.53 ± 0.42 |
| BB, 3+ at the flop | +3.24 ± 0.33 | +3.84 ± 0.32 | −0.60 ± 0.34 |
| A6 by seat, BB | +4.79 ± 0.45 | +5.75 ± 0.45 | −0.96 ± 0.44 |
| LBR6 at UTG / HJ / CO / BTN / SB | +0.67 / +0.22 / +0.92 / +0.77 / +0.01 | +0.37 / +0.02 / +0.43 / +0.04 / −0.24 | |

The few cells where M and E differ by about two SE mostly have E as the more exploitable: in
`limped` pots with three or more by 0.6 and in the big blind by 1.2. That fits PREREG's note on
E: its tree is 2.6 times M's, so its nodes see fewer visits. The exception is no-flop hands,
+0.19 ± 0.08 for M. None of it points at the merged lines: merging gives LBR6 nothing extra.

Per hand, in bb/100 in those hands (`results/fcpa6.txt`, "bb/100 in these hands"), at 64M (seed
1 / seed 2):

| Hands | S | M | E |
| --- | --- | --- | --- |
| 3+ at the flop | +190 / +179 | +112 / +107 | +105 / +117 |
| `limped` and 3+ | | +74 / +77 | +80 / +86 |
| `limp-raised` and 3+ | | +207 / +174 | +168 / +173 |
| `raised` and 3+ | +190 / +179 | +199 / +187 | +168 / +201 |
| Number of 3+ hands (of 600,000) | 23,411 / 23,353 | 77,591 / 80,733 | 78,177 / 79,530 |

Limped multiway pots are worth less to LBR6 per hand than raised ones, and M and E have about
three times as many multiway pots as S.

**Training length (cause c), 32M against 64M, pooled.** The change is paired by deal.

| Figure | 32M | 64M | 64M minus 32M |
| --- | --- | --- | --- |
| X3(M) | +6.59 ± 0.60 | +7.25 ± 0.58 | +0.66 ± 0.69 |
| X3(E) | +6.33 ± 0.60 | +7.43 ± 0.57 | +1.09 ± 0.70 |
| D3 | +0.25 ± 0.63 | −0.18 ± 0.59 | −0.43 ± 0.75 |
| X3L(M), `limped` | +6.69 ± 0.28 | +7.09 ± 0.29 | +0.40 ± 0.29 |
| X3L(E), `limped` | +7.11 ± 0.28 | +7.73 ± 0.29 | +0.62 ± 0.28 |
| M minus S, total | +7.43 ± 1.03 | +7.51 ± 1.00 | +0.08 ± 1.18 |

Nothing shrinks. The `limped` part edges up (z +1.4 and +2.2).

## LBR6-wide-T (seed 1, 64M, 6,000 deals, reported only)

| Cell | M minus S | E minus S | M minus E |
| --- | --- | --- | --- |
| total | −23.60 ± 9.49 | −12.66 ± 9.41 | −10.95 ± 9.15 |
| no flop | −36.80 ± 2.42 | −34.62 ± 2.40 | −2.18 ± 2.20 |
| 3+ at the flop | +7.76 ± 4.31 | +9.06 ± 4.42 | −1.31 ± 4.77 |
| line `limped` | +3.05 ± 1.06 | +3.70 ± 0.95 | −0.65 ± 1.23 |
| line `limp-raised` | +50.56 ± 4.69 | +59.24 ± 4.80 | −8.68 ± 5.27 |
| line `raised` | −40.42 ± 8.89 | −40.98 ± 8.74 | +0.56 ± 7.74 |
| `limped` and 3+ | +0.58 ± 0.68 | +0.71 ± 0.49 | −0.13 ± 0.71 |
| `limp-raised` and 3+ | +7.24 ± 1.97 | +9.27 ± 2.18 | −2.03 ± 2.73 |
| LBR6 in the BB | +0.66 ± 4.24 | +6.78 ± 4.23 | −6.12 ± 4.11 |
| BB, `limp-raised` | +15.97 ± 2.30 | +16.31 ± 2.30 | −0.34 ± 2.55 |

wide-T plays its own preflop and raises behind limpers. So its extra sits in `limp-raised` pots,
the very lines M merges. Even there, M is no worse than E. The answer is the same as fcpa6's.

## The strategies themselves (self-play, 50,000 deals, every seat the same file)

Percentages at 64M (seed 1 / seed 2; `results/selfplay.txt` has 32M too).

| | S | M | E |
| --- | --- | --- | --- |
| Hands reaching a flop | 46.4 / 46.0 | 65.2 / 65.6 | 65.5 / 65.8 |
| Hands with 3+ at the flop | 3.9 / 3.7 | 15.7 / 16.5 | 16.0 / 16.2 |
| Line `limped` | 0 | 26.5 / 27.2 | 26.8 / 27.1 |
| Line `limp-raised` | 0 | 9.0 / 9.1 | 8.9 / 9.1 |
| Line `raised` | 41.2 / 40.7 | 25.9 / 25.4 | 25.9 / 25.8 |
| First-in limp, UTG / HJ / CO / BTN | 0 | 11.0 / 14.1 / 17.3 / 15.8 (s1) | 11.3 / 14.7 / 16.3 / 14.7 (s1) |
| First-in complete, SB | 37.1 / 37.5 | 37.5 / 38.0 | 35.9 / 37.3 |
| First-in open-raise, UTG | 16.6 / 17.0 | 10.4 / 9.6 | 9.7 / 9.7 |
| First-in open-raise, BTN | 44.9 / 45.8 | 35.0 / 36.0 | 35.5 / 35.6 |
| SB over-limps behind limpers | | 31.3 / 32.5 | 30.7 / 31.1 |
| BB raises behind limpers | 44.7 / 42.7 (SB's complete only) | 16.1 / 15.6 | 15.2 / 15.8 |

M and E play the same preflop to within a point; the merge changes nothing visible here. Both
limp a large share of what S would open, and the small blind over-limps a third of the time. Most
multiway flops (12 of the 16%) come from unraised limped pots. No illegal action in any file.

## The data already in the repository (section 5, `results/existing.txt`)

**A1: the crossover's LBR6-wide-T**, Vlm minus C. Vlm is merged limps; C is the SB-only tree.
Each figure is the mean of three trainings' differences, with the SE from those three.

| Cell | 64M | 256M | 512M | 1,024M | 2,048M |
| --- | --- | --- | --- | --- | --- |
| total | −27.39 ± 4.06 | −19.69 ± 2.89 | −12.96 ± 6.62 | −10.30 ± 3.29 | −7.56 ± 1.58 |
| 3+ at the flop | +6.53 ± 2.84 | +13.47 ± 2.03 | +15.87 ± 0.68 | +16.24 ± 1.33 | +17.24 ± 0.86 |
| 3+ hands, C / Vlm | 4,457 / 7,177 | 4,220 / 8,533 | 4,074 / 9,002 | 4,076 / 9,615 | 4,073 / 9,809 |

With training, the merged-limp tree plays more multiway pots and LBR6's extra in them grows, while
the total closes toward zero.

**A2: Route L's free check, LBR6-fcpa6 at 1,024M**, Vlm minus C, unpaired:

- total +1.20 ± 3.86;
- 3+ at the flop +5.59 ± 2.03;
- 2 at the flop −6.50 ± 3.37;
- BB in its own hands +24.16 ± 10.63;
- 3+ hands: C 4,642, Vlm 16,413.

**The lab against Route L.** The lab reproduces the shape of the manager's first look at Route L
(L4096 minus R+):

| Figure | Route L | Lab, M minus S (fcpa6, 64M) |
| --- | --- | --- |
| 3 at the flop | +8.59 ± 1.40 | +6.38 ± 0.54 |
| 2 at the flop | −2.37 ± 3.09 | −2.02 ± 0.88 |
| No flop | +1.74 ± 0.19 | +2.28 ± 0.08 |
| BB by seat, in its own hands | +58.2 ± 11.1 | about +29 |

## What it means, and what it leaves open

- **Merging**: ruled out at lab scale. M and E agree in every cell to within about two SE, and
  where they come near that, E is mostly the more exploitable. Section 7's unmerging options, from
  `merged+limpers` (1.35 times the merged tree's slots) to `everyone` (2.94 times), would not
  remove the excess.
- **Limping itself**: the cause, by the rules.
  - Letting seats other than the small blind limp triples the share of multiway flops.
  - LBR6 profits there, most of all from the big blind, checking behind limpers.
  - LBR6's preflop is S's file, which has no such limps: it reads an off-tree limp as the
    smallest open, as Route L's R+ did. That is the same for M and E, so it cannot touch D3.
- **LBR6's multiway approximation (b)**: cannot create a gain, as above. Its figures can only
  understate what a stronger exploiter would win.
- **Training length (c)**: does not remove it.
  - Lab, 32M to 64M: flat or slightly up.
  - A1, 64M to 2,048M: the three-or-more part keeps growing.
  - E's larger tree, with fewer visits per node, shows the same excess, so the sampling of rare
    limp-raised nodes is not the driver either.
- **Not measured here**: whether limping costs strength against other players. Route L's x4,
  +4.61 ± 0.45 at the tuning tables, says that merged limps are ahead of Mark 3's game. Whether
  the extra exploitability in limped multiway pots is worth that is a question for the
  exploiter condition, and so for Kevin.
- **Lab scale**: k10 and 64M against k200 and 4,096M. The signature has the same shape (above),
  but the size of the effect at full scale is Route L's own reading, not this one.

## Files

| File | What |
| --- | --- |
| `PREREG.md` | The question, the arms, the measures and the rules, fixed before any run |
| `specs/{S,M,E}_{1,2}.json` | The six trainings (arm, training seed); `train.py` fills in the tables' path |
| `train.py` | Trains each run to 32M, then 64M; logs `results/train.jsonl` |
| `readings.py` | LBR6-fcpa6 by line (12 files), LBR6-wide-T (3 files), the self-play counts (12 files) |
| `analyze.py` | Section 4's figures and rules from the per-hand rows |
| `selfplay.py` | Section 4.4: limp rates by seat, lines, 3+ player flops |
| `existing.py` | Section 5: the crossover's and Route L's free check's reports, re-read |
| `results/train.jsonl`, `results/steps.jsonl` | Every training session and every reading step, with times |
| `results/{fcpa6,widet,self}/*.json` | The lbr6 and self-play reports (`by_line` included) |
| `results/{fcpa6,widet,selfplay,existing}.{txt,json}` | The analyses' output |
| `results/binaries_sha256.txt` | The binaries that ran |

The per-hand rows (`--line-rows` and `--deal-rows`, gzipped, about 3.5 MB a file) stayed in the
container, as did the 12 strategy files (0.32 GB for S, 0.93 GB for M, 2.35 GB for E), since the
brief asked for no new stores. `analyze.py` needs the rows, so rerunning the analysis means
rerunning the readings.

The new code:

- `lbr6 --by-line on` and `--line-rows FILE` (off by default; the existing output is unchanged;
  unit tests in `src/lines.rs` and `tests/by_line.rs`);
- `engine/crates/lbr6/examples/preflop_lines.rs`, the self-play counter;
- `engine/crates/abstract_game/examples/limp_merge_lines.rs`, the count in section 2.

## How to run it again

```bash
cd engine && cargo build --release -p blueprint -p lbr6 -p abstraction \
    && cargo build --release -p lbr6 --example preflop_lines
target/release/abstraction-build build --out K10 --buckets 10   # flop 222620ba..., turn 3e4caf69..., river db7e6243...
cd ..
D=docs/research/runs/s1b/blueprint2/route_l/diagnosis
python3 $D/train.py --k10 K10 --work WORK                          # about 10 hours on 4 cores
python3 $D/readings.py --k10 K10 --work WORK --raw RAW             # about 2.5 hours
python3 $D/analyze.py --raw RAW --json $D/results/fcpa6.json > $D/results/fcpa6.txt
python3 $D/analyze.py --raw RAW --settings widet --json $D/results/widet.json > $D/results/widet.txt
python3 $D/selfplay.py --json $D/results/selfplay.json > $D/results/selfplay.txt
python3 $D/existing.py --json $D/results/existing.json > $D/results/existing.txt
```

MCCFR's threads interleave, so rerunning the trainings gives files that differ in detail.

## The record of the runs

**Timings** (`results/train.jsonl`, `results/steps.jsonl`):

- **Training**: 10.2 hours of wall time over the 12 stages, one stage at a time.
  - A stage took 0.5 to 0.9 hours for S, 0.8 to 1.2 for M and 0.8 to 1.2 for E.
  - Peak memory was 1.7 to 2.0 GB for S, 4.7 to 5.7 GB for M and 7.7 to 10.1 GB for E.
  - Seed 2's M and E stages ran 40 to 50% slower than seed 1's, for reasons not established. The
    seed-1 readings shared the cores until 01:09 UTC on 18 Dec; after that the trainings ran
    alone.
  - S_2's 64M row counts only the session after the restart.
- **LBR6-fcpa6**: 192 to 444 s a file, 1.1 hours for the 12.
- **LBR6-wide-T**: 1,227 to 1,656 s a file, 1.2 hours for the 3.
- **Self-play**: 3 to 22 s a file.
- Seed 1 was read from 23:02 UTC on 17 Dec to 01:09 UTC on 18 Dec, seed 2 from 05:40 to 06:09
  UTC on 18 Dec.

**The dry run** (seed 1,316,060, before any real reading), end to end:

- S's spec trained to 300,000 iterations (24 s);
- LBR6-fcpa6 by line on 1,000 deals;
- the self-play counter on 5,000 deals;
- `analyze.py` on synthetic rows.

Its files were deleted and never read for any figure. So was a memory check on the same seed:
200 deals of LBR6 against E_1 at 32M, peak 2.9 GB.

**Interruptions:**

- The first start of the readings (23:02 UTC on 17 Dec) was stopped by hand after a few seconds.
  It was restarted detached, so it would survive the session's two-hour task limit.
- The container restarted at about 00:36 UTC on 18 Dec. That stopped:
  - S_2's 64M session, resumed from its checkpoint of 00:35, as `train.py` is built to;
  - LBR6-wide-T against E_1, run again from the start.

  Both leave an unmatched `start` line in `steps.jsonl`.

**One fix to `analyze.py`**, after seed 1's readings and before seed 2's. The "limping itself"
rule needs D3 "not above 0 at z >= 2.5". The code had also required both seeds positive before
counting D3 as above 0, which the text does not. It was fixed to match `PREREG.md` (commit
9a17a92). The verdict is the same either way: D3's z is −0.3, and its seeds differ in sign.
