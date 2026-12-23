#!/bin/bash
# AUDIT scratch, $0, offline, never merged. X32: does the project's search beat strong STRANGERS (files that sort the cards into
# other groups), or only copies of its own file? One seat of six: the base file, or the same file with search (S_off: search in pots
# of two after the flop, the file elsewhere), on the same deals. The difference is paired deal by deal.
#   SEARCH=program BASE=file TABLES=its card tables OUT=folder RES=folder in the repo SEED0=n HOURS=h bash x32.sh NAME=FILE [NAME=FILE ...]
# Every NAME=FILE is one kind of opponent table: five of that file. The runs take turns, DEALS (500) at a time, until HOURS is over.
# One line a pair of runs goes to $OUT/lines.jsonl; with RES set it is copied there, committed and pushed (BRANCH).
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); R="read=never-all-in+near-all-in"; T=${THREADS:-4}; DEALS=${DEALS:-500}; mkdir -p "$OUT"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps.txt"; }
if [ ! -s "$BASE.leaf" ]; then
  log "leaf tables"; "$SEARCH" leaf --strategy "$BASE" --tables "$TABLES" --deals 20000 --lanes 16 --threads "$T" --seed 1303604 > "$OUT/leaf-header.json" 2> "$OUT/leaf.err" || { log "LEAF FAILED"; exit 1; }
fi
log "leaf tables ready"
S="search6:$BASE?tables=$TABLES&$R&iters=400/300/1000&min=32&multi=off&leaf=$BASE.leaf&map=1"
end=$(( $(date +%s) + $(python3 -c "print(int(3600*${HOURS:-3}))") )); i=0
play() { "$SEARCH" table-match --strategies "$1?$R,$2" --map on --deals "$DEALS" --seed "$3" --threads "$T" --rows "$OUT/$4.rows" --out "$OUT/$4.report.json" > "$OUT/$4.line.json" 2> "$OUT/$4.err"; }
while [ "$(date +%s)" -lt "$end" ]; do
  for o in "$@"; do
    [ "$(date +%s)" -lt "$end" ] || break
    n=${o%%=*}; f=${o#*=}; seed=$(( SEED0 + i )); i=$((i+1)); t0=$(date +%s)
    if play "$f" "$BASE?$R" "$seed" b && play "$f" "$S" "$seed" s; then
      python3 "$D/x32_read.py" one "$n" "$seed" "$OUT" $(( $(date +%s) - t0 )) >> "$OUT/lines.jsonl" && log "$n $seed done"
    else log "$n $seed FAILED"; tail -c 300 "$OUT/b.err" "$OUT/s.err" >> "$OUT/steps.txt"; fi
    if [ -n "${RES:-}" ]; then mkdir -p "$RES"; cp "$OUT/lines.jsonl" "$OUT/steps.txt" "$RES/" 2>/dev/null; git add "$RES" && git commit -qm "Audit scratch: X32 $n $seed" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>" && git push -q origin "HEAD:${BRANCH:?}" 2>> "$OUT/push.log"; fi
  done
done
log "x32 finished"; python3 "$D/x32_read.py" pool "$OUT/lines.jsonl"
