#!/bin/bash
# The runs of PLAN.md here. $0, offline, four cores, nothing heavy beside it. What is there already isn't done again: the same command goes on after a stop.
#   bash run.sh OUT build                 the programs of this commit, into OUT/bin (5 minutes)
#   bash run.sh OUT train                 a lab file of big-tree's tree with 60 card groups, into OUT/lab, where there is none (50 minutes, 8 GB of disk)
#   FILE='x.bps?tables=k&map=1' bash run.sh OUT strikes           what five open councils lose, with and without the fitting (part 1 only)
#   FILE=... PART=2 bash run.sh OUT tables                       the weak tables, the rounds, cards and players of that part
# FILE is the lab file with its words; without it OUT/lab's. PRICE: what V2F pays for an open hand (0.23: what the strikes asked for, readings/strikes.txt; V2 pays 0.20).
# PRACTICE=1: the practice seeds, for the spread and the time. Never counted.
set -uo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../../../../.." && pwd); mkdir -p "${1:?}"; O=$(cd "$1" && pwd); shift; cd "$O" || exit 1
T=${THREADS:-4}; X=${BIN:-$O/bin}; F=${FILE:-$O/lab/mwi-1.bps?tables=$O/lab/k60&read=never-all-in+near-all-in&map=1}
PART=${PART:-1}; SIZES=${SIZES:-24,24,14,30,18}; case $PART in 1) R=3;; 2) R=12;; *) R=0;; esac; ROUNDS=${ROUNDS:-$R}; PRICE=${PRICE:-0.23}; V='credit=5&agree=off&bluffs=agree'
A="salt=1&home=seat&pays=0.20&$V"; B="salt=1&home=seat&pays=$PRICE&$V&pull=1:1:0.03"
PLAYERS=1316667 FOLK=1317854 FIRST=$((PART * 1000)) CARDS=$((1318768 + 5 * PART))
[ -n "${PRACTICE:-}" ] && { PLAYERS=1316610 FOLK=1317845 FIRST=$PRACTICE; }
log() { echo "$(date -u +%FT%TZ) $*" | tee -a steps.txt; }
for step in "$@"; do case $step in
  build)
    mkdir -p bin; (cd "$ROOT/engine" && cargo build --release -q -p council --example room --example warm --example strike --example lab && cp target/release/examples/{room,warm,strike,lab} "$O/bin/") && log "built from $(git -C "$ROOT" rev-parse --short HEAD)" ;;
  train)
    mkdir -p lab; H="$ROOT/engine/crates/blueprint/examples/hands_lab.rs"; cp "$ROOT/docs/research/runs/trainer_hands/programs/hands_lab.rs" "$H"
    (cd "$ROOT/engine" && cargo build --release -q -p blueprint --example hands_lab && cargo build --release -q -p abstraction --bins); rm -f "$H"
    [ -s lab/k60.ok ] || { "$ROOT/engine/target/release/abstraction-build" build --buckets 60 --seed 1 --threads $T --out lab/k60 > lab/k60.log 2>&1 && date -u > lab/k60.ok; }; log "card groups"
    echo "{\"players\":6,\"stack_bb\":100,\"menu\":\"six-mwi\",\"limp\":\"merged\",\"abstraction\":\"$O/lab/k60\",\"training\":{\"seed\":1,\"threads\":$T,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"dense\":{},\"linear\":[500,20000]}}" > lab/mwi.json
    "$ROOT/engine/target/release/examples/hands_lab" train lab/mwi.json 128 1318788 30760000 2400 1 lab/mwi.bps > lab/train.jsonl 2> lab/train.err; log "trained $?: $(ls lab/mwi*.bps)" ;;
  strikes) # everybody acts weak at the price of 0.06, as before: what opens is the notes' matter, and an open hand doesn't hang on the account
    mkdir -p strikes; own() { [ $1 = V2F ] && echo '&pull=1:1:0.03'; }; words() { echo "salt=1&home=seat&pays=0.06&credit=7.5&agree=off&bluffs=agree$(own $1)"; }
    for act in small:1 gives:6; do a=${act//:/}; for v in V2 V2F; do [ -s odds_$v-$a.txt ] && continue
      "$X/warm" --file "$F" --council "$(words $v)" --weak $act --tables 1316627 --seed 1318771 --sessions 40 --hands 5,10,20,40 --write 40 --odds odds.part --threads $T --out notes_$v-$a.txt > warm.log 2>&1 < /dev/null \
        && mv odds.part odds_$v-$a.txt && log "acted $act before $v" || log "acting $act before $v FAILED: $(tail -c 200 warm.log)"
    done; python3 "$D/read.py" slots odds_V2-$a.txt odds_V2F-$a.txt 16 > slots_$a.txt; log "$act: $(wc -l < slots_$a.txt) sessions open at both"; done
    "$X/strike" --file "$F" --council plain --settings fcpa6,trap6 --seed 1318772 --deals 300 --count 16 --threads $T --to strikes/plain >> strikes.log 2>&1; log "plain files"
    for ((slot = 0; slot < 16; slot++)); do for job in small1:fcpa6,trap6:16 gives6:trap6:8; do IFS=: read -r a who most <<< "$job"; [ $slot -lt $most ] || continue; for v in V2 V2F; do
      [ "$(ls strikes/$v-${a}_{fcpa6,trap6}_"$slot"_*.csv 2> /dev/null | wc -l)" = "$(tr , ' ' <<< $who | wc -w)" ] && continue
      "$X/strike" --file "$F" --council "$(words $v)" --notes notes_$v-$a.txt --slots slots_$a.txt --settings $who --seed 1318772 --deals 300 --first $slot --count 1 --threads $T --to strikes/$v-$a >> strikes.log 2>&1 \
        && log "slot $slot $v $a" || log "slot $slot $v $a FAILED: $(tail -c 200 strikes.log)"
    done; done; done ;;
  tables) # a round is the sessions of SIZES at every kind; the kinds of model related to the players sit out
    mkdir -p chips
    for ((round = 0; round < ROUNDS; round++)); do i=0; for k in formula:TDR amateur:GTD learned:GR gut: folk:; do IFS=: read -r kind letters <<< "$k"
      n=$(cut -d, -f$((i + 1)) <<< "$SIZES"); cards=$((CARDS + i)); [ -n "${PRACTICE:-}" ] && cards=1318800; i=$((i + 1))
      out=chips/$kind-$PART-$(printf %03d $round); [ -s $out.csv ] && continue
      "$X/room" --file "$F" --arms "$A${letters:+&kinds=$letters},$B${letters:+&kinds=$letters}" --table $kind --tables $([ $kind = folk ] && echo $FOLK || echo $PLAYERS) --seed $cards --first $((FIRST + round * n)) --sessions $n \
        --hands 300 --price ${PLAYOUT:-60} --threads $T --out $out.part > $out.txt 2>&1 && mv $out.part $out.csv && log "$(head -1 $out.txt)" || log "$out FAILED: $(tail -c 200 $out.txt)"
    done; done ;;
  *) echo "no step $step"; exit 1 ;;
esac; done
