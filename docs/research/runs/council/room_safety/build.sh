#!/bin/bash
# The lab build of README.md: this branch, the council's room and the outside bot's small file, with the words of a trial in a council's name.
#   bash build.sh FOLDER TARGET        FOLDER: a new worktree, never pushed. Programs: TARGET/release/examples
set -euo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../.." && pwd); ROOM=${ROOM:-87c3a6d2} SMALL=${SMALL:-e6306d75}
git -C "$ROOT" worktree add --detach "$1" HEAD; cd "$1"
for x in "$ROOM" "$SMALL"; do
  git -c user.name=lab -c user.email=lab@localhost merge -q --no-edit "$x" || {
    # only the seeds' list may clash, and no program here reads the merged one
    [ "$(git diff --name-only --diff-filter=U)" = docs/research/seeds.json ] || exit 1
    git checkout --ours docs/research/seeds.json; git add docs/research/seeds.json; git -c user.name=lab -c user.email=lab@localhost commit -q --no-edit; }
done
grep -q 'pub trial: Trial' engine/crates/council/src/agent.rs || git apply "$D/on_room.diff"
git apply "$D/softer.diff"      # the words rich=, bluffs=, folds=, calls= and weak=, and this job's seeds in the room's program
cd engine && CARGO_TARGET_DIR=$2 cargo build --release -p council --examples
