#!/bin/bash
# AUDIT scratch, $0. X22's follow-ups, one chain: the paired check on seed 1's 1,200 s files, then a second training seed of both
# trees (as trees.sh trains them), read by the two big matches, the paired check and wide-T. No fcpa6.
set -uo pipefail
O1=/root/x22out; OUT=/root/x22seed2; X=/root/x22; K=/root/pop/k10; BIN=/root/rem/engine/target/release; V=$BIN/examples/vec_lab
PAIR=/root/x19/audit_scratch/x20/target/release/x20; W=3600; R="read=never-all-in+near-all-in"; SUM=$OUT/summary-seed2.txt; mkdir -p "$OUT"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps-seed2.txt"; }
pair() { # Vre file, S file, out, label
  log "pair, $4"; "$PAIR" --pair yes --bp "$1" --opp "$2" --tables "$K" --hands 300000 --seed 78 --threads 4 > "$3" 2>> "$OUT/pair.err" || log "PAIR FAILED"
  sed "s/^/pair, $4 (first Vre, second S) /" "$3" | tee -a "$SUM"; }
pair "$O1/Vre-1200.bps" "$O1/S-1200.bps" "$OUT/pair-seed1-1200.txt" "seed 1, 1200 s"
log "step 1 done"
cp "$O1/S.json" "$O1/Vre.json" "$OUT/"
log "train S and Vre, seed 2, 1200,3600 s, 2 threads each"
for t in S Vre; do "$V" train --spec "$OUT/$t.json" --rows "$O1/rows.bin" --out "$OUT" --wall 1200,3600 --threads 2 --linear 20000,800000 --seed 2 --name "$t" > "$OUT/train-$t-seed2.jsonl" 2> "$OUT/train-$t.err" & done; wait
[ -f "$OUT/S-$W.bps" ] && [ -f "$OUT/Vre-$W.bps" ] || { log "TRAIN FAILED"; tail -3 "$OUT"/train-*.err; exit 2; }
for p in "S Vre" "Vre S"; do set -- $p; f=$OUT/big-one-$2-among-$1-$W-seed2.json; log "one $2 among five $1, 800,000 deals"
  "$BIN/blueprint" table-match --strategies "$OUT/$1-$W.bps?$R,$OUT/$2-$W.bps?$R" --tables "$K" --deals 800000 --seed 21800 --threads 4 --aivat off --map on > "$f" 2>> "$OUT/match.err" || log "MATCH FAILED"
  python3 -c "
import json,sys
x=json.load(open(sys.argv[1]))['report']['results'][1]
print('training seed 2, 800,000 deals: one', sys.argv[2], 'among five', sys.argv[3], 'at 3600 s: %+.2f +- %.2f' % (x['bb_per_100'], x['se']), 'illegal', x['illegal_actions'])" "$f" "$2" "$1" | tee -a "$SUM"
done
pair "$OUT/Vre-$W.bps" "$OUT/S-$W.bps" "$OUT/pair-seed2-3600.txt" "seed 2, 3600 s"
for t in S Vre; do log "wide-T against $t"; f=$OUT/wide-t-$t-$W-seed2
  "$BIN/lbr6" --against "blueprint:$OUT/$t-$W.bps?$R" --settings wide-t --deals 6000 --seed 1316269 --players 6 --threads 4 --tables "$K" --by-line on --out "$f.json" --deal-rows "$f.deals.csv" --line-rows "$f.lines.csv" > "$f.log" 2>&1 || log "wide-T against $t FAILED"; done
python3 -I "$X/audit_scratch/x22/paired.py" "$OUT/wide-t-Vre-$W-seed2.deals.csv" "$OUT/wide-t-S-$W-seed2.deals.csv" "training seed 2: wide-T wins, Vre minus S, at 3600 s" | tee -a "$SUM"
log "all done"
