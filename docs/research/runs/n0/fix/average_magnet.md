# The average magnet tried on 3-player Kuhn (development runs A1 and A2, seed 1,304,503)

`logs/A1.json` and `logs/A2.json` are the two configurations, run by `devrun.py` with an
uncommitted change to `tools/n0/train.py` that was reverted when both runs failed (the
committed `train.py` has no `"average"` magnet). The change, for the record:

- `Config.magnet = "average"`: the magnet is the run's linear reach-weighted average (the table
  the gate scores), refreshed at every snapshot (A / 1024 decisions) and on resume.
- At each snapshot: `magnet_table = log(max(avg.policy("linear"), 1e-300))` on legal actions.
- In the rollout, the magnet's log-probabilities are the table's rows for the sets visited
  (looked up by information set key), and the loss is train.py's moving-magnet loss
  (α KL(π, ρ) in place of -α H(π)).

Both runs used α constant (0.05 in A1, 0.1 in A2), β and the learning rate as D1. A1 collapsed
(policy entropy 0.03 to 0.07 from 2^20 decisions on, against 0.69 at the start; last iterate 0.25 at 2^21 and 0.43 to 0.73
after, the average rising to 0.50 by 2^23); A2 stalled (last iterate and average 0.16 to 0.19
from 2^20 to 2^23 decisions) (`logs/dev_k3_A1.log`, `logs/dev_k3_A2.log`). Both were stopped. The
exact flow of the same rule (`mflow.py --rule avg`) converges on 3-player Leduc at τ 0.3 (the
average 0.018 at time 220, `logs/l3_mflow_avg_0.3.log`), so the failure is the network
version's: it anchors to its own poor early average.
