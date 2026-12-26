#!/bin/bash
# The quick test of DECIDE.md: what does knowing a first raise to 6 cost? `rich6`, and `rich5` without the 6, 40 minutes each, on the cards, strangers, people and
# attackers of the pair that run.sh played on this machine. $0, 4 cores, 15 GB of memory, 12 GB of disk, about 2 hours.
#   M=2 bash docs/research/runs/shared_tree/six.sh       from the checkout of claude/shared-tree-lines-2 after a pull of claude/shared-tree-1; M is the machine's number
# It needs run.sh's finished folder ($W, ~/shared-tree-lab) and its programs, and writes into the same out-$M, new files only. It deletes nothing.
# Nothing else may run beside it: the trainings go by the clock. The same command goes on after a stop (a training that was cut off starts again).
# The lines go to the branch claude/shared-tree-lines-$M. NOPUSH=1 keeps them here; TINY=1 with M=0 is a trial (after run.sh's own trial).
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../.." && pwd); M=${M:?}; T=4; W=${W:-$HOME/shared-tree-lab}
[[ $M =~ ^[0-4]$ ]] || { echo "M is 1 to 4 (0 is the trial)"; exit 1; }
[ "$M" != 0 ] || [ -n "${NOPUSH:-}" ] || { echo "M=0 is a trial: NOPUSH=1"; exit 1; }
export CARGO_TARGET_DIR=${CARGO_TARGET_DIR:-$ROOT/engine/target}; BIN=${BIN:-$CARGO_TARGET_DIR/release}
F="$W/files-$M"; O="$W/out-$M"; K="$W/tables"; S=$((1319041 + 12 * (M - 1))); Q=$((S + 10)); [ "$M" != 0 ] || { S=1319111; Q=1319119; }
R="read=never-all-in+near-all-in"
if [ -n "${TINY:-}" ]; then LONG=60 DEALS=4000 ODD=2000 SESSIONS=20 FCPA=200 WIDE=20; else LONG=2400 DEALS=1000000 ODD=500000 SESSIONS=10000 FCPA=50000 WIDE=3000; fi
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/six-steps-$M.txt"; }
save() { # what for
  [ -n "${NOPUSH:-}" ] && return
  mkdir -p "$D/lines/$M" && cp "$W/six-steps-$M.txt" "$D/lines/$M/six-steps.txt" && tar cJf "$D/lines/$M/out.tar.xz" -C "$W" "out-$M"
  (cd "$ROOT" && git add "$D/lines/$M" && git commit -qm "The shared tree with a raise to 6, machine $M: $1" -m "Co-Authored-By: Claude <noreply@anthropic.com>" && git push -q origin "HEAD:claude/shared-tree-lines-$M") 2>> "$W/push.log" || log "push failed, the lines are kept"
}
stop() { log "$1 FAILED: $(tail -c 300 "$2" 2>/dev/null)"; save "$1 failed"; exit 1; }
no() { echo "$2" > "$W/six-no.txt"; stop "$1" "$W/six-no.txt"; }
runs=$(pgrep -af '^([^ ]*/)?bash ([^ ]*/)?(run|six_long|longer|second_lab)\.sh|^[^ ]*/(examples/(practise|arms|hands_lab|moves)|release/search|bin/search) ' | grep -v "^$$ " | head -2 | cut -c1-150)
[ -z "$runs" ] || [ -n "${TINY:-}" ] || no "the start" "something else of a lab still runs here: $runs"
for f in "$F/lean-1.bps" "$F/third-1.bps" "$K/k60/done" "$K/k60s/done" "$BIN/search" "$BIN/examples/arms" "$BIN/examples/hands_lab" "$O/learned-first.jsonl" "$O/wide-t-rich2.csv"; do [ -s "$f" ] || no "the files it needs" "missing: $f"; done
[ -s "$W/b/B-small.plcp" ] || [ -n "${TINY:-}" ] || no "the files it needs" "missing: the outside bot's file"
space=$(df --output=avail -B1000000000 "$W" | tail -1 | tr -d ' ')
[ "$space" -ge 12 ] || [ -s "$O/train-rich5.jsonl" ] || [ -n "${TINY:-}" ] || no "the disk" "$space GB free, 12 needed. Once run.sh is finished nothing reads these any more: $F/{mwi,mwi-s,rich,rich2}-1.bps"
train() { # name, seed: 40 minutes, one file at the end
  [ -s "$O/train-$1.jsonl" ] && return
  sync; echo 3 2> /dev/null > /proc/sys/vm/drop_caches || true
  log "train $1"; rm -f "${F:?}/${1:?}"-[0-9]*
  python3 -I "$D/spec.py" "$1" "$K/k60" "$D/trees.txt" $T > "$F/$1.json"
  "$BIN/examples/hands_lab" train "$F/$1.json" 128 "$2" "$((22000000 * LONG / 2400))" "$LONG" 1 "$F/$1.bps" > "$W/train-$1.part" 2> "$W/train-$1.err" && [ -s "$F/$1-1.bps" ] || stop "train $1" "$W/train-$1.err"
  mv "$W/train-$1.part" "$O/train-$1.jsonl"; save "$1 trained"
}
if [ $((M % 4)) = 2 ]; then train rich5 $((Q + 1)); train rich6 $Q; else train rich6 $Q; train rich5 $((Q + 1)); fi
ours() { echo "blueprint:$F/$1.bps?tables=$K/$2&$R&map=1"; }
B="plcp:$W/b/B-small.plcp?tables=$W/b/buckets-200"; [ -z "${NOB:-}" ] || B=$(ours lean-1 k60s)
if [ ! -s "$O/learned-six.jsonl" ]; then
  j="$W/six-jobs"; : > "$j"
  for w in b third lean; do
    case $w in b) who=$B;; *) who=$(ours $w-1 k60s);; esac
    for at in five in; do echo "$O/$at-$w-six.jsonl --at $at --who $who --deals $DEALS --seed $((S + 6)) --threads $T" >> "$j"; done
  done
  echo "$O/five-odd-six.jsonl --at five --who odd:$(ours lean-1 k60s) --deals $ODD --seed $((S + 6)) --threads $T" >> "$j"
  echo "$O/folk-six.jsonl --at folk --players 1317844 --first 1000 --sessions $SESSIONS --seed $((S + 7)) --threads $T" >> "$j"
  for w in formula amateur learned; do echo "$O/$w-six.jsonl --at $w --players 1316659 --sessions $SESSIONS --seed $((S + 7)) --threads $T" >> "$j"; done
  "$BIN/examples/arms" --arms "rich6=$(ours rich6-1 k60);rich5=$(ours rich5-1 k60)" --jobs "$j" 2> "$W/six-arms.err" | while read -r w; do log "${w##*/}"; done
  [ "${PIPESTATUS[0]}" = 0 ] || stop "the tables" "$W/six-arms.err"
  save "played"
fi
for a in rich6 rich5; do for s in fcpa6 wide-t; do
  f="$O/$s-$a.csv"; [ -s "$f" ] && continue; n=$FCPA; c=$((S + 8)); [ $s = fcpa6 ] || { n=$WIDE; c=$((S + 9)); }
  "$BIN/search" lbr6 --against "$(ours $a-1 k60)" --play "$(ours lean-1 k60s)" --settings $s --deals "$n" --seed $c --players 6 --threads $T --out "$W/six-report.json" --deal-rows "$W/six-rows.csv" > "$W/six-one" 2>&1 && mv "$W/six-rows.csv" "$f" && log "$s-$a.csv done" || stop "$s $a" "$W/six-one"
done; done
log "machine $M finished, the six"; save "the six, the end"
