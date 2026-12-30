#!/bin/bash
# Keeps a training alive that is larger than its memory limit ($0; PLAN.md, "The memory"). The kernel kills it at times although the compressed swap is almost
# empty: four threads that all ask for room at the limit can fail to find any page to move out. So this small program moves pages out early, once a second, and
# the training never stands at the limit. If it does all the same, it waits a second instead of being killed.
#   bash hold.sh [GROUP] [BYTES]     GROUP is the training's memory group (default: that of the running `practise`, waited for), BYTES the limit (13 GB)
# It ends when the training does. A running training can be taken over at any time: nothing of it is lost.
G=${1:-}; TOP=${2:-13000000000}; EARLY=$((TOP / 50)); STEP=$((TOP / 25)); R=/sys/fs/cgroup/memory
say() { echo "$(date -u +%FT%TZ) $*"; }
while [ -z "$G" ]; do
  p=$(pgrep -x practise | head -1); [ -z "$p" ] || G=$R$(awk -F: '$2 == "memory" {print $3}' "/proc/$p/cgroup")
  [ -n "$G" ] && [ "${G##*/}" != training ] && G=; [ -n "$G" ] || sleep 5
done
[ -w "$G/memory.limit_in_bytes" ] && [ -w "$G/memory.oom_control" ] || { say "no such group: $G"; exit 1; }
trap 'echo 0 > "$G/memory.oom_control"; say "end: $pushed times pages were moved out early, $waited times the training had to wait"' EXIT
trap 'exit 0' TERM INT
pushed=0 waited=0 idle=0
echo 1 > "$G/memory.oom_control"; echo "$TOP" > "$G/memory.limit_in_bytes" || { say "the limit can't be set"; exit 1; }
say "holds $G at $TOP bytes, moves out from $((TOP - EARLY)) on"
while [ "$idle" -lt 60 ]; do
  read -r used < "$G/memory.usage_in_bytes"; first=; read -r first < "$G/cgroup.procs"
  if [ -n "$first" ]; then idle=0; else idle=$((idle + 1)); fi
  if grep -q '^under_oom 1' "$G/memory.oom_control"; then      # somebody waits: a little more room wakes them, and the next lines take it back
    waited=$((waited + 1)); echo $((TOP + EARLY)) > "$G/memory.limit_in_bytes"
  fi
  if [ "$used" -gt $((TOP - EARLY)) ]; then
    # A limit under what is used: the kernel moves pages out in this program's time, and the old limit holds for the training until that is done.
    echo $((TOP - STEP)) > "$G/memory.limit_in_bytes" && pushed=$((pushed + 1)); echo "$TOP" > "$G/memory.limit_in_bytes"
  fi 2> /dev/null
  [ $((++n % 300)) != 0 ] || say "used $used, moved out $pushed times, waited $waited times"
  sleep 1
done
