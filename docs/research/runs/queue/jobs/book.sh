#!/bin/bash
# A book before the flop with the REAL files (../../book/README.md): @book try. In a tree whose engine has the example `book`.
# The files are taken by their sha256 from where the exams keep them and linked into a home of its own (~/queue/rivers), as rivers.sh does. What is made from them stays on the machine (~/queue/book): only figures go into OUT, which is pushed.
set -uo pipefail
WHAT=${1:?try} H=$HOME/queue/rivers K=$HOME/queue/book; mkdir -p "$H/bots" "$H/abstraction" "$K"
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
FILE=$(named five k200) MATES="$(named near k60n);$(named elder k60e);$(named other k40o);$(named coarse k12c);$FILE"
does() { # NAME WORDS...: a run of the program, its lines into OUT with its own memory and time
  local name=$1 p top=0 a; shift
  "$M" "$1" --file "$FILE" --mates "$MATES" "${@:2}" > "$OUT/$name.jsonl" 2> "$OUT/$name.txt" < /dev/null & p=$!
  local from; from=$(date +%s)
  while kill -0 $p 2> /dev/null; do a=$(awk '/RssAnon/{print int($2/1024)}' "/proc/$p/status" 2> /dev/null); [ "${a:-0}" -le "$top" ] || { top=$a; echo "$(($(date +%s) - from)) s: $a MB" >> "$OUT/$name.memory"; }; sleep 10; done
  wait $p; echo "$name ended with $?, $(($(date +%s) - from)) s, own memory at most $top MB, $(free -m | awk 'NR==2{print $7}') MB free afterwards" | tee -a "$OUT/steps.txt"
}
case $WHAT in
  try) # how fast and how big is it with the real files? Practice seeds, nothing counts
    does ask ask --seed 1323236 --minutes 15 --least 30 --threads 4 --out "$K/try-all.book" --raised "$K/try-raised.book"
    does lean lean --p 0.5 --seed 1323237 --minutes 25 --report 5 --least 30 --threads 4 --out "$K/try-lean.book"
    does attack attack --plays "file;$K/try-raised.book" --seed 1323238 --rounds 200000 --hands 50000 --threads 4
    does value value --plays "file;$K/try-all.book;$K/try-raised.book;$K/try-lean.book" --seed 1323239 --hands 50000 --threads 4
    ls -la "$K" >> "$OUT/steps.txt"; [ -s "$OUT/lean.jsonl" ];;
  *) echo "what? $WHAT"; exit 2;;
esac
