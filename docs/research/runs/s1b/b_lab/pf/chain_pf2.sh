#!/bin/bash
# S_pf's chain from speed on (the pilot passed; speed-record's R name fixed in run_pf.py).
set -uo pipefail
S=/tmp/claude-0/s/319342955670/scratchpad/s1b
P=$S/pf
ARGS=(--repo /tmp/claude-0/s/319342955670/scratchpad/wt-pfrun --engine "$P/bin/search"
      --pe "$P/lib" --out "$P/results" --play "$S/lab_n"
      --py311 /tmp/claude-0/s/319342955670/scratchpad/venv311/bin/python)
[ "$(git -C /tmp/claude-0/s/319342955670/scratchpad/wt-pfrun rev-parse HEAD)" = 41eec61b33ddd98e4f86b6d72620748430b98b62 ] || { echo "wt-pfrun moved"; exit 1; }
for step in speed e t; do
  echo "$step from $(date -u +%T)"
  /tmp/claude-0/s/319342955670/scratchpad/venv/bin/python "$P/run_pf.py" "$step" "${ARGS[@]}" \
    > "$P/$step.log" 2>&1 || { echo "$step stopped $(date -u +%T): $(tail -3 "$P/$step.log")"; exit 1; }
done
echo "chain done $(date -u +%T)"
