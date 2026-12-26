#!/bin/bash
# "D with the patch" (D.md): D with and without the big-raise patch on the same cards. $0, offline, one free machine, half an hour on 4 cores.
#   OURS=.../strategy.bps TABLES=.../k200 PATCH=.../big-1319016.patch B="OUTSIDE.plcp?tables=..." X=engine/target/release/examples OUT=folder bash with_patch.sh
# The engine is b0fd914f9's (`cargo build --release -p exam --example forks`). A table that is there is kept, so the same command goes on after a stop.
# PARTS="amateur" for one table. N=10: sessions of 300 hands a table. Read it once, when both are there: python3 with_patch.py OUT
set -uo pipefail
OUT=${OUT:?}; X=${X:?}; T=${T:-$(nproc)}; mkdir -p "$OUT"
F="${OURS:?}?tables=${TABLES:?}&read=never-all-in+near-all-in+tiny-first&map=1"; P="${PATCH:?}?from=1.6"
C="kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5"
D="over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01"
# In this order, and with_patch.py counts on it: the file with the patch (the marker), D's thinking alone without and with it, the council without and with it, D without and with it.
ARMS="free:patched:blueprint:$F|$P,$D@blueprint:$F,free:$D@patched:blueprint:$F|$P"
ARMS+=",council:$F&$C,council:$F&patch=$P&$C,both:council:$F&$C|$D@blueprint:$F,both:council:$F&patch=$P&$C|$D@patched:blueprint:$F|$P"
at() { # name, table, seed
  [ -s "$OUT/$1.jsonl" ] && return
  if "$X/forks" --plain "blueprint:$F" --arms "$ARMS" --table "$2" --players 1316601 --seed "$3" --hands 300 --count "${N:-10}" --pairs 300 --ways own --threads "$T" --whole-from 20 > "$OUT/$1.part" 2> "$OUT/$1.err"; then
    mv "$OUT/$1.part" "$OUT/$1.jsonl"; echo "$(date -u +%FT%TZ) $1" | tee -a "$OUT/steps.txt"
  else echo "$(date -u +%FT%TZ) $1 FAILED: $(tail -1 "$OUT/$1.err" | cut -c1-300)" | tee -a "$OUT/steps.txt"; exit 1; fi
}
for part in ${PARTS:-amateur bot}; do
  case $part in amateur) at amateur amateur 1319819;; bot) S="plcp:${B:?}"; at bot "strong:${S/plcp:plcp:/plcp:}" 1319820;; *) echo "no part $part"; exit 2;; esac
done
echo "$(date -u +%FT%TZ) finished" | tee -a "$OUT/steps.txt"
