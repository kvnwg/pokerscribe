#!/bin/bash
# The exam of a bot that thinks, one or more parts of it on a machine of its own. $0, 4 cores, 15 GB of memory, 15 GB of disk (20 more for a while where the outside bot's file is made).
# From the repository's root, at the commit that README.md names:
#   MACHINE=3/10 bash docs/research/runs/exam/thinker/kit/kit.sh                        (what the third of ten machines has to play; the same command goes on after a stop)
#   PART="formula-1 formula-2" bash docs/research/runs/exam/thinker/kit/kit.sh          (or named parts: python3 kit.py plan)
# It builds the engine, checks every file's sha256, makes the card tables, plays, and packs the rows UNREAD into rows/. Commit that folder. Nothing else runs beside it.
# PRACTICE=1: a dry run of four sessions a part. SHARE=2/3: the second third of the part's sessions. The other names are in kit.py.
set -uo pipefail
[ -n "${MACHINE:-}${PART:-}" ] || { echo "MACHINE=3/10, or PART=... (python3 docs/research/runs/exam/thinker/kit/kit.py plan names them)"; exit 1; }
[ -n "${BIN:-}" ] || (cd engine && cargo build --release -p abstraction -p outside && cargo build --release -p exam --example forks) || exit 1
KIT=docs/research/runs/exam/thinker/kit/kit.py
if [ -n "${MACHINE:-}" ]; then exec python3 $KIT machine "$MACHINE" ${LEFT_OUT:-}; fi
exec python3 $KIT play $PART
