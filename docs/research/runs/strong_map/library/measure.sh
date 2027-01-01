#!/bin/bash
# What README.md says about the six files, after library.sh: measure.sh WORK face SESSIONS THREADS NAME... | measure.sh WORK style SESSIONS HANDS THREADS. $0.
# WORK/bin needs `forks` and `style` (examples of the crate `exam`; style.rs lies here, copy it into engine/crates/exam/examples to build it).
# FIVE and FIVE_CARDS say where `five` and its card groups are. Measured with: face 1000 4, style 10000 100 4.
set -euo pipefail
W=${1:?} WHAT=${2:?}; shift 2; B=${BOTS_HOME:-$HOME} RD='read=never-all-in+near-all-in&map=1'
FIVE="blueprint:${FIVE:-$B/bots/five/strategy.bps}?tables=${FIVE_CARDS:?}&$RD"
of() { echo "blueprint:$B/bots/lib-$1/small.bps?tables=$B/abstraction/lib-$1&$RD"; }
case $WHAT in
  face) N=$1 T=$2; shift 2; mkdir -p "$W/face"; declare -A SEED=([pot]=1322741 [drip]=1322742 [hammer]=1322743 [quick]=1322744 [careful]=1322745 [caller]=1322746)
    for n in "$@"; do
      "$W/bin/forks" --plain "$FIVE" --arms "free:$(of "$n")" --table strong:same --seed "${SEED[$n]}" --hands 300 --count "$N" --pairs 20 --ways own --threads "$T" --whole-from 0 --each no --rivers whole --detail 1 > "$W/face/$n.part"
      mv "$W/face/$n.part" "$W/face/$n.jsonl"
      python3 - "$n" "$W/face/$n.jsonl" <<'P'
import json, sys
lines = [json.loads(l) for l in open(sys.argv[2])]  # a session has a line of its sums, and one of every fork
rows = [r for r in lines if 'arms' in r]
hands = sum(r['hands'] for r in rows); mean = sum(r['arms'][0]['ways'][1] for r in rows) / hands  # chips a hand = bb/100 (a blind is 100 chips)
each = [r['arms'][0]['ways'][1] / r['hands'] for r in rows]; n = len(each)
near, all_ = [0.0, 0.0], [0, 0]
for r in lines:
    for f in (f for arm in r.get('detail', []) for f in arm): near[f[1] > 0] += f[6]; all_[f[1] > 0] += 1
print(f"{sys.argv[1]}: {mean:+.2f} ± {(sum((x - mean) ** 2 for x in each) / (n - 1) / n) ** 0.5:.2f} bb/100 against five in the same chair, {n} sessions, {hands} hands; apart from five before the flop {near[0] / all_[0]:.2f}, after it {near[1] / all_[1]:.2f}")
P
    done ;;
  style) A=("five=$FIVE"); for n in pot drip hammer quick careful caller; do A+=("$n=$(of $n)"); done
    "$W/bin/style" 1322747 "$1" "$2" "$3" "$FIVE" "${A[@]}" > "$W/how_they_play.jsonl" ;;
  *) echo "face or style"; exit 2 ;;
esac
