# Loading the leaf tables in f16, or with the opponent alone choosing: the lab no-worse checks

Pre-registered 4 Dec 2026 by the S4/S5 worker for Manager Fred, before any pilot hand. $0: this
container only. Manager, 4 Dec 2026, 00:24 UTC: "expose `leaf_values` and leaf choice in search6,
off by default. Pre-register the lab no-worse checks, C (f16) first, then B. Time a pilot, and
tell me before running anything long."

## Why

Mark 4 (`search6`) values the leaves of a pot of two's flop solve with leaf tables built from
Mark 3. At k200 with 16 lanes in f32 they would take 117.8 GB (option A of the 4 Dec options,
`../leaf_starts/RESULTS.md`), which doesn't fit the 128 GB machine. Two of the options load the
same f32 file differently and need no other build:

- **C, f16 at load**: 58.9 GB. Each value is rounded to the nearest 16-bit float when read
  (within 2^-12 of its size, about 0.0002 of the pot on a share near 1).
- **B, the opponent alone choosing** (Modicum's 7 lanes, not Pluribus's 16): 51.5 GB once the
  7 lanes are loaded alone. 16-lane tables hold those 7 bit for bit.

Both change play by an unknown amount, so by safeguard 1 each counts as costing more than 2
bb/100 until it passes a no-worse check. These are those checks at lab scale, C first.

## The agents (fixed)

Files: `lab_r0.bps` (sha256 `bafa2857598cf346...`), its leaf tables `lab_r0.bps.leaf` (16
lanes, `d6f783b08f1d4c45...`) and the k10 bucket tables, as in S1b.0 (b)'s lab runs
(`../../s1b/b_lab/PREREG.md`).

- **S**, the previous version: (b)'s searcher, at the gate's two-player settings (both players
  choosing, the values as the file holds them).
  ```
  search6:lab_r0.bps?read=never-all-in&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&leaf=lab_r0.bps.leaf&map=1
  ```
- **C**: S with `&leaf-values=f16`.
- **B**: S with `&leaf-choice=opponent`. It reads 7 of the file's 16 lanes, so B's play here is
  B's play on a 7-lane file (`search/tests/six.rs`, the leaf options test, checks this bit
  for bit). B's memory needs a 7-lane file or a loader that keeps 7 lanes; neither is part of
  this plan.

The options are the ones the search6 name takes from #183 ("search6: leaf-choice and
leaf-values by name", off by default). The binary and the Python bindings are built from one
commit with them; its hash and the files' hashes are logged before the pilot's first hand. The
bindings go in a folder of their own on `PYTHONPATH`, not over the ones S1b's judged runs use.

## Conditions (fixed), for each variant V (C, then B)

| | What | Size | Seeds (C; B) |
| --- | --- | --- | --- |
| P | `tools/compare.py V N --base S --tables TABLE --seed SEED --jobs 1 --save P-TABLE.json`, V and S in the app's seat, one process a table. Each of the seven training tables (`TUNING_TABLES`) on its own decks, pooled: the "replayed 6 times" figure with each deck of each table one unit (compare.py's ALL line over the seven files, `read.py`) | N_V hands a table (Sizes) | 1,301,611 + i; 1,301,661 + i |
| L | `search lbr6 --settings wide-t --players 6 --deals N_L --seed SEED --threads 4 --tables k10 --deal-rows`, once against V and once against S on the same seed, paired by deal: LBR6's all-in equity against V minus against S | N_L deals each | 1,301,632; 1,301,682 |
| R | P again on fresh seeds, after P passes | N_V hands a table | 1,301,621 + i; 1,301,671 + i |
| pilot | P at 120 hands a table, and L at 100 deals with `--threads 1` (for the seconds a deal); never pooled | as said | P 1,301,601 + i, L 1,301,631; P 1,301,651 + i, L 1,301,681 |

i is the table's place in `TUNING_TABLES` (mixed 0, stations 1, nits 2, tags 3, lags 4,
maniacs 5, fish247 6). The seeds are the allocation `s1b0-leaf-load-lab-checks` in
`docs/research/seeds.json`.

## Reading (fixed)

V passes the lab no-worse check if all three hold:

1. **P**: x_V - 2.5 SE_V > -2.0 bb/100, x_V the pooled "replayed 6 times" difference (V minus
   S). This is Kevin's no-worse bar of 29 Nov 2026 (CLAUDE.md): for a change that only saves
   memory, never a claim of strength.
2. **L**: LBR6-wide-T doesn't win more against V than against S: z_L = x_L / SE_L < +2.5, with
   x_L = 100 x (sum over deals of the difference in all-in equity, in big blinds) / (hands
   against V), and SE_L from the per-deal differences.
3. **R**: the repeat passes rule 1 on its own seeds.

As in Phase 7's f16 check (`experiments.md`, "Phase 7: the leaf tables' layout and f16", Part
B), the repeat is of the paired simulation; LBR is run once. A miss on any one is a fail: no
more hands, deals or seeds after it, and that option keeps counting as over 2 bb/100.
`read.py` computes every figure from the run's files.

**Reported, never judged**: each table's figure; the luck-adjusted and raw figures; the hands
where V and S part (the parting share); LBR6's actual chips and A6; the core-seconds; the
searcher's counts where a tool gives them.

## Sizes (fixed rule, figures from each variant's pilot)

- **N_V** (P and R), the same at every table, a multiple of 120 (20 decks of 6):
  N_V = max(600, 120 x ceil((3.34 x 100 x sd_V / 2.0)^2 / (7 x 120))), sd_V the pilot's pooled
  SE times sqrt(840). With sd_V right, that gives P an 80% chance to pass if V changes nothing
  (3.34 = 2.5 + 0.84). If N_V comes out above 2,400 (16,800 hands, about 21 core-hours with
  both searchers asked at every decision), the check stops before any judged hand and goes to
  the manager: it can't reach that power within the cap.
- **N_L**, a multiple of 100, at least 1,000 and at most 6,000: the largest whose two arms take
  at most 3 container-hours on 4 threads at the pilot's seconds a deal. Its MDE (3.34 SE_L,
  from the pilot's paired sd) is reported with it.
- **Each pilot's figures, the sizes they give and the projected hours go to the manager before
  any judged hand.** Nothing judged runs without the manager's go.

The pilot stops and goes to the manager if it shows a systematic problem: an illegal action, a
decision the engine couldn't replay in more than 1% of those asked, `problems` other than none
(as Amendment 1 reads it), or V losing to S by more than 3 SE at the pilot's size. The same
holds in a judged run.

## How it runs

- Beside S1b.0 (b)'s judged runs, on the same 4 cores: nothing here starts before their speed
  run ends (it needs the machine alone). Their results don't depend on load (work-based
  limits, no clock), so these processes only make them slower; they run at `nice 10`, at most
  four at a time.
- **Restarts**: each table, each LBR6 arm and each pilot writes its own file at the end. A run
  killed before then is rerun from the start on its own seed, which plays the same hands. A
  partial output is never read, and no condition is read until all its runs are done.
- The files go under `runs/` here (P-*.json, L-*.json, L-*.csv, the times), with `read.py`'s
  output, on a branch of the worker's own.

## Safeguards (CLAUDE.md, 1 Dec 2026)

1. **Trade-offs.**
   - (a) Lab scale: k10, a 64M-iteration lab file, 10-bucket leaf tables. f16's relative
     rounding is the same at k200, but how much a solve moves with it, and how much the
     opponent-only choice changes, may differ there. A lab pass supports choosing the option;
     it isn't a k200 result. Whether k200 needs its own check is Kevin's call.
   - (b) Each check's power is 80% at the cap; a miss can be noise. A miss isn't rerun.
   - (c) LBR6-wide-T is the only exploiter here. BR6 can't play against a searcher. The S1a
     lesson (`../s1a/NO_WORSE.md`): the tables can miss exploitability that a best response
     sees, and LBR6-wide-T saw most of it there.
   - (d) B is judged on its play only (above).
2. **Free check.** Each variant's pilot, at $0, on every opponent kind the reading uses.
3. **Coverage.** The training set only (ROADMAP 2.6): the seven training tables and
   LBR6-wide-T. Choosing how to load is choosing a setting, which the development (held-out)
   tables are never used for. No development, held-out or sealed opponent is used.
4. **Independent review.** Not needed: $0.

## Amendment 1 (4 Dec 2026, the manager's decisions of 01:35 and 01:36 UTC; after C's pilot, before any judged hand)

**What happened.** C's pilot stopped on the rule above: at mixed, the table's `problems` were
`all in 100bb deep preflop with KQo: 1` and `all in 100bb deep preflop with AKo: 1`.
- These come from `tools/simulate.py`'s `check_advice`, a rule-engine heuristic: an all-in
  40 bb or more deep preflop with a hand outside its top 5%.
- They are S's own play. None of mixed's 120 hands differs between V and S, so V played them
  the same way, and a preflop all-in is decided before any leaf value is read.
- The table blueprints' mixed preflop trips this flag routinely. S1a's free check on main shows
  it on every table, in both arms (`../s1a/free_check/results/tables-C-*.out`): at mixed, 16
  times in the base arm's 6,000 hands and 17 times in the other arm's 552 hands that differ;
  from 5 (nits, tags) to 79 (stations) a table in the base arm.

C's pilot's files are in `pilot_C/` (`read.json` is `read.py`'s output), run by
`run_pilot.sh` (paths as laid out in the worker's scratchpad).

**Decisions.**
- C's pilot is accepted with this flag, as a deviation from the rule (01:35 UTC).
- From B's pilot on, in pilots and judged runs, this flag counts as a stop only in hands where
  V's and S's flags differ (01:36 UTC). Every other kind of `problems` stops a run as before,
  whichever arm shows it.

**How it is read.** `compare.py` plays V's arm only in the hands where V parts from S (the
hands that differ). So its second line's "problems in its hands" are V's flags in exactly the
hands where V and S can differ. In every other hand, V's flags are S's. `read.py` reports both lines a table. The flag stops a run when it
shows on V's line; the manager then compares it with S's play in that hand. Any other kind of
problem stops it on either line.

## Amendment 2 (4 Dec 2026, after Kevin took purification off S1b's default; before any judged hand)

Kevin took P off S1b's default (#190, `../../s1b/AMENDMENT_P_OFF.md`). The lab R0 is now the
unpurified 64M lab file with N, and S1b.0 (b) is pre-registered again on it. The manager (01:50
UTC): C's judged runs move to that file once S1b names it, with sd_V checked on it again; B's
pilot is repeated on it before any judged B hand. S1b named the file at 01:52 UTC.

**The files** (in place of "The agents"' files; everything else there stands):
- `lab_n.bps`: the unpurified 64M lab file, sha256 `f9d4ea259856353bc10b254fc781417da528253e4f5650e8f47ed2ff5f3dc97b`,
  read with `read=never-all-in` as before.
- `lab_n.bps.leaf`: its leaf tables, built for S1b by `search leaf --lanes 16 --deals 20000`
  with the 92c2147 binary (sha256 `7c2042ac...f89`), sha256
  `3948899e78977ebb292829fbaea3ba2761a79a966a20ab7a6142f659a584675d`.
- S becomes
  ```
  search6:lab_n.bps?read=never-all-in&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&leaf=lab_n.bps.leaf&map=1
  ```
  C and B are S with `&leaf-values=f16` and `&leaf-choice=opponent`, as before. The binary and
  bindings stay #183's (fd287da, now on main), both arms of every comparison on the same ones.

**Pilots again, on lab_n** (never pooled, at most four processes, nice 10; the same shape as
"pilot"): C's tables 1,301,633 + i and LBR6 1,301,640; B's tables 1,301,683 + i and LBR6
1,301,690. Each variant's sizes come from its own pilot here by the fixed rule in "Sizes", and
go to the manager with the hours before any judged hand. The stop rule reads as Amendment 1
says.

**Judged seeds**: unchanged, as "Conditions" lists them. None of them has been played.

**The pilots on the purified file** (`pilot_C/` and `pilot_B/`) stay as they were run: pilots, reported,
never pooled, and not used for the sizes.

**Order**: after S1b's timing pilot on lab_n (which needs the machine alone), and not while S1b's
speed run for lab_n runs (it needs the machine alone too). Beside S1b's other judged runs they
only make those slower (work-based limits, no clock).

## Amendment 3 (4 Dec 2026, after #192; before any judged hand)

The manager adopted #192's misread fix: agents built from now read with
`never-all-in+near-all-in`, (b)'s lab R0 included (S1b, PREREG_N.md, #190). The manager (02:33
UTC) chose that C and B follow (b)'s S.

**The build**: main at #192's merge, 4add526 (`search` built with `--locked`, sha256
`c5a85f73d35e070ffcf6dbf964c82bf66058f25145c52d918aa37c5b80053b1e`; its bindings, on
PYTHONPATH only, `cf5f930464e1627ada318e09909e963e0dceca6ff866ddfa9dde583478dd7404`; its
tools). The same build S1b's runs use. Both arms of every comparison run on it.

**The agents**: the files stay Amendment 2's (`lab_n.bps`, `lab_n.bps.leaf`). Both arms read
`never-all-in+near-all-in`:
```
search6:lab_n.bps?read=never-all-in+near-all-in&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&leaf=lab_n.bps.leaf&map=1
```
C and B are S with `&leaf-values=f16` and `&leaf-choice=opponent`, as before.

**Pilots again, on this build** (never pooled, at most four processes, nice 10; the shape of
"pilot"): C's tables 1,301,641 + i and LBR6 1,301,648; B's tables 1,301,691 + i and LBR6
1,301,698. Each variant's sizes come from its own pilot here by the fixed rule in "Sizes", and
go to the manager with the hours before any judged hand. The stop rule reads as Amendment 1
says.

**Judged seeds**: unchanged, as "Conditions" lists them. None of them has been played.

**Amendment 2's pilots**: C's on `lab_n.bps` with N alone (`pilot_C_n/`) is kept as a pilot
only (the manager): it ran in full and is reported, never pooled and not used for the sizes.
B's was not run.

**Order**: after S1b's registered timing pilot on this build, which needs the machine alone.

## The go and the sizes (4 Dec 2026, the manager's decisions of 08:34 UTC; before any judged hand)

Amendment 3's pilots (`pilot_C_nn/`, `pilot_B_nn/`; `experiments.md`, Phase 8b) gave these
sizes by the rule in "Sizes".

**C: go**, at the rule's sizes, $0, in the container, below S1b's judged runs:
- P and R: N_V = 600 hands a table (the floor; the formula gives 240).
- L: N_L = 1,000 deals (the floor; the 3-hour fit is 400 deals). L takes about 6 container-hours,
  and its MDE is about 45 bb/100 at the pilot's sd.
- Seeds as "Conditions" lists them: P 1,301,611 + i, L 1,301,632, R 1,301,621 + i.
- Run by `run_judged.sh C` (paths as in the worker's scratchpad). P and L run together, and R
  starts only once P has passed. Every rule of "Reading" and "Sizes" applies, with Amendment 1:
  a miss stops everything at once, and so does a systematic problem. The outputs go to
  `judged_C/` (P, L) and `judged_C_R/` (R), with `read.py`'s readings.

**B: stopped, as the rule says.** Its N_V is 17,040 hands a table, over the 2,400 cap. The
manager: no spend and no amendment. B keeps counting as over 2 bb/100. At the cap, P's chance to
pass if B changes nothing would have been 11%. B is revisited only if it becomes the leading
design, and then as a costed plan for Kevin.
