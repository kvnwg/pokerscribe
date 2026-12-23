#!/bin/bash
# AUDIT scratch, $0. The two additions to X22, each started when the step before it is done:
# (2) the two matches again, 800,000 deals on a fresh seed, once the fcpa6 attacker is read;
# (1) the paired check of Vre's and S's last files, once both attackers are done.
set -uo pipefail
OUT=/root/x22out; K=/root/pop/k10; BIN=/root/rem/engine/target/release; PAIR=/root/x19/audit_scratch/x20/target/release/x20
W=3600; R="read=never-all-in+near-all-in"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps.txt"; }
running() { pgrep -f x22/trees.sh > /dev/null; }
until [ "$(cat "$OUT/summary.txt" 2>/dev/null | wc -l)" -ge 2 ]; do running || { echo "trees.sh ended before its matches"; exit 2; }; sleep 5; done
"$PAIR" --pair yes --bp "$OUT/Vre-$W.bps" --opp "$OUT/S-$W.bps" --tables "$K" --hands 200 --seed 1 --threads 1 > "$OUT/pair-smoke.txt" 2>&1 || log "PAIR SMOKE TEST FAILED"
until grep -q "fcpa6 wins" "$OUT/summary.txt"; do running || break; sleep 5; done
for p in "S Vre" "Vre S"; do set -- $p; log "one $2 among five $1, 800,000 deals, seed 21800"
  "$BIN/blueprint" table-match --strategies "$OUT/$1-$W.bps?$R,$OUT/$2-$W.bps?$R" --tables "$K" --deals 800000 --seed 21800 --threads 4 --aivat off --map on > "$OUT/big-one-$2-among-$1-$W.json" 2>> "$OUT/match.err" || log "BIG MATCH FAILED"
  python3 -c "
import json,sys
x=json.load(open(sys.argv[1]))['report']['results'][1]
print('800,000 deals, seed 21800: one', sys.argv[2], 'among five', sys.argv[3], 'at', sys.argv[4], 's: %+.2f +- %.2f' % (x['bb_per_100'], x['se']), 'illegal', x['illegal_actions'])" "$OUT/big-one-$2-among-$1-$W.json" "$2" "$1" "$W" | tee -a "$OUT/summary.txt"
done
until grep -q "attackers done" "$OUT/steps.txt"; do running || { echo "trees.sh ended before its attackers were done"; exit 2; }; sleep 5; done
log "pair, Vre first, S second, 300,000 hands a table"
"$PAIR" --pair yes --bp "$OUT/Vre-$W.bps" --opp "$OUT/S-$W.bps" --tables "$K" --hands 300000 --seed 78 --threads 4 > "$OUT/pair.txt" 2>> "$OUT/pair.err" || log "PAIR FAILED"
sed 's/^/pair (first Vre, second S) /' "$OUT/pair.txt" | tee -a "$OUT/summary.txt"
log "additions done"
