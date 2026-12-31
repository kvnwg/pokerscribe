# costume.sh: the cheat in costume. From outside: G, SMALL, BOT (files in the form FILE?tables=DIR&read=RULES&map=1), LOCKED (the words of break.sh), L (folder of rows and of the program fill, here fill11)
one() { # name words suit stranger first sessions ways line
  at=$4; [ $at = small ] && x=$SMALL y0=0 || { x=$BOT; y0=1000; }; [ $3 = small ] && y="$SMALL" || y="$G"
  to=$L/costume/$3-$1/$at/$5; [ -s $to/${7//:/_}.csv ] && return; mkdir -p $to
  $L/fill11 --file "$G" --strangers "$x;$x;$x;$x" --unknown 1 --who $7 --suit "$y" --seed 1321783 --first $(($5 + y0)) --sessions $6 --threads 4 --line ${8:-10:0.3} --price 8 --council "$2" --to $to; date -u
}
CAP="${LOCKED/rise=0.04/rise=0}&loudest=1"
CAP15="${LOCKED/rise=0.04/rise=0}&loudest=1.5"
for first in 0 24 48; do for at in small bot; do one cap1.5 "$CAP15" small $at $first 24 cloak:trap-all:0:0.3; one 0.04 "$LOCKED" small $at $first 24 cloak:trap-all:0:0.3; one cap1 "$CAP" small $at $first 24 cloak:trap-all:0:0.3; done; done
# the other cells: 0.1: LOCKED with rise=0.1. both: rise=0.1 and fits=10:0.1, --line 10:0.1. untold: the words up to pull=... with rise=0.02&log=on&fits=100:100, --line 100:100.
# five-0.04: --suit "$G", ways cloak:trap-all:0:1 and :0.3. limping: --who strong:trap-all:0,limps:trap-all:0 --seed 1321784 --sessions 200 without --council (and --lure folds).
