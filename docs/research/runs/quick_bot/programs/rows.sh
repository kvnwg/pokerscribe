# The rows of ../README.md, for helper.sh. Every piece has its own file and is played once, so the same command goes on after a stop.
# table NAME WHERE BOT FROM TO: the bot in one seat, sessions FROM to TO of 300 hands; pieces of 1,000 sessions, a line a session.
table() {
  local name=$1 where=$2 bot=$3 from=$4 to=$5 seed at people i f
  case $where in
    formula) seed=1319553 at=formula people=1316671;;
    amateur) seed=1319554 at=amateur people=1316671;;
    learned) seed=1319555 at=learned people=1316671;;
    folk)    seed=1319556 at=folk people=1317849;;
    five-sealed)  seed=1319557 at="five:$SEALED" people=0;;
    five-big)     seed=1319558 at="five:${BIG:?}" people=0;;
    five-outside) seed=1319559 at="five:${B:?}" people=0;;
    *) echo "no table is called $where"; return 1;;
  esac
  for ((i = from; i < to; i += 1000)); do
    f="$OUT/$name.$where.$i.csv"; [ -s "$f" ] && continue
    "$BIN/examples/stranger" --arms "$bot" --at "$at" --players $people --seed ${SEED:-$seed} --first $i --sessions $((to - i < 1000 ? to - i : 1000)) --threads 4 --rows "$f.new" > "$f.txt" 2>&1 || { say "$f FAILED"; tail -3 "$f.txt"; return 1; }
    grep -o "illegal at its table [0-9]*" "$f.txt" >> "$OUT/illegal.txt"; rm "$f.txt"; mv "$f.new" "$f"; say "$name $where $i"
  done
}
# attack NAME SETTING BOT FROM TO: LBR6 alone against five of the bot, deals FROM to TO, each from all six seats; a line a deal. PLAY: whose play fcpa6 has before the flop (usually the bot's own).
attack() {
  local name=$1 how=$2 bot=$3 from=$4 to=$5 seed step i f
  case $how in fcpa6) seed=1319551 step=10000;; wide-t) seed=1319552 step=2000;; *) return 1;; esac
  for ((i = from; i < to; i += step)); do
    f="$OUT/$name.$how.$i.csv"; [ -s "$f" ] && continue
    "$BIN/search" lbr6 --against "$bot" --settings $how ${PLAY:+--play "$PLAY"} --seed ${SEED:-$seed} --first-deal $i --deals $((to - i < step ? to - i : step)) --threads 4 --block 16 --out "$f.json" --deal-rows "$f.new" > "$f.txt" 2>&1 || { say "$f FAILED"; tail -3 "$f.txt"; return 1; }
    rm "$f.txt"; mv "$f.new" "$f"; say "$name $how $i"
  done
}
