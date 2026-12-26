#!/bin/bash
# The main test of DECIDE.md: the shared tree `rich6`, trained 160 minutes with 36 card groups, against `wide` and today's tree, which the longer look
# (next_tree/longer/) trained just as long on this machine. ONE training, then the same deals, strangers, people and attackers. $0, 4 cores, about 3 and a half hours.
#   M=3 bash docs/research/runs/shared_tree/six_long.sh       as root, from the checkout of claude/next-tree-lines-3 after a pull of claude/shared-tree-1; M is 2, 3 or 4
# It needs that machine's folder of the longer look ($LAB/longer, LAB is ~/next-tree-lab). It deletes nothing there and writes only into $LAB/longer/six.
# Nothing else may run beside it: the training goes by the clock. The same command goes on after a stop (a training that was cut off starts again).
# The lines go to the branch claude/next-tree-lines-$M, folder shared_tree/lines/long-$M. NOPUSH=1 keeps them here. M=0 with TINY=1 is a trial.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../.." && pwd); NEXT="$D/../next_tree/longer"; TWO="$D/../council/two_files/second_lab"; M=${M:?}; T=4
LAB=${LAB:-$HOME/next-tree-lab}; L="$LAB/longer"; W="$L/six"; K="$L/k36"; F="$W/files"; O="$W/out"; OLD="$L/out"; mkdir -p "$F" "$O"
[[ $M =~ ^[2-4]$ ]] || { [ "$M" = 0 ] && [ -n "${TINY:-}" ] && NOPUSH=1; } || { echo "M is 2, 3 or 4 (0 with TINY=1 is the trial)"; exit 1; }
S=$((1318801 + 8 * (M - 1))); [ "$M" != 0 ] || S=1318833
if [ -n "${TINY:-}" ]; then LONG=120 CURVE=3000 FINAL=6000 ODD=3000 SESSIONS=40 MANY=80 FCPA=200 WIDE=20 TRY=3000 SOME=20 FEW=100 LITTLE=8
else LONG=9600 CURVE=1000000 FINAL=4000000 ODD=1000000 SESSIONS=8000 MANY=30000 FCPA=100000 WIDE=6000 TRY=100000 SOME=300 FEW=1000 LITTLE=40; fi
export LEAST_GB=0.7
R="read=never-all-in+near-all-in"; AT=753b6d61a78119f1264544e28d94911ac3312317      # the engine that plays and trains pairs 1 to 4 of PLAN.md
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
save() {
  [ -n "${NOPUSH:-}" ] && return
  mkdir -p "$D/lines/long-$M" && cp "$W/steps.txt" "$D/lines/long-$M/" && tar cJf "$D/lines/long-$M/out.tar.xz" -C "$W" --exclude='*.part' out
  (cd "$ROOT" && git add "$D/lines/long-$M" && { git diff --cached --quiet || git commit -qm "The shared tree, long, machine $M: $1" -m "Co-Authored-By: Claude <noreply@anthropic.com>"; } && git push -q origin "HEAD:claude/next-tree-lines-$M") 2>> "$W/push.log" || log "push failed, the lines are kept"
}
stop() { log "$1 FAILED: $(tail -c 300 "$2" 2>/dev/null)"; save "$1 failed"; exit 1; }
no() { echo "$2" > "$W/no.txt"; stop "$1" "$W/no.txt"; }

# 1. Is everything here, and is there room?
[ "$(id -u)" = 0 ] || no "the start" "run it as root"
runs=$(pgrep -af '^([^ ]*/)?bash ([^ ]*/)?(second_lab|two_files|run|longer|learners|six)\.sh|^[^ ]*/(examples/(practise|arms|room|strike|planner|lone|warm|hands_lab|moves)|release/search) ' | grep -v "^$$ " | head -2 | cut -c1-150)
[ -z "$runs" ] || [ -n "${TINY:-}" ] || no "the start" "something else of a lab still runs here: $runs"
TABLES="five-b in-b five-third in-third five-lean in-lean five-odd folk formula amateur learned"
need="$LAB/files/lean-1.bps $LAB/files/third-1.bps $LAB/tables/k60s/done $LAB/b/B-small.plcp $LAB/b/buckets-200 $K/done $L/files/wide-160.bps $L/files/mwi-160.bps"
for x in wide mwi; do for t in $TABLES; do need="$need $OLD/$t-final-$x.jsonl"; done; need="$need $OLD/fcpa6-$x.csv $OLD/wide-t-$x.csv $OLD/train-$x.jsonl"; done
for f in $need; do [ -s "$f" ] || no "the files it needs" "missing: $f"; done
[ "$(cat "$K"/{flop,river,turn}.abs | sha256sum | cut -d" " -f1)" = "$(cat "$OLD/k36.sha256")" ] || no "the card tables" "$K isn't what the longer look trained with"
space=$(df --output=avail -B1000000000 "$W" | tail -1 | tr -d ' ')
if [ ! -s "$O/train-rich6.jsonl" ]; then
  [ "$space" -ge 6 ] || no "the disk" "$space GB free, 6 needed, 13 with the files on the way. Nothing reads these any more: $L/files/{mwi,wide}-{40,80}.bps"
  [ "$space" -ge 13 ] && export FILES_AT="40=$((LONG / 4)),80=$((LONG / 2))" || log "only $space GB of disk: no files on the way, so no curve"
  left=$(awk '/^MemAvailable/ {printf "%d", $2 / 976563}' /proc/meminfo); [ "$left" -ge 13 ] || [ -n "${TINY:-}" ] || no "the memory" "$left GB free, 13 needed: something else runs"
fi
squeeze() { # as in longer.sh: pages that are nearly all zeros are squeezed, and the training itself gets 12 GB
  echo 1 > /proc/sys/vm/overcommit_memory
  grep -q zram0 /proc/swaps || { echo 28G > /sys/block/zram0/disksize && mkswap /dev/zram0 && swapon -p 100 /dev/zram0; } || return 1
  echo 100 > /proc/sys/vm/swappiness; echo 0 > /proc/sys/vm/page-cluster
  C=/sys/fs/cgroup/memory$(awk -F: '$2 == "memory" {print $3}' /proc/self/cgroup); C=${C%/training}/training
  mkdir -p "$C" && echo 12000000000 > "$C/memory.limit_in_bytes" && echo 100 > "$C/memory.swappiness"
}
squeeze > "$W/squeeze.txt" 2>&1 || stop "memory that squeezes" "$W/squeeze.txt"

# 2. The programs, all from one commit, in a copy of its own. The trainer is the longer look's with its two small patches.
BIN="$W/target/release"
if [ ! -s "$W/built" ]; then
  log "build"; mkdir -p "$W/src"
  { git -C "$ROOT" archive $AT engine data docs/research/runs/exam/outside | tar x -C "$W/src" && (cd "$W/src" && patch -N -p1 < "$TWO/memory.patch" && patch -N -p1 < "$NEXT/files_at.patch") \
    && (cd "$W/src/engine" && export CARGO_TARGET_DIR="$W/target" && cargo build --release -p search --bin search && cargo build --release -p folk --example arms && cargo build --release -p council --example practise); } > "$W/build.txt" 2>&1 || stop build "$W/build.txt"
  date -u > "$W/built"
fi

# 3. Do these programs play the longer look's hands, card for card? Some tables of `wide` and `mwi` again, against the rows that are there.
ours() { echo "blueprint:$1?tables=$2&$R&map=1"; }
B="plcp:$LAB/b/B-small.plcp?tables=$LAB/b/buckets-200"; LEAN=$(ours "$LAB/files/lean-1.bps" "$LAB/tables/k60s"); THIRD=$(ours "$LAB/files/third-1.bps" "$LAB/tables/k60s")
file() { case $1 in rich6) echo "$F/rich6-$2.bps";; *) echo "$L/files/$1-$2.bps";; esac; }
tables() { # folder, group, deals, deals of the resized bets (0: none), tables of the weak kinds, the first of them, the arms
  local j="$W/jobs" w who at; : > "$j"; mkdir -p "$1"
  for w in b third lean; do case $w in b) who=$B;; third) who=$THIRD;; lean) who=$LEAN;; esac
    for at in five in; do echo "$1/$at-$w-$2.jsonl --at $at --who $who --deals $3 --seed $((S + 2)) --threads $T" >> "$j"; done; done
  [ "$4" = 0 ] || echo "$1/five-odd-$2.jsonl --at five --who odd:$LEAN --deals $4 --seed $((S + 2)) --threads $T" >> "$j"
  echo "$1/folk-$2.jsonl --at folk --players 1317844 --first $6 --sessions $5 --seed $((S + 3)) --threads $T" >> "$j"
  for w in formula amateur learned; do echo "$1/$w-$2.jsonl --at $w --players 1316659 --first $6 --sessions $5 --seed $((S + 3)) --threads $T" >> "$j"; done
  "$BIN/examples/arms" --arms "$7" --jobs "$j" 2> "$W/arms.err" | while read -r w; do log "${w##*/}"; done
  [ "${PIPESTATUS[0]}" = 0 ] || stop "tables $2" "$W/arms.err"
}
attack() { # where to, the file attacked, settings, deals
  "$BIN/search" lbr6 --against "$2" --play "$LEAN" --settings "$3" --deals "$4" --seed $((S + ($([ "$3" = fcpa6 ] && echo 4 || echo 5)))) --players 6 --threads $T --out "$W/report.json" --deal-rows "$W/rows.csv" > "$W/one" 2>&1 && mv "$W/rows.csv" "$1" && log "$(basename "$1") done" || stop "$3" "$W/one"
}
if [ ! -s "$O/check.txt" ]; then
  log "the same hands?"
  for x in wide mwi; do
    tables "$W/check" "final-$x" "$TRY" "$TRY" "$SOME" 60000 "160=$(ours "$(file $x 160)" "$K")"
    attack "$W/check/fcpa6-$x.csv" "$(ours "$(file $x 160)" "$K")" fcpa6 "$FEW"; attack "$W/check/wide-t-$x.csv" "$(ours "$(file $x 160)" "$K")" wide-t "$LITTLE"
  done
  python3 -I "$D/six_check.py" "$W/check" "$OLD" > "$W/check.txt" 2>&1; code=$?
  log "$(tail -1 "$W/check.txt")"
  [ $code -le 1 ] || stop "the check" "$W/check.txt"
  cp "$OLD"/train-{wide,mwi}.jsonl "$OLD"/minutes-{wide,mwi}.jsonl "$OLD"/*-curve-{wide,mwi}.jsonl "$O/" 2> /dev/null
  # Code 1: some differ. Then the two finished files play everything again, with these programs, after the training.
  [ $code = 1 ] || cp "$OLD"/*-final-{wide,mwi}.jsonl "$OLD"/{fcpa6,wide-t}-{wide,mwi}.csv "$O/"
  cp "$W/check.txt" "$O/check.txt"; save "checked"
fi

# 4. The training, 160 minutes by the clock. The rounds expected only set the discounts, and they are `wide`'s.
if [ ! -s "$O/train-rich6.jsonl" ]; then
  sync; echo 3 2> /dev/null > /proc/sys/vm/drop_caches || true
  log "train rich6"
  python3 -I "$D/spec.py" rich6 "$K" "$D/trees.txt" $T > "$F/rich6.json"
  (echo $BASHPID > "$C/cgroup.procs"; exec "$W/target/release/examples/practise" "$F/rich6.json" $((S + 6)) GR 0 "$((84000000 * LONG / 9600))" 0 $LONG "$F/rich6") > "$W/train.part" 2> "$W/train.err" && [ -s "$F/rich6-time.bps" ] || stop "train rich6" "$W/train.err"
  mv "$F/rich6-time.bps" "$F/rich6-160.bps"; cp "$W/train.err" "$O/minutes-rich6.jsonl"; mv "$W/train.part" "$O/train-rich6.jsonl"; log "rich6 trained: $(tail -1 "$O/train-rich6.jsonl" | cut -c1-250)"; save "rich6 trained"
fi

# 5. Its games, the last file's first. A file whose rows are there already doesn't play again.
for x in rich6 wide mwi; do
  a="$(ours "$(file $x 160)" "$K")"
  [ -s "$O/learned-final-$x.jsonl" ] || { tables "$O" "final-$x" $FINAL $ODD $MANY 60000 "160=$a"; save "$x played"; }
  [ -s "$O/fcpa6-$x.csv" ] || attack "$O/fcpa6-$x.csv" "$a" fcpa6 $FCPA
  [ -s "$O/wide-t-$x.csv" ] || attack "$O/wide-t-$x.csv" "$a" wide-t $WIDE
  save "$x attacked"
done
if [ -s "$F/rich6-40.bps" ] && [ ! -s "$O/learned-curve-rich6.jsonl" ]; then
  arms=; for n in 40 80 160; do arms="$arms;$n=$(ours "$F/rich6-$n.bps" "$K")"; done
  tables "$O" curve-rich6 $CURVE 0 $SESSIONS 50000 "${arms#;}"
fi
log "machine $M finished, rich6 long"; save "rich6 long, the end"
