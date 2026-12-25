#!/bin/bash
# Does training past 3 rounds a situation still pay against strangers? README.md has the rule. $0, one 4-core machine, nothing else running.
#   W=/a/folder/outside/the/repo bash run.sh all        (a step whose result is there is skipped, so the same command goes on)
#   SMOKE=1 W=... bash run.sh all                       the whole chain, tiny, on seeds that are never read
set -uo pipefail
W=${W:?}; HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$HERE/../../../.." && pwd); BIN=$REPO/engine/target/release
AUDIT=$REPO/docs/research/runs/audit_2026_12_23/programs; POPS=$AUDIT/pops; X24=$W/x24t/release/x24
R='read=never-all-in+near-all-in'
if [ -n "${SMOKE:-}" ]; then STAGES=(400000 800000 1600000 4000000); EVERY=1700; STRANGER=60000; DEALS=4000; PARTS=4; HANDS=4000; S=(x 1316918 1316919 1316920 1316921 1316918 1316919 1316920 1316921)
else STAGES=(113200000 226400000 452800000 1132000000); EVERY=483750; STRANGER=10000000; DEALS=500000; PARTS=16; HANDS=800000
  #    main training, second training, two card tables, two strangers' trainings, matches, weaker tables
  S=(x 1316923 1316924 1316925 1316926 1316927 1316928 1316929 1316930); fi
O=$W/out; mkdir -p "$O"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$O/steps.txt"; }
step() { # name, result file, command (its stdout is the result)
  local n=$1 f=$O/$2; shift 2; [ -s "$f" ] && return 0; log "$n"
  if "$@" > "$f.part" 2> "$f.err"; then mv "$f.part" "$f"; rm -f "$f.err"; else log "$n FAILED: $(tail -c 300 "$f.err")"; return 1; fi; }
build() { (cd "$REPO/engine" && RUSTFLAGS="-C target-cpu=native" cargo build --release -p blueprint -p abstraction --bins) >&2 &&
  (cd "$AUDIT/x24" && RUSTFLAGS="-C target-cpu=native" cargo build --release --target-dir "$W/x24t") >&2 && git -C "$REPO" rev-parse HEAD; }
cards() { "$BIN/abstraction-build" build --out "$W/$1" --buckets 10 --threads 4 "${@:2}"; }
# today's trainer, R4's settings, without pruning (README.md): the discounts end at 1.7% of the LAST file
train() { # folder, seed, stages wanted
  local d=$W/$1 last=${STAGES[$(($3-1))]} snaps; snaps=$(IFS=,; echo "${STAGES[*]:0:$(($3-1))}"); mkdir -p "$d"
  echo "{\"players\":6,\"stack_bb\":100,\"menu\":\"six-lean\",\"abstraction\":\"$W/k10\",\"training\":{\"seed\":$2,\"threads\":4,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"linear\":[$EVERY,$((EVERY*40))],\"dense\":{}}}" > "$d.json"
  "$BIN/blueprint" train --spec "$d.json" --dir "$d" --until "$last" --snapshots "$snaps" --every-minutes 60 --report-minutes 30; }
# the strangers: other card groups, the new trainer (every hand), one fixed length
stranger() { local d=$W/$1; mkdir -p "$d"
  echo "{\"players\":6,\"stack_bb\":100,\"menu\":\"six-lean\",$3\"abstraction\":\"$W/$2\",\"training\":{\"seed\":$4,\"threads\":4,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"linear\":[20000,800000],\"dense\":{},\"every_hand\":true}}" > "$d.json"
  "$BIN/blueprint" train --spec "$d.json" --dir "$d" --until "$STRANGER" && rm -f "$d/checkpoint.ckpt"; }
bps() { ls "$W/$1/strategy-$2.bps"; }
part() { # five of A, one of B, first deal
  "$BIN/blueprint" table-match --strategies "$1?$R,$2?$R" --map on --aivat off --shared-randomness on --deals "$DEALS" --first-deal "$3" --seed "${S[7]}" --threads 1; }
matches() { # folder, stages: every file, both strangers, both seatings, the same deals, in parts, four at a time
  local i=0 k n f x b
  for k in $(seq 0 $((PARTS-1))); do for n in $(seq 1 "$2"); do f=$(bps "$1" "${STAGES[$((n-1))]}"); for x in A B; do
    b=$k; [ $x = B ] && b=$((k+PARTS))
    for s in one five; do
      if [ $s = one ]; then a1=$(bps "s$x" "$STRANGER"); a2=$f; else a1=$f; a2=$(bps "s$x" "$STRANGER"); fi
      ( step "match $1 $n $x $s $k" "m-$1-$n-$x-$s-$k.json" part "$a1" "$a2" $((b*DEALS)) ) &
      i=$((i+1)); [ $((i%4)) = 0 ] && wait
    done; done; done; done; wait; }
weak() { local a=$W/main/strategy-${STAGES[$1]}.bps b=$W/main/strategy-${STAGES[$2]}.bps
  "$X24" --pair yes --bp "$a" --opp "$b" --tables "$W/k10" --hands "$HANDS" --seed "${S[8]}" --threads 4; }
people() { local f="" n; for n in 3 2 1 0; do f+=,$W/main/strategy-${STAGES[$n]}.bps; done
  "$X24" --versus yes --bots "$POPS/$1-odd.bin" --bp "${f:1}" --tables "$W/k10" --hands "$HANDS" --seed "${S[8]}" --threads 4 "${@:2}"; }

step "build" build.txt build || exit 2
step "our card groups" k10.txt cards k10 || exit 2
step "the training" train-main.jsonl train main "${S[1]}" 4 || exit 2
step "card groups of stranger A" ka.txt cards ka --seed "${S[3]}" --river-feature equity --turn-histogram equity || exit 2
step "card groups of stranger B" kb.txt cards kb --seed "${S[4]}" --river-feature equity --turn-histogram equity || exit 2
step "stranger A, today's tree" train-sA.jsonl stranger sA ka "" "${S[5]}" || exit 2
step "stranger B, limps" train-sB.jsonl stranger sB kb '"limp":"merged",' "${S[6]}" || exit 2
matches main 4
step "THE ANSWER" reading.txt python3 -I "$HERE/read.py" "$O" "$PARTS"
for p in "1 0" "2 1" "3 2" "3 1"; do set -- $p; step "weaker tables, file $(($1+1)) and $(($2+1))" "weak-$(($1+1))-$(($2+1)).jsonl" weak "$1" "$2"; done
for p in small big; do step "learned types, $p" "types-$p.jsonl" people "$p"; step "copies of single people, $p" "doubles-$p.jsonl" people "$p" --doubles-file "$POPS/doubles-$p-odd2.bin"; done
step "a second training, to 3 rounds" train-second.jsonl train second "${S[2]}" 2 && matches second 2
step "everything read" reading-all.txt python3 -I "$HERE/read.py" "$O" "$PARTS"
log "all done"
