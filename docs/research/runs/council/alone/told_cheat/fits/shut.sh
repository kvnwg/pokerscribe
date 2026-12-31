#!/bin/bash
# shut.sh SHUT NEXT BRAVER OUT PART...: WHOM_IT_SHUTS.md. Goes on where it stopped, four evenings at a time. SHUT is shut.rs built beside tighter.rs; NEXT and BRAVER the rows of `tighter.sh weak`; WEAK from outside, as there.
# PART: braver (192 evenings, 4 kinds of tables), next (64 of the folk), own (16 of each of our kinds' own people), check (32 of the people that were looked at for nothing here), gut (the 64 evenings of five `gut`, NEXT the rows of `gut.sh play`).
set -uo pipefail
export B=$1 N=$2 D=$3 O=$4
export READER="salt=1&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0&door=0.02&fits=10:0.2&shout=1&shared=off&ahead=12:2&trust=10:0.2&kinds=GTDRP"
one() { IFS=: read -r part kind people cards n <<< "$1"; o=$O/$part/$kind-$n; [ -e "$o-bits.csv" ] && return; mkdir -p "$O/part/$part"; p=$O/part/$part/$kind-$n
  case $part in braver) rows=$D/$kind-$n.csv;; next | gut) rows=$N/$kind-$n.csv;; *) rows=-;; esac
  "$B" "$WEAK" "$kind" "$people" "$cards" "$n" 1 300 "$p" 1 "$rows" "$READER" 2> "$p.txt" && mkdir -p "$O/$part" && mv "$p.csv" "$o.csv" && mv "$p-bits.csv" "$o-bits.csv" || { echo "$1 failed"; tail -2 "$p.txt"; }; }
export -f one
folk=(1317841 1317849 1317859)
for part in "${@:5}"; do
  case $part in
    braver) for r in $(seq 0 47); do n=$((9100 + r)); echo "$part:folk:${folk[r % 3]}:1322406:$n $part:formula:1316671:1322403:$n $part:amateur:1316671:1322404:$n $part:learned:1316671:1322405:$n"; done;;
    next) for r in $(seq 0 63); do echo "$part:folk:${folk[r % 3]}:1322406:$((9100 + r))"; done;;
    own) for r in $(seq 0 15); do for k in G T D R; do echo "$part:$k:1322411:1322411:$((9200 + r))"; done; done;;
    gut) for r in $(seq 0 63); do echo "$part:gut:1317354:1322412:$((9100 + r))"; done;;
    check) for r in $(seq 0 31); do echo "$part:folk:1317853:1322410:$((9200 + r))"; done;;
  esac
done | tr ' ' '\n' | xargs -P 4 -I{} bash -c 'one {}'
echo "SHUT ${*:5}: all played"
