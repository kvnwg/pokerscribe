#!/bin/bash
# What LBR6 wins from the outside bot, on the exam's own attackers' deals (../AS_BASE.md, part 2).
#   attack.sh DIR AT OUT SETTINGS PLAY [DEALS] [SEED] [PART]
# DIR: the bot's folder (../README.md, "Steps"). AT: 127.0.0.1:PORT[-LAST_PORT][?suits=on]. SETTINGS: fcpa6 or wide-t.
# PLAY: what fcpa6 plays before the flop. In the exam that is R+ (blueprint:FILE?tables=DIR&read=never-all-in+near-all-in).
# With another one its figures can't be set beside the exam's. wide-t doesn't use it: write none.
# DEALS (5000) from deal 0 of SEED (1316712, the exam's), in parts of PART (100). The same command goes on after a stop.
set -eu; dir=$1; at=$2; out=$3; how=$4; play=$5; deals=${6:-5000}; seed=${7:-1316712}; part=${8:-100}
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../../.." && pwd); mkdir -p "$out"
case $how:$play in
  fcpa6:none) echo "fcpa6 needs a strategy to play before the flop" >&2; exit 2 ;;
  wide-t:*) more=() ;;
  *) more=(--play "$play") ;;
esac
for ((first = 0; first < deals; first += part)); do
  name=$out/$how-$seed-$first
  [ -s "$name.csv" ] && continue
  "$here/../offline.sh" "$dir" "${LBR6:-$root/engine/target/release/outside-lbr6}" --against "outside:$at" --settings "$how" \
    "${more[@]}" --load map --deals "$part" --first-deal "$first" --seed "$seed" --threads "${THREADS:-8}" --a6 off \
    --deal-rows "$name.tmp" --out "$name.json" > /dev/null 2> "$name.asked"
  mv "$name.tmp" "$name.csv"; echo "$(date -u +%H:%M) $how $first"
done
