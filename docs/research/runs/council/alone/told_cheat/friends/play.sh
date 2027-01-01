#!/bin/bash
# README.md here: two friends at the told door, real files, one free machine (4 cores), $0.
#   bash play.sh "second:exam:fight:200 small:next:fight:64"      plays the list in this order, STRANGER:FORM:WAY:EVENINGS, and goes on where it stopped
# STRANGER: second, small, bot (the outside bot), three of the same. FORM: next, exam (tonight's words). WAY: once, saver, turns (README.md, "The three ways"), fight, shut (the fight beside our plain file), knows.
# The program: engine at commit fd0f6d12f with ../saver/striker.patch and then friends.patch; cargo build --release -p council --example friends. BIN says where it is.
# The rows: W/out/STRANGER-FORM-WAY/FIRST.csv, 8 evenings each. The files are found as ../saver/play.sh finds them.
set -uo pipefail
J=$(cd "$(dirname "$0")" && pwd); W=${W:-$HOME/friends} BIN=${BIN:-$HOME/friends/friends} SEED=${SEED:-1323281} O=never-all-in+near-all-in
OURS="$HOME/bots/five/strategy.bps?tables=$HOME/braver-exam/cards/k200&read=$O+tiny-first&map=1"
small="$HOME/bots/stranger/strategy.bps?tables=$HOME/braver-exam/cards/k10&read=$O&map=1"
second="$HOME/bots/second/strategy.bps?tables=$HOME/abstraction/k200-second&read=$O&map=1"
bot="plcp:$HOME/bots/outside/B-small.plcp?tables=$HOME/bots/outside/buckets-200&map=1"
WORDS="salt=1&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0&door=0.02&fits=10:0.2&shout=1&shared=off${MORE:-}"
for n in $1; do
  IFS=: read -r who form way many <<< "$n"; x=${!who}; at=$W/out/$who-$form-$way${NAME:-}; mkdir -p "$at"
  thinks=$WORDS; [ $form = next ] || thinks="$thinks&deals=2&margin=0.7"
  case $way in
    once|turns) how="--way $way" ;;
    saver) how="--way plan --plan $J/../saver/saver-0.2.txt" ;;
    fight) how="--way once --free fight --price 0" ;;
    knows) how="${KNOWS:?how he plays who knows the mend}" ;;      # README.md, "An attack that knows the mend"
    shut) how="--way once --free fight --price 0 --shut 1" ;;
    *) echo "no way $way"; exit 1 ;;
  esac
  case $who in second) from=0 ;; small) from=1000 ;; bot) from=2000 ;; esac
  for ((k = from; k < from + many; k += 8)); do
    f=$at/$(printf %04d $k); [ -s "$f.csv" ] && continue
    "$BIN" --file "$OURS" --strangers "$x;$x;$x" --council "$thinks&ahead=12:2&trust=10:0.2" --thinks "$thinks" --seed $SEED --first $k --sessions 8 $how --to "$f.part" > "$f.txt" 2>&1 && mv "$f.part" "$f.csv" || { echo "$(date -u +%H:%M) $at $k CRASHED"; tail -2 "$f.txt"; }
  done
  echo "$(date -u +%H:%M) $who-$form-$way${NAME:-}: $(ls "$at"/*.csv | wc -l) blocks"
done
