#!/bin/bash
# Does the new way of sharing rows cost strength? (README.md, "The same strength".) $0, 4 cores, 8 GB of memory, 10 GB of disk.
#   bash docs/research/runs/many_cores/strength.sh BLUEPRINT TABLES OTHER_TABLES FOLDER
# Two trainings in today's way and two in the new one, all of the same length in rounds, on today's tree with 20 card groups. Then each against
# five strangers and a stranger against five of it, and the two ways against each other. A stranger sorts the cards by other tables. The new way
# merges every 1,024 rounds here: on 4 threads a number is then as old as on 64 threads that merge every 64. But the run is 220 times shorter, so
# the busiest rows change 1,221 times, not 272,000, and an old number costs far more here (README.md, "What a lag costs").
set -euo pipefail
BIN=$1 K=$2 KS=$3 W=$4 ROUNDS=${ROUNDS:-5000000} DEALS=${DEALS:-1500000}; mkdir -p "$W"
R="read=never-all-in+near-all-in"
train() { # name, card tables, seed, way: today, or the rounds between two merges
  [ -s "$W/$1.bps" ] && return
  local how=""; [ "$4" = today ] || how="\"sharing\":{\"patient\":true,\"merge_every\":$4},"
  mkdir -p "$W/$1"
  echo "{\"spec\":{\"players\":6,\"stack_bb\":100,\"menu\":\"six-lean\",\"abstraction\":\"$2\",\"training\":{\"seed\":$3,\"threads\":4,\"compact_scale\":100.0,\"regret_floor\":-3100000.0,\"dense\":{},\"every_hand\":true,\"hands_per_deal\":128,\"linear\":[$((ROUNDS * 27 / 4000)),$((ROUNDS * 27 / 100))]}},$how\"until\":$ROUNDS,\"every_minutes\":60.0}" > "$W/$1.json"
  "$BIN" --config "$W/$1.json" --checkpoint-dir "$W/$1" > "$W/$1.jsonl"
  mv "$W/$1/strategy.bps" "$W/$1.bps"; rm -r "${W:?}/$1"
}
match() { # name, file 0, file 1, seed, AIVAT (between files of one kind only)
  local l; for l in 0,1,1,1,1,1 1,0,0,0,0,0; do
    [ -s "$W/match-$1-${l%%,*}.json" ] || "$BIN" table-match --strategies "$W/$2.bps?$R,$W/$3.bps?$R" --lineup $l --deals "$DEALS" --seed "$4" --threads 4 --aivat $5 --map on > "$W/match-$1-${l%%,*}.part"
    [ -s "$W/match-$1-${l%%,*}.json" ] || mv "$W/match-$1-${l%%,*}.part" "$W/match-$1-${l%%,*}.json"; done
}
train stranger "$KS" 1317802 today
train today-1 "$K" 1317803 today; train new-1 "$K" 1317805 1024; train new-2 "$K" 1317806 1024; train today-2 "$K" 1317804 today
for x in today-1 new-1 today-2 new-2; do match "stranger-$x" $x stranger 1317811 off; done      # the same deals for all four
match pair-1 new-1 today-1 1317812 on; match pair-2 new-2 today-2 1317813 on; match pair-3 new-1 today-2 1317814 on; match pair-4 new-2 today-1 1317815 on
# Added after those were read (README.md, "Does the loss fade?"): merging every 64 rounds, so 19,531 changes in the same run.
train often-1 "$K" 1317821 64; train often-2 "$K" 1317822 64
match often-1 often-1 today-1 1317823 on; match often-2 often-2 today-2 1317824 on; match often-3 often-1 today-2 1317825 on; match often-4 often-2 today-1 1317826 on
echo done
