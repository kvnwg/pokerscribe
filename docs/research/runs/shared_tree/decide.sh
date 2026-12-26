#!/bin/bash
# Which tree would the full-size training take (DECIDE.md here)? The plain bigger tree `wide` and two shared ones, `rich` and `rich6`, 80 minutes each
# at 36 card groups, all on the same cards. $0, 4 cores, 15 GB of memory, 22 GB of disk, about 5 hours. It needs run.sh's finished folder.
#   M=2 bash docs/research/runs/shared_tree/decide.sh       from a checkout of claude/shared-tree-1; M is the machine's number, 1 to 4
# Nothing else may run beside it: the trainings go by the clock. The same command goes on after a stop (a training that was cut off starts again).
# The lines go to the branch claude/shared-tree-lines-$M. NOPUSH=1 keeps them here; TINY=1 with M=0 is a trial (it needs run.sh's trial).
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../.." && pwd); M=${M:?}; T=4; W=${W:-$HOME/shared-tree-lab}
[[ $M =~ ^[0-4]$ ]] || { echo "M is 1 to 4 (0 is the trial)"; exit 1; }
[ "$M" != 0 ] || [ -n "${NOPUSH:-}" ] || { echo "M=0 is a trial: NOPUSH=1"; exit 1; }
export CARGO_TARGET_DIR=${CARGO_TARGET_DIR:-$ROOT/engine/target}; BIN=${BIN:-$CARGO_TARGET_DIR/release}
OLD="$W/files-$M"; F="$W/decide-files-$M"; O="$W/decide-$M"; K="$W/tables"; mkdir -p "$F" "$O"
S=$((1319041 + 12 * (M - 1))); U=$((1319089 + 5 * (M - 1))); [ "$M" != 0 ] || { S=1319101; U=1319113; }
R="read=never-all-in+near-all-in"
if [ -n "${TINY:-}" ]; then LONG=60 DEALS=4000 HALF=2000 SESSIONS=20 FCPA=200 WIDE=20; else LONG=4800 DEALS=2000000 HALF=500000 SESSIONS=30000 FCPA=50000 WIDE=3000; fi
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/decide-steps-$M.txt"; }
save() { # what for
  [ -n "${NOPUSH:-}" ] && return
  mkdir -p "$D/lines/$M" && cp "$W/decide-steps-$M.txt" "$D/lines/$M/decide-steps.txt" && tar cJf "$D/lines/$M/decide.tar.xz" -C "$W" "decide-$M"
  (cd "$ROOT" && git add "$D/lines/$M" && git commit -qm "Which tree, machine $M: $1" -m "Co-Authored-By: Claude <noreply@anthropic.com>" && git push -q origin "HEAD:claude/shared-tree-lines-$M") 2>> "$W/push.log" || log "push failed, the lines are kept"
}
stop() { log "$1 FAILED: $(tail -c 300 "$2" 2>/dev/null)"; save "$1 failed"; exit 1; }
for f in "$OLD/lean-1.bps" "$OLD/third-1.bps" "$K/k60s/done" "$BIN/search" "$BIN/examples/arms" "$BIN/examples/hands_lab" "$BIN/abstraction-build"; do [ -s "$f" ] || { echo "missing: $f" > "$W/decide-no.txt"; stop "the start" "$W/decide-no.txt"; }; done
[ -s "$W/b/B-small.plcp" ] || [ -n "${TINY:-}" ] || { echo "missing: the outside bot's file" > "$W/decide-no.txt"; stop "the start" "$W/decide-no.txt"; }
if [ ! -s "$K/k36/done" ]; then
  log "card tables k36"
  { "$BIN/abstraction-build" build --buckets 36 --seed 1 --threads $T --out "$K/k36" && "$BIN/abstraction-build" check "$K/k36"; } > "$W/k36.txt" 2>&1 || stop "card tables k36" "$W/k36.txt"
  date -u > "$K/k36/done"
fi
cat "$K"/k36/{flop,river,turn}.abs | sha256sum | cut -d" " -f1 > "$O/k36.sha256"
space=$(df --output=avail -B1000000000 "$W" | tail -1 | tr -d ' ')
[ "$space" -ge 22 ] || [ -s "$O/train-wide.jsonl" ] || [ -n "${TINY:-}" ] || { echo "$space GB free, 22 needed. The 20-minute files of run.sh may go: $OLD/{mwi,mwi-s,rich,rich2}-1.bps" > "$W/decide-no.txt"; stop "the disk" "$W/decide-no.txt"; }
train() { # name, seed, rounds expected in 40 minutes (they only set the discounts)
  [ -s "$O/train-$1.jsonl" ] && return
  sync; echo 3 2> /dev/null > /proc/sys/vm/drop_caches || true
  log "train $1"; rm -f "${F:?}/${1:?}"-[0-9]*; touch "$F/$1-1.go"
  python3 -I "$D/spec.py" "$1" "$K/k36" "$D/trees.txt" $T > "$F/$1.json"
  "$BIN/examples/hands_lab" train "$F/$1.json" 128 "$2" "$(($3 * LONG / 2400))" "$LONG" 2 "$F/$1.bps" > "$W/train-$1.part" 2> "$W/train-$1.err" && [ -s "$F/$1-2.bps" ] || stop "train $1" "$W/train-$1.err"
  mv "$W/train-$1.part" "$O/train-$1.jsonl"; save "$1 trained"
}
arms3=(wide rich rich6)
for i in 0 1 2; do
  case ${arms3[$(((i + M) % 3))]} in
    wide) train wide $U 24000000;;
    rich) train rich $((U + 1)) 25000000;;
    rich6) train rich6 $((U + 2)) 22000000;;
  esac
done
ours() { echo "blueprint:$1.bps?tables=$K/$2&$R&map=1"; }
B="plcp:$W/b/B-small.plcp?tables=$W/b/buckets-200"; [ -s "$W/b/B-small.plcp" ] || B=$(ours "$OLD/lean-1" k60s)
play() { # group, which of the files, deals, sessions a weak kind, the first of their tables
  local w who at j="$W/decide-jobs"; [ -s "$O/learned-$1.jsonl" ] && return; : > "$j"
  for w in b third lean; do
    case $w in b) who=$B;; *) who=$(ours "$OLD/$w-1" k60s);; esac
    for at in five in; do echo "$O/$at-$w-$1.jsonl --at $at --who $who --deals $3 --seed $((U + 3)) --threads $T" >> "$j"; done
  done
  echo "$O/five-odd-$1.jsonl --at five --who odd:$(ours "$OLD/lean-1" k60s) --deals $HALF --seed $((U + 3)) --threads $T" >> "$j"
  echo "$O/folk-$1.jsonl --at folk --players 1317844 --first $5 --sessions $4 --seed $((U + 4)) --threads $T" >> "$j"
  for w in formula amateur learned; do echo "$O/$w-$1.jsonl --at $w --players 1316659 --first $5 --sessions $4 --seed $((U + 4)) --threads $T" >> "$j"; done
  "$BIN/examples/arms" --arms "wide$6=$(ours "$F/wide-$2" k36);rich$6=$(ours "$F/rich-$2" k36);rich6$6=$(ours "$F/rich6-$2" k36)" --jobs "$j" 2> "$W/decide-arms.err" | while read -r w; do log "${w##*/}"; done
  [ "${PIPESTATUS[0]}" = 0 ] || stop "tables $1" "$W/decide-arms.err"
  save "played, $1"
}
play first 2 "$DEALS" "$SESSIONS" 100000 ""
for a in wide rich rich6; do for s in fcpa6 wide-t; do
  f="$O/$s-$a.csv"; [ -s "$f" ] && continue; n=$FCPA; c=$((S + 10)); [ $s = fcpa6 ] || { n=$WIDE; c=$((S + 11)); }
  "$BIN/search" lbr6 --against "$(ours "$F/$a-2" k36)" --play "$(ours "$OLD/lean-1" k60s)" --settings $s --deals "$n" --seed $c --players 6 --threads $T --out "$W/decide-report.json" --deal-rows "$W/decide-rows.csv" > "$W/decide-one" 2>&1 && mv "$W/decide-rows.csv" "$f" && log "$s-$a.csv done" || stop "$s $a" "$W/decide-one"
done; done; save attackers
play second 1 "$HALF" $((SESSIONS / 5)) 100000 -half
log "machine $M finished, which tree"; save "which tree, the end"
