#!/bin/bash
# gut.sh again TIGHTER OLD ROUNDS NEW: the evenings of so many rounds of `tighter.sh weak` in OLD priced again into NEW. Two things are new: the council without its plan (`bare=` of tighter.rs), so that a line can take the plan too, and everybody is asked in the mood of his evening (tighter.rs took the mood of the evening's start until 31 December, 23:00 UTC; only the folk have moods, the three kinds' old columns must come out the same to the last digit, or it stops).
# gut.sh play TIGHTER OUT ROUNDS [KIND...]: WHOM_IT_SHUTS.md, section 3: five gut, one gut and one of the folk among strangers (STRANGERS from outside, see tighter.rs), an evening of each a round; our chair has a line that shuts nobody out, neither the door (fits=) nor the plan (trust=).
# gut.sh on TIGHTER ROWS ROUNDS NEW [KIND...]: the rows of `again`, `play` or `tighter.sh weak` with two columns more, the decisions over 10 + 0.1 priced anew with the council playing on for us, on 100 deals (`tighter on`): without its plan, and with a line at 10 + 0.1 itself. For both locks nothing else is right.
# WEAK and MORE from outside, as in tighter.sh. Four at a time; goes on where it stopped.
set -uo pipefail
export B=$2 O=$3 N=${5:-} WORDS="salt=1&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03${MORE:-}"
export ON="$WORDS&rise=0&door=0.02&fits=10:0.1&shout=1&shared=off"
export LEAD="$WORDS&rise=0&door=0.02&fits=100:100&shout=1&shared=off"
folk=(1317841 1317849 1317859)
again() { IFS=: read -r kind people cards first many <<< "$1"; p=$N/part/$kind-$first; [ ! -e "$N/$kind-$((first + many - 1))-starts.csv" ] || return 0
  for n in $(seq "$first" $((first + many - 1))); do cat "$O/$kind-$n.csv"; done > "$p-old.csv"
  "$B" again "$WEAK" "$kind" "$people" "$cards" "$first" "$many" 300 1000 "$p-old.csv" "$p.csv" "$LEAD" 2> "$p.txt" && [ "$(wc -l < "$p.csv")" = "$(wc -l < "$p-old.csv")" ] || { echo "$1 failed"; tail -2 "$p.txt"; return; }
  [ "$kind" = folk ] || cmp -s <(cut -d, -f1-13 "$p.csv") "$p-old.csv" || { echo "$1: NOT THE SAME"; return; }
  for n in $(seq "$first" $((first + many - 1))); do awk -F, -v n="$n" '$1 == n' "$p.csv" > "$N/$kind-$n.csv" && cp "$O/$kind-$n-starts.csv" "$N/"; done; }
on() { IFS=: read -r kind people cards first many <<< "$1"; p=$N/part/$kind-$first; [ ! -e "$N/$kind-$((first + many - 1))-starts.csv" ] || return 0
  for n in $(seq "$first" $((first + many - 1))); do cat "$O/$kind-$n.csv"; done > "$p-old.csv"
  "$B" on "$WEAK" "$kind" "$people" "$cards" "$first" "$many" 300 100 "$p-old.csv" "$p.csv" "$ON" 2> "$p.txt" || { echo "$1 failed"; tail -2 "$p.txt"; return; }
  cmp -s <(cut -d, -f1-15 "$p.csv") "$p-old.csv" || { echo "$1: NOT THE SAME"; return; }
  for n in $(seq "$first" $((first + many - 1))); do awk -F, -v n="$n" '$1 == n' "$p.csv" > "$N/$kind-$n.csv" && cp "$O/$kind-$n-starts.csv" "$N/"; done; }
one() { IFS=: read -r kind people cards n <<< "$1"; o=$O/$kind-$n; [ ! -e "$o-starts.csv" ] || return 0; p=$O/part/$kind-$n
  "$B" "$WEAK" "$kind" "$people" "$cards" "$n" 1 300 1000 "$p" 1 "$LEAD&ahead=12:2&trust=100:100" "$WORDS&rise=0.02" "bare=$LEAD" 2> "$p.txt" && mv "$p.csv" "$o.csv" && mv "$p-starts.csv" "$o-starts.csv" || { echo "$1 failed"; tail -2 "$p.txt"; }; }
export -f again on one
if [ "$1" = again ]; then
  mkdir -p "$N/part"
  for r in $(seq 0 $(($4 - 1))); do n=$((9100 + r)); echo "folk:${folk[r % 3]}:1322406:$n:1"; [ $((r % 8)) = 0 ] && for k in formula:3 amateur:4 learned:5; do echo "${k%:*}:1316671:132240${k#*:}:$n:$(($4 - r < 8 ? $4 - r : 8))"; done; done | xargs -P 4 -I{} bash -c 'again {}'; echo "AGAIN: all priced"; exit
fi
if [ "$1" = on ]; then
  mkdir -p "$N/part"; kinds=("${@:6}"); [ $# -gt 5 ] || kinds=(formula amateur learned folk)
  for r in $(seq 0 $(($4 - 1))); do for k in "${kinds[@]}"; do n=$((9100 + r)); m=$((9200 + r)); case $k in
    formula) echo "$k:1316671:1322403:$n:1";; amateur) echo "$k:1316671:1322404:$n:1";; learned) echo "$k:1316671:1322405:$n:1";; folk) echo "$k:${folk[r % 3]}:1322406:$n:1";;
    gut) echo "$k:1317354:1322412:$n:1";; gut+) echo "$k:1317354:1322413:$m:1";; folk+) echo "$k:${folk[r % 3]}:1322414:$m:1";;
  esac; done; done | xargs -P 4 -I{} bash -c 'on {}'; echo "ON ${kinds[*]}: all priced"; exit
fi
kinds=("${@:5}"); [ $# -gt 4 ] || kinds=(gut gut+ folk+); mkdir -p "$O/part"
for r in $(seq 0 $(($4 - 1))); do for k in "${kinds[@]}"; do case $k in
  gut) echo "gut:1317354:1322412:$((9100 + r))";; gut+) echo "gut+:1317354:1322413:$((9200 + r))";; folk+) echo "folk+:${folk[r % 3]}:1322414:$((9200 + r))";;
esac; done; done | xargs -P 4 -I{} bash -c 'one {}'; echo "GUT ${kinds[*]}: all played"
