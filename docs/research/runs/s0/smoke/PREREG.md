# S1b's free check: pre-registration (stub, 3 Dec 2026)

ROADMAP section 8 (S1b's row) and S0-min's row "a miniature training smoke test before the first
paid run". Safeguard 2: before S1b's paid run, a small version runs at $0. **This is a stub.** The
tree is not chosen yet:
- limps: Kevin decides among A, B, D or a cheaper route after the limp study;
- pruning: Kevin decides whether S1b uses the importance-weighted mode (the Phase 8b worker's cfr
  PR, off by default).

When both are decided, the blanks below are filled and committed before the check runs. Nothing
here is judged until then. The rehearsal on today's tree (`REHEARSAL.md`) is a rehearsal of the
harness only, not this check.

## What runs

**Part 1, the smoke test** (`tools/smoke_test.py run`, built). It trains a lab-bucket blueprint
of S1b's tree for minutes through the trainer contract the paid run uses, then:

- stops and resumes the run on one thread;
- benches the tree against Mark 3's algorithm on the same tables.

```
python tools/smoke_test.py run --spec docs/research/runs/s0/smoke/rehearsal_spec.json \
    --tables <lab tables> --limp <BLANK> --layout <BLANK> --pruning '<BLANK>' \
    --out <empty directory> --label "S1b free check, part 1"
```

**Part 2, against the current best** (TODO, not built: it depends on the limp choice). It plays
part 1's lab blueprint against the current best at lab scale:

- the current best: a lab `six-lean` with S1a's fixes at the same core-hours, and B0;
- the seven tuning tables (`TUNING_TABLES`), paired, never the held-out ones;
- LBR6-wide-T, never LBR6-wide-H;
- an arena among five B0, and an arena among five of the lab baseline (the equilibrium board's
  lab version);
- off-tree shares and limp shares;
- limps and the wider menu, each left out once at lab scale (leave-one-out, ROADMAP 2.9).

Its seeds are the allocation `s1b-free-check` in `docs/research/seeds.json`, 1,302,301 to
1,302,400. Part 1 uses only the training seed (1).

## The blanks

| Input | Value | Decided by |
| --- | --- | --- |
| `--limp` | BLANK: `menu` (A, as today), or `everyone` (B and D) | Kevin, after the limp study |
| `--layout` | BLANK: `dense` (D, settled for today's tree by #145), or `index` (B) | follows the limp choice |
| `--pruning` | BLANK: Pluribus's `{"warmup": 8750000, "threshold": -3000000.0, "probability": 0.95}` at lab scale, or the importance-weighted mode's object (#148 added the mode to `cfr`; the `blueprint` spec doesn't carry it yet, so that wiring comes first if Kevin chooses it) | Kevin |
| `--tables` | k10 if the tree fits this machine, else fewer buckets (see "Memory" below) | this pre-registration |
| `--until`, `--first` | 16,000,000 iterations, stages from 1,000,000 at each doubling | this pre-registration |
| `--threads` | 4 (this container) | this pre-registration |
| `--recovery-until` | 2,000,000 on one thread, the stop 5 s after the first stage | this pre-registration |
| `--bench-seconds`, `--bench-warmup` | 60 and 20, in the order reference, candidate, candidate, reference | this pre-registration |
| Commit, `blueprint` sha256 | BLANK: recorded by the run in `meta.json` | the run |

**Memory.** With everyone's limps, the tree's dense arrays at k10 are 15.32 GB (`blueprint size
--players 6 --stack 100 --menu six-lean --buckets 10 --limp everyone`). This container has 15 GB
in all, so the harness refuses that run before it trains. Three ways round it:
- k5 tables: 8.90 GB of arrays;
- the index layout, which holds only what play reaches;
- a bigger machine: Kevin's Mac, or a few dollars of cloud, asked first.

The choice is made here when the tree is known.

## What each reading decides (declared before any run)

| Reading | Passes when | If not |
| --- | --- | --- |
| 1. Convergence (the stop rule's readings: the change at each doubling, lab scale) | Reported, not judged. A change that grows from one doubling to the next, or a stage with no reading, is flagged | A flag is a systematic problem: stop and report before spending (safeguard 2) |
| 2. Memory against the model | Resident at each session's end at most 1.10 times (base plus the model's arrays); the peak, exports included, at most 1.10 times (base plus arrays plus the strategy file and its weights) | Stop and report: the paid run's memory plan rests on the model |
| 3. Checkpoint recovery | Exact: the checkpoint, every stage file (probabilities, and the header but for the training seconds) and every change reading of the stopped and resumed run equal the straight run's, on one thread; and the negative control (a copy at the stop resumed on two threads) differs | Stop and report |
| 4. The full run's cost | Reported with its basis (a hypothesis); it goes to Kevin with S1b's cap. Not a gate: S1b's calibration measures the speed and memory | Kevin sets the cap |
| Part 2 | Declared when part 2 is built (TODO) | |

## Trade-offs (safeguard 1)

| Trade-off | Saves | Cost to play | How measured |
| --- | --- | --- | --- |
| Lab buckets (k10 or fewer), not k200 (T19) | money, memory | none to play: this is a check, not a file anyone plays. What it can miss: a problem that shows only at k200 | the paid run's own checks (its calibration's memory and speed) |
| Minutes of training (16M), not the full run | money, time | none to play; the change readings are lab-scale ones, early in training | S1b's calibration reads the stop rule on the real run |
| The speed ratio from a bench of the first 80 s of each run | time | none to play; the projection may be off where the ratio changes later in training (dense's gain at k200 shrank from 2.35 to 1.72 times over 64M iterations, `runs/phase8b/s1a/full_average/BENCH_RESULT.md`) | the calibration's measured speed |
| The projection's scaling of iterations to the stop by information sets (central) or not at all (low) | none | none to play; the cost may be off by more than the range | the calibration |

## Coverage (safeguard 3)

Part 1 meets no opponent: it checks training, memory, recovery and cost. Part 2 is where the
blueprint meets other play: the tuning tables, LBR6-wide-T (bets off the menu), the B0 arena and
the lab baseline.
