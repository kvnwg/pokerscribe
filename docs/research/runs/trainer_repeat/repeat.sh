#!/bin/bash
# The repeat of the fast trainer's speed test. PLAN.md has the reading. $0, about 3 hours on 4 cores with nothing else running.
#   RES=folder/in/the/repo BRANCH=branch bash X/docs/research/runs/trainer_repeat/repeat.sh X ENGINE K10 OUT OLD_256M.bps OLD_512M.bps
# X: a checkout with this folder. ENGINE: the engine/ folder of a checkout of main (built here; one program of the audit is copied
# into its examples, don't commit it). K10: the card tables the old files were trained with. A step whose result is there is skipped.
set -uo pipefail
X=$1; E=$2; K=$3; OUT=$4; P256=$5; P512=$6; T=${THREADS:-4}; W=${WALL:-300,820,1800,3600}; MID=${MID:-820}
VEC=$X/docs/research/runs/audit_2026_12_23/programs/vec; HERE=$X/docs/research/runs/trainer_repeat; R="read=never-all-in+near-all-in"
BIN=$E/target/release; V=$BIN/examples/vec_lab; DEALS=${DEALS:-200000}; BIG=${BIG:-800000}; FC=${FC:-100000}; WT=${WT:-6000}; mkdir -p "$OUT/r"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/r/steps.txt"; }
push() { [ -n "${RES:-}" ] || return 0; mkdir -p "$RES"; cp "$OUT"/r/* "$RES/" 2>/dev/null; git add "$RES"; git commit -qm "Trainer repeat: $1" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>" && git push -q origin "HEAD:${BRANCH:?}" 2>> "$OUT/push.log"; }
step() { local n=$1 f=$OUT/r/$2; shift 2; [ -s "$f" ] && return 0; log "$n"
  if "$@" > "$f.part" 2> "$OUT/$(basename "$f").err"; then mv "$f.part" "$f"; push "$n"; else log "$n FAILED: $(tail -c 200 "$OUT/$(basename "$f").err")"; rm -f "$f.part"; return 1; fi; }
build() { cp "$VEC/vec_lab.rs" "$E/crates/blueprint/examples/" && (cd "$E" && cargo build --release -p blueprint -p lbr6 --bins && cargo build --release -p blueprint --example vec_lab) >&2 && echo built; }
train() { "$V" train --spec "$OUT/spec.json" --rows "$OUT/rows.bin" --out "$OUT" --wall "$W" --threads "$T" --linear 20000,800000 --seed "$1" --name "vec-s$1"; }
grid() { # four programs with one thread each, a quarter of the pairs each
  local pairs=() i; for v in "$OUT"/vec-s[23]-*.bps; do for p in "$P256" "$P512"; do pairs+=("$v:$p" "$p:$v"); done; done
  for i in 0 1 2 3; do local mine=""; for j in "${!pairs[@]}"; do [ $((j % 4)) = $i ] && mine="$mine${pairs[$j]},"; done
    "$V" eval --spec "$OUT/spec.json" --rows "$OUT/rows.bin" --pairs "${mine%,}" --deals "$DEALS" --seed 1317101 > "$OUT/grid-$i.jsonl" & done; wait
  [ "$(cat "$OUT"/grid-?.jsonl | grep -c '^{')" -ge "${#pairs[@]}" ] && cat "$OUT"/grid-?.jsonl; }
match() { "$BIN/blueprint" table-match --strategies "$1?$R,$2?$R" --deals "$BIG" --seed 1317102 --threads "$T" --aivat off --map on; }
attack() { "$BIN/lbr6" --against "blueprint:$2?$R" --settings "$1" "${@:5}" --deals "$3" --seed "$4" --players 6 --threads "$T" --tables "$K" --out "$OUT/$1-$N.json" --deal-rows "$OUT/$1-$N.csv" >&2 && cat "$OUT/$1-$N.json"; }
sed "s#K10_DIR#$K#" "$VEC/spec-k10.json" > "$OUT/spec.json"
step "build" build.txt build || exit 2
for s in 2 3; do step "train seed $s, $W s" "train-s$s.jsonl" train $s || exit 2; done
step "every pair, both ways" grid.jsonl grid
for s in 2 3; do v=$OUT/vec-s$s-$MID.bps; step "one new (seed $s) among five old" "one-new$s.json" match "$P512" "$v"; step "one old among five new (seed $s)" "one-old$s.json" match "$v" "$P512"; done
for a in "old $P512" "new2 $OUT/vec-s2-$MID.bps" "new3 $OUT/vec-s3-$MID.bps"; do set -- $a; N=$1; step "fcpa6 against $N" "fcpa6-$N.json" attack fcpa6 "$2" "$FC" 1317103 --play "blueprint:$P512?$R"; step "wide-T against $N" "wide-t-$N.json" attack wide-t "$2" "$WT" 1317104; done
for a in fcpa6 wide-t; do for n in new2 new3; do step "$a, $n minus old" "$a-$n.pair.json" python3 -I "$X/docs/research/runs/audit_2026_12_23/programs/x22/paired.py" "$OUT/$a-$n.csv" "$OUT/$a-old.csv" "$a wins, $n minus old"; done; done
log "all done"; push "all done"
