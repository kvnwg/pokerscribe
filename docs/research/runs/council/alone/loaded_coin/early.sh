#!/bin/bash
# The cheat's early look (README.md). early.sh FILE CARDS STRANGER ITS_CARDS BIN OUT: FILE our best file, BIN the folder that holds warm, strike and lone. $0, 4 cores, about an hour. Goes on after a stop.
# PRACTICE=1: tiny, on practice cards.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); R="read=never-all-in+near-all-in"; F="$1?tables=$2&$R+tiny-first&map=1"; X="$3?tables=$4&$R&map=1"; B=$5 O=$6; mkdir -p "$O"
W=$(awk -F'\t' '$1 == "trim-rise-0.02" { print $2 }' "$D/../forms.txt"); W="${W/credit=60/credit=0}&coin=0.2"; [[ "$W" == *credit=0* ]] || exit 1
who=trap-all,trap6,fcpa6 slots=20 deals=150 strikes=1321322 notes=1321323 acts=1321324 lone=1321325
[ -z "${PRACTICE:-}" ] || { slots=1 deals=8 strikes=1321334 notes=1321334 acts=1321334 lone=1321334; }
[ -s "$O/notes.txt" ] || { "$B/warm" --file "$F" --council "$W" --weak file --tables 1316671 --seed $notes --sessions $slots --write $slots --hands 20 --threads 4 --out "$O/part" > "$O/warm.txt" 2>&1 && mv "$O/part" "$O/notes.txt"; } || exit 1
for ((k = 0; k < slots; k++)); do echo "$k $k 20"; done > "$O/slots"
"$B/strike" --file "$F" --council plain --settings $who --seed $strikes --deals $deals --count $((3 * slots)) --to "$O/plain" > "$O/plain.txt" 2>&1 || exit 1
for ((k = 0; k < slots; k++)); do
  "$B/strike" --file "$F" --council "$W" --notes "$O/notes.txt" --slots "$O/slots" --settings $who --seed $strikes --deals $deals --first $k --count 1 --to "$O/coin" >> "$O/coin.txt" 2>&1 || exit 1
  [ -s "$O/lone-$k-coin.csv" ] || "$B/lone" --file "$F" --strangers "$X;$X;$X;$X" --council "$W" --names coin --seed $acts --strikes $lone --settings $who --deals $deals --first $k --sessions 1 --more $((2 * deals)) \
    --threads 4 --out "$O/lone-$k-WAY.csv" >> "$O/lone.txt" 2>&1 || exit 1
done
date -u +%FT%TZ > "$O/end"
