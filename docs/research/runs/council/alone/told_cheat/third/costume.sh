# costume.sh: the cheat in costume. From outside: G, SMALL, BOT (files in the form FILE?tables=DIR&read=RULES&map=1), LOCKED (the words of break.sh), L (folder of rows and of the program), and run by hand cell by cell
one() { # name words suit stranger first sessions ways line
  at=$4; [ $at = small ] && x=$SMALL y0=0 || { x=$BOT; y0=1000; }; [ $3 = small ] && y="$SMALL" || y="$G"
  to=$L/costume/$3-$1/$at/$5; mkdir -p $to
  $L/fill11 --file "$G" --strangers "$x;$x;$x;$x" --unknown 1 --who $7 --suit "$y" --seed 1321783 --first $(($5 + y0)) --sessions $6 --threads 4 --line ${8:-10:0.3} --price 8 --council "$2" --to $to; date -u
}
CAP="${LOCKED/rise=0.04/rise=0}&loudest=1"
BOTH="$(echo "$LOCKED" | sed 's/rise=0.04/rise=0.1/;s/fits=10:0.3/fits=10:0.1/')"
for at in small bot; do one cap1 "$CAP" small $at 0 24 cloak:trap-all:0:0.3; done
for at in small bot; do one both "$BOTH" small $at 0 24 cloak:trap-all:0:0.3 10:0.1; done
for first in 24 48; do for at in small bot; do one 0.04 "$LOCKED" small $at $first 24 cloak:trap-all:0:0.3; one cap1 "$CAP" small $at $first 24 cloak:trap-all:0:0.3; done; done
