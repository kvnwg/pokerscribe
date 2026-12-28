#!/bin/bash
# README.md, part 10: the patch from 2 times our size on (`from=2`) instead of 1.6. $0, offline.
#   OURS=.../strategy.bps TABLES=.../k200 PATCH=.../big-1320003.patch BIN=engine/target/release PY=python-with-torch-and-the-binding B='.../B-small.plcp?tables=.../buckets-200' OUT=folder bash higher.sh PART...
# The parts, in the order of the rule: learn (question a: eight learners for each of the two grids, and, deciding nothing, the same learners against from=1.6), attack (question b: LBR6 with wide-t's sizes, on part
# 8's deals, whose row for from=1.6 is OLD, and with the open to 5 at 4.9), outside (question d), weak (question c). What is there isn't played again. Read with read_higher.py.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); : "${OURS:?}" "${TABLES:?}" "${PATCH:?}" "${BIN:?}" "${OUT:?}"; T=${T:-4}; mkdir -p "$OUT"; export PY ABR6=${ABR6:-$BIN/abr6}; X=${X:-$BIN/examples}
R="never-all-in+near-all-in+tiny-first"; F="$OURS?tables=$TABLES&read=$R&map=1"; O="blueprint:$F"
M="council:$F&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5&patch=$PATCH"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/steps.txt"; }
tables() { # name, table, seed, count
  [ -s "$OUT/$1.jsonl" ] && return
  "$X/forks" --plain "$O" --arms "$M?from=1.6,$M?from=2" --sizes "$PATCH" --table "$2" --seed "$3" --hands 300 --count "$4" --pairs 100 --ways all --each no --minutes 600 --threads "$T" > "$OUT/part" 2> "$OUT/err" && mv "$OUT/part" "$OUT/$1.jsonl" && log "$1"
}
attack() { # name, from, settings, seed
  [ -s "$OUT/attack/$1.json" ] && return
  "$BIN/search" lbr6 --against "patched:$O|$PATCH?from=$2" --play "$O" --settings "$3" --deals "${WIDE:-22000}" --seed "$4" --players 6 --threads "$T" --load map --out "$OUT/attack/part" --deal-rows "$OUT/attack/$1.csv" > "$OUT/attack/$1.txt" 2>&1 \
    && mv "$OUT/attack/part" "$OUT/attack/$1.json" && log "attack $1"
}
for part in "$@"; do case $part in
  learn) export SEEDS="${TRAIN:-1320081 1320082 1320083 1320084 1320085 1320086 1320087 1320088}" EVAL=${EVAL:-1320089} MANY=${MANY:-8}; H=${HANDS:-1000000}
    HANDS=$H GRIDS="wide under" bash "$D/../adapting/curve.sh" "$OUT/learn" train higher "patched:$O|$PATCH?from=2" "$TABLES"
    for g in wide under; do
      ONLY=$g-$H bash "$D/../adapting/curve.sh" "$OUT/learn" eval higher "patched:$O|$PATCH?from=2" "$TABLES"
      AS=today ONLY=$g-$H bash "$D/../adapting/curve.sh" "$OUT/learn" eval higher "patched:$O|$PATCH?from=1.6" "$TABLES"
    done; ! grep FAILED "$OUT/learn/steps.txt";;
  attack) mkdir -p "$OUT/attack"; [ -s "$OUT/attack/wide-t-1.6.json" ] || for e in csv json; do cp "${OLD:?}/wide-t-from=1.6.$e" "$OUT/attack/wide-t-1.6.$e" || exit 1; done
    attack wide-t-2 2 wide-t 1320009 && attack under-1.6 1.6 wide-t:open=4.9 "${SEED:-1320090}" && attack under-2 2 wide-t:open=4.9 "${SEED:-1320090}";;
  weak) for k in amateur:480 learned:360 formula:120; do tables "${k%:*}" "${k%:*}" "${SEED:-1320091}" "${N:-${k#*:}}" || exit 1; done;;
  outside) S="plcp:${B:?}"; tables outside "strong:${S/plcp:plcp:/plcp:}" "${SEED:-1320092}" "${N:-60}";;
  *) echo "no part $part"; exit 2;;
esac || { log "FAILED $part"; exit 1; }; log "$part finished"; done
