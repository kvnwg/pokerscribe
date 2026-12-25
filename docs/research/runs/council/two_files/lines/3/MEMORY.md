# Machine 3: the training of `gr40` ran out of memory

FAILED: `practise` (G, R, p = 0.4) was killed by the kernel at 18:36:10 UTC, 25 December 2026, 8 minutes 46 seconds into its 40 minutes. No file and no line of the training exists. Nothing else heavy ran beside it, and the machine has no swap.

- Memory in use when it was killed: 13.9 GB (13,932,672 kB). The page expected about 11 GB. The machine has 16,087 MB in all.
- The script wasn't changed and wasn't started again: the same command would most likely stop at the same place. The build is kept, so a new start goes straight to the training.
- Not known: how much the training would need for the full 40 minutes, and whether p = 0.4 alone is the cause.
- Machine 5 trains with p = 0.4 too, so it may meet the same.

From the kernel's log:

```
[  830.122229] hierarchical_memory_limit 14338220032
[  830.122230] hierarchical_memsw_limit 9223372036854771712
[  830.122255] oom-kill:constraint=CONSTRAINT_MEMCG,nodemask=(null),cpuset=/,mems_allowed=0,oom_memcg=/process_api/01a2ae70-895c-777c-a680-6d0fd02d5ad4/claude-code-bash,task_memcg=/process_api/01a2ae70-895c-777c-a680-6d0fd02d5ad4/claude-code-bash,task=practise,pid=15874,uid=0
[  830.122313] Memory cgroup out of memory: Killed process 15874 (practise) total-vm:53097188kB, anon-rss:13932672kB, file-rss:2492kB, shmem-rss:0kB, UID:0 pgtables:61504kB oom_score_adj:0
```
