#!/bin/bash
# AUDIT scratch, $0. X26b: does a share of blind guessing in the card reading remove the plain play-outs' loss, and can the council do without memory and gate? Resumable;
# results are copied and pushed after each table.   bash scratch/pop/x26b.sh   from the repository's root
set -uo pipefail
X=/root/x17wt; REM=/root/rem; K=/root/pop/k10; O=/root/pop/X22; B=$O/S-3600.bps; P=$X/audit_scratch/x20/pops
OUT=/root/pop/X26b; RES=$PWD/scratch/pop/results/X26b; T=${THREADS:-4}; SECS=${SECS:-300}; mkdir -p "$OUT" "$RES"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps.txt"; }
job() { # name seed engine arms table options
  local n=$1 s=$2 e=$3 a=$4; shift 4
  [ -f "$OUT/$n.done" ] && return
  log "$n: $a, seed $s"
  if "$e/audit_scratch/x24b/target/release/x24" --council yes --bp "$B" --tables "$K" --library "$P/small-even.bin,$P/big-even.bin" --netlib "$P/doubles-big-even2.bin" --threads "$T" --secs "$SECS" --session 300 "$@" --arms "$a" --seed "$s" > "$OUT/$n.txt" 2>> "$OUT/err.txt"; then touch "$OUT/$n.done"; log "$n done"; else log "$n FAILED"; fi
  cp "$OUT"/*.txt "$RES/"; git add "$RES" && git commit -qm "Audit scratch: X26b $n

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01UoYu8qMm78GVAFVdrDMDfS" && git push -q -u origin claude/audit-pop-scratch 2>> "$OUT/push.log" || log "PUSH FAILED $n"
}
until ! pgrep -f "^bash scratch/pop/x26.sh" > /dev/null; do sleep 2; done
for d in "$X" "$REM"; do (cd "$d/audit_scratch/x24b" && RUSTFLAGS="-C target-cpu=native" cargo build --release > "$OUT/build-$(basename "$d").log" 2>&1) & done; wait
for d in "$X" "$REM"; do [ -x "$d/audit_scratch/x24b/target/release/x24" ] || { log "BUILD FAILED $d"; exit 2; }; done
job real-average 9970 $X GTDpb,GTDph,GTDuo --table real-average
job real-five 9971 $X GTD,GTDp,GTDph,GTDuo --table real-five
job doubles-small 9972 $X GTRpb,GTRph,GTRuo --table doubles --doubles-file "$P/doubles-small-odd2.bin"
job stations 9973 $X TDRph,TDRuo --table stations
job copies 9974 $X GTDRuo --table file
job other-tree 9975 $REM GTDRuo,GTDRph --table file --opp "$O/L2Wre-3600.bps"
log "x26b finished"
