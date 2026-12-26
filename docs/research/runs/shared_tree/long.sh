#!/bin/bash
# The long pair (PLAN.md, "The long pair"): today's tree and one richer shared tree, 120 minutes each, after pair 1 on the same machine.
#   ARM=rich bash docs/research/runs/shared_tree/long.sh        (or rich2)
# It needs pair 1's strangers and the outside bot's file in $W. No rule reads it. `read.py one $W/out-5` shows it: there "40 minutes" is 120, and "20" is 80.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ARM=${ARM:?rich or rich2}; T=4; W=${W:-$HOME/shared-tree-lab}; BIN=${BIN:?}
S=$((1319041 + 12 * 4)); F="$W/files-5"; O="$W/out-5"; K="$W/tables"; mkdir -p "$F" "$O"
R="read=never-all-in+near-all-in"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps-5.txt"; }
train() { # name, seed, rounds expected in all: they only set the discounts
  [ -s "$O/train-$1.jsonl" ] && return
  sync; echo 3 2> /dev/null > /proc/sys/vm/drop_caches || true
  log "train $1"; rm -f "${F:?}/${1:?}"-[0-9]*; touch "$F/$1-1.go" "$F/$1-2.go"
  python3 -I "$D/spec.py" "$1" "$K/k60" "$D/trees.txt" $T > "$F/$1.json"
  "$BIN/examples/hands_lab" train "$F/$1.json" 128 "$2" "$3" 7200 3 "$F/$1.bps" > "$W/train-$1.part" 2> "$W/train-$1.err" && [ -s "$F/$1-3.bps" ] || { log "train $1 FAILED: $(tail -c 300 "$W/train-$1.err")"; exit 1; }
  mv "$W/train-$1.part" "$O/train-$1.jsonl"; rm -f "$F/$1-1.bps"
}
[ "$ARM" = rich ] && a="4 70500000" || a="5 66000000"; read -r seed rounds <<< "$a"
train "$ARM" $((S + seed)) "$rounds"; train mwi $((S + 2)) 72000000
ours() { echo "blueprint:$1.bps?tables=$K/$2&$R&map=1"; }
B="plcp:$W/b/B-small.plcp?tables=$W/b/buckets-200"; strangers="$W/files-1"
play() { # group, arms, sessions a weak kind
  local w who at j="$W/jobs-5"; : > "$j"
  for w in b third lean; do
    case $w in b) who=$B;; *) who=$(ours "$strangers/$w-1" k60s);; esac
    for at in five in; do echo "$O/$at-$w-$1.jsonl --at $at --who $who --deals 1000000 --seed $((S + 6)) --threads $T" >> "$j"; done
  done
  echo "$O/five-odd-$1.jsonl --at five --who odd:$(ours "$strangers/lean-1" k60s) --deals 500000 --seed $((S + 6)) --threads $T" >> "$j"
  echo "$O/folk-$1.jsonl --at folk --players 1317844 --first 1000 --sessions $3 --seed $((S + 7)) --threads $T" >> "$j"
  for w in formula amateur learned; do echo "$O/$w-$1.jsonl --at $w --players 1316659 --sessions $3 --seed $((S + 7)) --threads $T" >> "$j"; done
  "$BIN/examples/arms" --arms "$2" --jobs "$j" 2> "$W/arms-5.err" | while read -r w; do log "${w##*/}"; done
  [ "${PIPESTATUS[0]}" = 0 ] || log "arms $1 FAILED: $(tail -c 300 "$W/arms-5.err")"
}
play first "mwi=$(ours "$F/mwi-3" k60);$ARM=$(ours "$F/$ARM-3" k60)" 10000
play second "mwi-half=$(ours "$F/mwi-2" k60);$ARM-half=$(ours "$F/$ARM-2" k60)" 2000
log "the long pair is through"; python3 -I "$D/read.py" one "$O" > "$W/one-pair-5.txt" 2>&1
