#!/bin/bash
# AUDIT scratch, $0. Starts X32 (the manager's x32.sh, in /root/x32) once X31's last step has ended.  From the repository's root:
#   setsid nohup bash scratch/pop/x32go.sh > /root/x32/run.log 2>&1 &
until grep -q 'x31 finished' /root/pop/X31/steps.txt && ! pgrep -f "^bash scratch/pop/x31.sh" > /dev/null; do sleep 3; done
export SEARCH=/root/main32/engine/target/release/search BASE=/root/pop/X22/S-3600.bps TABLES=/root/pop/k10 OUT=/root/x32 RES=scratch/pop/results/X32 BRANCH=claude/audit-pop-scratch SEED0=3220000 HOURS=3
exec bash /root/x32/x32.sh Sb=/root/pop/X31/Sb-1200.bps
