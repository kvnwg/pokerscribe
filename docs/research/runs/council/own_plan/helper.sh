#!/bin/bash
# The hands of README.md on a free machine: $0, 4 cores, 15 GB of memory. The one command stands on README.md; the same command goes on after a stop. PART:
#   formula, amateur, learned, folk    the weak tables: today's council, the fifth plan and the new gate for raises, both at three prices, on the same cards      needs nothing more
#   strong                             the same among five copies of big-tree and among five of the outside bot                                needs the outside bot's small file
#   trick                              what an attacker who has read everything wins from five open councils of each kind, and what paying costs
#   live                               the attacker who plans a session at five live councils; explains, decides nothing
# FROM and TO: a share of a table's sessions (0 to SESSIONS), or of the attackers' 16 slots, to share one part between machines.
# SEED: other cards for a dry run, never for what counts.
# It builds in the checkout it stands in and writes in ~/own-plan-3-files. While another count of hands runs on this machine, it waits (NOWAIT=1: it doesn't).
# The rows are packed UNREAD into docs/research/runs/council/own_plan/rows/ of the checkout where the command was given: commit that folder.
set -uo pipefail
PART=${PART:?formula, amateur, learned, folk, strong, trick or live}; HOME_REPO=$(git rev-parse --show-toplevel) || exit 1
HERE=$(cd "$(dirname "$0")" && pwd); C=$(cd "$HERE/.." && pwd); ROOT=$(cd "$HERE/../../../../.." && pwd); S=${S:-$HOME/search-road}; L=${L:-$HOME/own-plan-3-files}; T=${T:-4}; mkdir -p "$L"
SESSIONS=${SESSIONS:-400} STRONG=${STRONG:-400} EACH=${EACH:-40} HANDS=${HANDS:-300} FIRST=${FIRST:-2000}
UNTIL=${UNTIL:-2027-01-01T00:00:00Z}            # no new piece after this
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$L/steps.txt"; }
case $PART in formula|amateur|learned|folk|copies|strong|trick|live) ;; *) echo "PART: formula, amateur, learned, folk, strong, trick or live"; exit 1;; esac
NAME=$PART${FROM:+-from-$FROM}

BIG_FILE=${BIG_FILE:-$HOME/bots/big-tree/strategy.bps}
[ -s "$BIG_FILE" ] || { echo "the bot's file isn't at $BIG_FILE: ask the manager"; exit 1; }
[ -n "${ANYFILE:-}" ] || [ "$(sha256sum "$BIG_FILE" | cut -c1-8)" = 05a2ae68 ] || { echo "$BIG_FILE is another file"; exit 1; }
[ -n "${ANYFILE:-}" ] || { [ "$(git -C "$ROOT" rev-parse HEAD:engine)" = "$(cat "$HERE/engine.txt")" ] && git -C "$ROOT" diff --quiet HEAD -- engine; } || { echo "the engine in $ROOT isn't the one of the plan (engine.txt)"; exit 1; }
while [ -z "${NOWAIT:-}" ] && pgrep -f "runs/[a-z_/]*(helper|match|files|run)\.sh|examples/(forks|truth|hands_lab|council_river|room|strike|planner) " | grep -vx "$$" | grep -vx "$PPID" > "$L/others.txt"; do
  [ -n "${told:-}" ] || log "another count of hands runs here (process $(tr '\n' ' ' < "$L/others.txt")): waiting"; told=1; sleep 20
done

X=${X:-$ROOT/engine/target/release/examples}
[ -n "${NOBUILD:-}" ] || { log "building"; (cd "$ROOT/engine" && cargo build --release -p council --example room --example warm --example strike --example planner) || exit 1; }
K=${K:-$S/k200}; [ -s "$K/flop.abs" ] || { K=$L/k200; [ -s "$K/flop.abs" ] || { log "the 200 card groups, 10 minutes"; (cd "$ROOT/engine" && cargo build --release -p abstraction) && "$ROOT/engine/target/release/abstraction-build" build --out "$K.new" --buckets 200 --threads "$T" && mv "$K.new" "$K"; } || exit 1; }
[ -n "${ANYFILE:-}" ] || (cd "$K" && printf '%s  %s\n' 668e7275c81d5442709820a39a7e9e7d33aab84f4abab1c52d37e99e06ab29cc flop.abs 5fca9a892093d47fd4259a2c93bf0d344064f032872753f4cb924900d220254e turn.abs 2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325 river.abs | sha256sum -c --quiet) || { echo "$K: other card groups"; exit 1; }
if [ "$PART" = strong ]; then
  BF=$S/B; [ -s "$BF/B-small.plcp" ] || { BF=$L/B; log "the outside bot's small file, about an hour"; bash "$ROOT/docs/research/runs/outside_bot/small/get.sh" "$BF" "$T" || exit 1; }
fi
FILE="$BIG_FILE?tables=$K&read=never-all-in+near-all-in&map=1"
V0='salt=1&home=seat&pays=0.06&credit=7.5'; OWN="$V0&plans=file-before" GATE="$V0&raises=average"      # the fifth plan, and the new gate for raises
arms() { local k=${1:+&kinds=$1} x a; a=$V0$k; for x in "$OWN" "$GATE"; do a="$a,$x$k,${x/0.06/0.09}$k,${x/0.06/0.13}$k"; done; echo "$a"; }

play() { # table, first session, how many, file; SEED for practice
  case $1 in
    formula) k=TDR seed=1319681 players=1316671;; amateur) k=GTD seed=1319682 players=1316671;; learned) k=GR seed=1319683 players=1316671;;   # the kinds of model that a table is made from sit out
    folk)    k= seed=1319684 players=1317849;;
    copies)  k= seed=1319685 players=0; five=$FILE;; outside) k= seed=1319686 players=0; five="plcp:$BF/B-small.plcp?tables=$BF/buckets-200";;
  esac
  case $1 in copies|outside) more=(--table files --five "$five");; *) more=(--table "$1" --tables "$players");; esac
  "$X/room" --file "$FILE" --arms "$(arms "$k")" "${more[@]}" --seed "${SEED:-$seed}" --first "$2" --sessions "$3" --hands "$HANDS" --price 60 --threads "$T" --moves "$4.moves" --out "$4.new" > "$4.log" 2>&1 && mv "$4.new" "$4"
}

to=$L/rows/$NAME; mkdir -p "$to"
case $PART in
trick)
  # Somebody acts weak among five councils until they open; then what two attackers win from five councils with those notes, and from five plain files on the same deals.
  cd "$to" || exit 1; mkdir -p strikes payers
  [ -s notes.txt ] || { "$X/warm" --file "$FILE" --council "$V0" --weak small:1 --tables 1316627 --seed "${SEED:-1319688}" --sessions 40 --hands 5,10,20,40 --write 40 --odds odds.txt --threads "$T" --out notes.part > warm.log 2>&1 && mv notes.part notes.txt && log "acted weak"; } || { log "acting weak FAILED: $(tail -c 300 warm.log)"; exit 1; }
  python3 "$C/room_safety/read.py" choose odds.txt 16 > slots.txt
  strike() { "$X/strike" --file "$FILE" --council "$2" "${@:4}" --settings trap6,fcpa6 --seed "${SEED:-1319689}" --deals "${DEALS:-300}" --first "$3" --count 1 --threads "$T" --to "strikes/$1" >> strikes.log 2>&1 && log "slot $3, $1" || { log "slot $3, $1 FAILED: $(tail -c 300 strikes.log)"; exit 1; }; }
  for slot in $(seq ${FROM:-0} $((${TO:-${SLOTS:-16}} - 1))); do
    strike plain plain "$slot"; strike today "$V0" "$slot" --notes notes.txt --slots slots.txt; strike own "$OWN" "$slot" --notes notes.txt --slots slots.txt; strike gate "$GATE" "$slot" --notes notes.txt --slots slots.txt
  done
  # The ways of paying: by whoever has slot 0.
  [ "${FROM:-0}" = 0 ] && for ((n = 0; n < ${PAYERS:-400}; n += 100)); do [ -s "payers/$n/books_trap6_1.csv" ] && continue; rm -rf "payers/$n.new"; mkdir -p "payers/$n.new"
    "$X/planner" --file "$FILE" --books 0 --who trap6,books:trap6:0.5,books:trap6:1 --seed "${SEED:-1319690}" --first "$n" --sessions $((${PAYERS:-400} < 100 ? ${PAYERS:-400} : 100)) --hands "$HANDS" --threads "$T" --to "payers/$n.new" > payers.log 2>&1 && mv "payers/$n.new" "payers/$n" && log "ways of paying, sessions from $n" || { log "ways of paying FAILED: $(tail -c 300 payers.log)"; exit 1; }
  done;;
live)
  cd "$to" || exit 1
  for ((n = ${FROM:-0}; n < ${TO:-40}; n += ${LIVE:-8})); do for who in "today $V0" "own $OWN" "gate $GATE"; do d=${who%% *}/$n; [ -d "$d" ] && continue; rm -rf "$d.new"; mkdir -p "$d.new"
    "$X/planner" --file "$FILE" --council "${who#* }" --who plans:trap6:0 --seed "${SEED:-1319691}" --first "$n" --sessions "${LIVE:-8}" --hands "$HANDS" --threads "$T" --to "$d.new" > live.log 2>&1 && mv "$d.new" "$d" && log "live, ${who%% *}, sessions from $n" || { log "live FAILED: $(tail -c 300 live.log)"; exit 1; }
  done; done;;
*)
  tables=$PART; end=$SESSIONS; [ "$PART" = strong ] && { tables="copies outside"; end=$STRONG; }
  for t in $tables; do p=$L/practice-$t.csv
    [ -s "$p" ] || { log "practice at $t, never counted"; SEED=1319710 play "$t" 2900 2 "$p" || { log "the practice FAILED: $(tail -c 300 "$p.log")"; exit 1; }; }
    python3 "$HERE/read.py" practice "$p" "$HERE/known/$t.csv" | tee -a "$L/steps.txt"; [ "${PIPESTATUS[0]}" = 0 ] || exit 1
  done
  pieces=(); for ((n = ${FROM:-0}; n < ${TO:-$end}; n += EACH)); do for t in $tables; do pieces+=("$t:$n"); done; done; left=${#pieces[@]}
  for piece in "${pieces[@]}"; do IFS=: read -r t n <<< "$piece"; left=$((left - 1)); f=$to/$t-$(printf %04d "$n").csv; many=$((${TO:-$end} - n < EACH ? ${TO:-$end} - n : EACH))
    [ -s "$f" ] && continue
    [ "$(date -u +%FT%TZ)" \> "$UNTIL" ] && { log "stopped by the clock before $piece"; break; }
    from=$(date +%s); play "$t" $((FIRST + n)) "$many" "$f" || { log "$piece FAILED: $(tail -c 300 "$f.log")"; exit 1; }
    took=$(($(date +%s) - from)); log "$piece took $took s; $left pieces to go, about $((left * took / 60)) minutes"
  done;;
esac
out=$HOME_REPO/docs/research/runs/council/own_plan/rows/$NAME; mkdir -p "$out"
tar cJf "$out/rows.tar.xz" -C "$to" --exclude='*.new' --exclude=notes.txt . && cp "$L/steps.txt" "$out/steps.txt"
log "PART $NAME DONE, unread: commit $out"
