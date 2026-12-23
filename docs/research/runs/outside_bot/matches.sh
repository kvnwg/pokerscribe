#!/bin/bash
# The strength reading (README.md).   matches.sh DIR OUR_15_MIN.bps OUR_60_MIN.bps K200 OUT
# The outside bot's server listens on 8391, search off (serve.sh). A finished match is skipped.
set -eu; dir=$1; early=$2; file=$3; tables=$4; out=$5; here=$(cd "$(dirname "$0")" && pwd)
bin=$(cd "$here/../../../.." && pwd)/engine/target/release/outside-match; mkdir -p "$out"
R='?read=never-all-in+near-all-in'; T=outside:127.0.0.1:8391
one() { # one NAME FIVE ONE SEED: the second agent sits alone among five of the first
  [ -s "$out/$1.json" ] && return
  "$here/offline.sh" "$dir" "$bin" --strategies "$2,$3" --tables "$tables" --map on --deals "${DEALS:-200000}" \
    --seed "$4" --threads 4 > "$out/$1.tmp" && mv "$out/$1.tmp" "$out/$1.json"
  date; python3 -I "$here/show.py" "$out/$1.json"
}
one ours-among-theirs   "$T" "$file$R" 1316905
one theirs-among-ours   "$file$R" "$T" 1316906
one ours-among-theirs-2 "$T" "$file$R" 1316907
one theirs-among-ours-2 "$file$R" "$T" 1316908
one early-among-theirs  "$T" "$early$R" 1316905
one theirs-among-early  "$early$R" "$T" 1316906
