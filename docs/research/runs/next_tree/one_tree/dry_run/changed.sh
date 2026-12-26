#!/bin/bash
# Has anything that is built or run on the rented machine changed since the newest last look at a tree? $0, a few seconds, on the Mac or anywhere:
#   bash docs/research/runs/next_tree/one_tree/dry_run/changed.sh five       (or wide; or finer, for a launch with finer cards, whose own two files are left out for the others)
# It takes the commit from the reports of the machine that runs the last looks (elsewhere.sh, dry_run/reports/steps.txt on its branch; another branch
# as the second word), and compares it with this checkout by content. What it leaves out isn't built or run there: the home bot, the Python door, the
# kits' tests, texts. The trainer is built from every other crate.
set -uo pipefail
FORM=${1:?five, wide or finer}; BRANCH=${2:-claude/exam-thinker-lines-5}; H=docs/research/runs/next_tree/one_tree/dry_run
cd "$(dirname "$0")/../../../../../.." || exit 1
# OWN is never empty: a Mac's bash is 3.2, which takes an empty list for an unset name and stops there.
case "$FORM" in five|wide) OWN=(':!tools/full_size/finer.py' ':!tools/full_size/finer_job.py');; finer) OWN=(':!*.md');; *) echo "the word is five, wide or finer"; exit 1;; esac
# Without the two switches a fetch can start Git's own tidying, which writes the packs anew: gigabytes that a small disk may not have.
fetch() { git -c gc.auto=0 -c maintenance.auto=false fetch -q origin "$1"; }
fetch "$BRANCH" || { echo "$FORM: GitHub can't be reached"; exit 1; }
LOOK=$(git show "FETCH_HEAD:$H/reports/steps.txt" | sed -n "s/.*THE LAST LOOK HAS PASSED: $FORM, commit \([0-9a-f]\{40\}\).*/\1/p" | tail -1)
[ -n "$LOOK" ] || { echo "$FORM: NO LAST LOOK YET on $BRANCH"; exit 1; }
git cat-file -e "$LOOK^{commit}" 2> /dev/null || fetch "$LOOK" || { echo "$FORM: the last look's commit $LOOK isn't on GitHub"; exit 1; }
SEEN=$(git diff --stat "$LOOK" -- engine tools/big_tree tools/cloud tools/fast_trainer tools/full_size tools/going_on tools/hands_file tools/multiway_guard.py \
  tools/s1b_b tools/s1b_bp2 tools/s1b_r0s ':!engine/crates/play/*' ':!engine/crates/py/*' ':!tools/*/tests/*' ':!*.md' "${OWN[@]}") || exit 1
[ -z "$SEEN" ] && { echo "$FORM: NOTHING HAS CHANGED since the last look on $LOOK"; exit 0; }
echo "$SEEN"; echo "$FORM: CHANGED since the last look on $LOOK. One more last look first (dry_run/README.md)"; exit 1
