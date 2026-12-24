#!/bin/bash
# The bigger tree's free check, $0, on 4 cores (README.md has the questions and the rules, written first).
#   bash run.sh LAB K10
# LAB: train.sh's folder, it also gets the results. K10: the card tables with 10 groups. About 5 hours. A step whose result is there is skipped.
set -uo pipefail
L=$1; K=$2; B=${BIN:-$(cd "$(dirname "$0")/../../../../.." && pwd)/engine/target/release}; T=${THREADS:-4}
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
among() { step "m-$1-among-$2.json" "$B/blueprint" table-match --strategies "$2.bps?$R,$1.bps?$R" --tables "$K" --deals "$D" --seed "${MS:-1317219}" --threads "$T" --aivat off --map on; }

# 1. The trees at the ten tables and against bets off the menu.
F=S=S.bps,MWI=MWI.bps,M=M.bps
tables free "$F"
seat free-odd-S.json "$F" odd:S.bps 1317211
seat free-odd-MWI.json "$F" odd:MWI.bps 1317212
seat free-minraise.json "$F" bots:minraise 1317213
seat free-raise.json "$F" bots:raise 1317214

# 2. Can search stand on six-mwi? Coarse tables: the question is whether it runs, never how well it plays.
step leaf.txt "$B/search" leaf --strategy MWI.bps --tables "$K" --lanes 16 --deals "${LEAF:-1000}" --seed 1317224 --threads "$T"
step search.json "$B/search" table-match --strategies "MWI.bps?$R,search6:MWI.bps?$R&multi=average" --tables "$K" --deals "${SEARCH:-60}" --seed 1317224 --threads "$T" --aivat off --map on
rm -f MWI.bps.leaf

# 3. Strong strangers, as in ../../tree_choice: today's tree (Sb) and one with limps (Mb), other card groups, the new trainer, 15 minutes.
[ -s kb/flop.abs ] || "$B/abstraction-build" build --buckets 10 --seed 1317248 --river-feature equity --turn-histogram equity --out kb > kb.log 2>&1 || exit 1
stranger() { # name, seed, what its spec has besides
  [ -s "$1.bps" ] && return 0
  printf '{"players": 6, "stack_bb": 100, "menu": "six-lean", %s"abstraction": "%s/kb", "training": {"seed": %s, "threads": %s, "compact_scale": 100.0, "regret_floor": -3100000.0, "linear": [20000, 800000], "dense": {}, "every_hand": true}}' "$3" "$PWD" "$2" "$T" > "$1.json"
  mkdir -p "run-$1"; timeout -s TERM "${STRANGER:-900}" "$B/blueprint" train --spec "$1.json" --dir "run-$1" --until 2000000000 --every-minutes 1000 --report-minutes 5 --streamed-export on > "$1.out" 2> "$1.err"
  "$B/blueprint" export --spec "$1.json" --checkpoint "run-$1/checkpoint.ckpt" --out "$1.bps" --streamed on > "$1.export" 2>&1 && rm -rf "run-$1"; }
stranger Sb 1317249 "" && stranger Mb 1317250 '"limp": "merged", ' || exit 1
for x in Sb Mb; do for f in S S-early M MWI LONG; do
  step "m-$f-among-$x.json" "$B/blueprint" table-match --strategies "$x.bps?$R,$f.bps?$R" --deals $((2 * D)) --seed 1317251 --threads "$T" --aivat off --map on
done; done

# What fcpa6 wins from each tree, from two of them half way, and from the file whose discounts end at 27%, on the same deals.
for f in S M MWI M-early MWI-early LONG; do step "fcpa6-$f.json" "$B/lbr6" --against "blueprint:$f.bps?$R" --settings fcpa6 --play "blueprint:S.bps?$R" --deals "${FC:-100000}" --seed 1317253 --players 6 --threads "$T" --tables "$K" --out "r/fcpa6-$f.out.json" --deal-rows "r/fcpa6-$f.csv"; done

# 4. When the discounts end: at 8% (MWI, MWI2) or at 27% (LONG, LONG2) of the training.
for a in LONG LONG2; do for b in MWI MWI2; do MS=1317247 among "$a" "$b"; MS=1317247 among "$b" "$a"; done; done
echo finished > r/finished.txt
