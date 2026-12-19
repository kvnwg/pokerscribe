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
