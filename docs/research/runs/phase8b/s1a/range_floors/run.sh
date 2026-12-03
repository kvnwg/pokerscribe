#!/bin/bash
# Range floors (ROADMAP 4.1 item 3, #29): the lab count, $0, a 4-core container, 2 Dec 2026.
# The file is the S1a free check's index run I (k10 six-lean, 100 big blinds, 64M iterations,
# `../free_check`; sha256 40a587ea95561128...). The turn solves time on 4 threads.
set -euo pipefail
I=${I:?the free check index file I (strategy-64000000.bps)}
SEARCH=${SEARCH:-engine/target/release/search}
"$SEARCH" table-ranges --strategy "$I" --hands 2000 --seed 1 --spots 4 --threads 4 --out lab.json
