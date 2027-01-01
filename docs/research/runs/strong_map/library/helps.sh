#!/bin/bash
# The rows of HELPS.md: helps.sh TRUTH OUT river [HANDS FIRST SEED-SHIFT] | helps.sh STRONG_MAP OUT before [HANDS OFTEN DRAWS SEED-SHIFT]. TABLES="small": only these. WHAT=attack: also what the enemy who knows everything wins.
# The river as ../../lean_on_several/brake.sh plays it, before the flop as ../before.sh (both on claude/gifted-hypatia-gvgjrh, f0763a460), with other files asked, other forms and other seeds. The files in the usual places
# (~/bots/NAME/small.bps, ~/abstraction/GROUPS). One program needs 13 GB with all eleven files. A block that is there isn't played again.
set -eu
M=$1 O=$2 PART=$3; shift 3; A=$HOME/abstraction B=$HOME/bots; mkdir -p "$O"
T="read=never-all-in+near-all-in+tiny-first&map=1" S="read=never-all-in+near-all-in&map=1"
FIVE="patched:blueprint:$B/five/small.bps?tables=$A/k200&$T|$B/five/big-raises.patch?from=1.6"
FOUR="near:k60n elder:k60e other:k40o coarse:k12c" SIX=; for n in pot drip hammer quick careful caller; do SIX="$SIX lib-$n:lib-$n"; done
say() { echo "$(date -u +%FT%TZ) $*" >> "$O/steps.txt"; }
sits() {
  case $1 in
    small) others="blueprint:$B/stranger/strategy.bps?tables=$A/k10&$S" n=1;;
    second) others="blueprint:$B/second/strategy.bps?tables=$A/k200-second&$S" n=2;;
    big-tree) others="blueprint:$B/big-tree/strategy.bps?tables=$A/k200&$S" n=3;;
  esac
}
TABLES=${TABLES:-second big-tree small}
case $PART in
  river) HANDS=${1:-20000} FIRST=${2:-0} SHIFT=${3:-0}
    THINKS="streets=river&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01"
    lean() { local on= x; for x in "$@"; do on="$on&lean-on=$B/${x%:*}/small.bps?tables=$A/${x#*:}"; done; echo "over:$THINKS&lean=0.75&lean-known=0$on@$FIVE"; }
    for ((h = FIRST; h < FIRST + HANDS; h += ${BLOCK:-20000})); do for table in $TABLES; do sits $table; f=$O/$table-$h; [ ! -s "$f.jsonl" ] || continue; at=$(date +%s)
      "$M" ${WHAT:-} "over:$THINKS@$FIVE" "strong:$others" $((1323240 + n + SHIFT)) $((h / ${EACH:-1000})) $((${BLOCK:-20000} / ${EACH:-1000})) "${EACH:-1000}" "${THREADS:-4}" \
        also "$(lean $FOUR)" "$(lean $FOUR $SIX)" "$(lean $SIX)" "$(lean lib-drip:lib-drip lib-hammer:lib-hammer)" > "$f.part" 2> "$f.txt" < /dev/null && mv "$f.part" "$f.jsonl" && say "$table from $h: $(($(date +%s) - at)) s" || say "$table from $h DIED"      # a, b, c, d
    done; done;;
  before) HANDS=${1:-2000000} OFTEN=${2:-200} DRAWS=${3:-4000} SHIFT=${4:-0} ASKED=
    for x in $FOUR $SIX; do ASKED="${ASKED}blueprint:$B/${x%:*}/small.bps?tables=$A/${x#*:}&$T;"; done
    for table in $TABLES; do sits $table; f=$O/before-$table; [ ! -s "$f.jsonl" ] || continue; at=$(date +%s)
      "$M" --file "$FIVE" --others "$others" --helpers "$ASKED$FIVE" --part before --hands "$HANDS" --often "$OFTEN" --draws "$DRAWS" --seed $((1323243 + n + SHIFT)) --bot "$FIVE" --leads yes --threads "${THREADS:-4}" \
        > "$f.part" 2> "$f.txt" < /dev/null && mv "$f.part" "$f.jsonl" && say "before, $table: $(($(date +%s) - at)) s, $(tail -c 300 "$f.txt" | tr '\n' ' ')" || say "before, $table DIED"
    done;;
  *) echo "river or before"; exit 2;;
esac
say "THROUGH $PART"
