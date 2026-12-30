#!/bin/bash
# play.sh TABLE FILE CARDS ROOM UNTIL: does the council win more if it plans ahead (../PLANNING_BUILD.md)? Whole rounds of 8 sessions until the hour UNTIL (seconds since 1970). The same command goes on after a stop.
# TABLE: formula, amateur, learned, folk or gut. OUT (~/rest) gets build/. Cards nobody has played (sessions from 800 on; FROM=140 begins 40 rounds later, for a second machine). SMALL=1: a try of a minute or two. ROOM needs `ahead=`.
# WORDS='draws=real' puts those words into every form, with the plan and without it; the rows get names of their own.
# PART=bot: B without and with the plan, the pair that is judged. PART=why: where the fairy's lead is lost, each without and with the plan: the truth, the five in our types' words, our four kinds without caution.
set -uo pipefail
t=${1:?}; F="${2:?}?tables=${3:?}&read=never-all-in+near-all-in+tiny-first&map=1"; X=${4:?}; UNTIL=${5:?}; O=${OUT:-$HOME/rest}; mkdir -p "$O/build"
P="&ahead=${AHEAD:-16:4}" P1="&ahead=16:1" WORDS=${WORDS:-} TAG= W=1316671 n=8 hands=300; [ "${SMALL:-0}" = 1 ] && n=1 hands=20
[ -z "$WORDS" ] || { TAG=-$(tr -cd 'a-z0-9' <<< "$WORDS") WORDS="&${WORDS#&}"; }
B='salt=1&home=seat&agree=off&pays=0.19&credit=60&copies=2&counts=now&lent=1&bluffs=off&sizes=agree&rise=0.02&pull=1:1:0.03'$WORDS
FREE='salt=1&home=seat&agree=off&gate=off&margin=0&hedge=0&pull=1:1:0.03'$WORDS TRUTH='see=truth&margin=0&hedge=0'$WORDS TYPES='see=words&margin=0&hedge=0'$WORDS
SEERS="$TRUTH,$TRUTH$P1,$TYPES,$TYPES$P1"
case $t in formula) S=1320656;; amateur) S=1320657;; learned) S=1320658;; folk) S=1320659 W=1317849 SEERS="$TRUTH,$TRUTH$P1";; gut) S=1320660 W=1316650 SEERS=;; *) echo "which table?"; exit 1;; esac
case ${PART:=bot} in bot) ARMS="$B,$B$P" END=;; why) ARMS="${SEERS:+$SEERS,}$FREE,$FREE$P" END=-why;; *) echo "PART=bot or why"; exit 1;; esac
[ "${SMALL:-0}" = 1 ] && S=1320692
for r in $(seq "${FROM:-100}" $((${FROM:-100} + 39))); do f=$O/build/$t-$(printf %03d "$r")$END$TAG; [ -s "$f.csv" ] && continue; [ "$(date +%s)" -ge "$UNTIL" ] && break
  if "$X" --file "$F" --arms "$ARMS" --table "$t" --tables $W --seed $S --first $((8 * r)) --sessions $n --hands $hands --price 60 --threads "${T:-$(nproc)}" --out "$f.part" > "$f.txt" 2>&1
  then mv "$f.part" "$f.csv"; echo "$(date -u +%T) $t $r" >> "$O/build.txt"; else echo "$(date -u +%T) $t $r FAILED: $(tail -c 300 "$f.txt")" | tee -a "$O/build.txt"; exit 1; fi
done
echo "$(date -u +%T) $t ended" >> "$O/build.txt"
