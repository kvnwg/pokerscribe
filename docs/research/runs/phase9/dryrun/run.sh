#!/bin/bash
# Phase 9's dry run at 20 big blinds and $0 (README.md, section 9, item 7), on this
# repository's 4-thread cloud session, from the repository's root:
#
#   docs/research/runs/phase9/dryrun/run.sh [ROOT]          (ROOT default /root/p9dry)
#
# Before it: the k200 tables and the 20bb blueprint, trained again with Phase 5's spec
# (blueprint-spec.json here):
#   engine/target/release/abstraction-build build --out /root/abstraction/k200 --buckets 200
#   engine/target/release/blueprint train --spec docs/research/runs/phase9/dryrun/blueprint-spec.json \
#       --dir /root/p9dry/bp --until 64000000 --every-minutes 10
# plan.json here names those files. Everything is offline, against our own agents (rule 4).
set -euo pipefail
R=${1:-/root/p9dry}
HERE=docs/research/runs/phase9/dryrun
B=engine/target/release/search
S=$R/bp/strategy-64000000.bps
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$R/log.txt"; }
(cd engine && cargo build --release --locked --bin search --bin valuenet)

log "B stage 1 (the data job, T, F, O1)"
python3 -m tools.valuenet stage1 --plan $HERE/plan.json --work "$R/work" --out "$R/out" --threads 4 \
  >> "$R/stage1.log" 2>&1
log "C gate.py, stage 1"
python3 docs/research/runs/phase9/gate.py 1 "$R/out" --plan $HERE/plan.json > "$R/gate1.log" 2>&1 || true

F=$R/out/f-$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['f']['chosen'])" "$R/out/stage1.json").psvnet
LEAF=$(ls "$R"/work/*.leaf | head -1)
log "D benches: V (F $F) and S (leaf tables $LEAF), 50 hands, seed 6381"
[ -f "$R/out/bench-v.json" ] || $B bench --strategy "$S" --hands 50 --seed 6381 --threads 4 --leaf-choice both \
  --leaf-source fnet --value-net "$F" --out "$R/out/bench-v.json" >> "$R/bench.log" 2>&1
[ -f "$R/out/bench-s.json" ] || $B bench --strategy "$S" --hands 50 --seed 6381 --threads 4 --leaf-choice both \
  --leaf "$LEAF" --out "$R/out/bench-s.json" >> "$R/bench.log" 2>&1
log "E V (search-b) against S (search), 2,000 deals, seed 6391, shared randomness"
[ -f "$R/out/match.json" ] || $B match --strategy "$S" --deals 2000 --seed 6391 --threads 4 --against search \
  --shared-randomness 1 --leaf "$LEAF" --leaf-choice both --b-leaf-source fnet --b-value-net "$F" \
  --out "$R/out/match.json" >> "$R/match.log" 2>&1
log "done"
