#!/bin/bash
# THE QUEUE: a free machine takes its next job by itself. The list is jobs.txt beside this program on the manager's branch; the machine reads it anew before every job.
#   MACHINE=3 BRANCH=claude/my-own bash queue.sh      starts detached and comes back at once. After any stop, a new container too, the same line goes on; what is done isn't done again
#   bash ~/queue/queue.sh look | stop                 what it is doing | stops it (the job in work begins anew with the next start)
#   AFTER='a command'                                 it begins with the first job once this command succeeds (asked once a minute)
# A line of jobs.txt is  ID | MACHINES | COMMIT | WHAT . MACHINES: `3`, `1 2 10` or `all`. The queue's own tree (~/queue/tree) is at COMMIT, and WHAT runs in it with OUT (a folder of its own), N (the machine's number) and BRANCH:
#   path/of/a/script.sh WORDS      a script of that commit. What it leaves in OUT is pushed, unread: docs/research/runs/queue/rows/ID-N.tar.xz on BRANCH
#   @name WORDS                    the same with jobs/name.sh beside the list
#   kit path/of/a/kit.sh WORDS     a kit that starts detached, pushes its rows itself and knows `look`: the queue waits until it no longer runs; it was good if `look` then says ALL ITS ... ARE THERE
# X=Y words before all that are put into its environment (~~ in them is a blank), {N} is the machine's number and {COMMIT} the commit. `END` alone on a line: whoever has done his jobs is through. Without it he goes on looking, once a minute.
# A job that fails is tried once more, after the others; then the headline says FAILED TWICE, and the queue goes on.
set -uo pipefail
W=${W:-${HOME:?}/queue} LIST=${LIST:-claude/gifted-hypatia-gvgjrh} REMOTE=${REMOTE:-origin} AT=docs/research/runs/queue PAUSE=${PAUSE:-60} AFTER=${AFTER:-}; mkdir -p "$W/out" "$W/said" "$W/done" "$W/failed"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
runs() { [ -s "$W/pid" ] && [ -r "/proc/$(cat "$W/pid")/cmdline" ] && tr '\0' ' ' < "/proc/$(cat "$W/pid")/cmdline" | grep -q "queue.sh run"; }
case ${1:-} in
  look) tail -n 4 "$W/steps.txt"; echo "$(ls "$W/done" | wc -l) jobs done, $(find "$W/failed" -name '*.2' | wc -l) failed. Now $(date -u +%H:%M) UTC"
    if [ -e "$W/ended" ]; then echo "THE QUEUE HAS ENDED."; elif runs; then echo "It runs."; else echo "IT DOESN'T RUN: the start line again."; fi; exit 0;;
  stop) runs || { echo "It doesn't run."; exit 0; }; kill -- "-$(cat "$W/pid")"; sleep 2; runs && { echo "IT STILL RUNS"; exit 1; }; say "stopped on purpose; the start line goes on"; exit 0;;
  run) ;;
  "") [[ "${MACHINE:-}" =~ ^[0-9]+$ ]] && [ -n "${BRANCH:-}" ] && [ "$BRANCH" != main ] || { echo "NOT STARTED: MACHINE=3 BRANCH=claude/my-own"; exit 1; }
    runs && { echo "It runs already."; exit 0; }
    REPO=${REPO:-$(git rev-parse --show-toplevel 2>/dev/null)} && [ -n "$REPO" ] || { echo "NOT STARTED: from inside the repository, or with REPO=its folder"; exit 1; }
    [ "$0" -ef "$W/queue.sh" ] || cp "$0" "$W/queue.sh"
    rm -f "$W/ended"; export W LIST REMOTE PAUSE AFTER MACHINE BRANCH REPO; setsid nohup bash "$W/queue.sh" run >> "$W/program.txt" 2>&1 < /dev/null & echo $! > "$W/pid"; say "machine $MACHINE: started"; exit 0;;
  *) echo "look, stop or nothing"; exit 2;;
esac
# --- the detached part ---
echo $$ > "$W/pid"; cd "$REPO" || exit 1; GIT=(git -c gc.auto=0 -c maintenance.auto=false)
push() ( # HEADLINE [FILE PATH]: on top of what BRANCH holds, without touching a checkout
  export GIT_INDEX_FILE=$W/index
  for wait in 2 4 8 16 32 0; do
    "${GIT[@]}" fetch -q "$REMOTE" "+refs/heads/$BRANCH:refs/kit/queue-mine" && git read-tree refs/kit/queue-mine && { [ -z "${2:-}" ] || git update-index --add --cacheinfo "100644,$(git hash-object -w "$2"),$3"; } &&
      new=$(git commit-tree "$(git write-tree)" -p refs/kit/queue-mine -m "$1") && "${GIT[@]}" push -q "$REMOTE" "$new:refs/heads/$BRANCH" && exit 0
    sleep $wait
  done; exit 1
) >> "$W/push.txt" 2>&1
work() { # ID COMMIT WHAT...
  local id=$1 commit=$2 tree=$W/tree kit= script also=(); shift 2
  { git cat-file -e "$commit^{commit}" 2>/dev/null || "${GIT[@]}" fetch -q "$REMOTE" "$commit"; } && { [ -e "$tree/.git" ] || { git worktree prune; git worktree add -q --detach "$tree" "$commit"; }; } && git -C "$tree" reset -q --hard && git -C "$tree" checkout -q -f --detach "$commit" || return 1
  rm -rf "${W:?}/out/$id"; mkdir -p "$W/out/$id"
  while [[ "${1:-}" =~ ^[A-Z_]+= ]]; do also+=("${1//~~/ }"); shift; done
  [ "${1:-}" != kit ] || { kit=1; shift; }
  script=${1:?nothing to do}; shift
  if [ "${script:0:1}" = @ ]; then git show "refs/kit/queue:$AT/jobs/${script:1}.sh" > "$W/said/$id.sh" && script=$W/said/$id.sh || return 1; fi
  does() ( cd "$tree" && exec env -u MACHINE -u W -u LIST -u REMOTE -u PAUSE -u AFTER -u REPO OUT="$W/out/$id" N="$MACHINE" BRANCH="$BRANCH" ${also[@]+"${also[@]}"} bash "$script" "$@" )
  does "$@" || return 1
  [ -n "$kit" ] || return 0
  while grep -q "^It runs" <<< "$(does look)"; do sleep "$PAUSE"; done      # with the job's own X=Y words: some kits have a folder for each set of them
  grep -E "ALL ITS [A-Z ]*ARE THERE" <<< "$(does look)"; }
[ -z "$AFTER" ] || { say "it waits for: $AFTER"; until bash -c "$AFTER" > /dev/null 2>&1; do sleep "$PAUSE"; done; say "the wait is over"; }
push "QUEUE, MACHINE $MACHINE: IT BEGINS, $(df -BG --output=avail "$W" | tail -n 1 | tr -d ' G') GB of disk are free" || say "THE FIRST PUSH DIDN'T GO THROUGH"
idle=
while :; do
  "${GIT[@]}" fetch -q "$REMOTE" "+refs/heads/$LIST:refs/kit/queue" 2>> "$W/push.txt" && git show "refs/kit/queue:$AT/jobs.txt" > "$W/jobs.new" 2>> "$W/push.txt" && mv "$W/jobs.new" "$W/jobs.txt"; touch "$W/jobs.txt"
  next=; again=
  while IFS='|' read -r id who commit words; do
    id=$(echo $id) who=" $(echo $who) " commit=$(echo $commit)
    [[ "$id" =~ ^[a-z0-9.-]+$ && "$commit" =~ ^[0-9a-f]{40}$ ]] && { [ "$who" = " all " ] || [[ "$who" == *" $MACHINE "* ]]; } && [ ! -e "$W/done/$id" ] && [ ! -e "$W/failed/$id.2" ] || continue
    words=${words//\{N\}/$MACHINE} words=${words//\{COMMIT\}/$commit}
    if [ -e "$W/failed/$id.1" ]; then again=${again:-$id|$commit|$words}; else next=$id'|'$commit'|'$words; break; fi
  done < "$W/jobs.txt"
  next=${next:-$again}
  if [ -z "$next" ]; then
    ! grep -qx "END" "$W/jobs.txt" || { say "ALL ITS JOBS ARE DONE"; push "QUEUE, MACHINE $MACHINE: ALL ITS JOBS ARE DONE"; touch "$W/ended"; exit 0; }
    [ -n "$idle" ] || { say "nothing to do; it looks again every $PAUSE seconds"; idle=1; }; sleep "$PAUSE"; continue
  fi
  idle=; IFS='|' read -r id commit words <<< "$next"; say "$id begins"; from=$(date +%s)
  if work "$id" "$commit" $words >> "$W/said/$id.txt" 2>&1 < /dev/null; then
    rows=; if [ -n "$(ls -A "$W/out/$id")" ]; then rows=$W/$id.tar.xz; tar -C "$W/out/$id" -cJf "$rows" .; fi
    touch "$W/done/$id"; say "$id done, $((($(date +%s) - from) / 60)) minutes"; push "QUEUE, MACHINE $MACHINE: $id IS THERE" $rows ${rows:+$AT/rows/$id-$MACHINE.tar.xz} || say "THE PUSH OF $id DIDN'T GO THROUGH"
  elif [ -e "$W/failed/$id.1" ]; then touch "$W/failed/$id.2"; say "$id FAILED TWICE"; push "QUEUE, MACHINE $MACHINE: $id FAILED TWICE: $(tail -c 200 "$W/said/$id.txt" | tr '\n' ' ')"
  else touch "$W/failed/$id.1"; say "$id FAILED; once more after the others"; fi
done
