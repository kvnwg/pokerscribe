#!/bin/bash
# The programs of ../README.md in their order: run.sh WORK OURS STRANGER. OURS and STRANGER are names of files, as `council` takes them (FILE?tables=DIR&map=1&...).
# Build before: cargo build --release -p council --example unshown --example unshown_own --example unshown_table. About an hour and a half on 4 cores.
set -euo pipefail
W=$1; F=$2; X=$3; B=$(git rev-parse --show-toplevel)/engine/target/release/examples
name() { case $1 in file:*) echo stranger;; *) echo "${1//:/-}";; esac; }
each() { # program, letters of the rows, then the players who sit alone
  local p=$1 l=$2; shift 2
  for w in formula amateur learned gut folk; do t=1316672; [ $w = folk ] && t=1317858
    "$B/$p" --file "$F" --who $w --tables $t --seed 1320701 --sessions 30 --price 400 --out "$W/$l-$w.csv"; done
  for w in "$@"; do "$B/$p" --file "$F" --who "$w" --seed 1320701 --sessions 60 --price 400 --out "$W/$l-$(name "$w").csv"; done
}
each unshown s1 file "file:$X" limps:1 calls stays small:3 gives:6 enters:3
# 110 spots, those of ../table.tab.gz: the thirty most usual with 3,200 deals (seed 1,320,702), the next eighty with 4,800 (seed 1,320,704)
zcat "$(dirname "$0")/../table.tab.gz" | cut -d';' -f1,2 | awk '!x[$0]++' > "$W/spots"
head -30 "$W/spots" | sed 's/$/;3200/' > "$W/usual"; tail -80 "$W/spots" | sed 's/$/;4800/' > "$W/deep"
"$B/unshown_table" --file "$F" --spots "$W/usual" --out "$W/usual.tab" --seed 1320702; "$B/unshown_table" --file "$F" --spots "$W/deep" --out "$W/deep.tab" --seed 1320704
each unshown_own o1 file "file:$X" limps:1 stays gives:6
# in chips, beside our file in the same seat
for w in limps:1 enters:3 gives:6; do "$B/unshown" --file "$F" --who $w --seed 1320703 --sessions 3000 --price 2 --out /dev/null; done
