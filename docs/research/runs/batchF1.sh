#!/bin/bash
cd /home/claude/PokerScribe
run() { echo "=== $1 | $2 | stacks $3 | $5" ; python3 tools/compare.py --shared-cards "$1" "$2" --tables "$4" --stacks "$3" --profiles $6; }
run '{"ev_sizing": true}' 3000 even fish247 "profiles, base = baseline"
run '{"semibluff_turn": "combo"}' 2000 even fish247 "profiles, base = baseline (always)"
