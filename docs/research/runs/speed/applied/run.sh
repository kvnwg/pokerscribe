#!/bin/bash
# Identity and timing evidence for the AIVAT lazy-groups change: main's aivat.rs (old) against
# the patched one (new). $0, a cloud session's container (4 cores), 19 Dec 2026. Paths are that
# container's (old: a worktree of main at 768a612). Each step's exit status went to status.txt.
set -uo pipefail
S=/tmp/claude-0/s/870062704169/scratchpad
OLD=$S/old/engine
NEW=/home/user/pokerscribe/engine
OUT=$S/evidence
LAB=/home/user/lab
mkdir -p "$OUT/bin" "$OUT/timing" "$OUT/rows" "$LAB/rows"
step() { local name=$1; shift; local t0=$(date +%s); "$@"; local rc=$?; echo "$name rc=$rc $(( $(date +%s) - t0 ))s $(date -u +%FT%TZ)" >> "$OUT/status.txt"; return 0; }

echo "start $(date -u +%FT%TZ) old=$(git -C $S/old rev-parse HEAD) new_aivat=$(sha256sum $NEW/crates/arena/src/aivat.rs | cut -c1-64) old_aivat=$(sha256sum $OLD/crates/arena/src/aivat.rs | cut -c1-64)" >> "$OUT/status.txt"

for v in old new; do
  dir=$OLD; [ $v = new ] && dir=$NEW
  step build-$v bash -c "cd $dir && cargo build --release --locked -p blueprint --example six_max_lab > $OUT/build-$v.log 2>&1"
  cp "$dir/target/release/examples/six_max_lab" "$OUT/bin/six_max_lab-$v"
done
sha256sum "$OUT"/bin/* >> "$OUT/status.txt"

# The engine's tests, old then new (the new run includes the tie-share check).
for v in old new; do
  dir=$OLD; [ $v = new ] && dir=$NEW
  step test-$v bash -c "cd $dir && cargo test --release --locked > $OUT/test-$v.log 2>&1"
  # The pinned AIVAT-on hashes, printed.
  step optin-arena-$v bash -c "cd $dir && cargo test --release --locked -p arena --test aivat_opt_in -- --nocapture > $OUT/optin-arena-$v.log 2>&1"
  step optin-blueprint-$v bash -c "cd $dir && cargo test --release --locked -p blueprint --test aivat_opt_in -- --nocapture > $OUT/optin-blueprint-$v.log 2>&1"
done
step tie-new bash -c "cd $NEW && cargo test --release --locked -p arena --lib shared_boards -- --nocapture > $OUT/tie-new.log 2>&1"

# The lab blueprints (../variance/limps/ commands), trained with the old binary.
train() {
  local arm=$1 menu=$2 seed=$3
  [ -f "$LAB/$arm/strategy-16000000.bps" ] && return 0
  "$OUT/bin/six_max_lab-old" train --out "$LAB/$arm" --menu "$menu" --stages 1000000,4000000,16000000 \
    --threads 4 --seed "$seed" --players 6 --stack-bb 100 > "$OUT/train-$arm.log" 2>&1
}
step train-S train S six-lean 1300941
step train-M train M spec:limp=merged 1300942
(cd "$LAB" && sha256sum S/*.bps M/*.bps S/lab.json M/lab.json) > "$OUT/lab.sha256"

# The 100,000-deal timing lineup, AIVAT on, old and new alternating, two repeats (nothing else runs).
for arm in S M; do
  seed=1300969; [ $arm = M ] && seed=1300970
  files="$LAB/$arm/strategy-4000000.bps,$LAB/$arm/strategy-16000000.bps"
  for rep in 1 2; do
    for v in old new; do
      step match-$arm-$v-$rep "$OUT/bin/six_max_lab-$v" match --aivat on --files "$files" --lineup 1,0,0,0,0,0 \
        --deals 100000 --seed $seed --threads 4 --stack-bb 100 \
        --out "$OUT/timing/$arm-$v-on-$rep.json" 2> "$OUT/timing/$arm-$v-on-$rep.log"
    done
  done
  # The same match with every hand's AIVAT score and corrections saved (the 16M file's rows).
  for v in old new; do
    step rows-$arm-$v "$OUT/bin/six_max_lab-$v" match --aivat on --files "$files" --lineup 1,0,0,0,0,0 \
      --deals 100000 --seed $seed --threads 4 --stack-bb 100 \
      --out "$OUT/rows/$arm-$v.json" --rows "$LAB/rows/$arm-$v.bin" 2> "$OUT/rows/$arm-$v.log"
  done
done
sha256sum "$LAB"/rows/*.bin > "$OUT/rows/rows.sha256"
echo "done $(date -u +%FT%TZ)" >> "$OUT/status.txt"
