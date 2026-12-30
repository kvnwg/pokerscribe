#!/bin/bash
# The night's look at the next tree (PLAN.md here): today's tree and the bigger one, equal card groups, four times the training of the first look,
# both on the same cards. $0, 4 cores, 14 GB of memory, about 7 hours.
#   M=2 bash docs/research/runs/next_tree/longer/longer.sh       from a checkout of claude/next-tree-1, as root; M is 1 to 4
# It needs that machine's folder of the next tree's first look ($LAB, ~/next-tree-lab): files/lean-1.bps, third-1.bps, tables/k60s, b/.
# It starts only if nothing of the second lab runs, and if there is room. It deletes no old file: if the disk is short it stops. Nothing in the lab's folder may be deleted for it: other tests read those files.
# Nothing else may run beside it: the trainings go by the clock. The same command goes on after a stop (a training that was cut off starts again).
# The lines go to the branch claude/next-tree-lines-$M, folder next_tree/longer/lines/$M. NOPUSH=1 keeps them here. M=0 with TINY=1 is a trial.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../.." && pwd); TWO="$D/../../council/two_files/second_lab"; M=${M:?}; T=4
LAB=${LAB:-$HOME/next-tree-lab}; W=${W:-$LAB/longer}; G=${G:-36}; K="$W/k$G"; F="$W/files"; O="$W/out"; mkdir -p "$F" "$O"
KEPT="$D/lines/$M"; [ "$G" = 36 ] || KEPT="$D/lines/$M-g$G"     # the look itself has 36 card groups; every other number keeps its own lines
[[ $M =~ ^[1-4]$ ]] || { [ "$M" = 0 ] && [ -n "${TINY:-}" ] && NOPUSH=1; } || { echo "M is 1 to 4 (0 with TINY=1 is the trial)"; exit 1; }
S=$((1318801 + 8 * (M - 1))); [ "$M" != 0 ] || S=1318833
if [ -n "${TINY:-}" ]; then LONG=120 CURVE=3000 FINAL=6000 ODD=3000 SESSIONS=40 MANY=80 FCPA=200 WIDE=20
else LONG=9600 CURVE=1000000 FINAL=4000000 ODD=1000000 SESSIONS=8000 MANY=30000 FCPA=100000 WIDE=6000; fi
ROOM=${ROOM:-25}     # GB of disk: three files of each tree, 22.5 GB, in the trial too
export LEAST_GB=0.7 FILES_AT="40=$((LONG / 4)),80=$((LONG / 2))"
R="read=never-all-in+near-all-in"
TRAINER=f60baf5312abd57b288b9e362476cdb55b9756b2 PLAY_AT=e8d90935dba698ea09d573f1afc254cae1040eba
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
save() {
  [ -n "${NOPUSH:-}" ] && return
  mkdir -p "$KEPT" && cp "$W/steps.txt" "$KEPT/" && tar cJf "$KEPT/out.tar.xz" -C "$W" --exclude='*.part' out
  (cd "$ROOT" && git add "$KEPT" && { git diff --cached --quiet || git commit -qm "The next tree, longer, machine $M: $1" -m "Co-Authored-By: Claude <noreply@anthropic.com>"; } && git push -q origin "HEAD:claude/next-tree-lines-$M") 2>> "$W/push.log" || log "push failed, the lines are kept"
}
stop() { log "$1 FAILED: $(tail -c 300 "$2" 2>/dev/null)"; save "$1 failed"; exit 1; }
no() { echo "$2" > "$W/no.txt"; stop "$1" "$W/no.txt"; }

# 1. Is there room, and is everything here?
[ "$(id -u)" = 0 ] || no "the start" "run it as root"
# Only programs that really run: a waiting command that has one of these names in its text doesn't count.
runs=$(pgrep -af '^([^ ]*/)?bash ([^ ]*/)?(second_lab|two_files|run)\.sh|^[^ ]*/(examples/(practise|arms|room|strike|planner|lone|warm|hands_lab)|release/search) ' | grep -v "^$$ " | head -2 | cut -c1-150)
[ -z "$runs" ] || no "the start" "another part of the lab still runs here: $runs"
for f in "$LAB/files/lean-1.bps" "$LAB/files/third-1.bps" "$LAB/tables/k60s/done" "$LAB/b/B-small.plcp" "$LAB/b/buckets-200"; do [ -s "$f" ] || no "the files it needs" "missing: $f"; done
space() { df --output=avail -B1000000000 "$W" | tail -1 | tr -d ' '; }
[ -s "$O/train-wide.jsonl" ] || [ "$(space)" -ge "$ROOM" ] || no "the disk" "$(space) GB free, $ROOM needed. Delete nothing in $LAB: other tests still read its files (PLAN.md)"
left=$(awk '/^MemAvailable/ {printf "%d", $2 / 976563}' /proc/meminfo); [ "$left" -ge 13 ] || no "the memory" "$left GB free, 13 needed: something else runs"
squeeze() { # as in second_lab.sh: pages that are nearly all zeros are squeezed, and the training itself gets 12 GB
  echo 1 > /proc/sys/vm/overcommit_memory
  grep -q zram0 /proc/swaps || { echo 28G > /sys/block/zram0/disksize && mkswap /dev/zram0 && swapon -p 100 /dev/zram0; } || return 1
  echo 100 > /proc/sys/vm/swappiness; echo 0 > /proc/sys/vm/page-cluster
  C=/sys/fs/cgroup/memory$(awk -F: '$2 == "memory" {print $3}' /proc/self/cgroup); C=${C%/training}/training
  mkdir -p "$C" && echo 12000000000 > "$C/memory.limit_in_bytes" && echo 100 > "$C/memory.swappiness"
}
squeeze > "$W/squeeze.txt" 2>&1 || stop "memory that squeezes" "$W/squeeze.txt"

# 2. The programs: those of the second lab if they are here. Only the trainer is built again, because it writes files on the way now.
get() { git -C "$ROOT" cat-file -e "$1" 2> /dev/null || git -C "$ROOT" fetch -q origin "$1"; }
if [ ! -s "$W/built" ]; then
  log "build"; TARGET="$W/target-weak"; [ ! -d "$LAB/two/target-weak" ] || TARGET="$LAB/two/target-weak"
  { mkdir -p "$W/src-weak" && get $TRAINER && git -C "$ROOT" archive $TRAINER engine data | tar x -C "$W/src-weak" \
    && (cd "$W/src-weak" && patch -p1 < "$TWO/memory.patch" && patch -p1 < "$D/files_at.patch") \
    && (cd "$W/src-weak/engine" && CARGO_TARGET_DIR="$TARGET" cargo build --release -p council --example practise) && cp "$TARGET/release/examples/practise" "$W/practise"; } > "$W/build.txt" 2>&1 || stop build "$W/build.txt"
  date -u > "$W/built"
fi
BIN="$LAB/two/target/release"; [ -x "$BIN/examples/arms" ] && [ -x "$BIN/search" ] || BIN="$W/target/release"
CARDS="$BIN/abstraction-build"; [ -x "$CARDS" ] || CARDS="$W/target/release/abstraction-build"
if [ ! -x "$BIN/examples/arms" ] || [ ! -x "$BIN/search" ] || { [ ! -x "$CARDS" ] && [ ! -s "$K/done" ]; }; then
  log "build, the players and the card tables' program"
  { mkdir -p "$W/src" && get $PLAY_AT && git -C "$ROOT" archive $PLAY_AT engine data docs/research/runs/exam/outside | tar x -C "$W/src" \
    && (cd "$W/src/engine" && export CARGO_TARGET_DIR="$W/target" && cargo build --release -p abstraction --bin abstraction-build \
      && { [ "$BIN" != "$W/target/release" ] || { cargo build --release -p folk --example arms && cargo build --release -p search --bin search; }; }); } > "$W/build-play.txt" 2>&1 || stop "build, the players" "$W/build-play.txt"
fi
if [ ! -s "$K/done" ]; then
  log "card tables, $G groups"; mkdir -p "$K"
  { "$CARDS" build --buckets "$G" --seed 1 --threads $T --out "$K" && "$CARDS" check "$K"; } > "$W/cards.txt" 2>&1 || stop "card tables" "$W/cards.txt"
  date -u > "$K/done"
fi
cat "$K"/{flop,river,turn}.abs | sha256sum | cut -d" " -f1 > "$O/k$G.sha256"

# 3. A tree: 160 minutes by the clock, with files after 40 and 80 on the way. The rounds expected only set the discounts. Then all its games.
ours() { echo "blueprint:$1?tables=$2&$R&map=1"; }
B="plcp:$LAB/b/B-small.plcp?tables=$LAB/b/buckets-200"; LEAN=$(ours "$LAB/files/lean-1.bps" "$LAB/tables/k60s"); THIRD=$(ours "$LAB/files/third-1.bps" "$LAB/tables/k60s")
train() { # tree, seed, rounds expected
  [ -s "$O/train-$1.jsonl" ] && return
  log "train $1"
  python3 -I "$D/../spec.py" "$1" "$1" "$K" "$D/../trees.txt" $T > "$F/$1.json"
  bash "$D/hold.sh" "$C" >> "$W/hold.txt" 2>&1 &       # the kernel kills a training that stands at its limit (PLAN.md, "The memory")
  (echo $BASHPID > "$C/cgroup.procs"; exec "$W/practise" "$F/$1.json" "$2" GR 0 "$(($3 * LONG / 9600))" 0 $LONG "$F/$1") > "$W/train.part" 2> "$W/train.err" && [ -s "$F/$1-time.bps" ] || stop "train $1" "$W/train.err"
  mv "$F/$1-time.bps" "$F/$1-160.bps"; cp "$W/train.err" "$O/minutes-$1.jsonl"; mv "$W/train.part" "$O/train-$1.jsonl"; log "$1 trained: $(tail -1 "$O/train-$1.jsonl" | cut -c1-250)"; save "$1 trained"
}
tables() { # group, deals, tables of the weak kinds, the first of them, the arms
  local j="$W/jobs" w who at; : > "$j"
  for w in b third lean; do case $w in b) who=$B;; third) who=$THIRD;; lean) who=$LEAN;; esac
    for at in five in; do echo "$O/$at-$w-$1.jsonl --at $at --who $who --deals $2 --seed $((S + 2)) --threads $T" >> "$j"; done; done
  [[ $1 != final* ]] || echo "$O/five-odd-$1.jsonl --at five --who odd:$LEAN --deals $ODD --seed $((S + 2)) --threads $T" >> "$j"
  # Fresh tables of people whom no tree was chosen on: the first look played the numbers under 11,000, the second lab those from 20,000 to 44,000.
  echo "$O/folk-$1.jsonl --at folk --players 1317844 --first $4 --sessions $3 --seed $((S + 3)) --threads $T" >> "$j"
  for w in formula amateur learned; do echo "$O/$w-$1.jsonl --at $w --players 1316659 --first $4 --sessions $3 --seed $((S + 3)) --threads $T" >> "$j"; done
  "$BIN/examples/arms" --arms "$5" --jobs "$j" 2> "$W/arms.err" | while read -r w; do log "${w##*/}"; done
  [ "${PIPESTATUS[0]}" = 0 ] || stop "tables $1" "$W/arms.err"
  save "$1 played"
}
games() { # tree
  local arms= n; [ -s "$O/learned-final-$1.jsonl" ] && return
  for n in 40 80 160; do [ ! -s "$F/$1-$n.bps" ] || arms="$arms;$n=$(ours "$F/$1-$n.bps" "$K")"; done
  tables "curve-$1" $CURVE $SESSIONS 50000 "${arms#;}"; tables "final-$1" $FINAL $MANY 60000 "160=$(ours "$F/$1-160.bps" "$K")"
}
# Odd machines train today's tree first, even ones the bigger tree.
both="mwi wide"; [ $((M % 2)) = 1 ] || both="wide mwi"
for x in $both; do if [ $x = mwi ]; then train mwi $S 110000000; else train wide $((S + 1)) 84000000; fi; games $x; done
for s in fcpa6 wide-t; do for x in mwi wide; do
  f="$O/$s-$x.csv"; [ -s "$f" ] && continue; n=$FCPA; c=$((S + 4)); [ $s = fcpa6 ] || { n=$WIDE; c=$((S + 5)); }
  "$BIN/search" lbr6 --against "$(ours "$F/$x-160.bps" "$K")" --play "$LEAN" --settings $s --deals $n --seed $c --players 6 --threads $T --out "$W/report.json" --deal-rows "$W/rows.csv" > "$W/one" 2>&1 && mv "$W/rows.csv" "$f" && log "$s-$x.csv done" || stop "$s $x" "$W/one"
done; save "$s"; done
log "machine $M finished"; save "the end"
