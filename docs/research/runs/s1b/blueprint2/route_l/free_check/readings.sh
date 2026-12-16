#!/bin/bash
# The free check's readings (PLAN.md section 8, items (i) to (vi)), as plan.json pre-registers
# them: after both trainings, in this container, one step after the other on its four cores.
# Every step is skipped when its result is there, so the script can be stopped and run again
# (a stopped step plays again from its start; nothing is read twice: summarize.py reads the
# results once they are all in). Small results go to results/readings/, big files to $FC.
#
#   bash readings.sh                      # the readings, at plan.json's sizes
#   FC=DIR REC=DIR bash readings.sh       # the same on files trained elsewhere (amendment 1)
#   DRY=1 DRY_OUT=DIR VLM=F C=F VLM16=F C16=F BR6_VLM=F BR6_C=F [sizes] bash readings.sh
#
# DRY=1 is the dry run: stand-in files, small sizes (HANDS, DEALS_E, DEALS_A, BR6_ITERS,
# VALUE_HANDS, LEAF_DEALS, S_HANDS, COUNT_DEALS), results in DRY_OUT; nothing is checked against
# the trainings' records. A judged run takes plan.json's sizes, files and binaries or stops.
# REC is the folder of the trainings' records (RUN/train.jsonl, the "done" lines with each stage
# file's sha256): results/ for this container's trainings, results/cloud/ for the cloud's
# (plan.json, amendment 1: the relay's sha256s, checked against the bucket's).
# ONLY names the items this run does (plan.json, amendment 3: the readings split between two
# containers, the same commands, sizes, seeds, binaries and threads on each), e.g. ONLY=v on the
# second container and ONLY="i ii iii iv vi" here; the checks below then cover the files and
# builds those items use. Unset, it is all six, in order: the run as pre-registered.
set -euo pipefail
ONLY=${ONLY:-i ii iii iv v vi}
for x in $ONLY; do
  case $x in i|ii|iii|iv|v|vi) ;; *) echo "ONLY: no item '$x' (i, ii, iii, iv, v, vi)"; exit 2;; esac
done
on() { [[ " $ONLY " == *" $1 "* ]]; }
FC=${FC:-/root/fc}
K10=${K10:-/root/abstraction/k10}
PY=${PY:-python3}
W=$(dirname "$(realpath "$0")")
REC=${REC:-$W/results}
REPO=$(cd "$W/../../../../../../.." && pwd)
DRY=${DRY:-0}
want() { "$PY" -c "import json,sys; p=json.load(open('$W/plan.json')); print(eval(sys.argv[1]))" "$1"; }
RULES=$(want "p['read_rules']")
TABLES=(mixed stations nits tags lags maniacs fish247)
if [ "$DRY" = 1 ]; then
  OUT=${DRY_OUT:?}; SAVES=$OUT/saves; BIG=$OUT/big
  : "${VLM:?}" "${C:?}" "${VLM16:?}" "${C16:?}" "${BR6_VLM:?}" "${BR6_C:?}"
  HANDS=${HANDS:-12}; DEALS_E=${DEALS_E:-8}; DEALS_A=${DEALS_A:-64}; BR6_ITERS=${BR6_ITERS:-200000}
  VALUE_HANDS=${VALUE_HANDS:-2000}; LEAF_DEALS=${LEAF_DEALS:-200}; S_HANDS=${S_HANDS:-6}
  COUNT_DEALS=${COUNT_DEALS:-4}
else
  OUT=$W/results/readings; SAVES=$FC/saves; BIG=$FC
  VLM=$FC/runs/Vlm/strategy-1024000000.bps; C=$FC/runs/C/strategy-1024000000.bps
  VLM16=$FC/runs/Vlm/strategy-16000000.bps; C16=$FC/runs/C/strategy-16000000.bps
  BR6_VLM=$VLM; BR6_C=$C
  HANDS=$(want "p['items']['i']['hands_a_table']"); DEALS_E=$(want "p['items']['ii']['deals']")
  DEALS_A=$(want "p['items']['iii']['deals']"); BR6_ITERS=$(want "p['items']['iv']['iterations']")
  VALUE_HANDS=$(want "p['items']['iv']['value_hands_a_seat']"); LEAF_DEALS=$(want "p['items']['v']['leaf_deals']")
  S_HANDS=$(want "p['items']['v']['hands_a_table']"); COUNT_DEALS=$(want "p['items']['v']['count_deals']")
fi
mkdir -p "$OUT" "$SAVES" "$OUT/vi" "$BIG/br6" "$BIG/vi"
log() { echo "{\"step\":\"$1\",\"at\":\"$(date -u +%FT%TZ)\",\"host\":\"$(hostname)\"${2:+,$2}}" >> "$OUT/steps.jsonl"; }
stop() { echo "STOP: $*"; log "STOP: $*"; exit 2; }
sha() { sha256sum "$1" | cut -c1-64; }

# A process group's memory in KiB: the sum of its processes' proportional set sizes (a page
# shared by k of them, as a mapped strategy file is, counts 1/k in each).
pss() {
  local s=0 p v
  for p in $(ps -e -o pid=,pgid= | awk -v g="$1" '$2 == g {print $1}'); do
    v=$(awk '/^Pss:/ {print $2}' "/proc/$p/smaps_rollup" 2>/dev/null || true)
    s=$(( s + ${v:-0} ))
  done
  echo "$s"
}

# A step's command in its own process group: the seconds and the group's peak memory (pss, every
# 5 s) go to steps.jsonl; a failed command stops the readings (a function failure).
run() { # name, then the command; stdout to $STDOUT, stderr to $STDERR
  local name=$1; shift
  local t0 peak=0 now rc
  t0=$(date +%s)
  log "$name"
  setsid "$@" > "$STDOUT" 2> "$STDERR" &
  local pid=$!
  while kill -0 "$pid" 2>/dev/null; do
    now=$(pss "$pid")
    [ "$now" -gt "$peak" ] && peak=$now
    sleep 5
  done
  rc=0; wait "$pid" || rc=$?
  log "$name done" "\"exit\":$rc,\"seconds\":$(( $(date +%s) - t0 )),\"peak_pss_kib\":$peak"
  [ "$rc" = 0 ] || stop "$name failed (exit $rc, $STDERR)"
}

# --- the checks: files, binaries, tools as plan.json names them ---------------------------------
# Each item's files and builds: (i) to (iv) the two 1,024M files, (v) Vlm's, (vi) all four;
# the training build for (i) and (vi) (bindings), (ii) (lbr6), (iii) and (iv) (blueprint); the
# reading build for (v). All six (ONLY unset) check everything, as before.
if [ "$DRY" != 1 ]; then
  files=""
  if on i || on ii || on iii || on iv; then files="$files Vlm:1024000000 C:1024000000"; fi
  if on v; then files="$files Vlm:1024000000"; fi
  if on vi; then files="$files Vlm:16000000 C:16000000 Vlm:1024000000 C:1024000000"; fi
  for x in $(printf '%s\n' $files | sort -u); do
    run=${x%%:*}; until=${x##*:}
    f=$FC/runs/$run/strategy-$until.bps
    rec=$("$PY" -c "
import json, os
r='$REC/$run/train.jsonl'
s=[json.loads(l) for l in open(r) if '\"done\"' in l] if os.path.exists(r) else []
s=[d['sha256'] for d in s if d.get('done')==$until]
print(s[-1] if s else '')")
    [ -n "$rec" ] && [ "$(sha "$f")" = "$rec" ] || stop "$f: sha256 differs from $REC/$run/train.jsonl's record"
  done
  if on iii || on iv; then
    [ "$(sha "$FC/bin/blueprint")" = "$(want "p['binaries']['training']['blueprint']")" ] || stop "blueprint differs from plan.json"
  fi
  if on ii; then
    [ "$(sha "$FC/bin/lbr6")" = "$(want "p['binaries']['training']['lbr6']")" ] || stop "lbr6 differs from plan.json"
  fi
  if on i || on vi; then
    [ "$(sha "$FC/pe/pokerscribe_engine.abi3.so")" = "$(want "p['binaries']['training']['bindings']")" ] \
      || stop "the training build's bindings differ from plan.json"
  fi
  if on v; then
    [ "$(sha "$FC/v/bin/search")" = "$(want "p['binaries']['reading']['search']")" ] || stop "search differs from plan.json"
    [ "$(sha "$FC/v/pe/pokerscribe_engine.abi3.so")" = "$(want "p['binaries']['reading']['bindings']")" ] \
      || stop "the reading build's bindings differ from plan.json"
  fi
  for n in flop turn river; do
    [ "$(sha "$K10/$n.abs")" = "$(want "p['k10_sha256']['$n']")" ] || stop "k10 $n differs from plan.json"
  done
fi
"$PY" - "$W/plan.json" "$REPO" <<'EOF' || stop "a tool differs from plan.json"
import hashlib, json, sys
p, repo = json.load(open(sys.argv[1])), sys.argv[2]
bad = [f for f, h in p["tools_sha256"].items()
       if hashlib.sha256(open(f"{repo}/{f}", "rb").read()).hexdigest() != h]
sys.exit(f"tools changed: {bad}" if bad else 0)
EOF

agent() { echo "blueprint:$1?tables=$K10&read=$RULES&map=1"; }
# plan.json, amendment 5 (Kevin's decision (c1), after the reading of 16 Dec 11:31 UTC stopped on
# item (v) and after diagnostic (c)): item (v)'s searcher is S_off, the pre-registered searcher
# with multi=off (the blueprint plays every pot of three or more players), on fresh seeds. Its
# options and seeds are the amendment's; item (v)'s own entry keeps the options registered first.
# Amendment 4's mcache=32 goes with the multiway search (search6 refuses mcache= without one).
A5="[a for a in p['amendments'] if a['number'] == 5][0]['item_v']"
S_OPTS=$(want "$A5['search_options']")
S_SEED=$(want "$A5['seed']")
COUNT_SEED=$(want "$A5['count_seed']")
searcher() { echo "search6:$1?tables=$K10&read=$RULES&$S_OPTS&leaf=$1.leaf&map=1"; }
# Whether a saved S table was played under amendment 5 (its searcher's name has multi=off).
amended() { "$PY" -c "import json,sys; sys.exit(0 if '&multi=off&' in json.load(open(sys.argv[1]))['args']['other'] else 1)" "$1"; }
# The same for the counting run: the searcher's name in its output's last line.
counted() { "$PY" -c "import json,sys; l=json.loads(open(sys.argv[1]).read().strip().splitlines()[-1]); sys.exit(0 if any('&multi=off&' in x for x in l['strategies']) else 1)" "$1"; }

# --- (i) Vlm against C at the seven tables -------------------------------------------------------
if on i; then
  for k in 0 1 2 3 4 5 6; do
    t=${TABLES[$k]}
    [ -f "$OUT/T-$t.json" ] && continue
    STDOUT=$OUT/T-$t.out STDERR=$OUT/T-$t.err \
      run "T-$t" env PYTHONPATH="$FC/pe" "$PY" "$REPO/tools/compare.py" "$(agent "$VLM")" "$HANDS" \
        --base "$(agent "$C")" --tables "$t" --seed $(( $(want "p['items']['i']['seed']") + k )) --jobs 4 \
        --save "$SAVES/T-$t.json"
    "$PY" "$W/reduce.py" "$SAVES/T-$t.json" "$OUT/T-$t.json.tmp" && mv "$OUT/T-$t.json.tmp" "$OUT/T-$t.json"
  done
fi

# --- (ii) LBR6-fcpa6 against both, one exploiter (its preflop is C's) ----------------------------
if on ii; then
  for r in Vlm C; do
    [ -f "$OUT/E-$r.json" ] && continue
    if [ "$r" = Vlm ]; then f=$VLM; else f=$C; fi
    STDOUT=$OUT/E-$r.out STDERR=$OUT/E-$r.err \
      run "E-$r" "$FC/bin/lbr6" --against "blueprint:$f?read=$RULES" --play "blueprint:$C?read=$RULES" \
        --tables "$K10" --settings fcpa6 --deals "$DEALS_E" --seed "$(want "p['items']['ii']['seed']")" \
        --threads 4 --load map --out "$SAVES/E-$r.json" --deal-rows "$SAVES/E-$r.csv"
    "$PY" -c "
import json,sys
d=json.load(open('$SAVES/E-$r.json'))
sys.exit(0 if d['illegal_lbr6']==0 and d['illegal_opponents']==0 else 3)" || stop "illegal action in LBR6 against $r"
    gzip -cf "$SAVES/E-$r.csv" > "$OUT/E-$r.csv.gz"
    cp "$SAVES/E-$r.json" "$OUT/E-$r.json"
  done
fi

# --- (iii) the arena: Vlm at one seat among five C -----------------------------------------------
if on iii; then
  if [ ! -f "$OUT/A.json" ]; then
    STDOUT=$OUT/A.out STDERR=$OUT/A.err \
      run "A" "$FC/bin/blueprint" table-match --strategies "$C?read=$RULES,$VLM?read=$RULES" --map on \
        --deals "$DEALS_A" --seed "$(want "p['items']['iii']['seed']")" --tables "$K10" --threads 4 \
        --out "$SAVES/A.json"
    cp "$SAVES/A.json" "$OUT/A.json"
  fi
fi

# --- (iv) BR6 against both: trained on every seat, valued seat by seat ---------------------------
if on iv; then
  for r in Vlm C; do
    if [ "$r" = Vlm ]; then f=$BR6_VLM; else f=$BR6_C; fi
    resp=$BIG/br6/$r.bps
    if [ ! -f "$OUT/BR6-$r.json" ]; then
      STDOUT=$OUT/BR6-$r.json.tmp STDERR=$OUT/BR6-$r.err \
        run "BR6-$r" "$FC/bin/blueprint" respond --strategy "$f" --out "$resp" --iterations "$BR6_ITERS" \
          --threads 4 --seed "$(want "p['items']['iv']['seed']")" --tables "$K10"
      mv "$OUT/BR6-$r.json.tmp" "$OUT/BR6-$r.json"
    fi
    for k in 0 1 2 3 4 5; do
      [ -f "$OUT/BR6-$r-seat$k.json" ] && continue
      [ -f "$resp" ] || stop "BR6-$r: the response is gone before seat $k's valuation (run BR6-$r again)"
      STDOUT=$OUT/BR6-$r-seat$k.json.tmp STDERR=$OUT/BR6-$r-seat$k.err \
        run "BR6-$r-seat$k" "$FC/bin/blueprint" respond-value --strategy "$f" --response "$resp" --seat "$k" \
          --hands "$VALUE_HANDS" --seed $(( $(want "p['items']['iv']['value_seed']") + k )) --tables "$K10"
      mv "$OUT/BR6-$r-seat$k.json.tmp" "$OUT/BR6-$r-seat$k.json"
    done
    rm -f "$resp"
  done
fi

# --- (v) search on the merged base: its leaf tables, S against Vlm, the searcher's counts --------
if on v; then
  # S plays with the leaf file its record names (amendment 5): a record without its file stops.
  if [ -f "$OUT/leaf-file.json" ] && [ "$DRY" != 1 ]; then
    [ -f "$VLM.leaf" ] && [ "$(sha "$VLM.leaf")" = "$(want "__import__('json').load(open('$OUT/leaf-file.json'))['sha256']")" ] \
      || stop "$VLM.leaf differs from leaf-file.json's record (set leaf.json and leaf-file.json aside to build it again)"
  fi
  if [ ! -f "$OUT/leaf.json" ]; then
    STDOUT=$OUT/leaf.json.tmp STDERR=$OUT/leaf.err \
      run "leaf" "$FC/v/bin/search" leaf --strategy "$VLM" --tables "$K10" --deals "$LEAF_DEALS" --lanes 16 \
        --threads 4 --seed "$(want "p['items']['v']['leaf_seed']")"
    echo "{\"sha256\":\"$(sha "$VLM.leaf")\",\"bytes\":$(stat -c %s "$VLM.leaf")}" > "$OUT/leaf-file.json"
    mv "$OUT/leaf.json.tmp" "$OUT/leaf.json"
  fi
  for k in 0 1 2 3 4 5 6; do
    t=${TABLES[$k]}
    if [ -f "$OUT/S-$t.json" ]; then
      amended "$OUT/S-$t.json" && continue
      # Saved before amendment 5 (S with its multiway search): played again with S_off on the
      # amendment's seeds; the first result is kept beside it, unread.
      for x in json out err; do
        if [ -f "$OUT/S-$t.$x" ]; then mv "$OUT/S-$t.$x" "$OUT/S-$t.before-amendment5.$x"; fi
      done
    fi
    STDOUT=$OUT/S-$t.out STDERR=$OUT/S-$t.err \
      run "S-$t" env PYTHONPATH="$FC/v/pe" "$PY" "$REPO/tools/compare.py" "$(searcher "$VLM")" "$S_HANDS" \
        --base "$(agent "$VLM")" --tables "$t" --seed $(( S_SEED + k )) --jobs 4 \
        --save "$SAVES/S-$t.json"
    "$PY" "$W/reduce.py" "$SAVES/S-$t.json" "$OUT/S-$t.json.tmp" && mv "$OUT/S-$t.json.tmp" "$OUT/S-$t.json"
  done
  if [ -f "$OUT/S-count.json" ] && ! counted "$OUT/S-count.out"; then
    # Counted before amendment 5: counted again with S_off on the amendment's seed, the first
    # result kept beside it, unread.
    for x in json out err; do
      if [ -f "$OUT/S-count.$x" ]; then mv "$OUT/S-count.$x" "$OUT/S-count.before-amendment5.$x"; fi
    done
  fi
  if [ ! -f "$OUT/S-count.json" ]; then
    STDOUT=$OUT/S-count.out STDERR=$OUT/S-count.err \
      run "S-count" "$FC/v/bin/search" table-match --strategies "$VLM?read=$RULES,$(searcher "$VLM")" --map on \
        --deals "$COUNT_DEALS" --seed "$COUNT_SEED" --tables "$K10" --threads 4 \
        --out "$SAVES/S-count.json"
    cp "$SAVES/S-count.json" "$OUT/S-count.json"
  fi
fi

# --- (vi) coverage: the diagnosis's spots read by each file and by its uniform twin --------------
if on vi; then
  DIAG=$REPO/docs/research/runs/s1b/r0_search/diagnosis
  for r in Vlm C; do   # each file's uniform twin, made from its 16M file, kept with a record of both
    if [ "$r" = Vlm ]; then src=$VLM16; else src=$C16; fi
    u=$BIG/vi/uniform-$r.bps
    if ! [ -f "$OUT/vi/uniform-$r.json" ] || ! [ -f "$u" ] \
       || [ "$(want "__import__('json').load(open('$OUT/vi/uniform-$r.json'))['sha256']")" != "$(sha "$u")" ]; then
      rm -f "$OUT/vi/uniform-$r.json"
      "$PY" "$DIAG/mk_uniform.py" "$src" "$u" >> "$OUT/vi/mk_uniform.out"
      echo "{\"source\":\"$src\",\"source_sha256\":\"$(sha "$src")\",\"sha256\":\"$(sha "$u")\"}" > "$OUT/vi/uniform-$r.json"
    fi
  done
  for fam in spots bets; do
    if [ "$fam" = spots ]; then src=$DIAG/results/spots.json; else src=$DIAG/results/bet_spots.json; fi
    for x in Vlm C uniform-Vlm uniform-C; do
      case $x in Vlm) f=$VLM;; C) f=$C;; *) f=$BIG/vi/$x.bps;; esac
      [ -f "$OUT/vi/$fam-$x.json" ] && continue
      STDOUT=$OUT/vi/$fam-$x.out STDERR=$OUT/vi/$fam-$x.err \
        run "vi-$fam-$x" env PYTHONPATH="$FC/pe" "$PY" "$DIAG/spots.py" "$src" - - "$OUT/vi/$fam-$x.json.tmp" --from \
          --strategy "$(agent "$f")"
      mv "$OUT/vi/$fam-$x.json.tmp" "$OUT/vi/$fam-$x.json"
    done
    for r in Vlm C; do
      "$PY" "$DIAG/untrained.py" "$src" "$OUT/vi/$fam-uniform-$r.json" "$OUT/vi/$fam-$r.json" \
        > "$OUT/vi/untrained-$fam-$r.json"
    done
  done
  "$PY" "$W/coverage.py" "$OUT/vi" "$OUT/vi/coverage.json" > /dev/null
fi

log "readings done" "\"only\":\"$ONLY\""
echo "readings done ($ONLY): $OUT"
