#!/bin/bash
# `five`, the chosen tree, trained 160 minutes with 60 card groups on machine 1, against today's tree and `wide`, which longer.sh trained there just as long with the
# same card tables (PLAN.md, "`five` itself with 60 card groups"). ONE training, then the same deals, strangers, people and attackers. $0, 4 cores, about 3 and a half hours.
#   LAB=/home/user/lab bash docs/research/runs/next_tree/longer/five60.sh       as root. TINY=1 is the trial: two minutes a training, practice cards.
# Nothing else may run beside it: the training goes by the clock. The same command goes on after a stop (a training that was cut off starts again).
# It writes only into $OLD/five and pushes nothing.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../.." && pwd); SHARED="$D/../../shared_tree"; TWO="$D/../../council/two_files/second_lab"; T=4
LAB=${LAB:?}; OLD="$LAB/longer-60"; K="$OLD/k60"; P="$OLD/five"; W="$P"; [ -z "${TINY:-}" ] || W="$P/trial"; F="$W/files"; O="$W/out"; mkdir -p "$F" "$O"
S=1318801       # machine 1's block: the deals S+2 to S+5 are the ones `mwi` and `wide` played, and S+7 is the training of `five` (../../shared_tree/DECIDE.md)
if [ -n "${TINY:-}" ]; then LONG=120 CURVE=3000 FINAL=6000 ODD=3000 SESSIONS=40 MANY=80 FCPA=200 WIDE=20 SEED=1318840
else LONG=9600 CURVE=1000000 FINAL=4000000 ODD=1000000 SESSIONS=8000 MANY=30000 FCPA=100000 WIDE=6000 SEED=$((S + 7)); fi
export LEAST_GB=0.7 FILES_AT="40=$((LONG / 4)),80=$((LONG / 2))"
R="read=never-all-in+near-all-in"; AT=753b6d61a78119f1264544e28d94911ac3312317      # the engine that trained and played `five` with 36 groups (six_long.sh)
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
stop() { log "$1 FAILED: $(tail -c 300 "$2" 2>/dev/null)"; exit 1; }
no() { echo "$2" > "$W/no.txt"; stop "$1" "$W/no.txt"; }

# 1. Is everything here, and is there room?
[ "$(id -u)" = 0 ] || no "the start" "run it as root"
runs=$(pgrep -af '^([^ ]*/)?bash ([^ ]*/)?(second_lab|two_files|run|longer|finer_attack|learners)\.sh|^[^ ]*/(examples/(practise|arms|room|strike|planner|lone|warm|hands_lab|moves)|release/search) ' | head -2 | cut -c1-150)
[ -z "$runs" ] || no "the start" "something else of the lab still runs here: $runs"
TABLES="five-b in-b five-third in-third five-lean in-lean five-odd folk formula amateur learned"
need="$LAB/files/lean-1.bps $LAB/files/third-1.bps $LAB/tables/k60s/done $LAB/b/B-small.plcp $LAB/b/buckets-200 $OLD/files/wide-160.bps $OLD/files/mwi-160.bps"
for x in wide mwi; do for t in $TABLES; do need="$need $OLD/out/$t-final-$x.jsonl"; done; need="$need $OLD/out/fcpa6-$x.csv $OLD/out/wide-t-$x.csv $OLD/out/train-$x.jsonl"; done
for f in $need; do [ -s "$f" ] || no "the files it needs" "missing: $f"; done
[ "$(cat "$K"/{flop,river,turn}.abs | sha256sum | cut -d" " -f1)" = "$(cat "$OLD/out/k60.sha256")" ] || no "the card tables" "$K isn't what mwi and wide trained with"
space=$(df --output=avail -B1000000000 "$W" | tail -1 | tr -d ' '); [ -s "$O/train-five.jsonl" ] || [ "$space" -ge 16 ] || no "the disk" "$space GB free, 16 needed"
left=$(awk '/^MemAvailable/ {printf "%d", $2 / 976563}' /proc/meminfo); [ "$left" -ge 13 ] || no "the memory" "$left GB free, 13 needed: something else runs"
squeeze() { # as in longer.sh: pages that are nearly all zeros are squeezed, and the training itself gets 12 GB
  echo 1 > /proc/sys/vm/overcommit_memory
  grep -q zram0 /proc/swaps || { echo 28G > /sys/block/zram0/disksize && mkswap /dev/zram0 && swapon -p 100 /dev/zram0; } || return 1
  echo 100 > /proc/sys/vm/swappiness; echo 0 > /proc/sys/vm/page-cluster
  C=/sys/fs/cgroup/memory$(awk -F: '$2 == "memory" {print $3}' /proc/self/cgroup); C=${C%/training}/training
  mkdir -p "$C" && echo 12000000000 > "$C/memory.limit_in_bytes" && echo 100 > "$C/memory.swappiness"
}
squeeze > "$W/squeeze.txt" 2>&1 || stop "memory that squeezes" "$W/squeeze.txt"

# 2. The programs, all from the one commit that trained and played `five` with 36 card groups, with its two patches.
BIN="$P/target/release"
if [ ! -s "$P/built" ]; then
  log "build"; mkdir -p "$P/src"
  { git -C "$ROOT" cat-file -e $AT 2> /dev/null || git -C "$ROOT" fetch -q origin $AT; } && { git -C "$ROOT" archive $AT engine data docs/research/runs/exam/outside | tar x -C "$P/src" \
    && (cd "$P/src" && patch -N -p1 < "$TWO/memory.patch" && patch -N -p1 < "$D/files_at.patch") \
    && (cd "$P/src/engine" && export CARGO_TARGET_DIR="$P/target" && cargo build --release -p search --bin search && cargo build --release -p folk --example arms && cargo build --release -p council --example practise); } > "$W/build.txt" 2>&1 || stop build "$W/build.txt"
  date -u > "$P/built"
fi

# 3. Do these programs play the hands that `wide` and `mwi` played, digit for digit? A few of each table again.
ours() { echo "blueprint:$1?tables=$K&$R&map=1"; }
B="plcp:$LAB/b/B-small.plcp?tables=$LAB/b/buckets-200"; LEAN="blueprint:$LAB/files/lean-1.bps?tables=$LAB/tables/k60s&$R&map=1"; THIRD="blueprint:$LAB/files/third-1.bps?tables=$LAB/tables/k60s&$R&map=1"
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
if [ ! -s "$P/check.txt" ]; then
  log "the same hands?"
  for x in wide mwi; do
    a="$(ours "$OLD/files/$x-160.bps")"; tables "$P/check" "final-$x" 100000 100000 300 60000 "160=$a"
    attack "$P/check/fcpa6-$x.csv" "$a" fcpa6 1000; attack "$P/check/wide-t-$x.csv" "$a" wide-t 40
  done
  python3 -I "$SHARED/six_check.py" "$P/check" "$OLD/out" > "$W/check.txt" 2>&1 || stop "the check: not the same hands, so nothing may be put beside the old rows" "$W/check.txt"
  log "$(tail -1 "$W/check.txt")"; mv "$W/check.txt" "$P/check.txt"
fi
cp "$OLD/out"/train-{mwi,wide}.jsonl "$OLD/out"/*-{curve,final}-{mwi,wide}.jsonl "$OLD/out"/{fcpa6,wide-t}-{mwi,wide}.csv "$O/" || no "the old rows" "they can't be copied"

# 4. The training, 160 minutes by the clock. The rounds expected only set the discounts, and they are `wide`'s, as in five_long.sh.
if [ ! -s "$O/train-five.jsonl" ]; then
  sync; echo 3 2> /dev/null > /proc/sys/vm/drop_caches || true
  log "train five"
  python3 -I "$SHARED/spec.py" five "$K" "$SHARED/trees.txt" $T > "$F/five.json"
  bash "$D/hold.sh" "$C" >> "$W/hold.txt" 2>&1 &
  (echo $BASHPID > "$C/cgroup.procs"; exec "$BIN/examples/practise" "$F/five.json" "$SEED" GR 0 "$((84000000 * LONG / 9600))" 0 $LONG "$F/five") > "$W/train.part" 2> "$W/train.err" && [ -s "$F/five-time.bps" ] || stop "train five" "$W/train.err"
  mv "$F/five-time.bps" "$F/five-160.bps"; cp "$W/train.err" "$O/minutes-five.jsonl"; mv "$W/train.part" "$O/train-five.jsonl"; log "five trained: $(tail -1 "$O/train-five.jsonl" | cut -c1-250)"
fi

# 5. Its games, the last file's first.
a="$(ours "$F/five-160.bps")"
[ -s "$O/learned-final-five.jsonl" ] || tables "$O" final-five $FINAL $ODD $MANY 60000 "160=$a"
[ -s "$O/fcpa6-five.csv" ] || attack "$O/fcpa6-five.csv" "$a" fcpa6 $FCPA
[ -s "$O/wide-t-five.csv" ] || attack "$O/wide-t-five.csv" "$a" wide-t $WIDE
if [ ! -s "$O/learned-curve-five.jsonl" ]; then
  arms=; for n in 40 80 160; do arms="$arms;$n=$(ours "$F/five-$n.bps")"; done
  tables "$O" curve-five $CURVE 0 $SESSIONS 50000 "${arms#;}"
fi
log "finished"
