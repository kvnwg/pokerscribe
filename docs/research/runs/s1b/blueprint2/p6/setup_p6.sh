#!/bin/bash
# Part 6's files (PREREG.md here, "Files", order steps 1 and 2), at $0 in a 4-core container:
# the k10 tables, B's training to 64M, the leaf tables (R and E at turn and flop starts, the
# noise builds), the table reports and the expansions Rx. Resumable: a step whose output is
# there is skipped (a stopped training goes on from its checkpoint).
#
#   bash setup_p6.sh FILES
#
# FILES gets B.bps, k10 (a link), run/ (the training), R, E, N (noise) and Rx tables; results/
# here gets train.jsonl, setup.log, the reports (report_turn.*, report_flop.*) and
# files_sha256.txt. The binaries are built from the checkout's commit (engine/target/release).
set -euo pipefail
F=$(realpath -m "$1")
HERE=$(dirname "$(realpath "$0")")
REPO=$(realpath "$HERE/../../../../../..")
BIN=$REPO/engine/target/release
EX=$BIN/examples/leaf_rep
RES=$HERE/results
K10=/root/abstraction/k10
mkdir -p "$F" "$RES"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$RES/setup.log"; }

(cd "$REPO/engine" && cargo build --release --locked --bin blueprint --bin search \
    --bin abstraction-build && cargo build --release --locked -p search --example leaf_rep)

if [ ! -f "$K10/river.abs" ]; then
  say "k10 tables"
  "$BIN/abstraction-build" build --out "$K10" --buckets 10 >> "$RES/setup.log" 2>&1
fi
ln -sfn "$K10" "$F/k10"

if [ ! -f "$F/run/strategy-64000000.bps" ]; then
  say "training B to 64M"
  "$BIN/blueprint" train --spec "$HERE/spec.json" --dir "$F/run" --until 64000000 \
      >> "$RES/train.jsonl"
fi
[ -f "$F/B.bps" ] || cp "$F/run/strategy-64000000.bps" "$F/B.bps"
say "B $(sha256sum "$F/B.bps" | cut -d' ' -f1)"

# The representative tables (search leaf, the plan by group), then the tables at every member
# and the noise builds (leaf_rep build). R and E of a start share a seed.
leaf() {  # start ext seed lanes
  if [ ! -f "$F/R.$2" ]; then
    say "R.$2"
    "$BIN/search" leaf --strategy "$F/B.bps" --tables "$F/k10" --start "$1" --lanes "$4" \
        --deals 20000 --threads 4 --seed "$3" > "$RES/build_R_$1.json" 2>> "$RES/setup.log"
    mv "$F/B.bps.$2" "$F/R.$2"
  fi
  if [ ! -f "$F/E.$2" ]; then
    say "E.$2"
    "$EX" build --strategy "$F/B.bps" --tables "$F/k10" --start "$1" --lanes "$4" \
        --deals 20000 --threads 4 --seed "$3" --out "$F/E.$2" \
        > "$RES/build_E_$1.json" 2>> "$RES/setup.log"
  fi
}
noise() {  # start ext seed lanes
  if [ ! -f "$F/N.$2" ]; then
    say "N.$2"
    "$EX" build --strategy "$F/B.bps" --tables "$F/k10" --start "$1" --lanes "$4" \
        --deals 20000 --threads 4 --seed "$3" --out "$F/N.$2" \
        > "$RES/build_N_$1.json" 2>> "$RES/setup.log"
  fi
}
leaf turn leaf 1302901 16
leaf flop pfleaf 1302902 7
noise turn leaf 1302903 16
noise flop pfleaf 1302904 7

for s in turn flop; do
  ext=leaf; [ "$s" = flop ] && ext=pfleaf
  if [ ! -f "$F/Rx.$ext" ]; then
    say "report $s"
    "$EX" report --strategy "$F/B.bps" --tables "$F/k10" --start "$s" --rep "$F/R.$ext" \
        --every "$F/E.$ext" --noise "$F/N.$ext" --expand "$F/Rx.$ext.tmp" \
        --json "$RES/report_$s.json" > "$RES/report_$s.txt" 2>> "$RES/setup.log"
    mv "$F/Rx.$ext.tmp" "$F/Rx.$ext"
  fi
done

(cd "$F" && sha256sum B.bps R.leaf E.leaf N.leaf Rx.leaf R.pfleaf E.pfleaf N.pfleaf Rx.pfleaf \
    k10/flop.abs k10/turn.abs k10/river.abs) > "$RES/files_sha256.txt"
(cd "$BIN" && sha256sum blueprint search abstraction-build examples/leaf_rep) \
    > "$RES/binaries_sha256.txt"
say "done"
