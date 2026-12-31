#!/bin/bash
# free.sh: the strikes of ../planning_cheat.md on the real files, B and B that plans ahead, one of ours among four real strangers. One of N free machines (4 cores, 15 GB), $0.
#   COMMIT=... MACHINE=3/6 STRANGERS="small second" BRANCH=claude/my-own bash docs/research/runs/council/rest/planning_cheat/free.sh     starts it detached; the same line goes on after a stop
#   bash docs/research/runs/council/rest/planning_cheat/free.sh look                                                                    what it is doing
# All the rest is ../../alone/told_cheat/cheat.sh's. MINUTES=70 unless said otherwise; packs go unread to planning_cheat/rows/ on BRANCH every 15 minutes.
FORM=ahead exec bash "$(dirname "$0")/../../alone/told_cheat/cheat.sh" "$@"
