# Step 3's IW run at -30,000: the trigger, read before the run (3 Dec 2026)

`savings_declared.md`, section 4, gave IW one candidate line above the A/B's, **-30,000 on the
lab**, and a lab training run for it only if two readings of the branches came out a given way.
Both are read here before the run starts.

| Condition | Reading | Met |
| --- | --- | --- |
| Plain at -3M: production estimate under 15% | (i) 6.7% of nodes from 128M (ceiling (ii) 14.6%) | yes |
| IW at -30,000 saves at least 5 points more than at -300,000 at A64 | nodes 59.8% against 20.8%; CPU 49.9% against 6.1% | yes |

So it runs: `pruning_w30k.json` (the A/B's W spec, its seed and settings, with the line at
-30,000), 64M iterations on this container's 4 cores, alone, with the A/B's binary; then BR6 with
the A/B's settings (`run.sh`). One run: a screen (look 1 of `EVALUATION.md`), read beside the
A/B's P and W and the free check's I and A. Reported, not judged. What it reads: the training
time and nodes an iteration (the saving a run at this line gets over its own course, against P and
W at -300,000), the pruning counters and regrets from the checkpoint (as the A/B's readings 1 and
2), and BR6.

**Added before the run's first reading (3 Dec, 05:40, the run not yet started): quality at
matched compute.** BR6 at 64M compares the arms at matched iterations; the refocus asks for
quality at matched compute. So the run is then resumed to N iterations, N = 64M times W's training
seconds (3,373.2) over this run's training seconds to 64M, rounded up to the next million, and BR6
is read there too with the same settings. Both readings are reported. The resumed part's timing is
not read (it may share the cores with the Leduc runs), only its iteration count.
