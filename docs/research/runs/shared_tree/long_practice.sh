#!/bin/bash
# LONG.md: what do four times the practice bring, and do finer cards pay then? $0, 4 cores, 15 GB of memory, 10 GB of disk, 5 to 7 hours (estimated).
#   SET=3 setsid nohup bash ~/long-practice/docs/research/runs/shared_tree/long_practice.sh > ~/long-practice.txt 2>&1 < /dev/null &        (the whole command with the fetch is on the page)
# It finds or builds everything it needs, and the same command goes on after a stop (a training that was cut starts again). Nothing else heavy beside it.
# The rows go UNREAD to the branch that is checked out in HOMEREPO, folder shared_tree/lines/long-$SET. NOPUSH=1 keeps them here. SET=0 with TINY=1 is a trial.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../.." && pwd); SET=${SET:?}; T=4
W=${W:-$HOME/long-practice-lab}; K="$W/tables"; F="$W/files"; O="$W/out"; mkdir -p "$K" "$F" "$O"; HOMEREPO=${HOMEREPO:-/home/user/pokerscribe}
[[ $SET =~ ^[1-9]$ ]] || { [ "$SET" = 0 ] && [ -n "${TINY:-}" ] && NOPUSH=1; } || { echo "SET is 1 to 9 (0 with TINY=1 is a trial)"; exit 1; }
ARMS="k200 flopturn"; M=1000000; DEALS=1000000 SESSIONS=10000 FCPA=200000; [ -z "${TINY:-}" ] || M=10000 DEALS=6000 SESSIONS=40 FCPA=400
TRAINING=$((1319969 + SET)) CARDSEED=$((1319979 + SET)); [ "$SET" != 0 ] || TRAINING=1319999 CARDSEED=1319998        # LONG.md, "Seeds"
ATTACK=${ATTACK-$([ "$SET" -gt 2 ] || echo yes)}       # fcpa6 plays in sets 1 and 2
export LEAST_GB=0.7; R="read=never-all-in+near-all-in&map=1"; AT=753b6d61a78119f1264544e28d94911ac3312317; LONG=""
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
save() { # the headline
  [ -n "${NOPUSH:-}" ] && return
  local to="docs/research/runs/shared_tree/lines/long-$SET"; mkdir -p "$HOMEREPO/$to" && cp "$W/steps.txt" "$HOMEREPO/$to/" && tar cJf "$HOMEREPO/$to/out.tar.xz" -C "$W" --exclude='*.part' out
  for try in 1 2 3 4; do
    (cd "$HOMEREPO" && git add "$to" && { git diff --cached --quiet -- "$to" || git commit -qm "LONG PRACTICE, set $SET: $1" -m "${TRAILER:-Co-Authored-By: Claude <noreply@anthropic.com>}" -- "$to"; } && git push -q origin HEAD) 2>> "$W/push.log" && return; sleep $((try * 5))
  done; log "PUSH FAILED, the rows are committed in $HOMEREPO: push that branch by hand"
}
stop() { log "$1 FAILED: $(tail -c 300 "$2" 2>/dev/null)"; save "$1 FAILED"; exit 1; }
trap '[ -z "$LONG" ] || kill -9 $LONG 2> /dev/null' EXIT       # a training that is held goes with this program
log "set $SET starts: $(nproc) cores, $(free -g | awk 'NR==2{print $2}') GB, $(df --output=avail -BG "$W" | tail -1 | tr -d ' ') of disk free"

# 1. The programs, from this checkout. The trainer is the lab's with memory.patch and many_groups.patch, as in finer_five.sh.
TRAINER=${TRAINER:-$W/target/release/examples/practise}; BIN=${BIN:-$W/now/release}
if [ ! -x "$TRAINER" ]; then
  log "build the trainer"; rm -rf "${W:?}/src"; mkdir -p "$W/src"
  { git -C "$ROOT" archive $AT engine data | tar x -C "$W/src" && (cd "$W/src" && patch -N -p1 < "$D/../council/two_files/second_lab/memory.patch" && patch -N -p1 < "$D/many_groups.patch") \
    && (cd "$W/src/engine" && CARGO_TARGET_DIR="$W/target" cargo build --release -p council --example practise); } > "$W/build.txt" 2>&1 || stop "build the trainer" "$W/build.txt"
fi
if [ ! -x "$BIN/examples/arms" ] || [ ! -x "$BIN/abstraction-build" ] || [ ! -x "$BIN/search" ]; then
  log "build the players"; (cd "$ROOT/engine" && export CARGO_TARGET_DIR="$W/now" && cargo build --release -p folk --example arms && cargo build --release -p abstraction --bin abstraction-build && cargo build --release -p search --bin search) > "$W/build.txt" 2>&1 || stop "build the players" "$W/build.txt"
fi

# 2. What the machine has already (card tables by their sums, the strangers by what stands in the file, the outside bot by its size), then the rest.
python3 -I "$D/long_practice.py" find "$W" "$D/finer_five.txt" ${LOOK:-"$HOME" /home/user} > "$W/found.txt" 2>&1 || stop "look for the files" "$W/found.txt"; while read -r l; do log "$l"; done < "$W/found.txt"
cards() { # name, how it's built
  local name=$1; shift; [ -s "$K/$name/done" ] && return; log "card tables $name"; rm -rf "${K:?}/$name"
  "$BIN/abstraction-build" build "$@" --threads $T --out "$K/$name" > "$W/cards-$name.txt" 2>&1 || stop "card tables $name" "$W/cards-$name.txt"
  python3 -I "$D/long_practice.py" sums "$K/$name" "$name" "$D/finer_five.txt" > "$W/sums.txt" 2>&1 && date -u > "$K/$name/done" || stop "card tables $name, the sums" "$W/sums.txt"
}
cards k200 --buckets 200; cards flopturn --flop 1000 --turn 550 --streets turn,flop --over "$K/k200"
[ -e "$F/lean-1.bps" ] && [ -e "$F/third-1.bps" ] && [ -s "$K/k60s/done" ] || cards k60s --buckets 60 --seed 1317477
stranger() { # name, seed, rounds, the discounts' rounds: as ../shared_tree/run.sh made them, by rounds and not by the clock
  [ -e "$F/$1-1.bps" ] && return; log "train the stranger $1"
  python3 -I "$D/spec.py" "$1" "$K/k60s" "$D/trees.txt" $T > "$F/$1.json"
  "$TRAINER" "$F/$1.json" "$2" GR 0 "$4" "1=$(($3 * M / 1000000))" 0 "$F/$1" > "$W/stranger.part" 2> "$W/train.err" && [ -s "$F/$1-1.bps" ] || { rm -f "$F/$1-1.bps"; stop "train the stranger $1" "$W/train.err"; }; rm -f "$F/$1"-*.marks
}
stranger lean 1319991 10200000 12560000; stranger third 1319992 12000000 13500000
WHO="third lean"; [ -e "$W/b/B-small.plcp" ] && WHO="b third lean" || log "no outside bot here: this set plays the other two strangers only (LONG.md, the rule)"
grep "^small " "$D/finer_five.txt" > "$W/small.txt"; for a in $ARMS; do python3 -I "$D/spec.py" small "$K/$a" "$W/small.txt" $T > "$F/$a.json"; done
save "everything is here, the trainings start"

# 3. The games. In a set all files have the same training seed and play the same cards.
ours() { echo "blueprint:$1?tables=$2&$R"; }
LEAN=$(ours "$F/lean-1.bps" "$K/k60s")
games() { # group, the files (arm-when)
  [ -s "$O/learned-$1-$SET.jsonl" ] && return; local j="$W/jobs" arms="" f w who at
  for f in $2; do arms="$arms;$f=$(ours "$F/$f.bps" "$K/${f%-*}")"; done; : > "$j"
  for w in $WHO; do case $w in b) who="plcp:$W/b/B-small.plcp?tables=$W/b/buckets-200";; *) who=$(ours "$F/$w-1.bps" "$K/k60s");; esac
    for at in five in; do echo "$O/$at-$w-$1-$SET.jsonl --at $at --who $who --deals $DEALS --seed $CARDSEED --threads $T" >> "$j"; done; done
  echo "$O/folk-$1-$SET.jsonl --at folk --players 1317844 --first 70000 --sessions $SESSIONS --seed $CARDSEED --threads $T" >> "$j"
  for w in formula amateur learned; do echo "$O/$w-$1-$SET.jsonl --at $w --players 1316659 --first 70000 --sessions $SESSIONS --seed $CARDSEED --threads $T" >> "$j"; done
  "$BIN/examples/arms" --arms "${arms#;}" --jobs "$j" 2> "$W/arms.err" | while read -r w; do log "${w##*/}"; done
  [ "${PIPESTATUS[0]}" = 0 ] || stop "games $1" "$W/arms.err"
}
attack() { # files: fcpa6 on the same deals for every file of every set
  local f; [ -n "$ATTACK" ] || return 0
  for f in "$@"; do [ -s "$O/fcpa6-$f-$SET.csv" ] && continue
    "$BIN/search" lbr6 --against "$(ours "$F/$f.bps" "$K/${f%-*}")" --play "$LEAN" --settings fcpa6 --deals $FCPA --seed 1319990 --players 6 --threads $T --out "$W/report.json" --deal-rows "$W/rows.part" > "$W/one" 2>&1 \
      && mv "$W/rows.part" "$O/fcpa6-$f-$SET.csv" && log "fcpa6 against $f done" || stop "fcpa6 against $f" "$W/one"
  done
}

# 4. The trainings. The file after 25 million rounds has a training of its own, whose discounts are those of a training of that length. The long one has the discounts of 100 million.
short() { [ -s "$O/train-$1-25-$SET.jsonl" ] && [ -e "$F/$1-25.bps" ] && return; log "train $1, 25"
  "$TRAINER" "$F/$1.json" $TRAINING GR 0 $((25 * M)) "25=$((25 * M))" 0 "$F/$1" > "$W/train.part" 2> "$W/train.err" && [ -s "$F/$1-25.bps" ] || stop "train $1, 25" "$W/train.err"
  rm -f "$F/$1"-*.marks; mv "$W/train.part" "$O/train-$1-25-$SET.jsonl"; }
declare -A PIDS
begin() { # the long training, held as soon as the file after 100 million rounds is written
  log "train $1, 50 to 100"; : > "$W/long-$1.part"; "$TRAINER" "$F/$1.json" $TRAINING GR 0 $((100 * M)) "50=$((50 * M)),100=$((100 * M)),200=$((200 * M))" 0 "$F/$1" > "$W/long-$1.part" 2> "$W/train-$1.err" &
  PIDS[$1]=$!; LONG="$LONG ${PIDS[$1]}"
  until grep -q -- '-100"' "$W/long-$1.part"; do kill -0 "${PIDS[$1]}" 2> /dev/null || grep -q -- '-100"' "$W/long-$1.part" || stop "train $1, 100" "$W/train-$1.err"; sleep 2; done
  kill -STOP "${PIDS[$1]}" 2> /dev/null; [ -s "$O/train-$1-100-$SET.jsonl" ] && [ -s "$O/learned-through-$SET.jsonl" ] || cp "$W/long-$1.part" "$O/train-$1-100-$SET.jsonl"
}
finish() { [ -n "${PIDS[$1]:-}" ] || begin "$1"; log "train $1, 100 to 200"; kill -CONT "${PIDS[$1]}" 2> /dev/null; wait "${PIDS[$1]}" && grep -q -- '-200"' "$W/long-$1.part" || stop "train $1, 200" "$W/train-$1.err"
  rm -f "$F/$1"-*.marks; mv "$W/long-$1.part" "$O/train-$1-200-$SET.jsonl"; }
if [ ! -s "$O/learned-through-$SET.jsonl" ]; then
  for a in $ARMS; do short "$a"; done
  for a in $ARMS; do [ -s "$O/train-$a-100-$SET.jsonl" ] && [ -e "$F/$a-100.bps" ] || begin "$a"; done
  games through "k200-25 k200-50 k200-100 flopturn-25 flopturn-50 flopturn-100"
  log "set $SET is whole through 100 million rounds"; rm -f "$F"/*-50.bps; save "WHOLE through 100 million rounds, unread"
fi
attack k200-25 flopturn-100 k200-100 flopturn-25; [ -z "$ATTACK" ] || save "fcpa6 through 100 million rounds, unread"
if [ ! -s "$O/learned-end-$SET.jsonl" ]; then
  for a in $ARMS; do [ -s "$O/train-$a-200-$SET.jsonl" ] && [ -e "$F/$a-200.bps" ] || finish "$a"; done
  games end "k200-200 flopturn-200"
  log "set $SET is through 200 million rounds"; save "through 200 million rounds, unread"
fi
attack k200-200 flopturn-200
log "set $SET finished"; save "ALL DONE, unread"
