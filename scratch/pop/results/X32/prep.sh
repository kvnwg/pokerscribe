#!/bin/bash
# AUDIT scratch, $0. X32, this machine's part: the stranger Sb3 (today's tree on card tables built with seed 3 and x31.sh's flags, trained 20 minutes with seed 3), then x32.sh.
set -uo pipefail
export SEARCH=/root/main/engine/target/release/search BASE=/root/x22out/S-3600.bps TABLES=/root/pop/k10 OUT=/root/x32 RES=scratch/pop/results/X32 BRANCH=claude/audit-pop-scratch-b SEED0=3230000 HOURS=2.75
KB=/root/pop/k10b3; V=/root/rem/engine/target/release/examples/vec_lab
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps.txt"; }
cd /home/user/pokerscribe
log "card tables, seed 3"
/root/main/engine/target/release/abstraction-build build --buckets 10 --seed 3 --river-feature equity --turn-histogram equity --out "$KB" > "$OUT/tables-k10b3.txt" 2>&1 || { log "TABLES FAILED"; exit 2; }
sed 's#/root/pop/k10"#/root/pop/k10b3"#' /root/x22out/S.json > "$OUT/Sb3.json"; grep -q "\"$KB\"" "$OUT/Sb3.json" || { log "SPEC FAILED"; exit 2; }
log "bucket rows for the new tables"; rm -f "$OUT/rows-k10b3.bin"
"$V" train --spec "$OUT/Sb3.json" --rows "$OUT/rows-k10b3.bin" --out "$OUT/warm" --wall 5 --threads 4 --linear 20000,800000 --seed 3 --name warm > "$OUT/warm.txt" 2>&1 || { log "ROWS FAILED"; exit 2; }
rm -rf "$OUT/warm"
log "train Sb3, 1200 s, 4 threads"
"$V" train --spec "$OUT/Sb3.json" --rows "$OUT/rows-k10b3.bin" --out "$OUT" --wall 1200 --threads 4 --linear 20000,800000 --seed 3 --name Sb3 > "$OUT/train-Sb3.jsonl" 2> "$OUT/train-Sb3.err" || { log "TRAIN FAILED"; exit 2; }
[ -s "$OUT/Sb3-1200.bps" ] || { log "TRAIN FAILED"; exit 2; }
exec bash /root/x32/x32.sh "Sb3=$OUT/Sb3-1200.bps"
