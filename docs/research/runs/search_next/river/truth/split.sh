#!/bin/bash
# One free machine's share of the truth test (../TRUTH.md). $0, 4 cores. From a checkout of claude/river-truth-1:
#   M=1 B="FILE.plcp?tables=DIR" LAB="FILE.bps?tables=DIR&read=never-all-in+near-all-in&map=1" bash docs/research/runs/search_next/river/truth/split.sh
#   M=2 B="FILE.plcp?tables=DIR" bash docs/research/runs/search_next/river/truth/split.sh
# M=1: B among five of our lab file (the 452.8 million one, as in the outside bot's match), then among five of itself. M=2: B at the three weak
# kinds. It builds, plays and stops. The lines go to the branch claude/truth-lines-$M about every ten minutes. The same command goes on after a stop.
# Nobody looks at the lines before every table is complete. NOPUSH=1, NOBUILD=1, NUMBERS= and N= are for a trial (SEED=1316660, OUT= elsewhere).
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../../.." && pwd); M=${M:?}; export T=${T:-4} OUT=${OUT:-$HOME/truth-lines}; mkdir -p "$OUT"
case $M in 1) TABLES="B-ours B-same"; : "${LAB:?}";; 2) TABLES="B-learned B-formula B-amateur";; *) echo "M is 1 or 2"; exit 1;; esac
if [ "${1:-}" = save ]; then # after every part: into the repository, pushed at most every ten minutes and at the end
  [ -n "${NOPUSH:-}" ] && exit
  now=$(date +%s); last=$(cat "$OUT/pushed" 2>/dev/null || echo 0); [ "${2:-}" != end ] && [ $((now - last)) -lt 600 ] && exit
  mkdir -p "$D/lines"; for t in $TABLES; do [ -s "$OUT/$t.jsonl" ] && cp "$OUT/$t.jsonl" "$D/lines/"; done
  cp "$OUT/steps.txt" "$D/lines/steps-$M.txt" 2>/dev/null
  (cd "$ROOT" && git add "$D/lines" && git commit -qm "The truth test, machine $M: ${3:-}" -m "Co-Authored-By: Claude <noreply@anthropic.com>" && git push -q origin "HEAD:claude/truth-lines-$M") \
    2>> "$OUT/push.log" && echo "$now" > "$OUT/pushed" || echo "push failed, the lines are kept"
  exit
fi
[ -n "${NOBUILD:-}" ] || (cd "$ROOT/engine" && cargo build --release -p exam --example truth) || { echo "BUILD FAILED"; exit 1; }
export M B LAB="${LAB:-}" TABLES AFTER="bash $D/split.sh save part"
bash "$D/run.sh" 2>&1 | tee -a "$OUT/steps.txt"
tail -1 "$OUT/steps.txt" | grep -q '^finished$' && said="finished" || said="stopped, run it again"
echo "$(date -u +%FT%TZ) machine $M $said" | tee -a "$OUT/steps.txt"
bash "$D/split.sh" save end "$said"
