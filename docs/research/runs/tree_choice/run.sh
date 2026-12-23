#!/bin/bash
# Step 4.2 of the audit's plan: choose the tree. One machine's part: one training of each tree, then the same tests on the same
# deals. PLAN.md has the rule. $0, about 4 hours on 4 cores with nothing else running.
#   RES=folder/in/the/repo BRANCH=branch bash X/docs/research/runs/tree_choice/run.sh X REM K10 OUT I
# X: a checkout with this folder. REM: a checkout of claude/limp-review-remedies, whose engine knows the repaired menus (it is
# built, and gets two programs of the audit copied in; don't commit them). K10: card tables with 10 groups. I: 1 to 4.
# A step whose result is there is skipped, so the same command goes on after an interruption. With RES set, the small results are
# copied there, committed and pushed to BRANCH after every step.
set -uo pipefail
X=$1; REM=$2; K=$3; OUT=$4; I=$5; T=${THREADS:-4}; W=${WALL:-800,2400}; WX=${WALL_STRANGER:-900}; LAST=${W##*,}; FIRST=${W%%,*}
HERE=$X/docs/research/runs/tree_choice; AUDIT=docs/research/runs/audit_2026_12_23/programs; POPS=$X/$AUDIT/pops; R="read=never-all-in+near-all-in"
BIN=$REM/engine/target/release; V=$BIN/examples/vec_lab; X24=$REM/$AUDIT/x24/target/release/x24; KB=$OUT/kb
DEALS=${DEALS:-4000000}; HANDS=${HANDS:-400000}; FC=${FC:-100000}; WT=${WT:-6000}; B=1317000
mkdir -p "$OUT/r"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$OUT/r/steps.txt"; }
push() { [ -n "${RES:-}" ] || return 0; mkdir -p "$RES"; cp "$OUT"/r/* "$RES/" 2>/dev/null; git add "$RES"; git commit -qm "Tree choice, machine $I: $1" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>" && git push -q origin "HEAD:${BRANCH:?}" 2>> "$OUT/push.log"; }
step() { # name, result file, command: the command writes to stdout
  local n=$1 f=$OUT/r/$2; shift 2; [ -s "$f" ] && return 0; log "$n"
  if "$@" > "$f.part" 2> "$OUT/$(basename "$f").err"; then mv "$f.part" "$f"; push "$n"; else log "$n FAILED: $(tail -c 200 "$OUT/$(basename "$f").err")"; rm -f "$f.part"; return 1; fi
}
build() {
  mkdir -p "$REM/engine/crates/blueprint/examples" "$REM/$AUDIT"; cp "$X/$AUDIT/vec/vec_lab.rs" "$REM/engine/crates/blueprint/examples/"; cp -r "$X/$AUDIT/x24" "$REM/$AUDIT/"
  (cd "$REM/engine" && cargo build --release -p blueprint -p lbr6 -p abstraction --bins && cargo build --release -p blueprint --example vec_lab) >&2 && (cd "$REM/$AUDIT/x24" && cargo build --release) >&2 && echo built
}
train() { # name of the file, tree, card tables, their rows, wall, seed
  sed "s#\$K10#$3#" "$X/$AUDIT/x21/specs/$2.json" > "$OUT/$1.json"
  "$V" train --spec "$OUT/$1.json" --rows "$4" --out "$OUT" --wall "$5" --threads "$T" --linear 20000,800000 --seed "$6" --name "$1"; }
kb() { "$BIN/abstraction-build" build --buckets 10 --seed $((B+30+I)) --river-feature equity --turn-histogram equity --out "$KB"; }
match() { "$BIN/blueprint" table-match --strategies "$1?$R,$2?$R" --deals "$3" --seed $((B+60+I)) --threads "$T" --aivat off --map on; }
pair() { "$X24" --pair yes --bp "$1" --opp "$2" --tables "$K" --hands "$HANDS" --seed $((B+70+I)) --threads "$T"; }
versus() { "$X24" --versus yes --bots "$POPS/$1" --bp "$OUT/MW-$LAST.bps,$OUT/MWI-$LAST.bps,$OUT/S-$LAST.bps" --tables "$K" --hands "$HANDS" --seed $((B+70+I)) --threads "$T" "${@:2}"; }
attack() { # settings, tree, deals, seed
  "$BIN/lbr6" --against "blueprint:$OUT/$2-$LAST.bps?$R" --settings "$1" "${@:5}" --deals "$3" --seed "$4" --players 6 --threads "$T" --tables "$K" --by-line on --out "$OUT/$1-$2.json" --deal-rows "$OUT/$1-$2.csv" --line-rows "$OUT/$1-$2.lines.csv" >&2 && cat "$OUT/$1-$2.json"; }

step "build" build.txt build || exit 2
for t in S:1 MW:11 MWI:21; do n=${t%:*}; step "train $n, $W s" "train-$n.jsonl" train "$n" "$n" "$K" "$OUT/rows.bin" "$W" $((B+${t#*:}-1+I)) || exit 2; done
step "card tables of the strangers" kb.txt kb || exit 2
for t in Sb:S:40 Mb:M:50; do IFS=: read -r n tree s <<< "$t"; step "train the stranger $n, $WX s" "train-$n.jsonl" train "$n" "$tree" "$KB" "$OUT/rowsb.bin" "$WX" $((B+s+I)) || exit 2; done
for x in Sb Mb; do for t in S MW MWI; do
  step "one $t among five $x" "m-$t-among-$x-$LAST.json" match "$OUT/$x-$WX.bps" "$OUT/$t-$LAST.bps" "$DEALS"
  step "one $t among five $x, early files" "m-$t-among-$x-$FIRST.json" match "$OUT/$x-$WX.bps" "$OUT/$t-$FIRST.bps" $((DEALS/4))
done; done
for t in MW MWI; do
  step "one $t among five S (relatives)" "m-$t-among-S-$LAST.json" match "$OUT/S-$LAST.bps" "$OUT/$t-$LAST.bps" $((DEALS/4))
  step "one S among five $t (relatives)" "m-S-among-$t-$LAST.json" match "$OUT/$t-$LAST.bps" "$OUT/S-$LAST.bps" $((DEALS/4))
done
for p in "MW S" "MWI S" "MWI MW"; do set -- $p; step "weaker tables, $1 and $2" "weak-$1-$2.jsonl" pair "$OUT/$1-$LAST.bps" "$OUT/$2-$LAST.bps"; done
for p in small big; do step "learned types, $p stakes" "types-$p.jsonl" versus "$p-odd.bin"; step "single real players, $p stakes" "doubles-$p.jsonl" versus "$p-odd.bin" --doubles-file "$POPS/doubles-$p-odd2.bin"; done
for t in S MW MWI; do step "fcpa6 against $t" "fcpa6-$t.json" attack fcpa6 "$t" "$FC" $((B+80+I)) --play "blueprint:$OUT/S-$LAST.bps?$R"; done
for t in S MW MWI; do step "wide-T against $t" "wide-t-$t.json" attack wide-t "$t" "$WT" $((B+90+I)); done
for a in fcpa6 wide-t; do for p in "MW S" "MWI S" "MWI MW"; do set -- $p; step "$a, $1 minus $2" "$a-$1-$2.pair.json" python3 -I "$X/$AUDIT/x22/paired.py" "$OUT/$a-$1.csv" "$OUT/$a-$2.csv" "$a wins, $1 minus $2"; done; done
step "summary" "summary.json" python3 -I "$HERE/read.py" one "$OUT/r" "$LAST" "$FIRST"
log "all done"; push "all done"
