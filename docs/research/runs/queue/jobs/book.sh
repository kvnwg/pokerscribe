#!/bin/bash
# A book before the flop with the REAL files (../../book/REAL.md), in a tree whose engine has the example `book`:
#   @book try                          how fast and how big is it? Practice seeds, nothing counts
#   @book asked MINUTES SEED           the three pages that ask: asked, raised, quarter
#   @book equal                        three pages more from the same sums: equal1, equal3 and equal10 ask only about the moves that the file itself makes at least 1, 3 and 10 times in 100 with the hand
#   @book lean NAME P SEED MINUTES [WORDS]   a page that leans with chance P (WORDS: the program's own, such as --trust 10000), kept every hour; what each of them wins among the five files themselves (a look)
#   @book attack NAME...               X: what somebody who learns to beat five of ours wins from the plain file and from each of these pages
#   @book tables NAME...               W: whole hands at the three strangers' tables, the plain file and these pages on the same cards
#   @book sizes NAME...                what each page's moves win one at a time at the same three tables, for the split into big re-raises and the rest (real_sizes.py)
# The last three go to the machine that made the pages: no page leaves it. TRY_ROUNDS and TRY_HANDS: other sizes, for a try of the script.
# The files are taken by their sha256 from where the exams keep them and linked into a home of its own (~/queue/rivers), as rivers.sh does. What is made from them stays on the machine (~/queue/book): only figures go into OUT, which is pushed.
set -uo pipefail
WHAT=${1:?try, asked, lean, attack, tables or sizes} H=$HOME/queue/rivers K=$HOME/queue/book; mkdir -p "$H/bots" "$H/abstraction" "$K"
link() { # THERE SHA256 PLACE...: a link to the first place that holds the very file
  local there=$1 sha=$2 x; shift 2
  [ ! -e "$there.$sha" ] || [ ! -e "$there" ] || return 0
  for x in "$@"; do [ -f "$x" ] && [ "$(sha256sum "$x" | cut -d ' ' -f 1)" = "$sha" ] && { mkdir -p "$(dirname "$there")"; ln -sfn "$(readlink -f "$x")" "$there"; touch "$there.$sha"; return 0; }; done
  echo "MISSING: $there (sha256 $sha)"; return 1; }
old=("$HOME"/{pieces,told,braver,thinker}-exam)
bot() { link "$H/bots/$1/$2" "$3" "$HOME/bots/$1/strategy.bps" "$HOME/bots/$1/small.bps" || exit 1; }
cards() { # GROUPS SHA256
  local x; for x in "${old[@]/%//cards/$1}" "$HOME/abstraction/$1" "$HOME"/*/cards/"$1"; do
    [ -f "$x/river.abs" ] && [ "$(cat "$x"/{flop,turn,river}.abs | sha256sum | cut -d ' ' -f 1)" = "$2" ] && { ln -sfn "$(readlink -f "$x")" "$H/abstraction/$1"; return 0; }; done; echo "MISSING: the card groups $1"; exit 1; }
bot five small.bps 8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d
bot near small.bps 6553e8b360dfb674a0fe019c60f9fe3634ec10a98ce3d149fbf0e708b14c7cb3
bot elder small.bps 83112ee50b1b970311e49048d2976e182406d04ba4098a1490696bb9e4d39c3a
bot other small.bps c6b5b8c682fc57dd1550cd9119ddf3fc95cde37bfeaac6141751d6f6f732432b
bot coarse small.bps 2b9a8acfe312dd856d0a15c2550d8666623b7ccfb82a164a6f2558e04411344c
cards k200 367b49396f256c4df460f376146e0889b4bac9d3f350401877b23f3e7d880871
cards k60n ac776e00192234678cf36412d90bdfe20ba0509dfd648257f4ba0ceeeb8a9033
cards k60e 60bd0a9c6f465df9e82749aedff04ccff6448faeee358f6441b353c2e405ec1d
cards k40o f1205efa537393c62595cc27df65e149945be8a55ae92eca6bf198f889d0fcf1
cards k12c 03edd1e889d3e102838b0f2d0393570a794cc2df4b0801133f34afccf1b19a93
(cd engine && cargo build -q --release -p search --example book) || { echo "the engine didn't build"; exit 1; }
M=$PWD/engine/target/release/examples/book R="read=never-all-in+near-all-in+tiny-first&map=1"
named() { echo "blueprint:$H/bots/$1/small.bps?tables=$H/abstraction/$2&$R"; }
FILE=$(named five k200)
MATES="$(named near k60n);$(named elder k60e);$(named other k40o);$(named coarse k12c);$FILE"
does() { # NAME WORDS...: a run of the program, its lines into OUT with its own memory and time
  local name=$1 p top=0 a; shift
  "$M" "$1" --file "$FILE" --mates "$MATES" --threads 4 "${@:2}" > "$OUT/$name.jsonl" 2> "$OUT/$name.txt" < /dev/null & p=$!
  local from; from=$(date +%s)
  while kill -0 $p 2> /dev/null; do a=$(awk '/RssAnon/{print int($2/1024)}' "/proc/$p/status" 2> /dev/null); [ "${a:-0}" -le "$top" ] || { top=$a; echo "$(($(date +%s) - from)) s: $a MB" >> "$OUT/$name.memory"; }; sleep 10; done
  wait $p; a=$?; echo "$name ended with $a, $(($(date +%s) - from)) s, own memory at most $top MB, $(free -m | awk 'NR==2{print $7}') MB free afterwards" | tee -a "$OUT/steps.txt"; return $a
}
plays() { local x; echo -n file; for x in "$@"; do [ -s "$K/$x.book" ] || { echo "MISSING: the page $x wasn't made on this machine" >&2; return 1; }; echo -n ";$K/$x.book"; done; }
strangers() { # the names of the three strangers, who bet their own sizes
  local buckets s="read=never-all-in+near-all-in&map=1"
  bot second strategy.bps 1bfd3fde9bfd7a19dee45108dd55ed88c937592451fd31b64b78959054edcb64; cards k200-second 60e795798d87d72b9aa477613bafe677cd29979e68f3fcbb790884523ea67bff
  bot stranger strategy.bps ae30338d2e5a2024665da76999a0db507550ec75b3290d8b05065c96c1bf67fd; cards k10 385ff040a1befeef9a268887293ae3209e39e216045cf8448e9b66381bde9779
  link "$H/bots/outside/B-small.plcp" 5f436fba238fcd84893b41e909980fb197d62d8677d02884c137bac1eea61b03 "${old[@]/%//B/B-small.plcp}" "$HOME/bots/outside/B-small.plcp" "$HOME/exam-four-rows/B/B-small.plcp" || exit 1
  buckets=$(dirname "$(readlink -f "$H/bots/outside/B-small.plcp")")/buckets-200; [ -d "$buckets" ] || { echo "MISSING: the outside bot's card tables"; exit 1; }
  OUTSIDE="plcp:$H/bots/outside/B-small.plcp?tables=$buckets" SECOND="blueprint:$H/bots/second/strategy.bps?tables=$H/abstraction/k200-second&$s" SMALL="blueprint:$H/bots/stranger/strategy.bps?tables=$H/abstraction/k10&$s"; }
case $WHAT in
  try) # how fast and how big is it with the real files? Practice seeds, nothing counts
    does ask ask --seed 1323236 --minutes 15 --least 30 --out "$K/try-all.book" --raised "$K/try-raised.book"
    does lean lean --p 0.5 --seed 1323237 --minutes 25 --report 5 --least 30 --out "$K/try-lean.book"
    does attack attack --plays "file;$K/try-raised.book" --seed 1323238 --rounds 200000 --hands 50000
    does value value --plays "file;$K/try-all.book;$K/try-raised.book;$K/try-lean.book" --seed 1323239 --hands 50000
    ls -la "$K" >> "$OUT/steps.txt"; [ -s "$OUT/lean.jsonl" ];;
  asked) # the sums of the asking stay beside the pages, so that a bar for the lead can be laid on them
    does ask ask --seed "${3:?a seed}" --minutes "${2:?minutes}" --leads "$K/asked.leads" --out "$K/asked.book" --raised "$K/raised.book" || exit 1
    MATES='' does quarter join --leads "$K/asked.leads" --lead 0.25 --raised "$K/quarter.book" || exit 1
    plays asked raised quarter > /dev/null;;
  equal) for p in 1 3 10; do MATES='' does equal$p join --leads "$K/asked.leads" --among "$(printf '0.%02d' $p)" --out "$K/equal$p.book" || exit 1; done; plays equal1 equal3 equal10 > /dev/null;;
  lean)
    NAME=${2:?a name} P=${3:?a chance} SEED=${4:?a seed} MINUTES=${5:?minutes}
    if [ ! -e "$K/$NAME.made" ]; then
      rm -f "$K/$NAME".book "$K/$NAME"-after-*.book; main=$$
      (sleep 330; for hour in 1 2 3 4 5 6 7 8 9; do sleep 3600; kill -0 $main 2> /dev/null && [ ! -e "$K/$NAME.made" ] && cp "$K/$NAME.book" "$K/$NAME-after-$hour.book" || exit 0; done) & copies=$!      # between two savings, which come every ten minutes
      does lean lean --p "$P" --seed "$SEED" --minutes "$MINUTES" --report 10 --out "$K/$NAME.book" "${@:6}"; a=$?; kill $copies 2> /dev/null; [ $a = 0 ] || exit 1; touch "$K/$NAME.made"
    fi
    does value value --plays "$(plays $(cd "$K" && ls "$NAME"-after-*.book | sed 's/.book$//') "$NAME")" --seed 1323614 --hands "${TRY_HANDS:-200000}";;
  attack) P=$(plays "${@:2}") || exit 1; does attack attack --plays "$P" --seed 1323610 --rounds "${TRY_ROUNDS:-40000000}" --hands "${TRY_HANDS:-2000000}" --rows "$OUT/attack-rows.jsonl";;
  tables) P=$(plays "${@:2}") || exit 1; strangers; bad=0
    for table in "outside 1323611 $OUTSIDE" "second 1323612 $SECOND" "small 1323613 $SMALL"; do
      read -r name seed who <<< "$table"; MATES='' does "table-$name" table --plays "$P" --others "$who" --seed "$seed" --hands "${TRY_HANDS:-1000000}" --rows "$OUT/table-$name-rows.jsonl" || bad=1
    done; exit $bad;;
  sizes) plays "${@:2}" > /dev/null || exit 1; strangers; bad=0 ALSO=
    (cd engine && cargo build -q --release -p exam --example strong_map) || { echo "the engine didn't build"; exit 1; }
    for x in "${@:2}"; do ALSO="$ALSO${ALSO:+;}blueprint:$H/bots/five/small.bps?tables=$H/abstraction/k200&read=never-all-in+near-all-in+tiny-first+book:$K/$x.book&map=1"; done; echo "$*" > "$OUT/sizes.txt"
    for table in "outside 1323616 $OUTSIDE" "second 1323617 $SECOND" "small 1323618 $SMALL"; do
      read -r name seed who <<< "$table"
      "$PWD/engine/target/release/examples/strong_map" --file "$FILE" --others "$who" --helpers "$FILE" --part before --hands "${TRY_HANDS:-2000000}" --often 200 --draws 4000 --seed "$seed" --threads 4 --bot "$FILE" --leads yes --also "$ALSO" > "$OUT/sizes-$name.part" 2> "$OUT/sizes-$name.txt" < /dev/null \
        && mv "$OUT/sizes-$name.part" "$OUT/sizes-$name.jsonl" && echo "sizes at $name: $(tail -c 200 "$OUT/sizes-$name.txt" | tr '\n' ' ')" >> "$OUT/steps.txt" || bad=1
    done; exit $bad;;
  *) echo "what? $WHAT"; exit 2;;
esac
