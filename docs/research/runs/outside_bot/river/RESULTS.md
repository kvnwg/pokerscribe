# The outside bot's file with search on the river: it fails

24 December 2026, $0, two free cloud machines. **Failed by the rule (`PLAN.md`), read once, with every session played.**

**Search on the river makes the outside bot's file B better only against copies of itself.** Among our own lab file's players it is behind plain B, and at the `learned`
table it clearly loses. So it doesn't go into tonight's exam, and the next match, council and river search together on B, wasn't started.

| Table, one seat of six | Sessions of 300 hands | Plain B, bb/100 | With river search, minus plain B | Asked for | |
| --- | --- | --- | --- | --- | --- |
| `copies`: five plain B | 2,200 | -1.14 | **+3.63 ± 0.58** | | |
| `ours`: five of our lab file | 2,200 | +7.80 | **-1.26 ± 0.58** | above 0 | no |
| Both strong tables together | | | +1.18 ± 0.41 | 2.5 errors ahead | yes, 2.9 |
| `formula` | 1,600 | +28.22 | -0.19 ± 0.49 | minus 2 errors above -1 | no, -1.17 |
| `amateur` | 1,600 | +13.33 | +0.06 ± 0.58 | the same | no, -1.10 |
| `learned` | 3,200 | +30.90 | **-1.64 ± 0.41** | the same | no, -2.46 |

± is one standard error. No illegal move. Each table has exactly its planned sessions, none twice.

## What it says

- **It fails without my own added condition too.** The weak tables alone refuse it. `learned` is a real loss (4.0 errors). At `formula` and `amateur` it is about level, and the error is too
  large to say more: 1 bb/100 of true gain was needed there to pass with good chances.
- **The gain on the strong tables is all from the copies.** Against five of itself, river search wins 6.3 errors. That is no strength by itself (`CLAUDE.md`), and here
  one can see why: where the others play another way, the gain is gone.
- **A likely reason, not tested:** the search guesses the others' hands by asking what B would have done. Copies of B do exactly that. Others don't, so it answers hands they don't
  have. The 20% of blind guessing was meant to soften this, and here it isn't enough. The other suspects are bets of a size that B's game doesn't have, and the search's bet sizes, which aren't B's own.
- **It says nothing about river search on R4.** That is the search session's own match, with other files (`../../search_next/river/`). It has the same rule at the weak tables.

## Small print

- **Attackers can read this version:** wide-T played 48 deals against five of them on the real file, 66 seconds on 4 threads, no illegal move, nothing unsolved. What it won wasn't looked at.
  fcpa6 wasn't tried: `search lbr6` doesn't take B's own file as fcpa6's play before the flop, and the exam doesn't need that.
- **The second machine** played sessions 0 to 999 of `formula` and `amateur`, this one everything else. Both pushed changes of the plan (the sizes of the weak tables, who plays what) were
  made before anything was read.

Raw results: `results/strong.jsonl` (this machine, all its tables) and `results/weak.jsonl`. Read them again: `python3 -I read.py results/strong.jsonl results/weak.jsonl`.
