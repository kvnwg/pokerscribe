#!/bin/bash
# The free check's three lab runs, one after the other on 4 threads.
set -euo pipefail
B=/tmp/claude-0/-home-user-pokerscribe/9d3a79d7-5079-5933-974f-3a9fabb7df62/scratchpad/wt7/engine/target/release/blueprint
W=$(dirname "$(realpath "$0")"); cd "$W"
for run in dense:dense.json index:index.json index_aa:index.json; do
  name=${run%%:*}; spec=${run#*:}
  echo "{\"start\":\"$name\",\"at\":\"$(date -u +%FT%TZ)\"}" >> train.jsonl
  "$B" train --spec "$spec" --dir "$name" --until 64000000 | sed "s/^{/{\"run\":\"$name\",/" >> train.jsonl
done
echo '{"all":"done"}' >> train.jsonl
