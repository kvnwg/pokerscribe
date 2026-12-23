#!/bin/bash
# AUDIT scratch, $0. X26: how much of the council's gain is reading, and how much is play-outs mending the file. Resumable;
# results are copied and pushed after each table.   bash scratch/pop/x26.sh   from the repository's root
set -uo pipefail
X=/root/x17wt; REM=/root/rem; K=/root/pop/k10; O=/root/pop/X22; B=$O/S-3600.bps; P=$X/audit_scratch/x20/pops
OUT=/root/pop/X26; RES=$PWD/scratch/pop/results/X26; T=${THREADS:-4}; SECS=${SECS:-300}; mkdir -p "$OUT" "$RES"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps.txt"; }
job() { # name seed engine arms table options
  local n=$1 s=$2 e=$3 a=$4; shift 4
  [ -f "$OUT/$n.done" ] && return
  log "$n: $a, seed $s"
  if "$e/audit_scratch/x24/target/release/x24" --council yes --bp "$B" --tables "$K" --library "$P/small-even.bin,$P/big-even.bin" --netlib "$P/doubles-big-even2.bin" --threads "$T" --secs "$SECS" --session 300 "$@" --arms "$a" --seed "$s" > "$OUT/$n.txt" 2>> "$OUT/err.txt"; then touch "$OUT/$n.done"; log "$n done"; else log "$n FAILED"; fi
  cp "$OUT"/*.txt "$RES/"; git add "$RES" && git commit -qm "Audit scratch: X26 $n

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01UoYu8qMm78GVAFVdrDMDfS" && git push -q -u origin claude/audit-pop-scratch 2>> "$OUT/push.log" || log "PUSH FAILED $n"
}
job doubles-small 9950 $X GTR,GTRp,GTRu,GTRpo --table doubles --doubles-file "$P/doubles-small-odd2.bin"
job doubles-big 9951 $X GTR,GTRp,GTRu,GTRpo --table doubles --doubles-file "$P/doubles-big-odd2.bin"
job real-average 9952 $X GTD,GTDp,GTDu,GTDpo --table real-average
job stations 9953 $X TDR,TDRp,TDRu,TDRpo --table stations
job sensible-tag 9954 $X GTDR,GTDRp,GTDRu,GTDRpo --table sensible-tag
job copies 9955 $X GTDR,GTDRpo --table file
job other-tree 9956 $REM GTDR,GTDRp,GTDRpo --table file --opp "$O/L2Wre-3600.bps"
log "all done"
