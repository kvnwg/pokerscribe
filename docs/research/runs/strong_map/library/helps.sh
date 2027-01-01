#!/bin/bash
# The rows of HELPS.md: helps.sh STRONG_MAP OUT river [SIZE BLOCKS SEED-SHIFT] | helps.sh STRONG_MAP OUT before [HANDS OFTEN DRAWS SEED-SHIFT]. TABLES="small": only these. TWO="drip hammer": form d's two files.
# whom.sh and before.sh of this folder's parent (claude/gifted-hypatia-gvgjrh, f0763a460), with other files asked, other forms and other seeds. The files in the usual places (~/bots/NAME/small.bps, ~/abstraction/GROUPS). What is there isn't played again.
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
  river) SIZE=${1:-40000} BLOCKS=${2:-"0 1 2 3"} SHIFT=${3:-0} D=; for n in ${TWO:?the two files of form d}; do D="$D lib-$n:lib-$n"; done
    THINKS="streets=river&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01"
    lean() { local on= x; for x in "$@"; do on="$on&lean-on=$B/${x%:*}/small.bps?tables=$A/${x#*:}"; done; echo "over:$THINKS&lean=0.75&lean-known=0$on&lean-streets=river@$FIVE"; }
    FORMS="$(lean $FOUR);$(lean $FOUR $SIX);$(lean $SIX);$(lean $D)"      # a, b, c, d
    for k in $BLOCKS; do for table in $TABLES; do sits $table; f=$O/$table-$k; [ ! -s "$f.jsonl" ] || continue; at=$(date +%s)
      "$M" --file "$FIVE" --others "$others" --helpers "" --part two --from 3 --first $((k * SIZE)) --hands "$SIZE" --draws 1000 --seed $((1323240 + n + SHIFT)) --leads yes --threads "${THREADS:-4}" \
        --bot "over:$THINKS@$FIVE" --also "$FORMS" > "$f.part" 2> "$f.txt" < /dev/null && mv "$f.part" "$f.jsonl" && say "$table block $k: $(($(date +%s) - at)) s" || say "$table block $k DIED"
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
