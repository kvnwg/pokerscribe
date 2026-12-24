#!/bin/bash
# Looked at after the free check's answer was read (README.md, "One look afterwards"). It changes no rule and no answer. $0, about 40 minutes on 4 cores.
#   BIN=programs bash after.sh LAB K10
# The ten tables again, on the same cards, with every file the lab has: the quarter-time and half-time files, and the second trainings.
set -euo pipefail
cd "$1"; mkdir -p after; F=S=S.bps,S-early=S-early.bps,M=M.bps,M-early=M-early.bps
for f in MWI MWI-early MWI2 LONG LONG2; do F=$F,$f=$f.bps; done
seat() { [ -s "after/$1.json" ] || { "$BIN/examples/free_check" --files "$F" --tables "$K" --at "$1" --seed "$2" --sessions "${SESSIONS:-20000}" --threads 4 > "after/$1.part" && mv "after/$1.part" "after/$1.json"; }; }
K=$2; i=0
for t in mixed stations nits tags lags maniacs fish247; do i=$((i+1)); seat "$t" $((1317203+i)); done
seat formula 1316660; seat amateur 1316661; seat learned 1316662
echo finished > after/finished.txt
