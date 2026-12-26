#!/bin/bash
# The second main test of DECIDE.md: the shared tree `five` (`six` without the first raise to 6), 160 minutes with 36 card groups, against `wide` and today's tree.
# It is six_long.sh for the other tree, on the same machines and the same deals. ONE training, then the games. $0, 4 cores, about 3 hours and 20 minutes.
#   M=3 bash docs/research/runs/shared_tree/five_long.sh       as root, on machine 2, 3 or 4 once six_long.sh has said "finished", from the same checkout after a pull
#   STOP_SIX=now M=4 bash ...      `six` isn't wanted on this machine any more: six_long.sh is stopped here, whatever it does, and `five` trains at once
#   STOP_SIX=trained M=2 bash ...  waits until six_long.sh has trained `six`, stops it before its games, trains and plays `five`, and lets six_long.sh play its games at the end
# It takes six_long.sh's programs and its proof that they play the old hands, so nothing is built and nothing is proved twice. It writes only into $LAB/longer/five.
# Nothing else may run beside it: the training goes by the clock. The same command goes on after a stop (a training that was cut off starts again).
# The lines go to the branch claude/next-tree-lines-$M, folder shared_tree/lines/five-$M. NOPUSH=1 keeps them here. M=0 with TINY=1 is a trial.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../.." && pwd); NEXT="$D/../next_tree/longer"; TWO="$D/../council/two_files/second_lab"; M=${M:?}; T=4
LAB=${LAB:-$HOME/next-tree-lab}; L="$LAB/longer"; W="$L/five"; SIX="$L/six"; K="$L/k36"; F="$W/files"; O="$W/out"; OLD="$L/out"; mkdir -p "$F" "$O"
[[ $M =~ ^[2-4]$ ]] || { [ "$M" = 0 ] && [ -n "${TINY:-}" ] && NOPUSH=1; } || { echo "M is 2, 3 or 4 (0 with TINY=1 is the trial)"; exit 1; }
S=$((1318801 + 8 * (M - 1))); [ "$M" != 0 ] || S=1318833
if [ -n "${TINY:-}" ]; then LONG=120 CURVE=3000 FINAL=6000 ODD=3000 SESSIONS=40 MANY=80 FCPA=200 WIDE=20
else LONG=9600 CURVE=1000000 FINAL=4000000 ODD=1000000 SESSIONS=8000 MANY=30000 FCPA=100000 WIDE=6000; fi
export LEAST_GB=0.7
R="read=never-all-in+near-all-in"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
save() {
  [ -n "${NOPUSH:-}" ] && return
  mkdir -p "$D/lines/five-$M" && cp "$W/steps.txt" "$D/lines/five-$M/" && tar cJf "$D/lines/five-$M/out.tar.xz" -C "$W" --exclude='*.part' out
  (cd "$ROOT" && git add "$D/lines/five-$M" && { git diff --cached --quiet || git commit -qm "The shared tree without the 6, long, machine $M: $1" -m "Co-Authored-By: Claude <noreply@anthropic.com>"; } && git push -q origin "HEAD:claude/next-tree-lines-$M") 2>> "$W/push.log" || log "push failed, the lines are kept"
}
stop() { log "$1 FAILED: $(tail -c 300 "$2" 2>/dev/null)"; save "$1 failed"; exit 1; }
no() { echo "$2" > "$W/no.txt"; stop "$1" "$W/no.txt"; }

# 1. Is everything here, and is there room?
[ "$(id -u)" = 0 ] || no "the start" "run it as root"
[ -s "$SIX/out/check.txt" ] || no "the start" "six_long.sh has no proof here: its programs, its proof and its old rows are needed"
BIN="$SIX/target/release"
six_runs() { pgrep -f '^([^ ]*/)?bash ([^ ]*/)?six_long\.sh'; }        # the script, and below its programs: they are the only ones in that folder
six_works() { pgrep -f "^$BIN/(examples/(practise|arms)|search) "; }
if grep -q "machine $M finished" "$SIX/steps.txt" 2> /dev/null || [ -s "$W/six-stopped" ]; then :; else
  case ${STOP_SIX:-} in now|trained) ;; *) no "the start" "six_long.sh isn't finished here. STOP_SIX=now or STOP_SIX=trained says that it needn't be";; esac
  if [ "$STOP_SIX" = trained ]; then
    log "waits until six is trained"
    until [ -s "$SIX/out/train-six.jsonl" ] && ! pgrep -f "^$BIN/examples/practise " > /dev/null; do
      six_runs > /dev/null || [ -s "$SIX/out/train-six.jsonl" ] || no "the start" "six_long.sh doesn't run here and six isn't trained"; sleep 5; done
    for i in $(seq 24); do six_works > /dev/null || ! six_runs > /dev/null || sleep 5; done       # it pushes its training first
  fi
  p=$(six_runs) && kill $p; sleep 1; p=$(six_works) && kill $p
  for i in $(seq 60); do six_runs > /dev/null || six_works > /dev/null || break; sleep 1; done
  ! six_runs > /dev/null && ! six_works > /dev/null || no "the start" "six_long.sh doesn't stop"
  sleep 10      # its 12 GB come back
  echo "$STOP_SIX" > "$W/six-stopped"; log "six_long.sh was stopped here on purpose, by the word STOP_SIX=$STOP_SIX: $([ -s "$SIX/out/train-six.jsonl" ] && echo "six is trained, its games come after five's" || echo "no file of six from this machine")"
fi
runs=$(pgrep -af '^([^ ]*/)?bash ([^ ]*/)?(second_lab|two_files|run|longer|learners|six|six_long|readings|habits|gain)\.sh|^[^ ]*/(examples/(practise|arms|room|strike|planner|lone|warm|hands_lab|moves|forks)|release/search) ' | grep -v "^$$ " | head -2 | cut -c1-150)
[ -z "$runs" ] || [ -n "${TINY:-}" ] || no "the start" "something else of a lab still runs here: $runs"
TABLES="five-b in-b five-third in-third five-lean in-lean five-odd folk formula amateur learned"
need="$LAB/files/lean-1.bps $LAB/files/third-1.bps $LAB/tables/k60s/done $LAB/b/B-small.plcp $LAB/b/buckets-200 $K/done $L/files/wide-160.bps $L/files/mwi-160.bps"
for x in wide mwi; do for t in $TABLES; do need="$need $SIX/out/$t-final-$x.jsonl"; done; need="$need $SIX/out/fcpa6-$x.csv $SIX/out/wide-t-$x.csv $SIX/out/train-$x.jsonl"; done
for f in $need; do [ -s "$f" ] || no "the files it needs" "missing: $f"; done
[ "$(cat "$K"/{flop,river,turn}.abs | sha256sum | cut -d" " -f1)" = "$(cat "$OLD/k36.sha256")" ] || no "the card tables" "$K isn't what the longer look trained with"
space=$(df --output=avail -B1000000000 "$W" | tail -1 | tr -d ' ')
if [ ! -s "$O/train-five.jsonl" ]; then
  if [ "$space" -lt 13 ] && [ "$(cat "$W/six-stopped" 2> /dev/null)" = now ] && [ ! -s "$SIX/out/train-six.jsonl" ]; then      # what a training that was stopped left on the way
    rm -f "${SIX:?}"/files/six-{40,80}.bps; space=$(df --output=avail -B1000000000 "$W" | tail -1 | tr -d ' '); log "the unfinished six's files on the way are deleted, $space GB of disk now"
  fi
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

# 2. The programs are six_long.sh's, and nothing has changed since it proved that they play the longer look's hands.
for f in "$BIN/search" "$BIN/examples/arms" "$BIN/examples/practise" "$L/files/wide-160.bps" "$L/files/mwi-160.bps"; do [ "$f" -ot "$SIX/out/check.txt" ] || no "the proof" "$f is newer than six_long.sh's proof"; done
ours() { echo "blueprint:$1?tables=$2&$R&map=1"; }
B="plcp:$LAB/b/B-small.plcp?tables=$LAB/b/buckets-200"; LEAN=$(ours "$LAB/files/lean-1.bps" "$LAB/tables/k60s"); THIRD=$(ours "$LAB/files/third-1.bps" "$LAB/tables/k60s")
file() { case $1 in five) echo "$F/five-$2.bps";; *) echo "$L/files/$1-$2.bps";; esac; }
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
  for x in wide mwi six; do cp "$SIX/out"/train-$x.jsonl "$SIX/out"/minutes-$x.jsonl "$SIX/out"/*-curve-$x.jsonl "$SIX/out"/*-final-$x.jsonl "$SIX/out"/{fcpa6,wide-t}-$x.csv "$O/" 2> /dev/null; done
  cp "$SIX/out/check.txt" "$O/check.txt"; log "six_long.sh's proof: $(tail -1 "$O/check.txt")"; save "the old rows"
fi

# 3. The training, 160 minutes by the clock. The rounds expected only set the discounts, and they are `wide`'s.
if [ ! -s "$O/train-five.jsonl" ]; then
  sync; echo 3 2> /dev/null > /proc/sys/vm/drop_caches || true
  log "train five"
  python3 -I "$D/spec.py" five "$K" "$D/trees.txt" $T > "$F/five.json"
  (echo $BASHPID > "$C/cgroup.procs"; exec "$BIN/examples/practise" "$F/five.json" $((S + 7)) GR 0 "$((84000000 * LONG / 9600))" 0 $LONG "$F/five") > "$W/train.part" 2> "$W/train.err" && [ -s "$F/five-time.bps" ] || stop "train five" "$W/train.err"
  mv "$F/five-time.bps" "$F/five-160.bps"; cp "$W/train.err" "$O/minutes-five.jsonl"; mv "$W/train.part" "$O/train-five.jsonl"; log "five trained: $(tail -1 "$O/train-five.jsonl" | cut -c1-250)"; save "five trained"
fi

# 4. Its games, the last file's first. A file whose rows are there already doesn't play again.
x=five
a="$(ours "$(file $x 160)" "$K")"
[ -s "$O/learned-final-$x.jsonl" ] || { tables "$O" "final-$x" $FINAL $ODD $MANY 60000 "160=$a"; save "$x played"; }
[ -s "$O/fcpa6-$x.csv" ] || attack "$O/fcpa6-$x.csv" "$a" fcpa6 $FCPA
[ -s "$O/wide-t-$x.csv" ] || attack "$O/wide-t-$x.csv" "$a" wide-t $WIDE
save "$x attacked"
if [ -s "$F/five-40.bps" ] && [ ! -s "$O/learned-curve-five.jsonl" ]; then
  arms=; for n in 40 80 160; do arms="$arms;$n=$(ours "$F/five-$n.bps" "$K")"; done
  tables "$O" curve-five $CURVE 0 $SESSIONS 50000 "${arms#;}"
fi
log "machine $M finished, five long"; save "five long, the end"
if [ "$(cat "$W/six-stopped" 2> /dev/null)" = trained ] && ! grep -q "machine $M finished" "$SIX/steps.txt"; then exec env M="$M" LAB="$LAB" bash "$D/six_long.sh"; fi      # the games of `six`
