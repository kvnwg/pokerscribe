#!/bin/bash
# The menu error's harvest: the lab's 16M file against the training set's five lineups,
# one in 20 of its on-tree turn and river decisions kept, the bots' actions before the turn
# tallied against its menu.
B=target/release/bank
i=0
for bots in tag,mixed,tag,mixed,random mixed,mixed,mixed,mixed,mixed tag,mixed,raise,tag,mixed tag,mixed,minraise,tag,mixed tag,tag,tag,tag,tag; do
  i=$((i+1))
  $B harvest --agent LAB16/strategy-16000000.bps --hands 200000 --seed $((10+i)) --bots $bots \
     --sample 20 --classes on-tree --tally ./M$i.tally.json --out ./M$i.jsonl 2> ./M$i.err
  echo "M$i $bots: $(tail -1 ./M$i.err)"
done
