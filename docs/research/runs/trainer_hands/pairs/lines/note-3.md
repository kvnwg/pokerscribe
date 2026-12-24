# Machine 3: why `train mwi` failed at 19:03 UTC, and what was changed

- **What failed:** `memory allocation of 17179869184 bytes failed`, about 15 seconds into the bigger tree's training. Machines 1 and 5 stopped with the same line.
- **Why:** the trainer's store (`engine/crates/cfr/src/store.rs`) reserves segments of zeroed pages that get bigger as it grows, and touches them only as they are used. The next one is 16 GiB.
  Linux refuses one reservation above memory plus swap (`vm.overcommit_memory=0`), and this machine has 15.7 GiB and no swap. The trial's machine probably still had the swap file from
  `../../NEXT.md` (not checked). The memory really used isn't the problem.
- **What was changed here:** `sysctl -w vm.overcommit_memory=1` on this container, then the same command again. The script, seeds, sizes and program are untouched, and what the trainer computes doesn't depend on the setting.
- **Kept from before:** the build, the card tables and the stranger. The pair starts from zero.
- If memory really runs out now, the training is killed and the step says FAILED.
