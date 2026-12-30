#!/bin/bash
# night.sh UNTIL(HH:MM UTC, tomorrow if past): whole rounds of seven evenings of 300 hands, four at a time; no round begins after UNTIL. FILES: the folder with the lab file, its search tables and `more_price`.
S=${FILES:-/tmp/claude-0/s/218286063982/scratchpad}; cd "$S/more"; until=$(date -u -d "$1" +%s); [ $until -gt $(date +%s) ] || until=$((until + 86400))
export F="$S/lab/mwi-1.bps?tables=$S/lab/k60&read=never-all-in+near-all-in+tiny-first&map=1"
one() { IFS=: read -r t players seed n <<< "$1"; o=rows/$t-$players-$n; [ -e $o.csv ] || { ./more_price "$F" $t $players $seed $n 1 300 200 1 0 $o.part 1 "@1" "ahead=12:2@1" "ahead=24:2@1" "ahead=12:4@1" "ahead=24:4@1" "deals=2&ahead=12:2@1" 2> $o.txt; e=$?; [ $e = 0 ] && mv $o.part $o.csv; echo "$(date -u +%T) $o $e" >> rows/steps.txt; }; }
export -f one
rounds() { r=0; while [ $(date +%s) -lt $until ]; do
  echo "$(date -u +%T) round $r begins" >> rows/steps.txt; folk=(1317841 1317849 1317859)
  for x in formula:1316671:1321903:$((2*r)) amateur:1316671:1321904:$((2*r)) learned:1316671:1321905:$((2*r)) folk:${folk[r%3]}:1321907:$((r/3)) formula:1316671:1321903:$((2*r+1)) amateur:1316671:1321904:$((2*r+1)) learned:1316671:1321905:$((2*r+1)); do echo "$x"; done; r=$((r+1))
  # The next round is asked for when the queue is short.
  while [ $(cat rows/steps.txt | grep -c "rows/") -lt $((7*r-4)) ]; do sleep 5; done; done; }
rounds | xargs -P 4 -I{} bash -c 'one {}'
echo "$(date -u +%T) night end" >> rows/steps.txt
