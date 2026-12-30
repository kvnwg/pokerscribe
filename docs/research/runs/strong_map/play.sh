#!/bin/bash
# The rows of README.md here. play.sh OUT ROW... Lab files in $W (../council/mixed/files.sh), the program in $MAP (cargo build --release -p exam --example strong_map). A row that is there isn't played again.
set -uo pipefail
L=${W:-$HOME/mixed-lab}; O=${1:?}; shift; M=${MAP:-$(git rev-parse --show-toplevel)/engine/target/release/examples/strong_map}; mkdir -p "$O"; R="read=never-all-in+near-all-in&map=1"
OURS="patched:blueprint:$L/ours.bps?tables=$L/k60&$R|$L/real/mend.patch?from=1.6"; A="blueprint:$L/stranger.bps?tables=$L/k60s&$R"; B="blueprint:$L/stranger4.bps?tables=$L/k40t&$R"
C=${OUTSIDE:-$HOME/outside}; C="plcp:$C/weights/B-local-2e10.plcp?tables=$C/data/buckets-200"  # the outside bot, after ../outside_bot/download.sh
BOT="over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01@$OURS"
# The river's thinkers: today's in the bot's seat ($NOW), and a, b, c, d, e1, s4, s16, s4 with blind=0.05. `again-a`, `again-b`: the river decisions of two-a and two-b once more, on their draws.
r() { echo "over:streets=river&stop=0.004&iters=1000/1000&$1@$OURS"; }
NOW=$(r 'blind=0.2&known=0.01'); ALSO="$(r 'blind=0.05&known=0.01');$(r 'blind=0.2&anchor=4&floor=0.0001');$(r 'blind=0.05&anchor=4&floor=0.0001');$(r 'blind=0.2');$(r 'blind=0');$(r 'blind=0.2&step=4');$(r 'blind=0.2&step=16');$(r 'blind=0.05&step=4')"
# The second set: b, c, s4, s4a and s4f (s4a with a floor of 0.0001).
ALSO2="$(r 'blind=0.2&anchor=4&floor=0.0001');$(r 'blind=0.05&anchor=4&floor=0.0001');$(r 'blind=0.2&step=4');$(r 'blind=0.05&step=4');$(r 'blind=0.05&step=4&floor=0.0001')"
for row in "$@"; do f=$O/$row; [ ! -s "$f.jsonl" ] || continue
  case $row in *-a|*-a2) t=(--others "$A" --helpers "$B;$OURS");; *-b|*-b2) t=(--others "$B" --helpers "$A;$OURS");; *-ours) t=(--others "$OURS" --helpers "");; *-o) t=(--others "$C" --helpers "$B;$A;$OURS");; esac
  case $row in
    before-a) s=1321861;; before-b) s=1321862;; before-ours) s=1321863;; two-a|two-a2|again-a) s=1321864;; two-b|two-b2|again-b) s=1321865;; two-ours) s=1321866;; many-a|many-a2) s=1321867;; many-b|many-b2) s=1321868;; many-ours) s=1321869;; river-a|river-a2) s=1321870;; river-b|river-b2) s=1321871;; two-o) s=1321872;; river-o) s=1321873;; many-o) s=1321874;; *) echo "which row?"; exit 1;; esac
  case $row in before-*) p=(--part before --hands 1000000 --often 200 --draws 16000);; two-*2) p=(--part two --hands 12000 --first 12000 --draws 4000 --bot "$BOT");; two-*) p=(--part two --hands ${TWO:-12000} --draws 4000 --bot "$BOT");; many-*2) p=(--part many --hands 100000 --first 20000 --draws 4000);; many-*) p=(--part many --hands ${MANY:-20000} --draws 4000);;
    again-*) p=(--part two --from 3 --draws 4000 --bot "$NOW" --also "$ALSO" --again "$O/two-${row#again-}.jsonl");;
    river-*2) p=(--part two --from 3 --hands 120000 --first 120000 --draws 4000 --bot "$NOW" --also "$ALSO2");;
    river-o) p=(--part two --from 3 --hands 120000 --draws 4000 --bot "$NOW" --also "$ALSO2");;
    river-*) p=(--part two --from 3 --hands 120000 --draws 4000 --bot "$NOW" --also "$ALSO");; esac
  "$M" --file "$OURS" "${t[@]}" --seed $s "${p[@]}" --threads ${THREADS:-4} > "$f.new" 2> "$f.err" < /dev/null && mv "$f.new" "$f.jsonl" && echo "$(date -u +%T) $row $(cat "$f.err")"
done
