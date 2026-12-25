# Running notes (folded into the README at the end)

- 19 Dec, 19:08 UTC: S_1's first session was stopped (SIGTERM) at 13,498,700 iterations to restart
  the queue under the train.py that keeps seed-1 checkpoints. The trainer exported
  strategy-13498700.bps on the stop; train.py logged it as exit 0 with no sha256 (first line of
  results/train.jsonl). That file was deleted, never read.
- 19:31 UTC: S_1's resumed session reached 32M and wrote strategy-32000000.bps (sha256
  92329290c7adb9ce16bcdb2338d3757f88d332344e1916308a9ab827294f1779) and its checkpoint, then
  exited 1: the trainer measures the change from the previous export named in latest.txt, the
  deleted 13.5M file. The queue stopped there (second line of results/train.jsonl). Fixed at
  21:30 UTC by pointing latest.txt at the 32M file and restarting train.py; S_1 resumed from its
  32M checkpoint. About two hours of container time lost. Nothing read.
- **20 to 22 Dec 2026, the usage stop.** The weekly Claude usage limit stopped this session on
  20 Dec at about 06:30 UTC. The training queue and the readings loop kept running until the
  container was reclaimed, between 07:27 UTC (L2W_1's last checkpoint, 20 minutes into its 32M to
  64M stage) and 07:47 UTC. By then S_1, M_1, L2_1, MW_1, MI_1 and SW_1 had their 64M files and
  every seed-1 reading except L2W_1's had landed; no reading was cut short (no partial report,
  the last step logged ended with exit 0). The scratchpad survived the restart: K10, every
  strategy file, the checkpoints and the raw rows. On 22 Dec at 18:07 UTC train.py and
  readings.py were restarted unchanged; L2W_1 resumed from its 07:27 checkpoint and the queue goes
  on as section 8 of PREREG.md says. Binaries checked against results/binaries_sha256.txt.
  Gap: about 59 hours. Lost: L2W_1's work after its 07:27 checkpoint (under 20 minutes). After the
  restart the readings loop found only L2W_1's readings missing for seed 1.
- **A glimpse, 22 Dec.** While checking what survived, printing the last lines of
  results/steps.jsonl showed the stdout tail of the SW_1 table reading (one line of its replayed
  figure). Nothing has been analyzed; every rule was fixed in PREREG.md before any reading, and
  nothing was rerun or chosen because of it. Later checks print step names and exit codes only.
- **For the README, asked by the manager on 22 Dec (no new runs, no change to PREREG.md or the
  queue).** A short section on what this screen can and cannot tell apart as the cause of the
  multiway limped leak: (a) sizes missing from our multiway menu, (b) translation of off-menu
  bets, (c) too few training visits to those pots, (d) card buckets. The mechanism lane's menu6
  result shows that the exploiter needs those sizes. It does not show that a pot raise on our
  menu fixes the leak: say that only if MW and SW show it. End with the cheapest $0 follow-up
  that would separate what is still mixed together, with its cost in container hours.
- **22 Dec 2026, a container restart.** The container was restarted at 20:10 UTC, for a reason not
  known here. S_2 had its 64M file and all its own readings; M_2 was in its first stage. No reading
  was running. train.py and readings.py were restarted unchanged minutes later and M_2 resumed from
  its 20:06 checkpoint. Lost: a few minutes of M_2's training.
- **From the manager on 22 Dec, for the write-up (no change to the registered arms or rules).** The
  mechanism lane (#303) split LBR6's pot size by use with `potbet6`. In limped pots of three or
  more the pot-size first bet adds +0.01 ± 0.23 (M) and +0.25 ± 0.15 (L2); the pot-size raise adds
  +3.99 ± 0.31 (M) and +1.92 ± 0.21 (L2). So the raise is the suspect, and it is what MW, SW and
  L2W train against. Check these figures against #303 before quoting them. Say plainly whether
  training the raise closes that gap, and keep "sensitive to the attacker's raise" apart from
  "adding the raise repairs it". This arrived before any figure here was analyzed.
- **24 Dec 2026, part B.** `rung.py` ended at 19:23 UTC with every step at exit 0, no container stop since 22 Dec
  20:10. S, M, MW and R's readings were on disk from 05:15 and stayed unread. `rung_analyze.py --part B` was
  run once at 19:25. `after_b.py` was written after that reading (comparisons with SW and L2W, no rule uses them).
- **24 Dec 2026, the bigger tree's check** (`docs/research/runs/big_tree/free_check/AT_256M.md` on main, #343). It asks for S_1,
  M_1 and MWI_1 at 256M to be played at ten weaker tables after the readings above. Run from a separate worktree
  of main, as that page says, started at 19:26 after part B had been read and committed.
  Ended at 19:59 UTC, reader exit 0, read once. `after_bigtree.py` was written after that. The first write-up of
  part B (pushed about 19:34) said MWI "keeps all of limping's strength". The finer figures don't support "all", and
  the README, `experiments.md` and the PR were corrected the same evening.
