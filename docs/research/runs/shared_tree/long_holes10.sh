#!/bin/bash
# LONG.md, "Holes and finer cards", the second look: BR6 (the check for holes) with TEN times the rounds, one seat at a time, against the first two files of a set. $0, 4 cores, 3 GB of memory. About 2 hours 40 minutes a machine for all six seats, a third of that for the two seats that a machine plays first (estimated).
#   git -C ~/long-practice fetch -q origin claude/shared-tree-1 && git -C ~/long-practice checkout -q --detach FETCH_HEAD
#   SET=3 setsid nohup bash ~/long-practice/docs/research/runs/shared_tree/long_holes10.sh > ~/lab-holes10.txt 2>&1 < /dev/null &
# It stops long_holes.sh on the same machine (its wide-T would take half the cores) and starts it again at its end, where that one goes on. The same command goes on after a stop. Rows UNREAD to the branch checked out in HOMEREPO, folder shared_tree/lines/holes10-$SET. SET=0 with TINY=1 is a trial.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); SET=${SET:?}; T=4; W=${W:-$HOME/long-practice-lab}; F="$W/files"; HOMEREPO=${HOMEREPO:-/home/user/pokerscribe}; BIN=${BIN:-$W/now/release}
[[ $SET =~ ^[1-9]$ ]] || { [ "$SET" = 0 ] && [ -n "${TINY:-}" ] && NOPUSH=1; } || { echo "SET is 1 to 9 (0 with TINY=1 is a trial)"; exit 1; }
H="$W/holes10-$SET"; O="$H/out"; mkdir -p "$O"; SEED=$((1320126 + SET - 1)) VALUE=4000000 TIMES=10; [ -z "${TINY:-}" ] || SEED=1320140 VALUE=100000 TIMES=0.03
FILES=${FILES:-k200-25 flopturn-100}
# the seats (0 the button, 1 the small blind, 2 the big blind, 3 to 5 behind it) in an order in which the machines of sets 1, 3, 5 and 6 have all six after two each
case $SET in 3|4) SEATS=${SEATS:-1 3 2 5 0 4};; 5|7) SEATS=${SEATS:-0 2 5 1 4 3};; 6|8) SEATS=${SEATS:-5 1 0 4 3 2};; *) SEATS=${SEATS:-2 4 1 0 3 5};; esac
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$H/steps.txt"; }
save() { # the headline
  [ -n "${NOPUSH:-}" ] && return
  local to="docs/research/runs/shared_tree/lines/holes10-$SET"; mkdir -p "$HOMEREPO/$to" && cp "$H/steps.txt" "$HOMEREPO/$to/" && tar cJf "$HOMEREPO/$to/out.tar.xz" -C "$H" --exclude='*.part' out
  for try in 1 2 3 4; do
    (cd "$HOMEREPO" && git add "$to" && { git diff --cached --quiet -- "$to" || git commit -qm "LAB HOLES 10, set $SET: $1" -m "${TRAILER:-Co-Authored-By: Claude <noreply@anthropic.com>}" -- "$to"; } && git push -q origin HEAD) 2>> "$H/push.log" && return; sleep $((try * 5))
  done; log "PUSH FAILED, the rows are committed in $HOMEREPO: push that branch by hand"
}
stop() { log "$1 FAILED: $(tail -c 300 "$2" 2>/dev/null)"; save "$1 FAILED"; exit 1; }
log "set $SET, ten times the rounds, seats $SEATS"
for f in $FILES; do [ -s "$F/$f.bps" ] && [ -x "$BIN/blueprint" ] || { echo "missing: $F/$f.bps or $BIN/blueprint (long_holes.sh builds it)" > "$H/no.txt"; stop "what it needs" "$H/no.txt"; }; done
if [ -z "${TINY:-}" ]; then # only a long_holes.sh that leads its own group, as its command starts it: then the whole group is its own
  for p in $(pgrep -f '^bash .*/long_holes\.sh$'); do [ "$(ps -o pgid= -p "$p" | tr -d ' ')" = "$p" ] && kill -- "-$p" && log "stopped long_holes.sh ($p), it goes on at the end"; done; sleep 2
fi
for k in $SEATS; do
  for f in $FILES; do
    [ -s "$O/x10-$f-$k.json" ] && continue
    n=$(python3 -I - "$F/$f.bps" $TIMES <<'E'
import re, sys
print(round(int(re.search(r'"slots":(\d+)', open(sys.argv[1], "rb").read(8000).decode("latin-1"))[1]) * 7460748330 / 12135782574 / 6 * float(sys.argv[2])))
E
    ) || stop "the size of $f" "$F/$f.bps"
    "$BIN/blueprint" respond --strategy "$F/$f.bps" --tables "$W/tables/${f%-*}" --out "$H/answer.bps" --seat "$k" --iterations "$n" --linear "$((n / 30)),$((n / 2))" --threads $T --seed $SEED --value-hands $VALUE --value-seed $SEED > "$H/br6.part" 2> "$H/one" \
      && [ -s "$H/br6.part" ] && mv "$H/br6.part" "$O/x10-$f-$k.json" && rm -f "$H/answer.bps" && log "seat $k against $f done, $n rounds" || stop "seat $k against $f" "$H/one"
  done; save "seat $k against both files, unread"
done
log "set $SET, ten times the rounds: finished"; save "ALL SIX SEATS WHOLE, unread"
[ -n "${TINY:-}" ] || [ ! -d "$W/holes-$SET" ] || SET=$SET exec bash "$D/long_holes.sh"
