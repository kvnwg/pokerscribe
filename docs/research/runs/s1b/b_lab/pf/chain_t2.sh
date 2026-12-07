#!/bin/bash
# After T's pool ends: rerun the T shards the container's memory limit killed (exit -9, kernel
# memcg OOM), one at a time, keeping each failure record. Shards are seeded, so a rerun plays
# the same hands; the rerun changes only the time taken.
set -uo pipefail
S=/tmp/claude-0/s/319342955670/scratchpad/s1b
P=$S/pf
PY=/tmp/claude-0/s/319342955670/scratchpad/venv/bin/python
ARGS=(--repo /tmp/claude-0/s/319342955670/scratchpad/wt-pfrun --engine "$P/bin/search"
      --pe "$P/lib" --out "$P/results" --play "$S/lab_n"
      --py311 /tmp/claude-0/s/319342955670/scratchpad/venv311/bin/python)
[ "$(git -C /tmp/claude-0/s/319342955670/scratchpad/wt-pfrun rev-parse HEAD)" = 41eec61b33ddd98e4f86b6d72620748430b98b62 ] || { echo "wt-pfrun moved"; exit 1; }
say() { echo "$* $(date -u +%T)"; }

while kill -0 "$(cat $P/chain_pf.pid)" 2>/dev/null; do sleep 60; done
say "chain ended ($(tail -1 $P/chain_pf.log | cut -c1-80))"

for round in 1 2; do
  ls $P/results/t-*.failed.json >/dev/null 2>&1 || break
  mkdir -p $P/results/failed
  for f in $P/results/t-*.failed.json; do
    b=$(basename "$f" .failed.json)
    mv "$f" "$P/results/failed/$b.pool$round.failed.json"
    say "kept $b's failure record (pool $round)"
  done
  say "t rerun $round from"
  $PY "$P/run_pf.py" t "${ARGS[@]}" --cores 1 > "$P/t-rerun$round.log" 2>&1 \
    && { say "t rerun $round passed"; break; } \
    || say "t rerun $round stopped: $(tail -1 "$P/t-rerun$round.log")"
done
n=$(ls $P/results | grep -c '^t-.*\.done\.json$')
[ "$n" = 140 ] || { say "T has $n of 140 shards: stop"; exit 1; }
say "T complete (140 shards)"

