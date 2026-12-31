#!/bin/bash
# The stricter line for `soft` in today's best bot, two lab strangers on fresh cards (../README.md, "A stricter line"). Goes on after a stop.
set -uo pipefail; cd /home/user/pokerscribe/docs/research/runs/two_gears/programs || exit 1
export LAB=$HOME/three SPEC=$HOME/lab/G.bps BIN=$HOME/three/bin4 T=${T:-4} BASE=next SIGN=unsure/-15/50 ARMS=soft; O=$HOME/gears/stricter; mkdir -p "$O"
play() { local f=$O/$1-$3.jsonl; [ -s "$f" ] && return; SEED=$2 python3 gears.py play "$1" "$3" 20 > "$f.new" 2> "$f.err" && mv "$f.new" "$f" && rm "$f.err" && echo "$(date -u +%T) $1 $3"; }
for r in $(seq 0 11); do play other 1321975 $((20 * r)); play spec 1321976 $((20 * r)); done
echo "$(date -u +%T) all"
