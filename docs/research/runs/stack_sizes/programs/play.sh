#!/bin/bash
# Counts of README.md: pairs of files in the same chair on the same cards. Every row in parts, so that it goes on after a stop. $0.
#   L=folder of train.sh BIN=target/release OUT=folder bash play.sh ROW SESSIONS PARTS TABLE STACKS STREAM ARM [ARM ...]
# TABLE: strong:FILE, strong=NAME (a whole name), formula, amateur or learned. An arm: a file's name (o100), or NAME=whole name of an agent.
# STACKS: everybody's big blinds, or drawn:20,50,... SESSIONS of 300 hands are split into PARTS; the cards of a session depend on STREAM and its number alone.
set -uo pipefail
L=${L:?}; BIN=${BIN:?}; OUT=${OUT:?}; T=${T:-4}; ROW=$1; N=$2; PARTS=$3; TABLE=$4; STACKS=$5; STREAM=$6; shift 6
. "$(dirname "$0")/names.sh"
name() { case $1 in *=*) echo "${1#*=}";; *) plain "$1";; esac; }
case $TABLE in
  strong:*) TABLE="strong:$(plain "${TABLE#strong:}")"; SEED=1316601;;
  strong=*) TABLE="strong:${TABLE#strong=}"; SEED=1316601;;
  formula) SEED=1316672;; amateur) SEED=1316673;; learned) SEED=1316674;;
esac
ARMS=$(for a in "$@"; do name "$a"; done | paste -sd,); mkdir -p "$OUT"
for ((p = 0; p < PARTS; p++)); do
  f="$OUT/$ROW-$(printf %03d $p).json"; [ -s "$f" ] && continue
  "$BIN/exam" play --seed $SEED --table "$TABLE" --stacks "$STACKS" --stream "$STREAM" --arms "$ARMS" --sessions $((N / PARTS)) --first $((p * (N / PARTS))) --threads "$T" > "$f.part" 2> "$f.err" \
    && mv "$f.part" "$f" && rm -f "$f.err" || echo "$(date -u +%FT%TZ) $f FAILED: $(tail -c 300 "$f.err")"
done
