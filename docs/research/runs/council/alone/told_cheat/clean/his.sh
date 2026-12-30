#!/bin/bash
# README.md here, his side: whole evenings of trap-all and of the bookkeeper beside one of ours and four of the lab's strangers (files of ../../among_strangers/files.sh in $W), with what he is booked for all moves
# (`booked`) and for those after our fold (`gone`). The bookkeeper plays for what he gives before our fold (`--clean 1`). his.sh OUT. Goes on after a stop.
set -uo pipefail
L=${W:-$HOME/mixed-lab}; R="read=never-all-in+near-all-in&map=1"; F="$L/ours.bps?tables=$L/k60&$R"; O=${1:?}; B=${PLANNER:-$(git rev-parse --show-toplevel)/engine/target/release/examples/planner}
X3="$L/stranger3.bps?tables=$L/k10t&$R"; X4="$L/stranger4.bps?tables=$L/k40t&$R"; KEEPS='&agree=off&pull=1:1:0.03&bluffs=off&sizes=agree'; cards=1320593 n=40; [ -z "${PRACTICE:-}" ] || cards=1320638 n=1
one() { local to=$O/$1; shift; [ -e "$to/done" ] && return; mkdir -p "$to"; "$B" --file "$F" --books 1 --keeps "$KEEPS" --seed $cards --hands 300 --threads 4 --sessions $n --to "$to" "$@" > "$to/said.txt" 2>&1 < /dev/null && touch "$to/done" && echo "$(date -u +%T) $to"; }
for who in ${WHO:-trap-all books:trap-all:0.6}; do for x in 3 4; do his=$([ $x = 3 ] && echo "$X3" || echo "$X4"); one "$x-${who//:/_}" --clean 1 --who "$who" --beside strangers --strangers "$his;$his;$his;$his" --first $((x * 1000)); done; done
