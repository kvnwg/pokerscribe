# Machine 1: why the first training of the bigger tree failed, and the repair

24 December 2026, 19:05 UTC. `train mwi` stopped at once: `memory allocation of 17179869184 bytes failed`. No figure was made or read.

- **Cause:** the trainer asks for one block of 16 GiB of address space, most of which it never touches. This machine has 15.7 GB and no swap, and Linux refuses a single request
  larger than memory plus swap (`vm.overcommit_memory` = 0). A machine with a swap file may not meet this (a guess about the trial's machine, not checked).
- **Repair, on the machine only:** `echo 1 > /proc/sys/vm/overcommit_memory`, then the same command again. The script, sizes and seeds are unchanged. It changes when memory is granted, not what is computed.
- **State:** the training started again at 19:03:40 UTC and stood at 4.6 GB in memory after 40 seconds.
- **The other five machines** probably need the same line before their `train mwi`. It is lost when a machine restarts.
