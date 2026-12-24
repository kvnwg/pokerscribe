#!/bin/bash
# The bigger tree's free check, $0, on 4 cores (README.md has the questions and the rules, written first).
#   bash run.sh LAB K10
# LAB holds S.json and MWI.json (today's tree and six-mwi at 10 card groups), their trainings' S.bps and MWI.bps, and gets
# the results. K10: the card tables with 10 groups. A step whose result is there is skipped. About 3 hours, most of it the two
# trainings with smaller numbers.
set -uo pipefail
L=$1; K=$2; REPO=$(cd "$(dirname "$0")/../../../../.." && pwd); B=$REPO/engine/target/release; T=${THREADS:-4}
R="read=never-all-in+near-all-in"; N=${SESSIONS:-20000}; D=${DEALS:-2000000}; cd "$L" && mkdir -p r
step() { # result file, command
  local f=r/$1; shift; [ -s "$f" ] && return 0
  if "$@" > "$f.part" 2> "$f.err"; then mv "$f.part" "$f"; rm -f "$f.err"; else echo "$f FAILED: $(tail -c 300 "$f.err")" | tee -a r/failed.txt; return 1; fi
}
seat() { # result file, files, table, seed
  step "$1" "$B/examples/free_check" --files "$2" --tables "$K" --at "$3" --seed "$4" --sessions "$N" --threads "$T"; }
tables() { # prefix, files: the ten tables of the gates
  local i=0 t; for t in mixed stations nits tags lags maniacs fish247; do i=$((i+1)); seat "$1-$t.json" "$2" "$t" $((1317203+i)); done
  seat "$1-formula.json" "$2" formula 1316660; seat "$1-amateur.json" "$2" amateur 1316661; seat "$1-learned.json" "$2" learned 1316662; }
among() { step "m-$1-among-$2.json" "$B/blueprint" table-match --strategies "$2.bps?$R,$1.bps?$R" --tables "$K" --deals "$D" --seed 1317219 --threads "$T" --aivat off --map on; }

# 1. Both trees at the ten tables and against bets off the menu.
tables free S=S.bps,MWI=MWI.bps
seat free-odd-S.json S=S.bps,MWI=MWI.bps odd:S.bps 1317211
seat free-odd-MWI.json S=S.bps,MWI=MWI.bps odd:MWI.bps 1317212
seat free-minraise.json S=S.bps,MWI=MWI.bps bots:minraise 1317213
seat free-raise.json S=S.bps,MWI=MWI.bps bots:raise 1317214

# 2. Can search stand on six-mwi? Coarse tables: the question is whether it runs, never how well it plays.
step leaf.txt "$B/search" leaf --strategy MWI.bps --tables "$K" --lanes 16 --deals "${LEAF:-1000}" --seed 1317224 --threads "$T"
step search.json "$B/search" table-match --strategies "MWI.bps?$R,search6:MWI.bps?$R&multi=average" --tables "$K" --deals 300 --seed 1317224 --threads "$T" --aivat off --map on
rm -f MWI.bps.leaf

# 3. Smaller stored numbers: the same tree and as many hands, at 25 units a big blind and at 1.25.
AT=$(python3 -I -c 'import json; print(max(json.loads(x)["iterations"] for x in open("MWI.out") if x.startswith("{") and "iterations" in x))')
for x in MWI25:25.0:1317217 MWI1:1.25:1317218; do IFS=: read -r n scale seed <<< "$x"
  [ -s "$n.bps" ] && continue
  python3 -I -c 'import json, sys
s = json.load(open("MWI.json")); s["training"].update(compact_scale=float(sys.argv[2]), seed=int(sys.argv[3]), threads=int(sys.argv[4]))
json.dump(s, open(sys.argv[1] + ".json", "w"))' "$n" "$scale" "$seed" "$T"
  mkdir -p "run-$n"; step "train-$n.jsonl" "$B/blueprint" train --spec "$n.json" --dir "run-$n" --until "$AT" --every-minutes 1000 --report-minutes 5 --streamed-export on || exit 1
  mv "run-$n"/strategy-*.bps "$n.bps" && rm -rf "run-$n"
done
for n in MWI25 MWI1; do among "$n" MWI; among MWI "$n"; done
tables scale MWI=MWI.bps,MWI25=MWI25.bps,MWI1=MWI1.bps
echo finished > r/finished.txt
