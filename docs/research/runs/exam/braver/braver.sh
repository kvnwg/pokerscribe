#!/bin/bash
# The exam of the braver council on a free machine: 4 cores, 15 GB of memory. $0. From the repository's root, at the commit that PLAN.md names on the day:
#   PART="formula-1 formula-2" bash docs/research/runs/exam/braver/braver.sh      (the parts: braver.py plan). SHARE=2/3 or SHARE=40-79: a share of each part's sessions
#   MACHINE=3/20 bash docs/research/runs/exam/braver/braver.sh       (what the third of twenty machines has to play: braver.py machines 20)
# It builds the engine, checks every file, makes the card tables, plays, and packs the rows UNREAD into rows/. The same command goes on after a stop. Commit that folder. Nothing else runs beside it.
# PRACTICE=1: four practice sessions a part.
set -uo pipefail
[ -n "${MACHINE:-}${PART:-}" ] || { echo "MACHINE=3/20, or PART=... (python3 docs/research/runs/exam/braver/braver.py plan names them)"; exit 1; }
[ -z "${BIN:-}" ] || [ -n "${PRACTICE:-}" ] || { echo "a counted hand is played by the programs built here from the named commit: no BIN="; exit 1; }
[ -n "${BIN:-}" ] || (cd engine && cargo build --release -p abstraction -p outside && cargo build --release -p exam --example forks) || exit 1
[ -z "${MACHINE:-}" ] || exec python3 docs/research/runs/exam/braver/braver.py machine "$MACHINE"
exec python3 docs/research/runs/exam/braver/braver.py free $PART
