#!/bin/bash
# S_pf's runs (PREREG_PF.md, option A, Amendment 1) after t1 ends well and #212 (the amendment)
# is merged, alone in the container: pfleaf, eqoff, pilot (stops on its rule), speed, E, T.
# A's check waits for (b)'s results (run by hand: run_pf.py acheck --b ...).
set -uo pipefail
S=/tmp/claude-0/s/319342955670/scratchpad/s1b
P=$S/pf
c=$(cat "$S/chain_t1.pid")
while kill -0 "$c" 2>/dev/null; do sleep 60; done
grep -q "t1 done" "$S/chain_t1.log" || { echo "t1 did not finish: S_pf not started"; exit 1; }
until [ "$(gh api repos/kvnwg/pokerscribe/pulls/212 --jq .merged 2>/dev/null)" = true ]; do sleep 300; done
echo "S_pf from $(date -u +%T)"
ARGS=(--repo /tmp/claude-0/s/319342955670/scratchpad/wt-pfrun --engine "$P/bin/search"
      --pe "$P/lib" --out "$P/results" --play "$S/lab_n"
      --py311 /tmp/claude-0/s/319342955670/scratchpad/venv311/bin/python)
[ "$(git -C /tmp/claude-0/s/319342955670/scratchpad/wt-pfrun rev-parse HEAD)" = 41eec61b33ddd98e4f86b6d72620748430b98b62 ] || { echo "wt-pfrun moved"; exit 1; }
for step in pfleaf eqoff pilot speed e t; do
  echo "$step from $(date -u +%T)"
  /tmp/claude-0/s/319342955670/scratchpad/venv/bin/python "$P/run_pf.py" "$step" "${ARGS[@]}" \
    > "$P/$step.log" 2>&1 || { echo "$step stopped $(date -u +%T): $(tail -3 "$P/$step.log")"; exit 1; }
done
echo "chain done $(date -u +%T)"
