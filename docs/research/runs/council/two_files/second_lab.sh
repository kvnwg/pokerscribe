#!/bin/bash
# The second lab of "two files" (SECOND_LAB.md here): one file that practised with weak players, trained beside this machine's own `mwi` file of
# the next tree's lab, and both played on the same cards. $0, 4 cores, 14 GB of memory, 12 GB of free disk, about 2 hours.
#   echo 1 > /proc/sys/vm/overcommit_memory
#   M=2 bash docs/research/runs/council/two_files/second_lab.sh       M is 1 to 4, the machine's number in the next tree's lab
# It needs that lab's folder ($LAB, ~/next-tree-lab): files/mwi-2.bps, lean-1.bps, third-1.bps, tables/k60, k60s, b/. Delete none of the others: later tests read them (../../next_tree/longer/PLAN.md).
#   M=5 MWI=/path/mwi-1.bps K60=/path/k60 bash .../second_lab.sh      a machine with another lab file of the same tree and card groups, and no strangers:
# it leaves the strong tables out, and the attackers play `mwi` itself before the flop instead of `lean`.
# As root it turns on memory that squeezes its pages (zram), because the training needs more than a machine has (SECOND_LAB.md, "Memory").
# Nothing else may run beside it: the training goes by the clock, and stops earlier with what it has when the machine has less than LEAST_GB (0.7) left. The same command goes on after a stop (a training that was cut off starts again).
# The lines go to the branch claude/next-tree-lines-$M, as before. NOPUSH=1 keeps them here. M=0 with TINY=1 is a trial on made-up numbers.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../.." && pwd); M=${M:?}; T=4; LAB=${LAB:-$HOME/next-tree-lab}; W=${W:-$LAB/two}
case $M in
  0|1) NAME=gr20 KINDS=GR TABLES="learned folk";;             # practised without T and D, so it never met the makers of these two tables
  2) NAME=td20 KINDS=TD TABLES="formula amateur";;            # practised without G and R
  3) NAME=gr40 KINDS=GR TABLES="learned folk" CHANCE=0.4;;    # as machines 1 and 2, with twice as many weak players at the practice table
  5) NAME=td40 KINDS=TD TABLES="formula amateur" CHANCE=0.4;;
  4) NAME=gr10 KINDS=GR TABLES="learned folk" CHANCE=0.1;;    # half as many as machine 1 (the manager, 19:36 UTC: no file of all four kinds will be trained, so not a20)
  *) echo "M is 1 to 5"; exit 1;;
esac
[ "$M" != 0 ] || { [ -n "${TINY:-}" ] && NOPUSH=1; } || { echo "M=0 is a trial: TINY=1"; exit 1; }
P=${P:-${CHANCE:-0.2}}; S=$((1318701 + 8 * (M - 1))); case $M in 0) S=1318733;; 5) S=1318737;; esac
TRAIN=$S
# ONLY_TRAIN=1 stops after the training. AS=td10: a second file on this machine. Its name says who practises (gr or td) and how often (10, 20, 40). It trains with S + 4 (machine 5: S + 1, which it
# never plays, because it has no strangers) and plays on the first one's cards, so the three files can be held against each other.
if [ -n "${AS:-}" ]; then
  [ "$M" != 0 ] || { echo "a second file only on machines 1 to 5"; exit 1; }
  NAME=$AS; TRAIN=$((S + 4)); [ "$M" != 5 ] || TRAIN=$((S + 1))
  case $AS in gr[124]0) KINDS=GR TABLES="learned folk";; td[124]0) KINDS=TD TABLES="formula amateur";; *) echo "AS is gr10, td10, gr20 ..."; exit 1;; esac; P=0.${AS:2:1}
fi
MWI=${MWI:-$LAB/files/mwi-2.bps}; K60=${K60:-$LAB/tables/k60}; export LEAST_GB=${LEAST_GB:-0.7}
O="$W/out"; F="$W/files"; mkdir -p "$O" "$F"
if [ -n "${TINY:-}" ]; then SECONDS_=60 DEALS=4000 SESSIONS=100 FOLK=40 ATTACK=400; else SECONDS_=2400 DEALS=1000000 SESSIONS=24000 FOLK=12000 ATTACK=100000; fi
R="read=never-all-in+near-all-in"
WEAK=f60baf5312abd57b288b9e362476cdb55b9756b2      # the trainer with weak seats (council, --example practise) is read from this commit
PLAY_AT=e8d90935dba698ea09d573f1afc254cae1040eba   # and the programs that play from this one, the same on every machine
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$W/steps.txt"; }
save() {
  [ -n "${NOPUSH:-}" ] && return
  mkdir -p "$D/lines/$M" && cp "$W/steps.txt" "$D/lines/$M/" && tar cJf "$D/lines/$M/out.tar.xz" -C "$W" --exclude='*.part' out
  (cd "$ROOT" && git add "$D/lines/$M" && { git diff --cached --quiet || git commit -qm "Two files, second lab, machine $M: $1" -m "Co-Authored-By: Claude <noreply@anthropic.com>"; } && git push -q origin "HEAD:claude/next-tree-lines-$M") 2>> "$W/push.log" || log "push failed, the lines are kept"
}
stop() { log "$1 FAILED: $(tail -c 300 "$2" 2>/dev/null)"; save "$1 failed"; exit 1; }
need=("$MWI" "$K60/done"); [ "$M" = 5 ] || need+=("$LAB/files/lean-1.bps" "$LAB/files/third-1.bps" "$LAB/tables/k60s/done" "$LAB/b/B-small.plcp")
for f in "${need[@]}"; do [ -s "$f" ] || { echo "missing: $f" > "$W/missing.txt"; stop "the files it needs" "$W/missing.txt"; }; done

if [ ! -s "$W/built-3" ]; then
  log "build"; rm -f "${O:?}"/*      # lines of a start before the repair are void
  { cd "$ROOT" && for c in $WEAK $PLAY_AT; do git cat-file -e $c 2> /dev/null || git fetch -q origin $c || break; done \
    && rm -rf "${W:?}/src" "${W:?}/src-weak" && mkdir -p "$W/src" "$W/src-weak" && git archive $WEAK engine data | tar x -C "$W/src-weak" && git archive $PLAY_AT engine data docs/research/runs/exam/outside | tar x -C "$W/src" \
    && (cd "$W/src" && patch -p1 < "$D/second_lab/gut.patch") \
    && (cd "$W/src-weak" && patch -p1 < "$D/second_lab/memory.patch") \
    && (cd "$W/src-weak/engine" && CARGO_TARGET_DIR="$W/target-weak" cargo build --release -p council --example practise) \
    && (cd "$W/src/engine" && export CARGO_TARGET_DIR="$W/target" && cargo build --release -p folk --example arms && cargo build --release -p search --bin search); } > "$W/build.txt" 2>&1 || stop build "$W/build.txt"
  date -u > "$W/built-3"; log "built"
fi
# Weak players lead the training to many places that are visited once: each costs a page of 4 KB that is nearly all zeros. The squeezed pages take
# little, but they lie outside this shell's 14.3 GB, so the training itself gets 12 GB and leaves them the room.
squeeze() {
  echo 1 > /proc/sys/vm/overcommit_memory
  grep -q zram0 /proc/swaps || { echo 28G > /sys/block/zram0/disksize && mkswap /dev/zram0 && swapon -p 100 /dev/zram0; } || return 1
  echo 100 > /proc/sys/vm/swappiness; echo 0 > /proc/sys/vm/page-cluster
  G=/sys/fs/cgroup/memory$(awk -F: '$2 == "memory" {print $3}' /proc/self/cgroup); G=${G%/training}/training
  mkdir -p "$G" && echo 12000000000 > "$G/memory.limit_in_bytes" && echo 100 > "$G/memory.swappiness"
}
# The practised file: `mwi`'s own spec and card tables, 40 minutes by the clock. 26.5 million rounds are expected with p = 0.1, 23 with 0.2 and 18.5 with 0.4 (they only set the discounts), 30.76 were for `mwi`.
FULL=23000000; [ "$P" != 0.4 ] || FULL=18500000; [ "$P" != 0.1 ] || FULL=26500000; [ "$P" != 0 ] || FULL=30760000
if [ ! -s "$O/train-$NAME.jsonl" ]; then
  squeeze > "$W/squeeze.txt" 2>&1 || stop "memory that squeezes (run it as root)" "$W/squeeze.txt"
  log "train $NAME ($KINDS, p = $P)"
  python3 -I -c 'import json,sys; d=json.load(open(sys.argv[1])); d["abstraction"]=sys.argv[2]; print(json.dumps(d))' "$D/second_lab/spec.json" "$K60" > "$F/$NAME.json"
  (echo $BASHPID > "$G/cgroup.procs"; exec "$W/target-weak/release/examples/practise" "$F/$NAME.json" $TRAIN $KINDS "$P" "${EXPECTED:-$((FULL * SECONDS_ / 2400))}" 0 $SECONDS_ "$F/$NAME") > "$W/train.part" 2> "$W/train.err" && [ -s "$F/$NAME-time.bps" ] || stop "train $NAME" "$W/train.err"
  mv "$W/train.part" "$O/train-$NAME.jsonl"; cp "$W/train.err" "$O/minutes-$NAME.jsonl"; cat /sys/block/zram0/mm_stat > "$O/squeezed-$NAME.txt"; log "$NAME trained: $(tail -1 "$O/train-$NAME.jsonl" | cut -c1-300)"; save "$NAME trained"
fi
[ -z "${ONLY_TRAIN:-}" ] || { log "machine $M: $NAME trained, nothing else asked"; exit 0; }
ours() { echo "blueprint:$1?tables=$2&$R&map=1"; }
BASE=$(ours "$MWI" "$K60"); IT=$(ours "$F/$NAME-time.bps" "$K60"); PLAY=$(ours "$LAB/files/lean-1.bps" "$LAB/tables/k60s"); [ "$M" != 5 ] || PLAY=$BASE
# This machine's weak tables, then one of each file among five strong strangers.
j="$W/jobs"; : > "$j"
for t in $TABLES; do
  case $t in folk) who="--players 1317844 --first 20000 --sessions $FOLK";; gut) who="--players 1317349 --sessions $SESSIONS";; *) who="--players 1316659 --first 20000 --sessions $SESSIONS";; esac
  echo "$O/$t-$NAME.jsonl --at $t $who --seed $((S + 2)) --threads $T" >> "$j"
done
[ "$M" = 5 ] || for w in b third lean; do
  case $w in b) who="plcp:$LAB/b/B-small.plcp?tables=$LAB/b/buckets-200";; *) who=$(ours "$LAB/files/$w-1.bps" "$LAB/tables/k60s");; esac
  echo "$O/five-$w-$NAME.jsonl --at five --who $who --deals $DEALS --seed $((S + 1)) --threads $T" >> "$j"
done
"$W/target/release/examples/arms" --arms "mwi=$BASE;$NAME=$IT" --jobs "$j" 2> "$W/arms.err" | while read -r w; do log "${w##*/}"; done
[ "${PIPESTATUS[0]}" = 0 ] || stop "arms" "$W/arms.err"
save "$NAME played"
# What the three attackers win from five of each file, on the same deals.
for s in fcpa6 off6 trap6; do for x in mwi $NAME; do
  f="$O/$s-$x.csv"; [ -s "$f" ] && continue; who=$BASE; [ $x = mwi ] || who=$IT
  "$W/target/release/search" lbr6 --against "$who" --play "$PLAY" --settings $s --deals $ATTACK --seed $((S + 3)) --players 6 --threads $T --out "$W/report.json" --deal-rows "$W/rows.csv" > "$W/one" 2>&1 && mv "$W/rows.csv" "$f" && log "$s-$x.csv done" || stop "$s $x" "$W/one"
done; save "$s"; done
log "machine $M: $NAME finished"; save "the end"
