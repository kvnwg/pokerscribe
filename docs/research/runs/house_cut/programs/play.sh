#!/bin/bash
# The counts of ../README.md: the four files in the same chair on the same cards, at a table with the house's cut. Every count in parts, so that it goes on after a stop. $0.
#   L=folder of train.sh BIN=target/release OUT=folder bash play.sh ROW SESSIONS PARTS TABLE STREAM [ARM ...]
# TABLE: strong:FILE (five of scut or splain), formula, amateur or learned. The files don't look at the cut, so the line has both tables: with it, and `before` it.
set -uo pipefail
L=${L:?}; BIN=${BIN:?}; OUT=${OUT:?}; T=${T:-4}; ROW=$1; N=$2; PARTS=$3; TABLE=$4; STREAM=$5; shift 5
name() { local k=k30; [[ $1 == s* ]] && k=k30s; echo "blueprint:$L/$1.bps?tables=$L/$k&read=never-all-in+near-all-in+tiny-first&map=1"; }
case $TABLE in
  strong:*) TABLE="strong:$(name "${TABLE#strong:}")"; SEED=1316601;;
  formula) SEED=1316672;; amateur) SEED=1316673;; learned) SEED=1316674;;
esac
ARMS=$(for a in "${@:-plain}"; do name "$a"; done | paste -sd,); mkdir -p "$OUT"
for ((p = 0; p < PARTS; p++)); do
  f="$OUT/$ROW-$(printf %03d $p).json"; [ -s "$f" ] && continue
  "$BIN/exam" play --seed $SEED --table "$TABLE" --rake "${RAKE:-5,3,nfnd}" --stream "$STREAM" --arms "$ARMS" --sessions $((N / PARTS)) --first $((p * (N / PARTS))) --threads "$T" > "$f.part" 2> "$f.err" \
    && mv "$f.part" "$f" && rm -f "$f.err" || echo "$(date -u +%FT%TZ) $f FAILED: $(tail -c 300 "$f.err")"
done
