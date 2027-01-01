#!/bin/bash
# How far the eleven files are from each other: each in turn is the plain file at a table of its own copies, the ten others sit in the chair. spread.sh OUT SESSIONS THREADS [NAME...]
O=$1 N=$2 TH=$3; shift 3; mkdir -p "$O"; A=$HOME/abstraction B=$HOME/bots RD='read=never-all-in+near-all-in&map=1'
ALL="five:k200 near:k60n elder:k60e other:k40o coarse:k12c"; for n in pot drip hammer quick careful caller; do ALL="$ALL lib-$n:lib-$n"; done
of() { echo "blueprint:$B/${1%:*}/small.bps?tables=$A/${1#*:}&$RD"; }
for x in ${@:-$ALL}; do n=${x%:*}; [ ! -s "$O/$n.jsonl" ] || continue; ARMS=; for y in $ALL; do [ "$y" = "$x" ] || ARMS="$ARMS${ARMS:+,}free:$(of "$y")"; done
  ${FORKS:?the example forks of the crate exam} --plain "$(of "$x")" --arms "$ARMS" --table strong:same --seed 1323259 --hands 300 --count "$N" --pairs 1 --ways own --threads "$TH" --whole-from 0 --each no --rivers ${RIVERS:-whole} --detail 1 > "$O/$n.part" 2> "$O/$n.err" && mv "$O/$n.part" "$O/$n.jsonl"; echo "$(date -u +%H:%M:%S) $n $?" >> "$O/log"; done
