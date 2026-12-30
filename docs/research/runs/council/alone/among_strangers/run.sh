#!/bin/bash
# run.sh WORK STEP...: the steps of README.md, in blocks that are files of their own; the same command goes on after a stop. $0, 4 cores. WORK: the folder of files.sh. UNTIL: seconds since 1970 after which no new block starts.
# look: room --track. strikes N: up to N sessions a stranger, 4 a block. evenings N: payers and live evenings, 20 a block. PRACTICE=1: tiny blocks on practice cards, never counted.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); W=${1:?}; shift; B=${BIN:-$W/bin}; O=${OUT:-$W/rows}; T=${T:-4}; UNTIL=${UNTIL:-9999999999}; mkdir -p "$O"
R="read=never-all-in+near-all-in&map=1"; F="$W/ours.bps?tables=$W/k60&$R"
X3="$W/stranger3.bps?tables=$W/k10t&$R"; X4="$W/stranger4.bps?tables=$W/k40t&$R"
LOOK=1320801 WEAK=1320802 STRIKES=1320803 EVENINGS=1320804; DEALS=300; each=4; many=20; hands=300
[ -n "${PRACTICE:-}" ] && { LOOK=1320831 WEAK=1320832 STRIKES=1320833 EVENINGS=1320834; DEALS=${DEALS_P:-6}; each=1; many=2; hands=${HANDS_P:-60}; }
form() { awk -F'\t' -v n="$1" '$1 == n { print $2 }' "$D/../forms.txt"; }
ACCOUNT='salt=1&home=seat&pays=0.06&credit=900'; FIT='&agree=off&pull=1:1:0.03&rise=0.02'
WAYS="$ACCOUNT;$ACCOUNT$FIT&bluffs=agree;$ACCOUNT$FIT&bluffs=off&sizes=agree"      # ../safer/ways.txt and ../../bold/prices/ways.txt: today, fitted, trim
say() { echo "$(date -u +%FT%TZ) $*" >> "$O/steps.txt"; }
late() { [ "$(date +%s)" -ge "$UNTIL" ] && { say "the time is up"; exit 0; }; }
for step in "$@"; do IFS=: read -r what n <<< "$step"; case $what in
look) for s in 3 4; do x=X$s; f=$O/look-$s; [ -s "$f.csv" ] && continue
  "$B/room" --file "$F" --strong "${!x}" --weak 0 --table folk --tables 1317859 --seed $LOOK --first 0 --sessions ${n:-24} --hands $hands --threads "$T" --arms "$(form today)" --track "$f.csv" --out "$f.rows" > "$f.txt" 2>&1 && say "look $s" || { say "look $s FAILED"; exit 1; }; done;;
strikes) for ((k = 0; k < n; k += each)); do for s in 3 4; do x=X$s; f=$O/strikes-$s-$(printf %03d $k); [ -s "$f-trim.csv" ] && continue; late
  "$B/lone" --file "$F" --strangers "${!x};${!x};${!x};${!x}" --council "$WAYS" --names today,fitted,trim --seed $WEAK --strikes $STRIKES --settings trap6,trap-all,fcpa6 --deals $DEALS --books 1 \
    --first $((1000 * (s - 3) + k)) --sessions $each --threads "$T" --out "$f-WAY.csv" > "$f.txt" 2>&1 && say "strikes $s from $k" || { say "strikes $s from $k FAILED"; exit 1; }; done; done;;
evenings) for ((k = 0; k < n; k += many)); do for s in 3 4; do x=X$s; for who in file today lent-rise-0.02 trim-rise-0.02; do f=$O/evenings-$s-$who-$(printf %03d $k); [ -e "$f/done" ] && continue; late; mkdir -p "$f"
  if [ $who = file ]; then words=(--books 0 --who trap6,trap-all,books:trap6:0.5,books:trap6:1); else words=(--council "$(form $who)" --who plans:trap6:0.5); fi
  "$B/planner" --file "$F" "${words[@]}" --beside strangers --strangers "${!x};${!x};${!x};${!x}" --seed $EVENINGS --first $((1000 * (s - 3) + k)) --sessions $many --hands $hands --threads "$T" --to "$f" > "$f/said.txt" 2>&1 \
    && touch "$f/done" && say "evenings $s $who from $k" || { say "evenings $s $who from $k FAILED"; exit 1; }; done; done; done;;
*) echo "no step $step"; exit 1;;
esac; done
say "ended: $*"
