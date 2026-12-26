#!/bin/bash
# DECIDE.md, "Which reading of foreign bets decides what": the finished files of the two tests again, on the same cards, with other readings. No training. $0, 4 cores.
#   M=3 bash readings.sh long      after six_long.sh has said "finished", in the same checkout: six-nearest everywhere, then six-tiny and wide-tiny (about 45 minutes)
#   M=2 bash readings.sh quick     after six.sh has said "finished": six-nearest everywhere (about 25 minutes)
# It writes new files only, beside the test's own rows, and pushes them to the same branch. What is there already isn't played again.
# NOPUSH=1 keeps the lines here. TINY=1 is a trial. LAB, W and BIN as in the two scripts.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../.." && pwd); HOW=${1:-}; M=${M:?}; T=4; PLAIN="never-all-in+near-all-in"
case $HOW in
  long) LAB=${LAB:-$HOME/next-tree-lab}; L="$LAB/longer"; W="$L/six"; F="$W/files"; O="$W/out"; K="$L/k36"; BIN=${BIN:-$W/target/release}; X="$LAB/files"; S60="$LAB/tables/k60s"; STEPS="$W/steps.txt"
    B="plcp:$LAB/b/B-small.plcp?tables=$LAB/b/buckets-200"; s=$((1318801 + 8 * (M - 1))); C1=$((s + 2)) C2=$((s + 3)) C3=$((s + 4)) C4=$((s + 5)); FIRST="--first 60000"; FOLK=$FIRST
    ROWS="$D/lines/long-$M"; BRANCH=claude/next-tree-lines-$M; DONE="$O/wide-t-six.csv"; SIX="$F/six-160.bps"; DEALS=4000000 ODD=1000000 SESSIONS=30000 FCPA=100000 WIDE=6000;;
  quick) W=${W:-$HOME/shared-tree-lab}; F="$W/files-$M"; O="$W/out-$M"; K="$W/tables/k60"; BIN=${BIN:-${CARGO_TARGET_DIR:-$ROOT/engine/target}/release}; X="$F"; S60="$W/tables/k60s"; STEPS="$W/six-steps-$M.txt"
    B="plcp:$W/b/B-small.plcp?tables=$W/b/buckets-200"; s=$((1319041 + 12 * (M - 1))); C1=$((s + 6)) C2=$((s + 7)) C3=$((s + 8)) C4=$((s + 9)); FIRST=""; FOLK="--first 1000"
    ROWS="$D/lines/$M"; BRANCH=claude/shared-tree-lines-$M; DONE="$O/wide-t-five.csv"; SIX="$F/six-1.bps"; DEALS=1000000 ODD=500000 SESSIONS=10000 FCPA=50000 WIDE=3000;;
  *) echo "long or quick"; exit 1;;
esac
if [ "$M" = 0 ]; then      # a trial: practice seeds, and nothing is pushed
  [ -n "${TINY:-}" ] || { echo "M=0 is a trial: TINY=1"; exit 1; }
  NOPUSH=1; [ $HOW = long ] && s=1318833 || s=1319111; k=$([ $HOW = long ] && echo 2 || echo 6); C1=$((s + k)) C2=$((s + k + 1)) C3=$((s + k + 2)) C4=$((s + k + 3))
elif [[ ! $M =~ ^[1-4]$ ]] || [ $HOW$M = long1 ]; then echo "M is 2 to 4 for long, 1 to 4 for quick (0 with TINY=1 is a trial)"; exit 1; fi
FEW=3000 TRY=100000 SOME=1500; [ -z "${TINY:-}" ] || DEALS=4000 ODD=2000 SESSIONS=20 FCPA=200 WIDE=20 FEW=10 TRY=3000 SOME=20
[ -z "${TINY:-}" ] || [ $HOW = quick ] || DEALS=6000 ODD=3000 SESSIONS=80      # as many as six_long.sh's trial
N="$W/readings"; mkdir -p "$N"
log() { echo "$(date -u +%FT%TZ) readings: $*" | tee -a "$STEPS"; }
save() {
  [ -n "${NOPUSH:-}" ] && return
  mkdir -p "$ROWS"; if [ $HOW = long ]; then cp "$STEPS" "$ROWS/steps.txt"; else cp "$STEPS" "$ROWS/six-steps.txt"; fi
  tar cJf "$ROWS/out.tar.xz" -C "$W" --exclude='*.part' "$(basename "$O")"
  (cd "$ROOT" && git add "$ROWS" && { git diff --cached --quiet || git commit -qm "The shared tree, $HOW, machine $M: readings, $1" -m "Co-Authored-By: Claude <noreply@anthropic.com>"; } && git push -q origin "HEAD:$BRANCH") 2>> "$W/push.log" || log "push failed, the lines are kept"
}
stop() { log "$1 FAILED: $(tail -c 300 "$2" 2>/dev/null)"; save "$1 failed"; exit 1; }
no() { echo "$1"; exit 1; }
{ [ -s "$DONE" ] && grep -q "machine $M finished" "$STEPS"; } || [ -n "${TINY:-}" ] || no "the test itself isn't finished: $DONE, and 'machine $M finished' in $STEPS"
for f in "$SIX" "$X/lean-1.bps" "$X/third-1.bps" "$K/done" "$BIN/search" "$BIN/examples/arms"; do [ -s "$f" ] || no "missing: $f"; done
runs=$(pgrep -af '^([^ ]*/)?bash ([^ ]*/)?(run|six|six_long|five_long|longer|second_lab|learners)\.sh|^[^ ]*/(examples/(practise|arms|hands_lab|moves)|release/search|bin/search) ' | head -2 | cut -c1-150)
[ -z "$runs" ] || [ -n "${TINY:-}" ] || no "something else of a lab still runs here: $runs"
ours() { echo "blueprint:$1?tables=$2&read=$PLAIN${3:-}&map=1"; }     # file, card tables, more rules
LEAN=$(ours "$X/lean-1.bps" "$S60"); THIRD=$(ours "$X/third-1.bps" "$S60")
tables() { # programs, folder, group, the arm (name=agent), all or some of the tables, deals, resized, sessions
  local j="$N/jobs" w who at; : > "$j"; mkdir -p "$2"
  [ "$5" = some ] || for w in b third lean; do case $w in b) who=$B;; third) who=$THIRD;; lean) who=$LEAN;; esac
    for at in five in; do echo "$2/$at-$w-$3.jsonl --at $at --who $who --deals $6 --seed $C1 --threads $T" >> "$j"; done; done
  echo "$2/five-odd-$3.jsonl --at five --who odd:$LEAN --deals $7 --seed $C1 --threads $T" >> "$j"
  echo "$2/folk-$3.jsonl --at folk --players 1317844 $FOLK --sessions $8 --seed $C2 --threads $T" >> "$j"
  for w in formula amateur learned; do echo "$2/$w-$3.jsonl --at $w --players 1316659 $FIRST --sessions $8 --seed $C2 --threads $T" >> "$j"; done
  "$1/examples/arms" --arms "$4" --jobs "$j" 2> "$N/arms.err" | while read -r w; do log "${w##*/}"; done
  [ "${PIPESTATUS[0]}" = 0 ] || stop "tables $3" "$N/arms.err"
}
attack() { # programs, where to, the file attacked, settings, deals
  [ -s "$2" ] && return
  "$1/search" lbr6 --against "$3" --play "$LEAN" --settings "$4" --deals "$5" --seed "$([ "$4" = fcpa6 ] && echo $C3 || echo $C4)" --players 6 --threads $T --out "$N/report.json" --deal-rows "$N/rows.csv" > "$N/one" 2>&1 && mv "$N/rows.csv" "$2" && log "$(basename "$2") done" || stop "$4" "$N/one"
}

# 1. Always the nearer size: everything that `six` itself played.
if [ $HOW = long ]; then G=final-six-nearest A=160; else G=nearest A=six-nearest; fi
[ -s "$O/learned-$G.jsonl" ] || { tables "$BIN" "$O" $G "$A=$(ours "$SIX" "$K" +nearest)" all $DEALS $ODD $SESSIONS; save "six-nearest played"; }
attack "$BIN" "$O/fcpa6-six-nearest.csv" "$(ours "$SIX" "$K" +nearest)" fcpa6 $FCPA; attack "$BIN" "$O/wide-t-six-nearest.csv" "$(ours "$SIX" "$K" +nearest)" wide-t $WIDE; save "six-nearest, all of it"

# 2. The free rule for tiny bets, in the long test only: it isn't in the lab's engine, so it is built from a patch (branch claude/people-kind-1, 12ea6b3ba).
if [ $HOW = long ]; then
  NEW="$N/target/release"
  if [ ! -s "$N/built" ]; then
    log "build the rule for tiny bets"; rm -rf "${N:?}/src"; mkdir -p "$N/src"
    { cp -r "$W/src/." "$N/src/" && (cd "$N/src" && patch -N -p1 < "$D/tiny_check.patch" && cd engine && export CARGO_TARGET_DIR="$N/target" && cargo build --release -p search --bin search && cargo build --release -p folk --example arms); } > "$N/build.txt" 2>&1 || stop "the build" "$N/build.txt"
    date -u > "$N/built"
  fi
  if [ ! -s "$N/check.txt" ]; then      # with the plain reading the new programs must play the test's own hands, digit for digit
    tables "$NEW" "$N/check" final-six "160=$(ours "$SIX" "$K")" all $TRY $TRY $SOME
    python3 -I "$D/six_check.py" "$N/check" "$O" > "$N/check.part" 2>&1 || [ -n "${TINY:-}" ] || stop "the new programs play other hands" "$N/check.part"
    mv "$N/check.part" "$N/check.txt"; log "$(tail -1 "$N/check.txt")"
  fi
  for x in six wide; do file=$([ $x = six ] && echo "$SIX" || echo "$L/files/wide-160.bps")
    [ -s "$O/learned-final-$x-tiny.jsonl" ] || tables "$NEW" "$O" "final-$x-tiny" "160=$(ours "$file" "$K" +tiny-check)" some 0 $ODD $SESSIONS
    attack "$NEW" "$O/wide-t-$x-tiny.csv" "$(ours "$file" "$K" +tiny-check)" wide-t $FEW; save "$x-tiny"
  done
fi
log "machine $M finished, $HOW"; save "the end"
