#!/bin/bash
# The rows of ../README.md: play.sh OUT ROW...   ROW: two-a, two-b, families-a, families-b. Files in $W (files.sh), programs in $BIN (strong_map of commit bc54c58de, families of this branch).
# HANDS, FIRST, PIECE: the hands of `two-*`, in pieces, so that a stop loses at most one. SEED: practice cards, never counted. What is there isn't played again.
set -uo pipefail; HERE=$(cd "$(dirname "$0")" && pwd); O=${1:?}; shift; mkdir -p "$O"; W=${W:?}; T=${THREADS:-4}
R="read=never-all-in+near-all-in&map=1"
bp() { echo "blueprint:$W/$1.bps?tables=$W/$2&$R"; }
OURS="patched:$(bp ours k60)|$W/mend.patch?from=1.6"; A=$(bp A k60s); B=$(bp B k40t); A2=$(bp A2 k60u); B2=$(bp B2 k40u)
BOT="over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01@$OURS"
for row in "$@"; do
  case $row in *-a) HIM=$A; ALL="$A;$A2;$B2;$OURS"; k=1;; *-b) HIM=$B; ALL="$B;$B2;$A2;$OURS"; k=2;; *) echo "which row?"; exit 1;; esac
  case $row in
    two-*) for ((at = ${FIRST:-0}; at < ${FIRST:-0} + ${HANDS:-24000}; at += ${PIECE:-1000})); do f=$O/$row.$at.piece; [ ! -s "$f" ] || continue
        "$BIN/strong_map" --file "$OURS" --others "$HIM" --helpers "$ALL" --bot "$BOT" --part two --leads yes --draws 4000 --seed "${SEED:-$((1322210 + k))}" --first $at --hands "${PIECE:-1000}" --threads $T > "$f.new" 2> "$O/$row.err" < /dev/null && mv "$f.new" "$f" || { echo "$row STOPPED at $at"; exit 1; }
        echo "$(date -u +%T) $row $at"; done;;
    families-*) f=$O/$row.jsonl; [ ! -s "$f" ] || continue
        "$BIN/families" --file "$OURS" --others "$HIM" --models "$ALL" --seed "${SEED:-$((1322212 + k))}" --sessions "${SESSIONS:-40}" --threads $T > "$f.new" 2> "$O/$row.err" < /dev/null && mv "$f.new" "$f" || { echo "$row STOPPED"; exit 1; }
        echo "$(date -u +%T) $row";;
  esac
done
echo "$(date -u +%T) all"
