#!/bin/bash
# gut.sh mood TIGHTER OUT ROUNDS: the folk of so many rounds of `tighter.sh weak` priced again with everybody in the mood of his evening (tighter.rs took the mood of the evening's start until 31 December, 23:00 UTC); the old rows go into OUT/start.
# gut.sh play TIGHTER OUT ROUNDS [KIND...]: WHOM_IT_SHUTS.md, section 3: five gut, one gut and one of the folk among strangers (STRANGERS from outside, see tighter.rs), an evening of each a round; our chair has a line that shuts nobody out, neither the door (fits=) nor the plan (trust=).
# WEAK and MORE from outside, as in tighter.sh. Four evenings at a time; goes on where it stopped.
set -uo pipefail
export B=$2 O=$3 WORDS="salt=1&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03${MORE:-}"
folk=(1317841 1317849 1317859); mkdir -p "$O/part"
again() { IFS=: read -r people n <<< "$1"; o=$O/folk-$n.csv; [ ! -s "$o" ] || [ -e "$O/start/folk-$n.csv" ] && return; mkdir -p "$O/start"; p=$O/part/again-$n.csv
  "$B" again "$WEAK" folk "$people" 1322406 "$n" 1 300 1000 "$o" "$p" 2> "$p.txt" && [ "$(wc -l < "$p")" = "$(wc -l < "$o")" ] && mv "$o" "$O/start/" && mv "$p" "$o" || { echo "$1 failed"; tail -2 "$p.txt"; }; }
one() { IFS=: read -r kind people cards n <<< "$1"; o=$O/$kind-$n; [ -e "$o-starts.csv" ] && return; p=$O/part/$kind-$n
  "$B" "$WEAK" "$kind" "$people" "$cards" "$n" 1 300 1000 "$p" 1 "$WORDS&rise=0&door=0.02&fits=100:100&shout=1&shared=off&ahead=12:2&trust=100:100" "$WORDS&rise=0.02" 2> "$p.txt" && mv "$p.csv" "$o.csv" && mv "$p-starts.csv" "$o-starts.csv" || { echo "$1 failed"; tail -2 "$p.txt"; }; }
export -f again one
if [ "$1" = mood ]; then
  for r in $(seq 0 $(($4 - 1))); do echo "${folk[r % 3]}:$((9100 + r))"; done | xargs -P 4 -I{} bash -c 'again {}'; echo "MOOD: all priced again"; exit
fi
kinds=("${@:5}"); [ $# -gt 4 ] || kinds=(gut gut+ folk+)
for r in $(seq 0 $(($4 - 1))); do for k in "${kinds[@]}"; do case $k in
  gut) echo "gut:1317354:1322412:$((9100 + r))";; gut+) echo "gut+:1317354:1322413:$((9200 + r))";; folk+) echo "folk+:${folk[r % 3]}:1322414:$((9200 + r))";;
esac; done; done | xargs -P 4 -I{} bash -c 'one {}'; echo "GUT ${kinds[*]}: all played"
