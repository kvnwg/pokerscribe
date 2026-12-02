# S1a: the memory layout's no-worse run: its free check, and what it found (2 Dec 2026)

For Manager Fred, and through him Kevin. ROADMAP 4.1 item 4 and its gate row (`docs/research/
ROADMAP.md`, section 3: "`six-lean` trained in the new layout to Mark 3's iterations against
Mark 3"). **Nothing launched or paid, and no cloud run is proposed.**

**What the free check found.** Pluribus's layout keeps no average strategy after the flop: the
strategy there is the mean of snapshots of the current strategy. At lab scale (the cloud's spec
scaled by 1/16, k10 tables) that mean is far more exploitable than the full average:

| BR6 (a best response on the menu, 256M iterations, valued on 1M hands) | bb/100 |
| --- | ---: |
| The index run's file I | +3.89 ± 1.19 |
| A second index run A (the control: two trainings of one spec) | +5.51 ± 1.19 |
| The first plan's schedule C (12 snapshots from 20M) | +43.27 ± 1.98 |
| The revised schedule (16 snapshots from 4M) | +38.48 ± 1.87 |
| The same, each all-zero snapshot counted as uniform | +37.20 ± 1.88 |
| All 32 snapshots from 2M (the trainer's own file) | +18.91 ± 1.55 |
| The current strategy alone (one snapshot) | +494.17 ± 2.86 |

(± is the valuation's SE only; the response's own training adds noise, which the control
bounds: I and A, trained apart, read 1.6 apart.) The arena among index files and the seven
training tables saw none of it, and LBR6 fcpa6 saw only a few bb/100 (below): the trainer's own
file reads as I's equal to both (LBR6 fcpa6 -0.30 ± 2.49 against I, the arena -0.01 ± 0.59), yet
BR6 finds 15 bb/100 more in it, and the current strategy alone held its own in the arena (+1.17 ±
0.62) at +494 bb/100 to BR6. LBR6-wide-T saw
most of it (against C minus against I +25.3 ± 9.9 bb/100, z +2.56, so it wins more at the 2.5
bar; against the revised schedule +22.9 ± 10.0, z +2.30). (Corrected 2 Dec 2026, after the
full-average lab run: A, the second index run, read on the same deals afterwards, is +28.4 ± 10.8 above I (z +2.62), and C minus A is -3.1 ± 11.1. So this C minus I is within the spread of two index runs and is not
evidence; the fail rests on BR6. `full_average/RESULT.md`.) **So the snapshot mean fails
at lab scale, whatever schedule this run could give.** Without it, the layout saves no memory
(the index meets only a tenth of `six-lean`'s sets), so S1a's aim, Pluribus's memory for R1's
bigger tree, is not met by this layout as built.

**Proposed instead, Kevin's call: keep the full average everywhere in the new layout.** The
layout can hold strategy sums for every set (cfr supports it; blueprint fixes them to the
flop today). Then training is the index's own algorithm, bit for bit on one thread, and the
strategy file is the index run's byte for byte: play cannot change, so no no-worse run is
needed for strength. What changes is speed and memory:

| `six-lean` k200 at 1,024M | Index (Mark 3, measured) | New layout, average everywhere (model) |
| --- | ---: | ---: |
| Training | 10.57 GB | about 37.5 GB (12 bytes a slot, 35.3 GB, plus the base) |
| Peak with an export | 31.3 GB | about 55 GB (the file 5.9 GB and the weights 11 GB on top) |
| Checkpoint | about 6.8 GB (estimated) | 35.3 GB: a save of about 70 s at 0.5 GB/s |
| Speed | 1.03 h of training | not measured with sums everywhere; +46 to +63% without them (k10 lab) |

The trade-off, stated: about +27 GB in training (+24 GB over the layout as built) and +24 GB
at the peak, both inside the 128 GB machine; checkpoints five times bigger, so a Spot stop
without its 2-minute notice cannot save (the 30 s don't fit 70 s) and loses up to one timed
save (45 minutes); with the notice the save fits and the upload of 35 GB may not. For the gain
(speed) only a measurement tells: first $0 on the k10 lab (the option is a small change, its
proof the index's file byte for byte), then, if it holds, a short k200 bench on the cloud
(under $1, its cap to Kevin). It does not help R1: at 7 to 8 times the slots it needs 260 GB
or more, where the index needs a fraction of that. For R1 the index stays, unless a cheaper
average than the snapshot mean is found (a strategy question, paused under Kevin's 2 Dec rule).

**A lesson for the gates (coverage, safeguard 3).** The arena among blueprint copies and the
rule-bot tables cannot see exploitability on the menu: even the current strategy alone held its
own there (+1.17 ± 0.62 among five I) while BR6 wins +494 bb/100 against it. LBR6 fcpa6 saw a tenth of it. LBR6-wide-T seemed to see most of it (z +2.56 at 3,000 deals), but
two index runs differ there as much (corrected 2 Dec 2026: A minus I z +2.62,
`full_average/RESULT.md`). A change to the strategy's form (an average, a compression, a
rounding) needs BR6 in its gate, and LBR6-wide-T beside it, read against two reference runs.

## The free check (2 Dec 2026, $0, this container's 4 cores)

Scripts, declarations, logs and results: `free_check/` (its README). Lab: `six-lean`, six
players, 100bb, the k10 tables, the cloud trainer's settings scaled by 1/16 (linear to 17.5M,
pruning from 8.75M, the same thresholds and floor), 4 threads, seed 1. Three runs to 64M: the
new layout with a snapshot every 2M from 2M (so any schedule can be read from it, by a scratch
tool that averages any subset as the trainer does; on all 32 it gives the trainer's own file
byte for byte), the index (I), and a second index run of the same spec (A, the control for the
run-to-run difference). Readings declared before any 64M result (`free_check/declared.md`);
each later reading declared before it was read (`free_check/declared2.md`, parts 2 to 5). The
first plan's candidate C was the image of F = 320M, E = 64M: 12 snapshots, 20M to 64M.

**Training.**

| | New layout | Index (I) | Index again (A) |
| --- | ---: | ---: | ---: |
| Iterations a second, 4 threads | 26,459 | 16,200 | 18,287, then 15,706 |
| Information sets held at 64M | the layout's 75.5M | 11.77M (15.6%) | 11.80M (15.6%) |
| Information sets the file plays | 8.86M | 11.76M | 11.79M |
| Resident at the end; peak with the export | 1.32 GB; 2.37 GB | 1.10 GB; 1.72 GB | 0.99 GB; 1.64 GB |
| Export at 64M | 16.5 s (31 snapshots read back) | 1.9 s | 1.9 s |

A was stopped at 12,956,388 iterations by the container's 2-hour limit on a background command
(SIGTERM; it saved) and resumed from that checkpoint.

**The declared readings, on C:**

| Reading | Result | Declared rule |
| --- | --- | --- |
| Arena, C among five I, 400,000 deals | +0.44 ± 0.41 bb/100 (x - 2.5 SE -0.59; AIVAT +0.42 ± 0.28); repeat -0.16 ± 0.41 (-1.18; AIVAT +0.15 ± 0.28); control A: -0.50 ± 0.40 (-1.51) | passes |
| LBR6 fcpa6, 20,000 deals a file, A6, against C minus against I | +3.99 ± 2.53 (z +1.58); repeat +6.03 ± 2.57 (z +2.35); pooled +5.01 ± 1.80 (z +2.78). Control A minus I: -0.52 ± 2.46, +1.67 ± 2.46, pooled +0.57 ± 1.74. LBR6 wins 35.7 and 39.6 against I | each reading passes (z < 2.5); systematic |
| The seven tables, 6,000 hands a table, C against I | pooled +2.15 ± 2.40 (z +0.90); no table below z -0.22 (paired sd 491 a hand) | not powered at this size; nothing seen |
| BR6 (reported) | I +3.89 ± 1.19, A +5.51 ± 1.19, C +43.27 ± 1.98 | reported |
| LBR6-wide-T, 3,000 deals (reported) | I +312.1 ± 11.0 (A6); C +337.4 ± 11.4; C minus I, paired by deal, +25.3 ± 9.9 (z +2.56) | reported (it would fail the LBR condition). Corrected 2 Dec 2026: A minus I on the same deals is +28.4 ± 10.8 (z +2.62), C minus A -3.1 ± 11.1 |

The declared stop rule (ROADMAP section 8) stops a launch when "anything systematic shows":
LBR6's excess on both seeds, with the control flat, stopped the first plan before BR6 was read.

**The schedules** (declared reading 6 and the post-hoc ones of `declared2.md`): LBR6 fcpa6
against each, minus against I, on the same 20,000 deals (seed 1,301,905; the fresh seed
1,301,906 where given), and the arena among five I (200,000 deals; C's is 400,000 on its own
seed).

| Snapshots after the flop | Count | LBR6 minus I | on fresh deals | Arena |
| --- | ---: | ---: | ---: | ---: |
| 64M only (the current strategy) | 1 | +33.62 ± 2.66 | | +1.17 ± 0.62 |
| 32M to 64M, every 8M | 5 | +9.09 ± 2.55 | | +0.71 ± 0.59 |
| 8M to 64M, every 8M (post hoc) | 8 | +4.67 ± 2.57 | +5.33 ± 2.63 | -0.08 ± 0.59 |
| 20M to 64M, every 4M (C) | 12 | +3.99 ± 2.53 | +6.03 ± 2.57 | +0.44 ± 0.41 |
| 4M to 64M, every 4M (post hoc) | 16 | +1.10 ± 2.53 | +2.29 ± 2.57 | +0.24 ± 0.59 |
| 32M to 64M, every 2M | 17 | +6.03 ± 2.51 | | +0.71 ± 0.58 |
| 18M to 64M, every 2M | 24 | +3.93 ± 2.51 | | +0.41 ± 0.58 |
| 2M to 64M, every 2M (the trainer's file) | 32 | -0.30 ± 2.49 | +1.04 ± 2.57 | -0.01 ± 0.59 |
| A, the control (the full average) | | -0.52 ± 2.46 | +1.67 ± 2.46 | -0.50 ± 0.40 |

Between files on the same deals the noise is smaller (the files are alike): 18M every 2M minus
C -0.06 ± 1.24; 2M every 2M minus 18M every 2M -4.23 ± 1.39 (z -3.04); 4M every 4M minus C
-2.89 ± 1.45, and on the fresh deals -3.75 ± 1.36. So for LBR6 starting the snapshots early
mattered and more late ones did not; a rule declared before the confirmation chose 16 from 4M
(+0.61 ± 2.53 against A on the fresh deals; 8 from 8M read +3.66 ± 2.55 and failed it), and
the plan was revised to it (the cloud's F = E = 64M). Its other readings: the tables pooled
+1.82 ± 2.43 (z +0.75, nothing seen); LBR6-wide-T +335.0 ± 11.5, against I +22.9 ± 10.0 paired
(z +2.30); BR6 +38.48 ± 1.87. BR6 overturned the revision.

**The zeros.** A snapshot stores all zeros at a set whose regrets have no positive part (the
export writes nothing there; play reads zeros as uniform, as training plays such a set), and
the mean sums the stored integers, so such a snapshot counts as absent rather than uniform.
3,075,163 sets after the flop are zero in some of the 16 snapshots and not in others. Counting
those zeros as uniform changes 4.66M sets of the file, LBR6 by +0.03 ± 0.08, BR6 by -1.3: not
the cause. (If the snapshot mean is ever used, zeros should count as uniform, since that is
the training's current strategy; a one-line change to `Snapshots::average` with a test.)

**Why**, a guess, not tested: the current strategy after the flop is close to pure at many
sets (regret matching plays only the actions with positive regret), so the mean of a few dozen
of them is still lumpy where the full average, over every iteration, is smooth; a best response
on the whole menu finds the lumps, a one-step probe with two bet sizes (fcpa6) mostly does not.
Pluribus averaged about 54 snapshots and searched in real time after the first round, which
repairs the strategy where play goes; our blueprints are also played without search.

## Kept from the plan (for any later candidate)

- **The measurement**: the arena (1M deals), LBR6 fcpa6 (100,000 deals a file, paired by deal,
  fails at z +2.5), the seven tables (150,000 hands a table, sized from the paired sd of about
  490 bb/100 a hand: a candidate as good as Mark 3 passes a reading with chance 95%), each
  repeated on fresh seeds, BR6 and LBR6-wide-T beside; and now BR6 judged too, paired against a
  control index run where one exists. Its seeds would come from the block ROADMAP.md reserves
  for this gate (1,301,001 to 1,301,100, a run and its repeat; `roadmap-s1a-memory-layout` in
  `seeds.json` once PR #136 is merged), fixed at the gate's pre-registration.
- **`trainer-dense.json` and `cloud-dense.env.example`**: the training run as revised (snapshots
  from 64M every 64M), kept for the record. Not proposed: no cap is set, so `check` and
  `launch` refuse them.
- **Memory, corrected**: at Mark 3's scale (10.5% of the sets met) the layout as built holds
  about 3.5 GB more than the index in training (about 14 GB against 10.57) and peaks about the
  same (31 GB with an export); the free check's lab showed the same at 64M (1.32 against 1.10
  GB at the end, 15.6% met). The index costs 51 to 52 bytes a met set, the layout 8.7 bytes for
  every set, so the layout saves memory only past about a sixth of the game met. On the cloud's
  machines huge pages are "always", so the arrays are resident whole; with 4 KiB pages they
  would follow the sets play reaches (measuring it needs the arrays marked `MADV_NOHUGEPAGE`,
  a small change, proposed before R1 is sized).
- **The 30-second warning at k200** (the layout as built: 11.88 GB checkpoints, about 23 s at
  the 0.5 GB/s Mark 3's run saved at): the 120 s notice fits the save and the upload; without
  it the 30 s fit the save, barely. A save cut short leaves the previous checkpoint whole
  (written under a temporary name, then renamed), and the run resumes from the newest whole one
  (the disk's, or the bucket's if newer): at most one 64M interval (about 3 minutes) and the
  restart are lost, and a snapshot due at that checkpoint is written on resume (`catch_up`).
  With the average everywhere (35.3 GB checkpoints, about 70 s) the 30 s don't fit, as above.

## The four safeguards, for the proposal

1. **Trade-offs**: the average everywhere costs memory (above) for speed not yet measured;
   its cost to play is 0 bb/100 by proof (the index's file byte for byte on one thread; on 64
   threads two runs differ as any two index runs do, measured above: the arena -0.50 ± 0.40,
   LBR6 +0.6 ± 1.7, BR6 +1.6). The snapshot mean's cost to play, now measured at lab scale:
   about +33 bb/100 to BR6.
2. **The free check**: above. It stopped the plan.
3. **Coverage**: the lesson above; BR6 joins the gate for any change to the strategy's form.
4. **Independent review**: none needed: nothing paid is proposed (the k200 bench, if ever,
   under $1).
