#!/bin/bash
# usage: [FORMS="..."] run.sh SEED TABLE... (attack-B, B, formula, amateur, learned, same)
. /root/strong-guess/arms.sh
seed=$1; shift
[ -n "$FORMS" ] || FORMS="streets=river&safe=0.05 streets=river&safe=0.2 streets=river&safe=0.9 streets=river&safe=0.2&known=0.01 streets=river&safe=0.9&known=0.01"
cd /root/strong-guess
for t in "$@"; do
  case $t in
    attack-B|B) o="strong:$B";; formula) o=formula:1316699;; amateur) o=amateur:1316699;; learned) o=learned:1316699;; same) o=strong:same;;
  esac
  a=""; n=300; [ $t = attack-B ] && { a=attack; n=150; }
  out=/root/safe-river/rows/$t-$seed
  s=$(date +%s)
  ./truth-safe $a "over:$KOPT@$E0" "$o" $seed 0 $n 30 4 0.002 also "$OPT" $FORMS > $out.jsonl 2> $out.err || echo "FAILED $t"
  echo "$(date -u +%H:%M) $t $(( $(date +%s) - s )) s, $(wc -l < $out.jsonl) lines"
done
