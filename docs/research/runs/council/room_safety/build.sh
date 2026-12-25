#!/bin/bash
# The lab build of README.md: this branch, the council's room and the outside bot's small file, with the words of a trial in a council's name.
#   bash build.sh FOLDER TARGET               FOLDER: a new worktree, never pushed. Programs: TARGET/release/examples
#   PEOPLE=1 bash build.sh FOLDER TARGET      the same with the fifth kind of model, single people (`kinds=GTDRP`, `voice=0.5`), for the next version
set -euo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../.." && pwd); ROOM=${ROOM:-87c3a6d2} SMALL=${SMALL:-e6306d75}
# claude/people-kind-1 has the room and the small file in it already
if [ -n "${PEOPLE:-}" ]; then parts=(c44cb043) patches=(with_people.diff); else parts=("$ROOM" "$SMALL") patches=(on_room.diff softer.diff); fi
git -C "$ROOT" worktree add --detach "$1" HEAD; cd "$1"
for x in "${parts[@]}"; do
  git -c user.name=lab -c user.email=lab@localhost merge -q --no-edit "$x" || {
    # only pages and the seeds' list may clash, and no program here reads the merged ones
    clash=$(git diff --name-only --diff-filter=U); [ -z "$(grep -v ^docs/research/ <<< "$clash")" ] || exit 1
    git checkout --ours $clash; git add $clash; git -c user.name=lab -c user.email=lab@localhost commit -q --no-edit; }
done
# softer.diff: the words rich=, bluffs=, folds=, calls= and weak=, and this job's seeds. with_people.diff has all of it, and a line of notes there also holds
# what the player has been through, because the moods of single people come from it
for x in "${patches[@]}"; do
  [ $x = on_room.diff ] && grep -q 'pub trial: Trial' engine/crates/council/src/agent.rs && continue
  git apply "$D/$x"
done
cd engine && CARGO_TARGET_DIR=$2 cargo build --release -p council --examples
