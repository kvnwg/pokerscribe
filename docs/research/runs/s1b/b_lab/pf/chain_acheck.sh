#!/bin/bash
# A's equivalence check (PREREG_PF.md, Amendment 1) once E is done and T has started, so E's
# preflop solve times come from a machine with no more processes than cores. One shard at a time.
set -uo pipefail
S=/tmp/claude-0/s/319342955670/scratchpad/s1b
P=$S/pf
until grep -q '^t from' "$P/chain_pf.log"; do
  kill -0 "$(cat $P/chain_pf.pid)" 2>/dev/null || { echo "the chain ended before T: A's check not started"; exit 1; }
  sleep 60
done
echo "acheck from $(date -u +%T)"
/tmp/claude-0/s/319342955670/scratchpad/venv/bin/python "$P/run_pf.py" acheck \
  --repo /tmp/claude-0/s/319342955670/scratchpad/wt-pfrun --engine "$P/bin/search" \
  --pe "$P/lib" --out "$P/results" --play "$S/lab_n" --b "$S/bres/pref" --cores 1 \
  > "$P/acheck.log" 2>&1 && echo "acheck passed $(date -u +%T)" \
  || echo "acheck stopped $(date -u +%T): $(tail -2 "$P/acheck.log")"
