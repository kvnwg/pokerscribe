# The mend for tiny bets (`tiny-first`): copies and the two attackers

26 December 2026, $0, for the manager. The plan is `docs/research/runs/adapting/PLAN.md` on `claude/people-kind-1`, step N (4) with the form of step Q; the code is that branch's `cb887b875`, the program its `others.sh`. `big-tree`'s small form (sha256 `05a2ae68...`) with 200 card groups. Mended minus plain, on the same cards, bb/100, ± one standard error.

**By the plan's rule both attackers pass: neither wins more from the mended file by 2 errors.** The one who can bet tiny wins much less, for the other nothing changes. Complete, 10:06 UTC.

| Table | Plain | Mended minus plain | Size |
|---|---:|---:|---|
| Among five copies of the plain file | | **0, to the last digit** (the rule never fires there) | 300 sessions of 300 hands |
| The attacker with any bets (`wide-t`), five of the file | +328.42 ± 5.34 | **-57.90 ± 3.26: he wins less** (+270.52 ± 6.41) | 22,000 deals |
| The attacker with ordinary bets (`fcpa6`), five of the file | +40.20 ± 1.35 | **0, to the last digit** (he never bets tiny, so the rule never fires) | 100,000 deals |

- **The attacker with any bets wins a sixth less from the mended file** (z 17.8). 12,309 of the 22,000 deals came out differently. 0 illegal moves on either side.
- **What that doesn't say:** he still wins 270. After the flop this attacker knows one tiny bet, the smallest allowed, and then a fifth of the pot. Sizes between the two weren't tried here.
- The two zeros say that the mend breaks nothing where nobody bets tiny. They are no evidence that it is good.
- The rows: `wide-t.csv.tar.xz`, `fcpa6.csv.tar.xz`. Read with `pair.py PLAIN.csv MENDED.csv` (all-in equity, error by deal).
