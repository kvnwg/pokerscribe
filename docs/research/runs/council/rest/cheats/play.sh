#!/bin/bash
# play.sh [NAME...]: the cheats that we know at the forms NAME (../CHEATS.md), $0, lab files only. The same line goes on after a stop; a form named later joins on the same cards. `both` comes first, the others are held against it.
# TO (24) rounds, and COSTUME (8) pieces of the striker in costume: more only for an error that is too large (../CHEATS.md). FILES: the folder with the two lab files and their card groups; BIN: the folder with calm, fill, lone and search (calm.patch, back.patch, fcpa6.patch, each alone on this commit's engine); OUT: where the rows go; AT: how many pieces at a time.
S=${FILES:?the folder of the lab}; export BIN=${BIN:?the programs} S; mkdir -p "${OUT:?a folder for the rows}"; cd "$OUT" || exit 1
export OURS="$S/lab/mwi-1.bps?tables=$S/lab/k60&read=never-all-in+near-all-in" x="$S/lab2/lean-1.bps?tables=$S/lab2/k30&read=never-all-in+near-all-in&map=1"
# The council of our best bot to the letter (exam/told/FROZEN_NEXT.md), and what the cheat takes it for in the play-outs that price our moves: the same without its plan. Each form adds its words to both.
export PLAIN='kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0&door=0.02&fits=10:0.2&shout=1&shared=off&deals=2&margin=0.7' PLANS='&ahead=12:2&trust=10:0.2'
# A strike: the council that plans, open in every hand and with an account that always covers it (../planning_cheat_real/strike.sh).
export STRIKE='salt=1&home=seat&pays=0.06&credit=900&agree=off&pull=1:1:0.03&rise=0.02&bluffs=off&sizes=agree&ahead=12:2&deals=2&margin=0.7'
{ yes 0.05 | head -n 30; echo 0; } > strikes.plan      # 30 hands in costume, then all he can get
words() { case $1 in both) ;; each) echo '&each=0';; streets) echo '&streets=2:4:10&boards=40';; all) echo '&each=0&streets=2:4:10&boards=40';; *) echo "no form $1" >&2; exit 1;; esac; }
one() { read -r job form first <<< "$1"; w=$(words "$form") || exit 255; o=$job-$form-$first; [ -e "$o/done" ] && return; rm -rf "$o"; mkdir "$o"; ours="$OURS+tiny-first&map=1" four="$x;$x;$x;$x"
  case $job in
    calm) "$BIN/calm" --file "$ours" --strangers "$four" --unknown 1 --who cloak:trap-all:0:0.3 --suit "$x" --seed 1323100 --first "$first" --sessions 4 --threads 1 --line 10:0.2 --price 24 --council "$PLAIN$w$PLANS" --thinks "$PLAIN$w$PLANS" --quick "$PLAIN$w" --sample 60 --to "$o";;
    costume) "$BIN/fill" --file "$ours" --strangers "$four" --who fits:trap-quiet:0.1:D --seed 1323101 --first "$first" --sessions 2 --threads 1 --council "$PLAIN$w$PLANS" --thinks "$PLAIN$w" --mind 60 --sample 6 --to "$o";;
    newname) "$BIN/fill" --file "$ours" --strangers "$four" --who fits:trap-quiet:plan:D --leaves shut:40:4 --plan strikes.plan --seed 1323102 --first "$first" --sessions 4 --threads 1 --council "$PLAIN$w$PLANS" --thinks "$PLAIN$w" --mind 60 --sample 6 --to "$o";;
    strike) "$BIN/lone" --file "$OURS&map=1" --strangers "$four" --seed 1323103 --strikes 1323104 --first "$first" --sessions 2 --deals 16 --threads 1 --notes first --settings trap-all --after 60 --sample 100 --how storms:100 --council "$STRIKE;$STRIKE$w" --names "both,$form" --out "$o/WAY.csv" --odds "$o/WAY.odds";;
    fcpa6) "$BIN/search" lbr6 --settings fcpa6 --against "council:$ours&$PLAIN$w$PLANS" --play "blueprint:$S/lab/mwi-1.bps?read=never-all-in+near-all-in+tiny-first" --tables "$S/lab/k60" --deals 250 --first-deal "$first" --seed 1323105 --threads 1 --block 2 --out "$o/it.json" --deal-rows "$o/it.csv";;
  esac > "$o/said.txt" 2>&1 < /dev/null; e=$?; [ $e = 0 ] && touch "$o/done"; echo "$(date -u +%T) $o $e" >> steps.txt; }
export -f words one
forms=("$@"); [ "${1:-}" = both ] && [ $# -ge 2 ] || { echo "both first, and another form"; exit 1; }
n=${TO:-24} c=${COSTUME:-8}
for ((r = 0; r < (n > c ? n : c); r++)); do for form in "${forms[@]}"; do
  [ $r -ge $c ] || echo "costume $form $((2 * r))"; [ $r -ge 4 ] || echo "fcpa6 $form $((250 * r))"; [ $r -lt $n ] || continue
  echo "calm $form $((4 * r))"; echo "newname $form $((4 * r))"
  [ "$form" = both ] || for k in 0 1; do echo "strike $form $((4 * r + 2 * k))"; done
done; done | xargs -P "${AT:-4}" -I{} bash -c 'one "{}"'
echo "$(date -u +%T) end: ${forms[*]}" >> steps.txt
