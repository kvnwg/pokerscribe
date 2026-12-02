#!/bin/bash
# D: the free check's index spec with "dense": {} (dense.json), 64M iterations on 4 threads, with
# this PR's binaries (copied to bin/ before the run). The training process's resident memory
# (VmRSS) and its peak so far (VmHWM) are read every 30 s into mem.jsonl.
set -euo pipefail
SP=/tmp/claude-0/-home-user-pokerscribe/9d3a79d7-5079-5933-974f-3a9fabb7df62/scratchpad
B=$SP/s1a_fa/bin/blueprint
W=$(dirname "$(realpath "$0")"); cd "$W"
echo "{\"start\":\"dense\",\"at\":\"$(date -u +%FT%TZ)\"}" >> train.jsonl
"$B" train --spec dense.json --dir dense --until 64000000 > train-dense.out &
pid=$!
while kill -0 "$pid" 2>/dev/null; do
  rss=$(awk '/^VmRSS/ {print $2}' /proc/$pid/status 2>/dev/null || true)
  hwm=$(awk '/^VmHWM/ {print $2}' /proc/$pid/status 2>/dev/null || true)
  [ -n "$rss" ] && echo "{\"at\":\"$(date -u +%FT%TZ)\",\"rss_kib\":$rss,\"hwm_kib\":$hwm}" >> mem.jsonl
  sleep 30
done
wait "$pid"
sed 's/^{/{"run":"dense",/' train-dense.out >> train.jsonl
echo '{"all":"done"}' >> train.jsonl
