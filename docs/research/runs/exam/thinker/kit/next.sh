#!/bin/bash
# What machine N plays of the exam of the next version (next_machines.json, ../NEXT.md "Start"), one part after the other. From the repository's root, at the commit that NEXT.md names:
#   EXAM=NEXT W=~/next-exam-rows bash docs/research/runs/exam/thinker/kit/next.sh N
# The same command goes on after a stop. A part that fails or waits for a file stops nobody else: it is named at the end. Nothing of the practice's words may be left over.
set -uo pipefail
[ "${EXAM:-}" = NEXT ] && [ -n "${1:-}" ] || { echo "EXAM=NEXT W=... bash $0 N"; exit 1; }
unset PRACTICE SMALL SETTINGS BIN SHARE PART MACHINE CARDS LEFT_OUT LATE FETCH T WORD
KIT=docs/research/runs/exam/thinker/kit
plays=$(python3 $KIT/deal_next.py line "$1") && [ -n "$plays" ] || { echo "no machine is called $1"; exit 1; }
over=""
while read -r part share <&3; do
  SHARE=$share PART=$part bash $KIT/kit.sh || over="$over $part"
done 3<<< "$plays"
[ -z "$over" ] || { echo "MACHINE $1: DONE BUT FOR$over. The same command goes on"; exit 1; }
echo "MACHINE $1: ALL DONE"
