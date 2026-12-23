#!/bin/bash
# AUDIT scratch, $0. X22's follow-up, asked for while it trained: takes over when the four planned matches are done, so
# that the bigger matches come before the attackers. fcpa6 and wide-T are attack.sh's commands, unchanged. Resumable.
set -uo pipefail
X=/root/x17wt; REM=/root/rem; K=/root/pop/k10; OUT=/root/pop/X22; T=L2Wre; W=3600; R="read=never-all-in+near-all-in"; BIN=$REM/engine/target/release
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps.txt"; }
until [ "$(grep -c '^one ' "$OUT/summary.txt" 2>/dev/null || true)" = 4 ] || ! pgrep -f "^bash $X/audit_scratch/x22/trees.sh" > /dev/null || [ -f "$OUT/took-over" ]; do sleep 2; done
[ -f "$OUT/S-$W.bps" ] && [ -f "$OUT/$T-$W.bps" ] || { log "FOLLOW FAILED: no $W s files"; exit 2; }
if [ ! -f "$OUT/took-over" ]; then
  pkill -f "^bash $X/audit_scratch/x22/trees.sh"; pkill -f "^bash $X/audit_scratch/x22/attack.sh"; pkill -x lbr6; sleep 1
  rm -f "$OUT"/fcpa6-*; touch "$OUT/took-over"; log "follow-up takes over (big matches first, then the attackers)"
fi
for p in "S $T" "$T S"; do set -- $p; j=$OUT/big-one-$2-among-$1-$W.json
  [ -f "$j" ] && continue
  log "800,000 deals: one $2 among five $1"
  "$BIN/blueprint" table-match --strategies "$OUT/$1-$W.bps?$R,$OUT/$2-$W.bps?$R" --tables "$K" --deals 800000 --seed 21800 --threads 4 --aivat off --map on > "$j.tmp" 2>> "$OUT/match.err" && mv "$j.tmp" "$j" || { log "MATCH FAILED"; continue; }
  python3 -c "
import json,sys
x=json.load(open(sys.argv[1]))['report']['results'][1]
print('big: one', sys.argv[2], 'among five', sys.argv[3], 'at', sys.argv[4], 's, 800,000 deals, seed 21800: %+.2f +- %.2f' % (x['bb_per_100'], x['se']), 'illegal', x['illegal_actions'])" "$j" "$2" "$1" "$W" | tee -a "$OUT/summary.txt"
done
one() { [ -f "$OUT/$1-$2-$W.done" ] && return
  log "$1 against $2"
  "$BIN/lbr6" --against "blueprint:$OUT/$2-$W.bps?$R" --settings "$1" "${@:5}" --deals "$3" --seed "$4" --players 6 --threads 4 --tables "$K" --by-line on --out "$OUT/$1-$2-$W.json" --deal-rows "$OUT/$1-$2-$W.deals.csv" --line-rows "$OUT/$1-$2-$W.lines.csv" > "$OUT/$1-$2-$W.log" 2>&1 && touch "$OUT/$1-$2-$W.done" || log "$1 against $2 FAILED (see its log)"; }
pair() { grep -q "\"$2 wins" "$OUT/summary.txt" || python3 -I "$X/audit_scratch/x22/paired.py" "$OUT/$1-$T-$W.deals.csv" "$OUT/$1-S-$W.deals.csv" "$2 wins, $T minus S, at $W s" | tee -a "$OUT/summary.txt"; }
for t in S "$T"; do one fcpa6 "$t" 100000 1316268 --play "blueprint:$OUT/S-$W.bps?$R"; done; pair fcpa6 fcpa6
for t in S "$T"; do one wide-t "$t" 6000 1316269; done; pair wide-t wide-T
if [ ! -f "$OUT/pair.done" ]; then log "pair tool, $T against S"
  mkdir -p "$REM/audit_scratch"; [ -d "$REM/audit_scratch/x20" ] || cp -r "$X/audit_scratch/x20" "$REM/audit_scratch/x20" 2>/dev/null || git -C "$X" archive e2da9ff59a021229274cfa5224a5bf75a7d078a3 audit_scratch/x20 | tar -x -C "$REM"
  (cd "$REM/audit_scratch/x20" && cargo build --release) > "$OUT/build-pair.log" 2>&1 || { log "PAIR BUILD FAILED"; exit 2; }
  "$REM/audit_scratch/x20/target/release/x20" --pair yes --bp "$OUT/$T-$W.bps" --opp "$OUT/S-$W.bps" --tables "$K" --hands 300000 --seed 78 --threads 4 > "$OUT/pair.txt" 2> "$OUT/pair.err" && touch "$OUT/pair.done" || { log "PAIR FAILED"; exit 2; }
  cat "$OUT/pair.txt" | tee -a "$OUT/summary.txt"
fi
log "follow-up all done"
