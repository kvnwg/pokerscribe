#!/bin/bash
# The late-training test of the vector trainer. README.md says what each step answers.
#   run.sh build ENGINE_DIR
#   run.sh smoke ENGINE_DIR K10_DIR OUT_DIR
#   run.sh train ENGINE_DIR K10_DIR OUT_DIR THREADS [SEED]
#   run.sh grid  ENGINE_DIR K10_DIR OUT_DIR PROD.bps [PROD.bps ...]
#   run.sh match ENGINE_DIR K10_DIR OUT_DIR THREADS DEALS PROD.bps [PROD.bps ...]
#   run.sh respond ENGINE_DIR K10_DIR OUT_DIR SECONDS FILE.bps [FILE.bps ...]
# ENGINE_DIR is the checkout's engine/ directory; nothing there is changed except that `build`
# copies vec_lab.rs into crates/blueprint/examples/ (delete it afterwards, don't commit it).
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
cmd=$1; engine=$(cd "$2" && pwd)
vec=${CARGO_TARGET_DIR:-$engine/target}/release/examples/vec_lab
blueprint=${CARGO_TARGET_DIR:-$engine/target}/release/blueprint
if [ "$cmd" = build ]; then
  cp "$here/vec_lab.rs" "$engine/crates/blueprint/examples/vec_lab.rs"
  cd "$engine"
  cargo build --release -p blueprint --bins --example vec_lab
  exit
fi
k10=$(cd "$3" && pwd); mkdir -p "$4"; out=$(cd "$4" && pwd)
spec=$out/spec.json
sed "s#K10_DIR#$k10#" "$here/spec-k10.json" > "$spec"
rows=$out/rows-k10.bin
case $cmd in
smoke)
  # 20 and 60 seconds on two threads, then the longer file against the shorter one.
  "$vec" train --spec "$spec" --rows "$rows" --out "$out" --wall 20,60 --threads 2 --linear 2000,40000 --name smoke
  "$vec" eval --spec "$spec" --rows "$rows" --pairs "$out/smoke-60.bps:$out/smoke-20.bps,$out/smoke-20.bps:$out/smoke-20.bps" --deals 40000
  "$blueprint" table-match --strategies "$out/smoke-20.bps,$out/smoke-60.bps" --tables "$k10" --deals 30000 --seed 11 --threads 2 --aivat off | python3 "$here/read.py"
  ;;
train)
  threads=$5; seed=${6:-1}
  # The discount stops at a fixed 800,000 iterations, whatever the length: a snapshot is the
  # same file whether or not the run goes on, so nothing here knows the budget in advance.
  # WALL adds later snapshots, for example WALL=300,900,1800,3600,7200,14400.
  "$vec" train --spec "$spec" --rows "$rows" --out "$out" --wall "${WALL:-300,900,1800,3600}" --threads "$threads" --linear 20000,800000 --seed "$seed" --name "vec-s$seed" | tee -a "$out/train.jsonl"
  ;;
grid)
  # Every vec file against every production file, both ways, by the exact-over-hands reading.
  shift 4; pairs=
  for v in "$out"/vec-s*.bps; do for p in "$@"; do pairs="$pairs$v:$p,$p:$v,"; done; done
  "$vec" eval --spec "$spec" --rows "$rows" --pairs "${pairs%,}" --deals "${DEALS:-200000}" --seed 21 | tee "$out/grid.jsonl"
  ;;
match)
  # The project's own evaluator. --strategies A,B: B sits at one seat among five of A.
  threads=$5; deals=$6; shift 6
  for v in "$out"/vec-s*.bps; do for p in "$@"; do for pair in "$p,$v" "$v,$p"; do
    "$blueprint" table-match --strategies "$pair" --tables "$k10" --deals "$deals" --seed 31 --threads "$threads" --aivat off | tee -a "$out/match.jsonl" | python3 "$here/read.py"
  done; done; done
  ;;
respond)
  # A best response trained for SECONDS on one thread against each file: what it wins is a
  # lower bound on the file's exploitability inside the menu.
  seconds=$5; shift 5; files=$(IFS=,; echo "$*")
  "$vec" respond --spec "$spec" --rows "$rows" --file "$files" --cpu "$seconds" --deals 40000 --seed 41 | tee -a "$out/respond.jsonl"
  ;;
*) echo "unknown command $cmd"; exit 2 ;;
esac
