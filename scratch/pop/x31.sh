#!/bin/bash
# AUDIT scratch, $0, never merged. X31: does thinking still pay among strong files that sort cards into other groups? Resumable;
# results are copied and pushed after each step.   bash scratch/pop/x31.sh   from the repository's root
# Sb = today's tree on k10b, trained by the fast trainer with S's recipe and seed. E = the control: S's tree and tables, another
# trainer and seed. The trainer's row cache isn't tied to a table set, so Sb gets its own. The matches leave --tables out: each file
# then opens the tables it was trained on, and refuses any others.
set -uo pipefail
X=/root/x17wt; REM=/root/rem; K=/root/pop/k10; KB=/root/pop/k10b; O=/root/pop/X22; B=$O/S-3600.bps; E=/root/pop/E/strategy-22000000.bps
P=$X/audit_scratch/x20/pops; OUT=/root/pop/X31; RES=$PWD/scratch/pop/results/X31; T=4; SB=$OUT/Sb-1200.bps; R="read=never-all-in+near-all-in"
BIN=$REM/engine/target/release; X24=$X/audit_scratch/x31/target/release/x24; mkdir -p "$OUT" "$RES"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps.txt"; }
step() { # name, then a command; its output goes to name.txt
  local n=$1; shift
  [ -f "$OUT/$n.done" ] && return
  log "$n"
  if "$@" > "$OUT/$n.txt" 2>> "$OUT/err.txt"; then touch "$OUT/$n.done"; log "$n done"; else log "$n FAILED"; fi
  cp "$OUT"/*.txt "$RES/"; git add "$RES" && git commit -qm "Audit scratch: X31 $n

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01UoYu8qMm78GVAFVdrDMDfS" && git push -q -u origin claude/audit-pop-scratch 2>> "$OUT/push.log" || log "PUSH FAILED $n"
}
need() { [ -f "$OUT/$1.done" ] || { log "STOPPED: $1 is missing"; exit 2; }; }
warm() { rm -f "$OUT/rows-k10b.bin"; "$BIN/examples/vec_lab" train --spec "$OUT/Sb.json" --rows "$OUT/rows-k10b.bin" --out "$OUT/warm" --wall 5 --threads 4 --linear 20000,800000 --seed 1 --name warm && rm -rf "$OUT/warm"; }
match() { "$BIN/blueprint" table-match --strategies "$1?$R,$2?$R" --deals 200000 --seed 9900 --threads $T --aivat off --map on; }
think() { local s=$1 o=$2 k=$3; shift 3; "$X24" --think yes --at 2m --secs 400 --bp "$B" --tables "$K" --opp "$o" --opp-tables "$k" --threads $T --seed "$s" "$@"; }
council() { "$X24" --council yes --table file --session 300 --secs 480 --arms GTDR,GTDRuo,GTDRc,GTDRpo --bp "$B" --tables "$K" --library "$P/small-even.bin,$P/big-even.bin" --netlib "$P/doubles-big-even2.bin" --opp "$2" --opp-tables "$3" --threads $T --seed "$1"; }
step tables-k10b engine/target/release/abstraction-build build --buckets 10 --seed 2 --river-feature equity --turn-histogram equity --out "$KB"; need tables-k10b
sed "s#$K\"#$KB\"#" "$O/S.json" > "$OUT/Sb.json"; grep -q "\"$KB\"" "$OUT/Sb.json" || { log "SPEC FAILED"; exit 2; }
step rows-k10b warm; need rows-k10b
step train-Sb "$BIN/examples/vec_lab" train --spec "$OUT/Sb.json" --rows "$OUT/rows-k10b.bin" --out "$OUT" --wall 1200 --threads 4 --linear 20000,800000 --seed 1 --name Sb; need train-Sb
step a-one-S-among-Sb match "$SB" "$B"
step a-one-Sb-among-S match "$B" "$SB"
step b-think-Sb think 9901 "$SB" "$KB"
step c-think-E think 9902 "$E" "$K"
step d-council-Sb council 9903 "$SB" "$KB"
step e-council-E council 9904 "$E" "$K"
step b-think-Sb-heat3 think 9901 "$SB" "$KB" --heat 3
# not asked for: how strong the control is
step c-one-S-among-E match "$E" "$B"
step c-one-E-among-S match "$B" "$E"
log "x31 finished"
