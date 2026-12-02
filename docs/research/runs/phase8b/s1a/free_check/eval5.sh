#!/bin/bash
# S1a free check part 5 (declared2.md, "Part 5"): BR6 against `all` and `cur`. Resumable.
set -euo pipefail
SP=/tmp/claude-0/-home-user-pokerscribe/9d3a79d7-5079-5933-974f-3a9fabb7df62/scratchpad
B=$SP/wt7/engine/target/release/blueprint
W=$(dirname "$(realpath "$0")"); cd "$W"
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\"}" >> eval/steps.jsonl; }
for v in all cur; do
  [ -f eval/br6-$v.json ] && continue
  log "br6-$v"
  $B respond --strategy "$W/files/dense-$v.bps" --out files/br6-$v.bps --iterations 256000000 --threads 4 \
     --seed 1301907 --value-hands 1000000 --value-seed 1301908 > eval/br6-$v.json.tmp 2> eval/br6-$v.err
  mv eval/br6-$v.json.tmp eval/br6-$v.json; rm -f files/br6-$v.bps
done
log done5
