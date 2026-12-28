#!/bin/bash
# The library's own lab files: other card groups, other bet sizes, 11 minutes of training each on 4 free cores. $0.
#   library.sh cards NAME SEED       a card table of 20 groups
#   library.sh train NAME MENU CARDS SEED [SECONDS]
set -euo pipefail
W=${W:-/root/strong-guess/library}; BIN=${BIN:-/root/weak-lab/bin}; mkdir -p "$W"
case $1 in
  cards) [ -s "$W/$2/done" ] || { rm -rf "${W:?}/$2"; "$BIN/abstraction-build" build --buckets 20 --seed "$3" --threads 4 --out "$W/$2" > "$W/$2.txt" 2>&1; cat "$W/$2"/{flop,turn,river}.abs | sha256sum | cut -c1-16 > "$W/$2/done"; }; cat "$W/$2/done";;
  train) echo "{\"players\":6,\"stack_bb\":100,\"menu\":\"$3\",\"limp\":\"merged\",\"abstraction\":\"$W/$4\",\"training\":{\"seed\":1,\"threads\":4,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"dense\":{},\"linear\":[500,20000]}}" > "$W/$2.json"
    "$BIN/tremble_lab" "$W/$2.json" "$5" 0 plain 9000000 0 "${6:-660}" "$W/$2" > "$W/$2.part" 2> "$W/$2.err"; mv "$W/$2.part" "$W/$2.txt"; rm -f "$W/$2-time.marks"; cat "$W/$2.txt";;
esac
