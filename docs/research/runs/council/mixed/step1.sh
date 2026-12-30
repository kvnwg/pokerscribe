#!/bin/bash
# Step 1 of README.md: step1.sh WORK [main2|main1|why2|why1 ...]. $0, 4 cores. Every block of 20 sessions is a file of its own; the same command goes on where it stopped.
set -uo pipefail
W=${1:?}; shift; O=$W/step1; mkdir -p "$O"; R="read=never-all-in+near-all-in&map=1"
F="$W/ours.bps?tables=$W/k60&$R"; S="$W/stranger.bps?tables=$W/k60s&$R"
P="pays=0.06&credit=7.5"; B="$P&bold=0.19:1:agreed"; V="pays=0.19&credit=5&agree=off&bluffs=agree"
main=("$P" "$B" "$V" "$P&guests=0:0" "$B&guests=0:1.13:agreed" "$V&guests=0:0")
why=("$P" "$P&guests=0:0" "$P&guests=0:0&company=unpaid" "$P&guests=0:0&company=unsure" "$P&guests=0:0&company=models")
log() { echo "$(date -u +%FT%TZ) $*" >> "$W/log"; }
play() { # arms, weak ones, kind:letters:players:cards:from, first session
  IFS=: read -r kind letters players cards from <<< "$3"; local first=$((from + $4)) more=""; local f=$O/$1$2-$kind-$first; [ -s "$f.csv" ] && return
  local -n words=$1; [ "$1" = why ] && more=",see=truth&hedge=0"
  local arms; arms=$(printf "salt=1&home=seat${letters:+&kinds=$letters}&%s\n" "${words[@]}" | paste -sd,)$more
  "$W/bin/room" --file "$F" --strong "$S" --weak "$2" --table "$kind" --tables "$players" --seed "$cards" --first "$first" --sessions 20 --hands 300 --price 60 --threads 4 \
    --arms "$arms" --out "$f.part" --moves "$f.moves.csv" > "$f.txt" 2>&1 && mv "$f.part" "$f.csv" && log "$(basename "$f"): $(head -1 "$f.txt")" || { log "$f FAILED: $(tail -c 200 "$f.txt")"; exit 1; }
}
KINDS=(folk::1317859:1320565:100000 formula:TDR:1316671:1320566:120000 amateur:GTD:1316671:1320567:120000 learned:GR:1316671:1320568:120000 gut::1316671:1320569:120000)
for part in "${@:-main2}"; do for first in 0 20; do
  case $part in
  main?) for k in "${KINDS[@]}"; do play main "${part#main}" "$k" $first; done;;
  why?) [ $first = 0 ] && for k in "${KINDS[@]:0:2}"; do play why "${part#why}" "$k" 0; done;;
  esac
done; log "$part, up to $((first + 20)) sessions a kind"; done
