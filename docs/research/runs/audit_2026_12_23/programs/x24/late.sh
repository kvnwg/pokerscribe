#!/bin/bash
# AUDIT scratch, $0. The fast trainer's late file judged by attackers: is a file from the vector trainer that is as strong as the
# production trainer's 512M file also as hard to beat?   bash X/docs/research/runs/audit_2026_12_23/programs/x24/late.sh X REM K10 S4_512M.bps OUT [WALL]
# REM: any checkout with the engine at claude/limp-review-remedies (its lbr6 is the one attack.sh was tried with).
set -uo pipefail
X=$1; REM=$2; K=$3; P=$4; OUT=$5; W=${6:-820}; mkdir -p "$OUT"; R="read=never-all-in+near-all-in"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps.txt"; }
mkdir -p "$REM/engine/crates/blueprint/examples"; cp "$X/docs/research/runs/audit_2026_12_23/programs/vec/vec_lab.rs" "$REM/engine/crates/blueprint/examples/"
log build
(cd "$REM/engine" && cargo build --release -p blueprint -p lbr6 --bins && cargo build --release -p blueprint --example vec_lab) > "$OUT/build.log" 2>&1 || { log "BUILD FAILED"; tail -20 "$OUT/build.log"; exit 2; }
V=$REM/engine/target/release/examples/vec_lab; BIN=$REM/engine/target/release
sed "s#K10_DIR#$K#" "$X/docs/research/runs/audit_2026_12_23/programs/vec/spec-k10.json" > "$OUT/spec.json"
log "train the fast file, $W s, 4 threads"
"$V" train --spec "$OUT/spec.json" --rows "$OUT/rows.bin" --out "$OUT" --wall "$W" --threads 4 --linear 20000,800000 --seed 1 --name V > "$OUT/train-V.jsonl" 2> "$OUT/train-V.err" || { log "TRAIN FAILED"; tail -5 "$OUT/train-V.err"; exit 2; }
ln -sfn "$P" "$OUT/S-$W.bps"
for p in "S V" "V S"; do set -- $p; log "one $2 among five $1"
  "$BIN/blueprint" table-match --strategies "$OUT/$1-$W.bps?$R,$OUT/$2-$W.bps?$R" --tables "$K" --deals 400000 --seed 21700 --threads 4 --aivat off --map on > "$OUT/one-$2-among-$1.json" 2>> "$OUT/match.err"
  python3 -c "
import json,sys
x=json.load(open(sys.argv[1]))['report']['results'][1]
print('one', sys.argv[2], 'among five', sys.argv[3], '(S = 512M production file, V = fast file): %+.2f +- %.2f' % (x['bb_per_100'], x['se']), 'illegal', x['illegal_actions'])" "$OUT/one-$2-among-$1.json" "$2" "$1" | tee -a "$OUT/summary.txt"
done
log "a best response trained 300, 900 and 1,500 processor seconds against each (a lower bound on what a perfect attacker wins)"
for t in S V; do "$V" respond --spec "$OUT/spec.json" --rows "$OUT/rows.bin" --file "$OUT/$t-$W.bps" --cpu 300,900,1500 --deals 60000 --seed 41 > "$OUT/respond-$t.jsonl" 2> "$OUT/respond-$t.err" & done; wait
cat "$OUT"/respond-*.jsonl | tee -a "$OUT/summary.txt"
bash "$X/docs/research/runs/audit_2026_12_23/programs/x22/attack.sh" "$X" "$REM" "$K" "$OUT" V "$W" 100000 6000
log "all done"
