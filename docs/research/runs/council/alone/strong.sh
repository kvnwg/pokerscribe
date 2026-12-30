#!/bin/bash
# STRONG_TABLES.md: strong.sh WORK SET PART [SESSIONS]. $0, 4 cores. Every block of 20 sessions is a file of its own; the same command goes on where it stopped.
# PART: a1 five of the first stranger, a2 five of the second, b two weak of five beside the first stranger (the cards of ../mixed step 1), c one weak of five.
set -uo pipefail
W=${1:?}; SET=${2:?}; PART=${3:?}; N=${4:-40}; O=$W/strong; mkdir -p "$O"; R="read=never-all-in+near-all-in&map=1"
F="$W/ours.bps?tables=$W/k60&$R"; S1="$W/stranger.bps?tables=$W/k60s&$R"; S2="$W/stranger2.bps?tables=$W/k40t&$R"
P="pays=0.06&credit=7.5"; NEW="credit=60&copies=2&counts=now"; AVERAGE="agree=off&bluffs=agree"
base=("$P" "$P&bold=0.19:1:agreed" "pays=0.06&$NEW" "pays=0.19&$NEW&$AVERAGE" "pays=0.19&$NEW&$AVERAGE&pull=1:1:0.03")
new=("${base[@]:2}")
last=("${base[4]}&sure=0.999")   # the word came with eeb05d50, so this one and the mixed tables are played by BIN=room4
newer=("${new[@]}" "${last[@]}")
all=("${base[@]}" "${last[@]}")
safer=("pays=0.19&$NEW&lent=1&agree=off&calls=off&bluffs=off&pull=1:1:0.03")   # BIN=room5, from 20db8702b
mixed=("${new[@]}" "${safer[@]}" "${last[@]}"); mixedc=("${base[@]}" "${safer[@]}" "${last[@]}")
# The second round: forms by their names in forms.txt, the third and the fourth stranger, BIN=room7.
LENT="pays=0.19&$NEW&lent=1&$AVERAGE&pull=1:1:0.03"
rises=("$P" "$LENT" "$LENT&rise=0.02" "$LENT&rise=0.04" "$LENT&rise=0.06")
# ../mixed/ROOF.md: the two forms in the exam, A (lent-rise-0.02, its own rows are those of set rises) and B (trim-rise-0.02), and both when nothing is asked of a guest. BIN=room8.
A="$LENT&rise=0.02"; B="pays=0.19&$NEW&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02"
roof=("$A&guests=0:0" "$B" "$B&guests=0:0" "${A/pays=0.19/pays=0.000001}&guests=0:0")
# SITS_ALONE.md: today's, A and B told that nobody else at the table is one of ours. BIN=room8. What they are without the word: set rises (today's, A) and roof (B).
told=("$P&shared=off" "$A&shared=off" "$B&shared=off"); toldb=("${told[@]}" "$B")
first=("$P" "$A" "$B" "${told[@]}")   # with HANDS=100
again=("$A" "$B" "${told[@]:1}" "${A/rise=0.02/rise=0.03}&shared=off" "${A/rise=0.02/rise=0.04}&shared=off" "${B/rise=0.02/rise=0.03}&shared=off" "${B/rise=0.02/rise=0.04}&shared=off")
steepb=("${again[@]:6}"); steep=("${again[@]:4}"); a3=("${again[4]}"); a4=("${again[5]}"); b3=("${again[6]}"); b4=("${again[7]}")   # those of them that hold at the strong tables, at the mixed ones
S3="$W/stranger3.bps?tables=$W/k10t&$R"; S4="$W/stranger4.bps?tables=$W/k40t&$R"
log() { echo "$(date -u +%FT%TZ) $*" >> "$W/log"; }
play() { # weak ones, stranger, kind:letters:players:cards:from, first session
  IFS=: read -r kind letters players cards from <<< "$3"; local first=$((from + $4)); local f=$O/$PART-$SET-$kind-$first; [ -s "$f.csv" ] && return
  local -n words=$SET; local arms; arms=$(printf "salt=1&home=seat${letters:+&kinds=$letters}&%s\n" "${words[@]}" | paste -sd,)
  "$W/bin/${BIN:-room3}" --file "$F" --strong "$2" --weak "$1" --table "$kind" --tables "$players" --seed "$cards" --first "$first" --sessions 20 --hands "${HANDS:-300}" --price 60 --threads 4 \
    --arms "$arms" --out "$f.part" --moves "$f.moves.csv" --sure "$f.sure.csv" > "$f.txt" 2>&1 && mv "$f.part" "$f.csv" && log "$(basename "$f"): $(head -1 "$f.txt")" || { log "$f FAILED: $(tail -c 200 "$f.txt")"; exit 1; }
}
KINDS=(folk::1317859:1320565:100000 formula:TDR:1316671:1320566:120000 amateur:GTD:1316671:1320567:120000 learned:GR:1316671:1320568:120000 gut::1316671:1320569:120000)
for ((first = 0; first < N; first += 20)); do
  case $PART in
  a1) play 0 "$S1" folk::1317859:1320571:0 $first;;   # nobody weak sits there, so the kind is only a name
  a2) play 0 "$S2" folk::1317859:1320572:0 $first;;
  a3) play 0 "$S3" folk::1317859:1320576:0 $first;;
  a4) play 0 "$S4" folk::1317859:1320577:0 $first;;
  a5) play 0 "$S3" folk::1317859:1320578:0 $first;;   # fresh cards
  m1|m2|m3|m5) for k in "${KINDS[@]}"; do play "${PART#m}" "$S3" "$k" $first; done;;   # one, two, three and five weak of five beside the third stranger
  b) for k in "${KINDS[@]}"; do play 2 "$S1" "$k" $first; done;;
  c) for k in "${KINDS[@]}"; do play 1 "$S1" "$k" $first; done;;
  esac
done; log "strong $SET $PART, up to $N sessions"
