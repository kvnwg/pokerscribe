#!/usr/bin/env bash
# What can be played while free50 and the first two-player book are on their way (CHECK.md, "While the two old books are on their way"): the menu's face to face, then our two books' halves, unread. Goes on after a stop.
#   L=folder BIN=target/release bash docs/research/runs/stack_sizes/shelf/halves.sh
set -euo pipefail
C="python3 $(dirname "$0")/check.py"; export PYTHONDONTWRITEBYTECODE=1
$C play two-50 menu
for s in think fcpa6; do ONLY=two-50 $C play two-50 $s; ONLY=six-25 $C play six-25 $s; done
for s in think-weak wide-t; do ONLY=two-50 $C play two-50 $s; ONLY=six-25 $C play six-25 $s; done
echo HALVES WHOLE
