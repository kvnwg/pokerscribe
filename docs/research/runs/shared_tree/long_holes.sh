#!/bin/bash
# LONG.md, "Holes and finer cards": what BR6 (the check for holes) and LBR6-wide-T win from the files of a set of long_practice.sh. $0, 4 cores, 3 GB of memory, BR6 about an hour, wide-T about two hours more (estimated).
#   git -C ~/long-practice fetch -q origin claude/shared-tree-1 && git -C ~/long-practice checkout -q --detach FETCH_HEAD
#   SET=3 setsid nohup bash ~/long-practice/docs/research/runs/shared_tree/long_holes.sh > ~/lab-holes.txt 2>&1 < /dev/null &
# On the machine that trained the set. The same command goes on after a stop. The rows go UNREAD to the branch checked out in HOMEREPO, folder shared_tree/lines/holes-$SET. SET=0 with TINY=1 is a trial.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../.." && pwd); SET=${SET:?}; T=4; W=${W:-$HOME/long-practice-lab}; K="$W/tables"; F="$W/files"; HOMEREPO=${HOMEREPO:-/home/user/pokerscribe}
[[ $SET =~ ^[1-9]$ ]] || { [ "$SET" = 0 ] && [ -n "${TINY:-}" ] && NOPUSH=1; } || { echo "SET is 1 to 9 (0 with TINY=1 is a trial)"; exit 1; }
H="$W/holes-$SET"; O="$H/out"; mkdir -p "$O"; SEED=$((1320126 + SET - 1)) DEALSEED=1320135 VALUE=24000000 WIDE=22000 PART=1; [ -z "${TINY:-}" ] || SEED=1320140 DEALSEED=1320140 VALUE=100000 WIDE=50 PART=200
FILES=${FILES:-k200-25 flopturn-100 k200-100 flopturn-25}; BIN=${BIN:-$W/now/release}; R="read=never-all-in+near-all-in&map=1"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$H/steps.txt"; }
save() { # the headline
  [ -n "${NOPUSH:-}" ] && return
  local to="docs/research/runs/shared_tree/lines/holes-$SET"; mkdir -p "$HOMEREPO/$to" && cp "$H/steps.txt" "$HOMEREPO/$to/" && tar cJf "$HOMEREPO/$to/out.tar.xz" -C "$H" --exclude='*.part' out
  for try in 1 2 3 4; do
    (cd "$HOMEREPO" && git add "$to" && { git diff --cached --quiet -- "$to" || git commit -qm "LAB HOLES, set $SET: $1" -m "${TRAILER:-Co-Authored-By: Claude <noreply@anthropic.com>}" -- "$to"; } && git push -q origin HEAD) 2>> "$H/push.log" && return; sleep $((try * 5))
  done; log "PUSH FAILED, the rows are committed in $HOMEREPO: push that branch by hand"
}
stop() { log "$1 FAILED: $(tail -c 300 "$2" 2>/dev/null)"; save "$1 FAILED"; exit 1; }
log "set $SET, the holes"
if [ ! -x "$BIN/blueprint" ] || [ ! -x "$BIN/search" ]; then
  log "build the programs"; (cd "$ROOT/engine" && export CARGO_TARGET_DIR="$W/now" && cargo build --release -p blueprint --bin blueprint && cargo build --release -p search --bin search) > "$H/build.txt" 2>&1 || stop "build the programs" "$H/build.txt"
fi
for f in $FILES; do [ -s "$F/$f.bps" ] || { echo "missing: $F/$f.bps" > "$H/no.txt"; stop "the files it needs" "$H/no.txt"; }; done
br6() { # as many rounds for each number that it learns as in the check of `five`: 7,460,748,330 for 12,135,782,574 (its answer's bytes, two a number); the discounts as in every exam
  [ -s "$O/br6-$1.json" ] && return; local n; n=$(python3 -I - "$F/$1.bps" $PART <<'E'
import re, sys
print(round(int(re.search(r'"slots":(\d+)', open(sys.argv[1], "rb").read(8000).decode("latin-1"))[1]) * 7460748330 / 12135782574 / int(sys.argv[2])))
E
  ) || stop "the size of $1" "$F/$1.bps"
  "$BIN/blueprint" respond --strategy "$F/$1.bps" --tables "$K/${1%-*}" --out "$H/answer.bps" --iterations "$n" --linear "$((n / 30)),$((n / 2))" --threads $T --seed $SEED --value-hands $VALUE --value-seed $SEED > "$H/br6.part" 2> "$H/one" \
    && [ -s "$H/br6.part" ] && mv "$H/br6.part" "$O/br6-$1.json" && rm -f "$H/answer.bps" && log "BR6 against $1 done, $n rounds" || stop "BR6 against $1" "$H/one"
}
wide() { # the same deals for every file of every set
  [ -s "$O/wide-t-$1.csv" ] && return
  "$BIN/search" lbr6 --against "blueprint:$F/$1.bps?tables=$K/${1%-*}&$R" --play "blueprint:$F/lean-1.bps?tables=$K/k60s&$R" --settings wide-t --deals $WIDE --seed $DEALSEED --players 6 --threads $T --out "$H/report.json" --deal-rows "$H/rows.part" > "$H/one" 2>&1 \
    && mv "$H/rows.part" "$O/wide-t-$1.csv" && log "wide-T against $1 done" || stop "wide-T against $1" "$H/one"
}
two=${FILES%% *}; two="$two $(echo "$FILES" | cut -d' ' -f2)"
for f in $two; do br6 "$f"; done; save "BR6 against the first two files, unread"
for f in $FILES; do br6 "$f"; done; save "BR6 against all files WHOLE, unread"
for f in $two; do wide "$f"; done; save "wide-T against the first two files, unread"
for f in $FILES; do wide "$f"; done
log "set $SET, the holes: finished"; save "ALL DONE, unread"
