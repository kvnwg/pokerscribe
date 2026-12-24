#!/bin/bash
# AUDIT scratch, $0, never merged. Today's tree (S) and a bigger tree trained side by side by the fast trainer (2 threads each), then
# matched among strong files both ways, then met by two attackers.    bash X/docs/research/runs/audit_2026_12_23/programs/x22/trees.sh X REM K10 TREE OUT [SEED]
# TREE: Vre (re-raise sizes before the flop), L2Wre (those, some limps and the pot-size raise in big pots), or any name in specs/.
set -uo pipefail
X=$1; REM=$2; K=$3; T=$4; OUT=$5; SEED=${6:-1}; WALL=${WALL:-1200,3600}; LAST=${WALL##*,}; mkdir -p "$OUT"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps.txt"; }
mkdir -p "$REM/engine/crates/blueprint/examples"; cp "$X/docs/research/runs/audit_2026_12_23/programs/vec/vec_lab.rs" "$REM/engine/crates/blueprint/examples/"
log build
(cd "$REM/engine" && cargo build --release -p blueprint -p lbr6 --bins && cargo build --release -p blueprint --example vec_lab) > "$OUT/build.log" 2>&1 || { log "BUILD FAILED"; tail -20 "$OUT/build.log"; exit 2; }
V=$REM/engine/target/release/examples/vec_lab; BIN=$REM/engine/target/release
for t in S "$T"; do sed "s#\$K10#$K#" "$X/docs/research/runs/audit_2026_12_23/programs/x22/specs/$t.json" > "$OUT/$t.json"; done
log "bucket rows"
"$V" train --spec "$OUT/S.json" --rows "$OUT/rows.bin" --out "$OUT/warm" --wall 5 --threads 4 --linear 20000,800000 --seed 1 --name warm > "$OUT/warm.jsonl" 2>&1 || { log "WARM UP FAILED"; tail -5 "$OUT/warm.jsonl"; exit 2; }
rm -rf "$OUT/warm"
log "train S and $T, $WALL s, 2 threads each"
for t in S "$T"; do "$V" train --spec "$OUT/$t.json" --rows "$OUT/rows.bin" --out "$OUT" --wall "$WALL" --threads 2 --linear 20000,800000 --seed "$SEED" --name "$t" > "$OUT/train-$t.jsonl" 2> "$OUT/train-$t.err" & done; wait
R="read=never-all-in+near-all-in"
for w in $LAST 1200; do [ -f "$OUT/S-$w.bps" ] || continue; for p in "S $T" "$T S"; do set -- $p
  log "one $2 among five $1, $w s"
  "$BIN/blueprint" table-match --strategies "$OUT/$1-$w.bps?$R,$OUT/$2-$w.bps?$R" --tables "$K" --deals 200000 --seed 21700 --threads 4 --aivat off --map on > "$OUT/one-$2-among-$1-$w.json" 2>> "$OUT/match.err"
  python3 -c "
import json,sys
r=json.load(open(sys.argv[1]))['report']['results']; x=r[1]
print('one', sys.argv[2], 'among five', sys.argv[3], 'at', sys.argv[4], 's: %+.2f +- %.2f' % (x['bb_per_100'], x['se']), 'illegal', x['illegal_actions'])" "$OUT/one-$2-among-$1-$w.json" "$2" "$1" "$w" | tee -a "$OUT/summary.txt"
done; done
bash "$X/docs/research/runs/audit_2026_12_23/programs/x22/attack.sh" "$X" "$REM" "$K" "$OUT" "$T" "$LAST"
log "all done"
