#!/bin/bash
# tighter.sh weak TIGHTER OUT ROUNDS | cheat FILL OUT LINE ROUNDS [COSTUME PLAN]: README.md, "A tighter line for the told door". Goes on where it stopped.
# weak: rounds of four evenings of 300 hands, five weak players of a kind each, four at a time; TIGHTER is tighter.rs built on the engine of 451f69196 with exam.patch; WEAK from outside: the lab file, 'FILE?tables=DIR&read=RULES&map=1'; MORE from outside: more words for the council, '&deals=2&margin=0.7'.
# cheat: rounds of 8 evenings of the costume beside `second` at the line LINE, by forms.sh; FULL, SMALL, SECOND from outside.
set -uo pipefail
F=$(cd "$(dirname "$0")" && pwd)/forms.sh
if [ "$1" = cheat ]; then
  export SEED=1322401 AT=second WAYS=told LINE=$4 COSTUME=${6:-} PLAN=${7:-}
  PASSES=$(seq -s ' ' 0 $(($5 - 1))) bash "$F" "$2" "$3/$4" && echo "CHEAT $4: all played"; exit
fi
export B=$2 O=$3 TODAY="salt=1&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0&door=0.02&fits=10:0.2&shout=1&shared=off&ahead=12:2&trust=10:0.2${MORE:-}"
export UNTOLD="salt=1&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02${MORE:-}"
one() { IFS=: read -r kind people cards n <<< "$1"; o=$O/$kind-$n; [ -e "$o-starts.csv" ] && return; mkdir -p "$O/part"; p=$O/part/$kind-$n
  "$B" "$WEAK" "$kind" "$people" "$cards" "$n" 1 300 1000 "$p" 1 "$TODAY" "$UNTOLD" "bare=$BARE" 2> "$p.txt" && mv "$p.csv" "$o.csv" && mv "$p-starts.csv" "$o-starts.csv" || { echo "$1 failed"; tail -2 "$p.txt"; }; }
BARE=${TODAY/&ahead=12:2/}; export BARE=${BARE/&trust=10:0.2/}
export -f one
folk=(1317841 1317849 1317859)
for r in $(seq 0 $(($4 - 1))); do n=$((9100 + r)); echo "formula:1316671:1322403:$n amateur:1316671:1322404:$n learned:1316671:1322405:$n folk:${folk[r % 3]}:1322406:$n"; done | tr ' ' '\n' | xargs -P 4 -I{} bash -c 'one {}'
echo "WEAK: all played"
