# The finer cards for `five` on machine 3: how the run went

No playing figure stands here, and none was read. All times are UTC, 26 December 2026.

- **Set 1 only** (`SETS=1`). Set 2 of machine 3 is another machine's (branch `claude/shared-tree-lines-3`).
- Four trainings, 20 million rounds each, one after another from 14:03:59 to about 15:22: `k200`, `flop`, `flopturn`, `flopriver`. In the last one nothing was squeezed; the memory logs of the first three were overwritten by the script.
- All ten groups of games were through at 15:46:55, without an error.
- **The card tables are the writer's.** `steps.txt` says `flopturn` and `flopriver` had no sums to compare with: this checkout's `finer_five.txt` was older than those sums. Compared afterwards with the list on `claude/shared-tree-1`, all 12 sums are the same.
- `out.tar.xz` was unpacked again and was the same as the files on the machine.
- The files after 7 million rounds (shown only, no rule reads them) were through at 15:57:42, and at the weak tables at 16:41:39 (`k200` and `flopturn`).
- **Turn alone** (`TURN=1`): `turn` trained 20 million rounds from 16:15:31, all three sums of its card table are the writer's, its games were through at 16:39:09 and its early file's at 16:45:40.
