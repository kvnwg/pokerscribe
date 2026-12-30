#!/bin/bash
# The test on the real files (../README.md, step 4), one free machine with 4 cores. $0. From the repository's root:
#   C=<the commit>; git fetch -q origin $C && git checkout -q --detach $C && TABLES=bot,formula COMMIT=$C MACHINE=1/3 BRANCH=claude/my-own bash docs/research/runs/two_gears/programs/real.sh
#   bash docs/research/runs/two_gears/programs/real.sh look            what it is doing
# All the rest is ../../three_in/programs/whole.sh's: it comes back at once, goes on after a stop, pushes its rows unread every 20 minutes and a headline at the end.
export SELF=docs/research/runs/two_gears/programs/real.sh R=docs/research/runs/two_gears PROGRAM=gears.py TITLE="TWO GEARS, THE REAL FILES" W=${W:-$HOME/two-gears}
exec bash "$(dirname "$0")/../../three_in/programs/whole.sh" "$@"
