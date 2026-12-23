# Item 8: the full-scale limp experiment, draft design (19 Dec 2026, $0)

**Superseded where they differ by `SYNTHESIS.md`** (item 10, 23 Dec): S against L2 is now held,
not planned; the challenger arm and the selection stage are fixed by the pending results there.

**Draft.** Written before the other lanes report; item 10 finalizes it. Nothing here is launched,
and every cap goes to Kevin. The co-training benchmark is in `BENCH.md`.

## In plain words

- **Train two blueprints side by side, the same in every way except who may limp**: S (only the
  small blind, Mark 3's game) and L2 (the cutoff, button and small blind, at most two limpers),
  plus a remedy arm if item 5's lane finds one that beats L2. Read both at 1,024M, 2,048M and
  4,096M on the same cards. Route L's existing files (M, everyone limps) are read beside them for
  free, as the reference.
- **Mark 3 cannot be the S arm**: it was trained with pruning and the older index layout, so any
  gap would mix limps with those differences. A fresh S costs about $5 to $6 of training.
- **One training seed per arm first.** One seed is enough to decide which file becomes the base
  (the rules judge a file on its own readings). It is not always enough to say which tree is
  better in general: training luck moves a gap by about 0.5 to 1.2 bb/100. So a second seed per
  arm runs only if the first gap is ambiguous.
- **The exploiter readings need more deals than A0's**, or both arms will likely fail them at
  4,096M for reasons unrelated to limps (item 7). That is Kevin's decision.
- **Train the arms one stage at a time on one machine**, not both at once: the benchmark found
  no compute saving from training together, and interleaving needs half the memory (`BENCH.md`).
- **Cost** (`BENCH.md`, section 4): $1.6 if the first half hour stops it, $3.7 at a futility
  stop at 1,024M; **about $23 expected** for the comparison (with a second seed 0.4 of the
  time), $38.5 with the winner trained on to 16,384M; at most about $62, or $84 with a remedy
  arm.

## 1. Arms

Identical in everything but the limp rule:

| | S | L2 | R (remedy, if item 5 supports one) |
| --- | --- | --- | --- |
| Limp rule | small blind's complete only | `limited:co+btn+sb:2` | item 5's |
| Menu | `six-lean` | `six-lean` | `six-lean` |
| Tables | k200 (Route L's sha256s) | the same | the same |
| Trainer | external-sampling linear MCCFR, linear [7,000,000, 280,000,000], regret floor -3,100,000, compact scale 100 | the same | the same |
| Layout, averaging | dense, the full average | the same | the same |
| Pruning | none (T29) | none | none |
| Read rule | `never-all-in+near-all-in` | the same | the same |
| Stage files | 1,024M, 2,048M, 4,096M (and 8,192M, 16,384M if continued) | the same | the same |
| Seed | a fresh one | another fresh one | another |

- **M (reference, not trained)**: Route L's own stage files at 1,024M, 2,048M and 4,096M (in the
  bucket). Route L used the same trainer settings, tables and read rule (`route_l/route-l.json`),
  so M reads on the same decks as a third arm at no training cost. One seed only.
- **R+** (Mark 3's 1,024M) stays the anchor for the exploiter conditions (De against R+, as in
  A0 and M4), so the figures stay comparable with A0's and Route L's.

**Matched compute.** S is faster an iteration than L2. Besides matched iterations, S writes
extra stage files at rho x 1,024M, rho x 2,048M and rho x 4,096M, with rho fixed from both
arms' calibration speeds in the first 30 minutes (before any stage file). The trainer writes
stage files at `first x factor^k` today; a list of points is a small change at $0 with a test.
If it is not built, the matched-compute figure is interpolated between S's stages (log-linear),
stated as an interpolation.

## 2. Readings at each stage (paired, the same decks and deals for every file)

| Reading | 1,024M | 2,048M | 4,096M |
| --- | --- | --- | --- |
| **x(Y - S)**: Y against S directly, the seven tuning tables, duplicate deals, replayed 6 times | 60,000 hands a table | 60,000 | 120,000, then a repeat on fresh decks |
| Each against R+ (anchor) | 60,000 | 60,000 | 60,000 |
| M against S (reference) | 60,000 | 60,000 | 120,000 |
| LBR6-fcpa6 De against R+, `--by-line` | 20,000 deals | 20,000 | **100,000** (item 6's cheapest design; Kevin's decision; A0's size 20,000) |
| LBR6-wide-T De against R+, `--by-line` | 6,000 | 6,000 | **22,000** (item 6's cheapest design; Kevin's decision; A0's size 6,000) |
| Self-play counts (limp rates, 3+ flops) | yes | yes | yes |
| ABR6 | reported only, if S0.2's gate has passed by launch | | |
| BR6 | | | on the selected file, reported (1.4 hours) |

**Sizes and item 6.** The 4,096M exploiter deal counts are item 6's cheapest design (the
lbr6_power lane's `results/power.txt`, section 7: whole-gate pass probability 0.80 at its planning
scenario). Item 6 sizes the promotion gate's own strength reads at 150,000 hands a table; x(Y - S)
here selects between arms and is not that gate, so it stays at 120,000 (its SE, about 0.45, enters
SE_arch below). Taking 150,000 for it too would add about $0.2. All of these go to Kevin with item
6's tables.

**Breakdowns**, every strength figure: per table; per agent seat; per preflop line (no flop,
`sb-limped`, `limped`, `limp-raised`, `raised`); players at the flop; hands where a bot limped
first (class A) against the rest; the agent's own limps by seat. Every exploiter figure: by line,
by LBR6 seat, players at the flop.

**R+'s exploiter rows** are A0's (`fr`, `wr`, in the bucket) where the deals match; the 4,096M
readings at more deals need R+ read again on the larger deal set.

## 3. Rules, fixed before launch

**Calibration stop** (first 30 minutes, each arm): speed below 0.6 of the central figure,
resident memory over the machine's limit less a margin, or a checkpoint over 300 s.

**Interim stops** (futility only, so they cannot raise the false-pass rate):

- **M1 (1,024M) and M2 (2,048M)**: stop arm Y if x(Y - S) + 2.5 SE < -2.0 (clearly worse by more
  than 2). No "not ahead" stop: the lab shows limps gaining only after about 256M lab (about
  4.7 billion full-scale on t1), so an early tie is expected.
- **The exploiters at M1 and M2**: reported, not a stop.

**Selection at M4 (4,096M)**, for the file (the base candidate):

1. Y is selected over S if x(Y - S) >= 2.5 SE, its repeat on fresh decks x'(Y - S) >= 2.5 SE,
   and Y's De + 1.96 SE < Te for both exploiters (Te 10 fcpa6, 20 wide-T).
2. Otherwise S, if S beats the current base (2,048M if its repeat passed, else R+) by 2.5 SE
   with a repeat, and its exploiter bounds hold.
3. Otherwise neither: the current base stays, and everything is reported.

The SE here is the evaluation SE of the two files, as the rules define for a file.

**The architecture conclusion** (which tree to keep training), kept apart from the file:

- SE_arch = sqrt(SE_eval² + 2 sigma_t²), with sigma_t, one arm's training spread, from the
  crossover (about 0.1 to 0.8 bb/100 at lab; `BENCH.md`, section 3) until a replicate
  measures it at full scale.
- **Replicate** (a second seed for S and Y, to 4,096M, the same readings) if the first gap is
  ambiguous: 0 < x(Y - S) < 2 SE_arch, or an exploiter bound within one SE of its Te.
- **Continue** the selected arm alone past 4,096M under the curve rule (ROADMAP 2.10:
  continue while 0.53 times the last doubling's gain clears 0.025 bb/100 a dollar of the next),
  to 16,384M at most without a new cap.
- **Abandon limps** (stop all limp-tree work) if x(L2 - S) <= 0 at 4,096M on both seeds and M - S
  is above 0: limps help only when unrestricted, so the question becomes M's exploitability, not
  L2.
- **Revise** (to a remedy arm or more deals) if L2 is ahead on strength but fails an exploiter
  by less than one SE.
- **Expand** (L2 to 16,384M, a second remedy) only if L2 is selected.

**Held-out validation**, once, on the selected file: the held-out tables (`HELD_OUT_TABLES` in
`tools/simulate.py`), fresh decks, against S and against R+. Reported; S1b's gate judges the
agent.

## 4. Coverage (safeguard 3)

- **Strength**: the seven tuning tables (bots, including limping bots); held-out tables once at
  the end.
- **Exploiters**: LBR6-fcpa6 plays R+'s preflop, which has no limps outside the small blind and
  reads an off-tree limp as the smallest open; LBR6-wide-T plays its own preflop with sizes off
  every arm's menu and limps everywhere. So wide-T covers limps behind limps and off-menu
  sizes; fcpa6 covers the menu's own lines. Item 4's lane is auditing fcpa6's preflop choice.
- **Not covered**: search on top (the agent, not the blueprint); a search exploiter in multiway
  pots does not exist yet (item 9).

## 5. Trade-offs (safeguard 1)

| Trade-off | Cost to play (bb/100) | How measured |
| --- | --- | --- |
| One seed per arm, replicate only if ambiguous | none to the file; the architecture call may be wrong if a true gap under about 1 is read as 0 | SE_arch; the replication rule |
| Stop at 4,096M for the comparison | limps gain with training (crossover +0.3 to +0.7 a doubling at lab), so the gap at 4,096M understates later gaps | reported; the continuation runs the winner on |
| No search in the experiment | unknown: alpha unmeasured | S1b's gate on the agent |
| L2 drops UTG and HJ limps | unknown at full scale (lab can't tell); item 9's x4 breakdown measures it from Route L's files | before launch, if Kevin provides the files |

The last row's cost is unknown, so by safeguard 1 it goes to Kevin before adoption.

## 6. Machine, schedule and cost

**One c4a-highcpu-64 (128 GB), Spot, the arms interleaved stage by stage**: S to 1,024M, then
L2 (and the remedy arm) to 1,024M, read M1; each on to 2,048M, read M2; to 4,096M, read M4. Each
arm saves its checkpoint and stage file and stops; the next resumes from its own checkpoint. The
benchmark (`BENCH.md`) found training two arms at once no cheaper in compute (efficiency 1.046
and 1.072 against the ±5% band), with memory that adds, so interleaving gets the same matched
readings on the cheaper machine. About six switches to 4,096M, 0.2 hours in all.

| `cost.py`, $1.60 an hour | Central | Slow |
| --- | ---: | ---: |
| S and L2, one seed each, to 4,096M, every reading, BR6 | **$17.5** (10.9 h) | $24.4 (15.3 h) |
| A second seed each (only if ambiguous) | +$13.7 | +$18.8 |
| The selected arm on to 16,384M | +$15.5 | +$19.1 |

- **Minimum** $1.6 (calibration stop), $3.7 (futility at 1,024M).
- **Expected** $23.0 for the comparison; $38.5 with the continuation.
- **Maximum** $62.4; $84.0 with a remedy arm.
- **Suggested caps**, each to Kevin: the comparison **$45** ($65 with a remedy arm); the
  continuation **$25**.
- **Storage**: stage files 5.9 GB (S) and about 6.2 GB (L2) a stage; checkpoints 35 to 37 GB
  each, kept until Kevin decides, about $0.02 a GB a month.

## 7. Before any launch (the safeguards)

- **Free check** (safeguard 2): item 1's lab ladder (S, M, L2 to 512M, four seeds) against the
  tuning tables and both exploiters; if L2 loses clearly to S there, or shows a systematic
  problem, stop and report before spending.
- **Independent review** (safeguard 4): the run is over $10, so a fresh session reviews the plan
  and the job code; findings answered before launch.
- **Dry run**: the job is new (interleaved arms, matched stages), so a local dry run at k10 is
  mandatory, including a resume of each arm from its checkpoint after the other has run.
- **Each cap to Kevin.**
