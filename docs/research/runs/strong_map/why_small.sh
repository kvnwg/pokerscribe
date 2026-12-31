#!/bin/bash
# The rows of WHY_SMALL.md. FIVE, BIG, SECOND, SMALL, OUT: the files by name, as in play.sh; M: the built strong_map; O: where the rows go.
NOW="over:streets=river&stop=0.004&iters=1000/1000&blind=0.2&known=0.01@$FIVE"
go() { $M --file "$FIVE" --others "$2" --helpers "$BIG;$SECOND;$FIVE" --part two --from 3 --hands $4 --draws 1000 --seed $3 --bot "$NOW" --leads yes > $O/$1.jsonl; }
go small-1 "$SMALL" 1322121 120000; go out-1 "$OUT" 1322122 120000
go small-2 "$SMALL" 1322123 240000; go out-2 "$OUT" 1322124 240000
