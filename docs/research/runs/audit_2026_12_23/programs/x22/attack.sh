#!/bin/bash
# AUDIT scratch, $0. Two attackers against two trained files on the same deals.
#   bash X/docs/research/runs/audit_2026_12_23/programs/x22/attack.sh X REM K10 OUT TREE STAGE [FCPA6_DEALS] [WIDET_DEALS]      files OUT/S-STAGE.bps and OUT/TREE-STAGE.bps
set -uo pipefail
X=$1; REM=$2; K=$3; OUT=$4; T=$5; W=$6; FC=${7:-100000}; WT=${8:-6000}; R="read=never-all-in+near-all-in"; BIN=$REM/engine/target/release
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps.txt"; }
one() { "$BIN/lbr6" --against "blueprint:$OUT/$2-$W.bps?$R" --settings "$1" "${@:5}" --deals "$3" --seed "$4" --players 6 --threads 4 --tables "$K" --by-line on --out "$OUT/$1-$2-$W.json" --deal-rows "$OUT/$1-$2-$W.deals.csv" --line-rows "$OUT/$1-$2-$W.lines.csv" > "$OUT/$1-$2-$W.log" 2>&1 || log "$1 against $2 FAILED (see its log)"; }
for t in S "$T"; do log "fcpa6 against $t"; one fcpa6 "$t" "$FC" 1316268 --play "blueprint:$OUT/S-$W.bps?$R"; done
python3 -I "$X/docs/research/runs/audit_2026_12_23/programs/x22/paired.py" "$OUT/fcpa6-$T-$W.deals.csv" "$OUT/fcpa6-S-$W.deals.csv" "fcpa6 wins, $T minus S, at $W s" | tee -a "$OUT/summary.txt"
for t in S "$T"; do log "wide-T against $t"; one wide-t "$t" "$WT" 1316269; done
python3 -I "$X/docs/research/runs/audit_2026_12_23/programs/x22/paired.py" "$OUT/wide-t-$T-$W.deals.csv" "$OUT/wide-t-S-$W.deals.csv" "wide-T wins, $T minus S, at $W s" | tee -a "$OUT/summary.txt"
log "attackers done"
