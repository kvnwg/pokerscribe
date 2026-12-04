#!/bin/bash
# C's judged runs of the lab no-worse check (PLAN.md, "The go and the sizes"):
#   run_judged.sh C
# Build and agents as Amendment 3: 4add526 (search, bindings, tools), lab_n.bps and its leaf
# tables, both arms reading never-all-in+near-all-in. The sizes are the rule's from C's pilot.
# - P: compare.py C 600 --base S, one process a table, seeds 1,301,611 + i.
# - L: LBR6-wide-T, 1,000 deals, --threads 4, seed 1,301,632, against C and against S.
# - R: P again on seeds 1,301,621 + i, started only once P has passed.
# P and L run together: L's two arms and two tables at a time (at most four processes), all at
# nice 10, below S1b's judged runs. read.py reads a condition once all its files exist.
#
# Stops (PLAN.md, "Reading" and "Sizes", and Amendment 1). A condition that misses stops
# everything: no more hands or deals, and any piece still running is killed. So does a
# systematic problem:
# - a piece that fails;
# - an illegal action;
# - more than 1% of the decisions asked that the engine couldn't replay;
# - a problem that stops a run under Amendment 1;
# - C losing to S by more than 3 SE.
# STOP in the output folder holds the reason, and a later start refuses while it is there.
#
# Restart-safe: a piece whose file exists never runs again, and one killed before its end
# reruns from its start (it plays the same hands). A second start refuses while a run (or a
# piece of it) still holds the lock; a start after the machine restarted clears the old run's
# process ids, which the new machine may have given to other processes. Paths as laid out in
# the worker's scratchpad (as run_pilot.sh). The seeds and sizes can be overridden only for a
# test of the script on other seeds (JUDGED_TEST=1).
set -uo pipefail
V=${1:?C}
[ "$V" = C ] || { echo "only C has the manager's go" >&2; exit 2; }
H=$(dirname "$(realpath "$0")")
SP=$(dirname "$H")
L=$SP/s1b_lab                           # the lab files and their leaf tables
REPO=$SP/wt4add526                      # main at #192's merge
SRCH=$L/bin/search.4add526              # built from it (--locked)
PYB=$SP/py4add526                       # its bindings, on PYTHONPATH only
READ=never-all-in+near-all-in
T=/root/abstraction/k10
PBASE=1301611; RBASE=1301621; LSEED=1301632; NV=600; NL=1000
OUT=$H/judged_$V
if [ "${JUDGED_TEST:-0}" = 1 ]; then
  PBASE=${TEST_PBASE:?}; RBASE=${TEST_RBASE:?}; LSEED=${TEST_LSEED:?}; NV=${TEST_NV:?}
  NL=${TEST_NL:?}; OUT=${TEST_OUT:?}
fi
ROUT=${OUT}_R
RUN=$OUT/running
mkdir -p "$OUT" "$ROUT" "$RUN"
exec 9> "$OUT/lock"
flock -n 9 || { echo "a run of $V is already going" >&2; exit 1; }
rm -f "$RUN"/*.pid
BF=lab_n.bps
S="search6:$BF?read=$READ&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&leaf=$BF.leaf&map=1"
VN="$S&leaf-values=f16"
READPY=$REPO/docs/research/runs/phase8b/leaf_load/read.py
cd "$L"

log() { local m=${1//\"/\'}; echo "{\"step\":\"${m//$'\n'/ }\",\"at\":\"$(date -u +%FT%TZ)\"}" >> "$OUT/steps.jsonl"; }

stop() { # REASON: records it, then kills every piece still running
  echo "$1" >> "$OUT/STOP"
  log "STOP: $1"
  local f
  for f in "$RUN"/*.pid; do
    [ -f "$f" ] && kill -TERM -- "-$(cat "$f")" 2> /dev/null
  done
}

check_p() { # DIR TABLE: what in the table's output stops the run, if anything
  (cd "$REPO" && python3 - "$1" "$2" "$READPY" <<'EOF'
import importlib.util, os, re, sys
run, t, path = sys.argv[1:]
spec = importlib.util.spec_from_file_location("readpy", path)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
out = [s for s in m.read_problems(run)["stops"] if s.startswith(t + ":")]
text = open(os.path.join(run, f"P-{t}.out")).read()
asked = re.findall(r"asked (\d+) times, (\d+) the engine could not replay", text)
if not asked:
    out.append(f"{t}: no replay count in compare.py's output")
for a, b in asked:
    if int(b) * 100 > int(a):
        out.append(f"{t}: {b} of {a} decisions not replayed")
print("; ".join(out))
EOF
  )
}

check_l() { # NAME: an illegal action in an LBR6 arm stops the run
  python3 - "$OUT/$1.json" <<'EOF'
import json, sys
d = json.load(open(sys.argv[1]))
bad = {k: d.get(k) for k in ("illegal_lbr6", "illegal_opponents") if d.get(k) != 0}
print(f"{sys.argv[1].split('/')[-1]}: {bad}" if bad else "")
EOF
}

judge() { # DIR KIND (P or R): reads a condition; prints "pass" or the reason it stops
  (cd "$REPO" && python3 "$READPY" "$1" --label "C $2" > "$1/read.json") || { echo "read.py failed"; return; }
  python3 - "$1/read.json" <<'EOF'
import json, sys
d = json.load(open(sys.argv[1]))
p = d["P"]
if "missing" in p:
    print(f"files missing {p['missing']}")
elif d["problems"]["stops"]:
    print(f"problems {d['problems']['stops']}")
elif p["x"] < -3 * p["se"]:
    print(f"C loses to S by more than 3 SE ({p['x']:+.2f} ± {p['se']:.2f})")
elif not p["passes"]:
    print(f"misses the bar (x {p['x']:+.2f} ± {p['se']:.2f}, x - 2.5 SE {p['x_minus_2_5se']:+.2f})")
else:
    print("pass")
EOF
}

piece() { # NAME DIR BASE: runs it unless its file exists
  local n=$1 dir=$2 base=$3 f code
  [ -f "$OUT/STOP" ] && return 1
  case $n in P-*) f=$dir/$n.json ;; L-*) f=$dir/$n.csv ;; esac
  [ -f "$f" ] && return 0
  rm -f "$dir/$n".*
  log "$(basename "$dir") $n: start"
  local t0=$SECONDS
  case $n in
    P-*)
      local tb=${n#P-} i
      i=$(cd "$REPO" && python3 -c "import sys; sys.path.insert(0, 'tools'); import simulate; print(simulate.TUNING_TABLES.index('$tb'))")
      setsid bash -c '{ time PYTHONPATH="$0" nice -n 10 python3 "$1/tools/compare.py" "$2" "$3" --base "$4" \
          --tables "$5" --seed "$6" --jobs 1 --save "$7.part" > "$7.out" 2> "$7.err" ; } 2> "$7.time"' \
          "$PYB" "$REPO" "$VN" "$NV" "$S" "$tb" "$((base + i))" "$dir/$n" &
      ;;
    L-*)
      local against=$S
      [ "$n" = L-V ] && against=$VN
      setsid bash -c '{ time nice -n 10 "$0" lbr6 --against "$1" --settings wide-t --players 6 --deals "$2" \
          --seed "$3" --threads 4 --tables "$4" --out "$5.json" --deal-rows "$5.part" > "$5.out" \
          2> "$5.err" ; } 2> "$5.time"' "$SRCH" "$against" "$NL" "$LSEED" "$T" "$dir/$n" &
      ;;
  esac
  local pid=$!
  echo "$pid" > "$RUN/$(basename "$dir")-$n.pid"
  wait "$pid"; code=$?
  rm -f "$RUN/$(basename "$dir")-$n.pid"
  log "$(basename "$dir") $n: exit $code, $((SECONDS - t0)) s"
  [ -f "$OUT/STOP" ] && return 1
  if [ $code -ne 0 ]; then stop "$n in $(basename "$dir") failed (exit $code)"; return 1; fi
  mv "$dir/$n.part" "$f"
  local why
  case $n in
    P-*) why=$(check_p "$dir" "${n#P-}") ;;
    L-*) why=$(check_l "$n") ;;
  esac
  [ -n "$why" ] && { stop "$why"; return 1; }
  return 0
}

l_condition() { # L's two arms together, then its reading
  piece L-V "$OUT" 0 & local a=$!
  piece L-S "$OUT" 0 & local b=$!
  wait $a; wait $b
  [ -f "$OUT/STOP" ] && return
  (cd "$REPO" && python3 "$READPY" "$OUT" --label "C L" > "$OUT/read_L.json")
  local z
  z=$(python3 -c "import json; l = json.load(open('$OUT/read_L.json'))['L']; print('pass' if l.get('passes') else ('misses: ' + json.dumps(l)[:300]))")
  log "L: $z"
  [ "$z" = pass ] || stop "L $z"
}

tables() { # DIR BASE: the seven tables, two at a time
  local tb
  for tb in $TABLES; do echo "P-$tb"; done | xargs -P 2 -I{} bash -c 'piece {} "$0" "$1"' "$1" "$2"
}

export -f piece log stop check_p check_l
export OUT ROUT RUN REPO SRCH PYB T NV NL LSEED S VN L READPY

if [ -f "$OUT/STOP" ]; then
  echo "stopped before: $(cat "$OUT/STOP")" >&2
  exit 1
fi
TABLES=$(cd "$REPO" && python3 -c "import sys; sys.path.insert(0, 'tools'); import simulate; print(' '.join(simulate.TUNING_TABLES))")
log "start C: commit $(git -C "$REPO" rev-parse --short HEAD)$(git -C "$REPO" status --porcelain | grep -q . && echo ' (dirty)'), search $(sha256sum "$SRCH" | cut -c1-16), bindings $(sha256sum "$PYB"/pokerscribe_engine/*.so | cut -c1-16), $BF $(sha256sum "$BF" | cut -c1-16), leaf $(sha256sum "$BF.leaf" | cut -c1-16), read=$READ, N_V $NV, N_L $NL, seeds P $PBASE + i, R $RBASE + i, L $LSEED"

l_condition &
LC=$!

tables "$OUT" "$PBASE"
if [ ! -f "$OUT/STOP" ]; then
  verdict=$(judge "$OUT" P)
  log "P: $verdict"
  [ "$verdict" = pass ] || stop "P: $verdict"
fi
if [ ! -f "$OUT/STOP" ]; then
  tables "$ROUT" "$RBASE"
  if [ ! -f "$OUT/STOP" ]; then
    verdict=$(judge "$ROUT" R)
    log "R: $verdict"
    [ "$verdict" = pass ] || stop "R: $verdict"
  fi
fi
wait $LC
if [ -f "$OUT/STOP" ]; then
  log "C: fails or stopped: $(tr '\n' ' ' < "$OUT/STOP")"
  exit 1
fi
(cd "$REPO" && python3 "$READPY" "$OUT" --label "C" > "$OUT/read.json")
log "C: passes (P, L and R)"
