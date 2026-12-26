#!/bin/bash
# Step 2 of README.md: the councils V2, F, G and today's (V0) on the same cards. $0, offline. The same command goes on after a stop.
#   OWN=X step2.sh tables FIRST COUNT   sessions FIRST to FIRST + COUNT - 1 at each of the five weak kinds; X is G's own part (none: only V2 and F)
#   ONLY=3 OWN=0.75 step2.sh tables 400 40   the third council alone, G, on the same cards (files KIND-g400.csv; so G was played, after F was read)
#   OWN=X step2.sh live [SESSIONS]      somebody who knows the councils' notes at every hand strikes at five live ones of each kind
# FILE, TABLES: the lab file and its card groups. OUT: a folder outside the repository. BIN: cargo's release folder.
set -uo pipefail
: "${FILE:?}" "${TABLES:?}" "${OUT:?}" "${BIN:?}"
X=$BIN/examples; T=${T:-4}; F="$FILE?tables=$TABLES&read=never-all-in+near-all-in&map=1"; mkdir -p "$OUT/step2"; cd "$OUT/step2"
W='salt=1&home=seat&pays=0.13&credit=5&agree=off&bluffs=agree'; ARMS=("$W" "$W&counts=now" ${OWN:+"$W&counts=now&own=$OWN"} "salt=1&home=seat&pays=0.06&credit=7.5"); [ -n "${ONLY:-}" ] && ARMS=("${ARMS[$((ONLY - 1))]}")
log() { echo "$(date -u +%FT%TZ) $*" | tee -a steps.txt; }
case "${1:?}" in
tables)
  for a in formula:TDR:1316671:1318861 gut::1316671:1318864 folk::1317849:1318865 amateur:GTD:1316671:1318862 learned:GR:1316671:1318863; do
    IFS=: read -r kind letters players cards <<< "$a"; f=$kind-${ONLY:+g}$2.csv; [ -s "$f" ] && continue
    "$X/room" --file "$F" --arms "$(printf '%s\n' "${ARMS[@]}" | sed "s/home=seat/&${letters:+\&kinds=$letters}/" | paste -sd,)" --table $kind --tables $players --seed ${SEED:-$cards} \
      --first $2 --sessions $3 --hands ${HANDS:-300} --price 60 --threads $T --out "$f.part" > "$f.log" 2>&1 && mv "$f.part" "$f" && log "$f" || log "$f FAILED: $(tail -c 300 "$f.log")"
  done;;
live)
  n=0; for w in "${ARMS[@]}"; do n=$((n + 1)); [ -s live-$n/plans_trap6_0.csv ] && continue; mkdir -p live-$n
    "$X/planner" --file "$F" --council "$w" --who plans:trap6:0 --seed ${SEED:-1318866} --sessions ${2:-16} --hands ${HANDS:-300} --threads $T --to live-$n > live-$n.log 2>&1; log "live $w"; done;;
esac
