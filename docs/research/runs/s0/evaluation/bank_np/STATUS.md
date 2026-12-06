# E1b status: done (6 Dec 2026, 14:56 UTC)

The bank finished at 14:56 UTC, and the pre-registered analysis ran unchanged (`analysis.txt`).
The results are in `docs/research/experiments.md`, "S0: E1b, the no-pruning lab bank, results
(6 Dec 2026)". This file keeps the record of the interruptions.

- **Resumed 6 Dec 2026, 09:54 UTC.** Kevin allowed usage up to 95% of the week's allowance,
  relayed by the manager.
  - The scratch directory survived the pause.
  - The five trained files' and the binaries' sha256 matched the table below.
- **Restarted 12:46 UTC.** The container had been reclaimed while the session was idle; see
  "Interruptions".
- **N4's remaining readings and all of N5** ran from 12:46 to 14:56 UTC.

The record of the pause follows.

## The pause (4 Dec 2026, 04:35 UTC)

Paused by Kevin's decision of 4 Dec 2026 (relayed by the manager): his weekly Claude usage is at
72%, so the work waits for the reset on Tuesday 8 Dec. The bank was stopped between steps; nothing
has been read or analysed. The pre-registration is `docs/research/experiments.md`, "S0: E1b, the
no-pruning lab bank, pre-registered (3 Dec 2026)".

## Done

- **N0 to N3:**
  - trained to 64M;
  - every reading done: LBR6-wide-T on both deal sets, fcpa6 on both seeds and BR6;
  - for N1 to N3, also the arena and the seven tables.
- **N4:**
  - trained to 64M;
  - LBR6-wide-T on seed 1,301,909 done.
- **Results:** every finished step's result is in `results/` (`sync.sh`).

## Not done

- **N4:**
  - LBR6-wide-T on seed 1,300,911. It was stopped 30 seconds in and its partial output deleted,
    so it reruns in full.
  - fcpa6 on both seeds.
  - The arena and the seven tables.
  - BR6.
- **N5:** everything.
- **The analysis and the write-up.**

## Interruptions

- **Container restart, 4 Dec, about 00:58 UTC**, during N2's 32M-to-64M stage (started 00:37:58).
  - The stopped stage wrote nothing: the checkpoint and `latest.txt` stayed at 32M.
  - The binaries' sha256 were unchanged.
  - The driver restarted at 00:59:17 and reran that stage from the 32M checkpoint. Every stage is a
    separate trainer run from the previous checkpoint, so this is the path every member takes.
  - `steps.jsonl` shows `train-N2-64000000` twice. The training speed comes from `train-N2.jsonl`,
    which has only the completed run.
- **This pause**, 4 Dec, 04:35 UTC, during `lbr6-widet-N4-1300911`:
  - the driver and that LBR6 run were stopped;
  - no trainer was running.
- **The container was reclaimed after the resumption**, 6 Dec, soon after 09:54 UTC.
  - The driver was a detached process, and no harness-tracked task was running, so the session
    counted as idle.
  - Nothing ran: the restarted LBR6 reading left only an empty `.out`, which was deleted.
  - Restarted at 12:46 UTC. A tracked background check now keeps the container alive while the bank
    runs.
  - About 2 h 50 min of wall time was lost, at $0.

## Files at the pause

These are in this session's scratch directory, which the container may not keep. Under the manager
decision of 3 Dec, strategy files are not kept in the repository. The sha256 below let a retrain
be checked.

| Member | `strategy-64000000.bps` | `checkpoint.ckpt` (after 64M) |
| --- | --- | --- |
| N0 | cec971ca59bf9fb0b9ddc78738b5cae66237f0c7c89867e5a0705c3ed0ddae60 | 2910fef1ae4dd6a63fd63d9e1407d7ec0360f3240bcb3039adf64f06788e1efc |
| N1 | 5a9fbf0731de7092f1aa62e27beafc2ab104faca9f20758b05e7b21ca71fa4f9 | affcbaa13820febbe741635cb54db87775118bf02ed017d26a1f494d6f5fb1dc |
| N2 | be4d9d1cde3528ba518d4b5e2ddca5d683d0c6ed60902d213f04c5a445fbe612 | 340aa3da6dd509cd45d6adb3af3d9b67927fc8f5b4109738fc62097614052c24 |
| N3 | 433f5f20f0600af15a9a88b405f8d7b7432b72022be13b75b703c45916caca4c | 1be60fa3df22609dfc07a42caa94d527e4e7c19d7f0b9af8dbf1f13c2338968c |
| N4 | 8e65629626429350d4b822334de605042793846777aed34d2b47609c2b38db36 | 25e6a8881ea3e669c340ed79da4885ca6a0e5a74701cbcd327c4360243a89802 |

Compare a retrain by `checkpoint.ckpt`. A strategy file's header records its training seconds, so
its sha256 differs between runs even when the strategy is the same (`results/trainer_check.txt`).

## Resuming

**If the scratch directory survived** (`$SP/bank_np/runs/N0` to `N4`, `$SP/bank_np/bin`,
`/root/abstraction/k10`, `$SP/venv`):

```
cd docs/research/runs/s0/evaluation/bank_np
BANK_OUT=$SP/bank_np/results setsid nohup ./run.sh >> $SP/bank_np/run.log 2>&1 < /dev/null &
```

Here `$SP` is the scratch path in `run.sh`. The driver skips every finished step and starts at
`lbr6-widet-N4-1300911`. About 2.5 container-hours remain: N4's readings about 0.8 h, N5 about
1.7 h.

**If it did not survive:**

1. Rebuild the binaries from main at 0107730 and check them against `results/binaries_sha256.txt`.
2. Rebuild k10 as `../bank/results/k10_build_log.jsonl` records it, and check it against
   `results/k10_sha256.txt`.
3. Rebuild the Python environment as `python.yml` does.
4. Retrain N0 to N4 from `specs/`, about 45 minutes each, and compare each `checkpoint.ckpt` with
   the table above.
   - The trainer check reproduced a checkpoint byte for byte on one thread.
   - Four-thread training doesn't repeat bit for bit (E1's results entry in `experiments.md`), so
     a retrain would most likely be a new run.
   - If a member's checkpoint differs, it is a new run:
     - its readings rerun;
     - for N0, so do every member's arena and tables, which use N0 as the reference.
5. Restart the driver as above.

The cost stays $0 either way.
