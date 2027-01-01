#!/bin/bash
# The rows of README.md here. play.sh OUT ROW... Lab files in $W (../council/mixed/files.sh), the program in $MAP (cargo build --release -p exam --example strong_map). A row that is there isn't played again.
set -uo pipefail; HERE=$(cd "$(dirname "$0")" && pwd)
L=${W:-$HOME/mixed-lab}; O=${1:?}; shift; M=${MAP:-$(git rev-parse --show-toplevel)/engine/target/release/examples/strong_map}; mkdir -p "$O"; R="read=never-all-in+near-all-in&map=1"
OURS="patched:blueprint:$L/ours.bps?tables=$L/k60&$R|$L/real/mend.patch?from=1.6"; A="blueprint:$L/stranger.bps?tables=$L/k60s&$R"; B="blueprint:$L/stranger4.bps?tables=$L/k40t&$R"
N="blueprint:$L/near.bps?tables=$L/k60n&$R"  # near.sh: our own tree, other card groups, at no table
C=${OUTSIDE:-$HOME/outside}; C="plcp:$C/weights/B-local-2e10.plcp?tables=$C/data/buckets-200"  # the outside bot, after ../outside_bot/download.sh
TWIN="blueprint:$L/twin.bps?tables=$L/k60r&$R"; OLDER="blueprint:$L/older.bps?tables=$L/k60&$R"; COARSE="blueprint:$L/coarse.bps?tables=$L/k12&$R"  # cousins.sh, at no table either
S3="blueprint:$L/stranger3.bps?tables=$L/k10t&$R"  # the coarse stranger: 10 card groups, B's bet sizes
BOT="over:streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01@$OURS"
# The river's thinkers: today's in the bot's seat ($NOW), and a, b, c, d, e1, s4, s16, s4 with blind=0.05. `again-a`, `again-b`: the river decisions of two-a and two-b once more, on their draws.
r() { echo "over:streets=river&stop=0.004&iters=1000/1000&$1@$OURS"; }
NOW=$(r 'blind=0.2&known=0.01'); ALSO="$(r 'blind=0.05&known=0.01');$(r 'blind=0.2&anchor=4&floor=0.0001');$(r 'blind=0.05&anchor=4&floor=0.0001');$(r 'blind=0.2');$(r 'blind=0');$(r 'blind=0.2&step=4');$(r 'blind=0.2&step=16');$(r 'blind=0.05&step=4')"
# The second set: b, c, s4, s4a and s4f (s4a with a floor of 0.0001).
ALSO2="$(r 'blind=0.2&anchor=4&floor=0.0001');$(r 'blind=0.05&anchor=4&floor=0.0001');$(r 'blind=0.2&step=4');$(r 'blind=0.05&step=4');$(r 'blind=0.05&step=4&floor=0.0001')"
for row in "$@"; do f=$O/$row; [ ! -s "$f.jsonl" ] || continue
  case $row in *-a|*-a2) t=(--others "$A" --helpers "$B;$OURS");; *-b|*-b2) t=(--others "$B" --helpers "$A;$OURS");; *-ours) t=(--others "$OURS" --helpers "");; *-o|*-o2) t=(--others "$C" --helpers "$B;$A;$OURS");; *-c) t=(--others "$S3" --helpers "$B;$A;$OURS");; esac
  # near-ROW: the decisions of ROW once more, on their draws, with `near` and our own file as the advisers. short-ROW: the same with 1,000 play-outs a move. leads-ROW: the same with
  # every lab file that doesn't sit there as an adviser too, each saying of every move how far it is ahead (more.py reads it).
  # kinds-ROW: the same with the three of cousins.sh, the older tree, the twin and the coarse one (kinds.py joins them with leads-ROW).
  # With three or more in our bot plays the file, so there the leads are over the file's own mix (--bot).
  of=${row#near-}; of=${of#short-}; of=${of#leads-}; of=${of#kinds-}; more=
  # voices-a, -b, -o, -c: the spots before the flop once for each table, with the strangers who don't sit there, near, the coarse one and ours as advisers (voices.py reads them).
  case $row in voices-*) t[3]="${t[3]%;*};$N;$COARSE;$OURS";; leads-*) more="--leads yes"; t[3]="${t[3]%;*};$N;$OURS";; kinds-*) more="--leads yes"; t[3]="$OLDER;$TWIN;$COARSE";; near-*|short-*) t[3]="$N;$OURS";; esac
  case $of in
    before-a) s=1321861;; before-b) s=1321862;; before-ours) s=1321863;; two-a|two-a2|again-a) s=1321864;; two-b|two-b2|again-b) s=1321865;; two-ours) s=1321866;; many-a|many-a2) s=1321867;; many-b|many-b2) s=1321868;; many-ours) s=1321869;; river-a|river-a2) s=1321870;; river-b|river-b2) s=1321871;; two-o|two-o2) s=1321872;; river-o) s=1321873;; many-o) s=1321874;; two-c) s=1321885;; voices-a) s=1321888;; voices-b) s=1321889;; voices-o) s=1321890;; voices-c) s=1321891;; many-c) s=1321892;; *) echo "which row?"; exit 1;; esac
  case $row in near-*|short-*|leads-*|kinds-*) part=${of%%-*}; plays=1000; [[ $row != near-* ]] || plays=4000; p=(--part "${part/river/two}" --draws $plays $more --again "$O/$of.jsonl"); [[ $of != many-* || -z $more ]] || p+=(--bot "$OURS");; before-*) p=(--part before --hands 1000000 --often 200 --draws 16000);; voices-*) p=(--part before --hands 2000000 --often 200 --draws 4000 --bot "$OURS" --leads yes);; two-o2) p=(--part two --hands 36000 --first 12000 --draws 4000 --bot "$BOT");; two-c) p=(--part two --hands 24000 --draws 4000 --bot "$BOT");; two-*2) p=(--part two --hands 12000 --first 12000 --draws 4000 --bot "$BOT");; two-*) p=(--part two --hands ${TWO:-12000} --draws 4000 --bot "$BOT");; many-*2) p=(--part many --hands 100000 --first 20000 --draws 4000);; many-c) p=(--part many --hands 100000 --draws 4000);; many-*) p=(--part many --hands ${MANY:-20000} --draws 4000);;
    again-*) p=(--part two --from 3 --draws 4000 --bot "$NOW" --also "$ALSO" --again "$O/two-${row#again-}.jsonl");;
    river-*2) p=(--part two --from 3 --hands 120000 --first 120000 --draws 4000 --bot "$NOW" --also "$ALSO2");;
    river-o) p=(--part two --from 3 --hands 120000 --draws 4000 --bot "$NOW" --also "$ALSO2");;
    river-*) p=(--part two --from 3 --hands 120000 --draws 4000 --bot "$NOW" --also "$ALSO");; esac
  # After the flop a row can be played in pieces of $PIECE hands: what is there is kept when the program is stopped, and the hands are the same.
  h=0; b=0; for ((i = 0; i < ${#p[@]}; i++)); do case ${p[i]} in --hands) h=${p[i+1]};; --first) b=${p[i+1]};; esac; done
  k=${PIECE:-$h}; [[ $row != before-* && $row != voices-* && $h -gt 0 ]] || { h=1; k=1; b=-1; }
  for ((at = b; at < b + h; at += k)); do g=$f.$at; [ ! -s "$g.piece" ] || continue; q=(); [ "$b" -lt 0 ] || q=(--first $at --hands $k)
    "$M" --file "$OURS" "${t[@]}" --seed $s "${p[@]}" "${q[@]}" --threads ${THREADS:-4} > "$g.new" 2> "$f.err" < /dev/null && mv "$g.new" "$g.piece" || exit 1; done
  python3 "$HERE/join.py" "$f".*.piece > "$f.new" && mv "$f.new" "$f.jsonl" && rm "$f".*.piece && echo "$(date -u +%T) $row $(cat "$f.err")"
done
