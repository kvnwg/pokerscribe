#!/usr/bin/env bash
# Runs a command under one of the latency load conditions Kevin approved (2 Dec 2026), now
# optional diagnostics (docs/research/README.md, "Decision speed"). For the reference machine (a
# c4a-highcpu-64, Linux with cgroup v2, run as root); --dry-run prints the plan anywhere.
#
#   tools/latency/condition.sh CONDITION --cores 0-15 --w-bytes BYTES [--dry-run] -- COMMAND...
#
# CONDITION: D, C50, C100, CA, M125, M105 or C50+M105.
#   D      the command alone on its cores (a cpuset), no memory limit
#   C50    plus stress-ng with half as many busy threads as cores, pinned to the same cores
#   C100   plus as many busy threads as cores, on the same cores
#   CA     two copies of the command at once on the same cores
#   M125   memory.max = 1.25 x W, swap off for the cgroup
#   M105   memory.max = 1.05 x W, swap off for the cgroup
#   C50+M105  C50's load and M105's limit together
# W (--w-bytes) is the agent's peak resident memory measured under D. The limit counts the
# page cache, so memory-mapped files can be evicted and faulted back: the run's report
# reads the cgroup's memory.events and memory.stat to show whether there was pressure.
#
# In COMMAND, {cgroup} becomes the cgroup's directory (pass it as `--cgroup {cgroup}`),
# {condition} the condition and {copy} the copy number (1, or 1 and 2 under CA).
set -euo pipefail

usage() { sed -n '2,22p' "$0" | sed 's/^# \{0,1\}//'; exit 2; }

[[ $# -ge 1 ]] || usage
cond="$1"; shift
cores=""; w=""; dry=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --cores) cores="$2"; shift 2 ;;
    --w-bytes) w="$2"; shift 2 ;;
    --dry-run) dry=1; shift ;;
    --) shift; break ;;
    *) usage ;;
  esac
done
[[ $# -ge 1 && -n "$cores" ]] || usage
# A searcher whose multiway setting is faulty must not run (the message names the plan's line).
python3 "$(dirname "${BASH_SOURCE[0]}")/../multiway_guard.py" "$@" || exit 2

# Number of cores in a list such as 0-15 or 0-7,16-23.
ncores=0
IFS=',' read -ra parts <<< "$cores"
for p in "${parts[@]}"; do
  if [[ "$p" == *-* ]]; then ncores=$(( ncores + ${p#*-} - ${p%-*} + 1 )); else ncores=$(( ncores + 1 )); fi
done

stress=0; copies=1; factor=""
case "$cond" in
  D) ;;
  C50) stress=$(( ncores / 2 )) ;;
  C100) stress=$ncores ;;
  CA) copies=2 ;;
  M125) factor=125 ;;
  M105) factor=105 ;;
  C50+M105) stress=$(( ncores / 2 )); factor=105 ;;
  *) echo "unknown condition $cond" >&2; usage ;;
esac
limit="max"
if [[ -n "$factor" ]]; then
  [[ -n "$w" ]] || { echo "$cond needs --w-bytes (peak resident memory under D)" >&2; exit 2; }
  limit=$(( w * factor / 100 ))
fi

name="pokerscribe-latency-${cond/+/-}-$$"
cg="/sys/fs/cgroup/$name"
cmd_for() { # copy number -> the command with its tokens replaced
  local out=() a
  for a in "${@:2}"; do
    a="${a//\{cgroup\}/$cg}"; a="${a//\{condition\}/$cond}"; a="${a//\{copy\}/$1}"
    out+=("$a")
  done
  printf '%q ' "${out[@]}"
}

echo "condition $cond: cores $cores ($ncores), memory.max $limit, stress threads $stress, copies $copies"
echo "cgroup $cg"
if [[ $stress -gt 0 ]]; then
  echo "load: stress-ng --cpu $stress --cpu-method matrixprod --taskset $cores"
fi
for c in $(seq 1 $copies); do echo "copy $c: $(cmd_for "$c" "$@")"; done
[[ $dry -eq 0 ]] || exit 0

[[ -f /sys/fs/cgroup/cgroup.controllers ]] || { echo "cgroup v2 is needed" >&2; exit 1; }
[[ $(id -u) -eq 0 ]] || { echo "run as root" >&2; exit 1; }
command -v stress-ng >/dev/null || [[ $stress -eq 0 ]] || { echo "stress-ng is needed" >&2; exit 1; }

echo "+cpuset +memory" > /sys/fs/cgroup/cgroup.subtree_control
mkdir "$cg"
echo "$cores" > "$cg/cpuset.cpus"
echo 0 > "$cg/cpuset.mems"
echo "$limit" > "$cg/memory.max"
[[ "$limit" == max ]] || echo 0 > "$cg/memory.swap.max"

spid=""
cleanup() {
  [[ -z "$spid" ]] || kill "$spid" 2>/dev/null || true
  wait 2>/dev/null || true
  echo "memory.events:"; cat "$cg/memory.events" 2>/dev/null || true
  rmdir "$cg" 2>/dev/null || true
}
trap cleanup EXIT

if [[ $stress -gt 0 ]]; then
  stress-ng --cpu "$stress" --cpu-method matrixprod --taskset "$cores" --timeout 0 --quiet &
  spid=$!
  sleep 2
fi

pids=()
orig=("$@")
for c in $(seq 1 $copies); do
  eval "run=($(cmd_for "$c" "${orig[@]}"))"
  bash -c 'echo $$ > "$0/cgroup.procs"; exec "$@"' "$cg" "${run[@]}" &
  pids+=($!)
done
status=0
for p in "${pids[@]}"; do wait "$p" || status=$?; done
exit $status
