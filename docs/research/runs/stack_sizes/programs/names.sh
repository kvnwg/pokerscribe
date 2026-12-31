# The names of the bots of README.md, to be read with `. names.sh` once L (the folder of train.sh) is set. NAME is a file of train.sh, such as o100.
READ=never-all-in+near-all-in+tiny-first
groups() { case $1 in s*) echo k30s;; *) echo k30;; esac; }
words() { echo "tables=$L/$(groups "$1")&read=$READ&map=1"; }
plain() { echo "blueprint:$L/$1.bps?$(words "$1")"; }
# The thinking of our best bot, word for word (../../exam/thinker/FROZEN_FIVE.md).
THINK="streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01"
thinker() { echo "over:$THINK@$(plain "$1")"; }
# The whole bot: the council in pots of three and more and before the flop, the thinking in pots of two after the flop. Without the mend, which is made for one file and 100 blinds.
whole() { echo "both:council:$L/$1.bps?$(words "$1")&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5|$(thinker "$1")"; }
# Three files for three depths, the nearest one for each hand: depth s or depth o.
depth() { echo "depth:50+100+200@$(plain "$1"50)|$(plain "$1"100)|$(plain "$1"200)"; }
# Today's council, trim-rise-0.02 of ../../exam/braver/FROZEN_BRAVER.md, without the thinking and the mend.
FIT='agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02'
today() { echo "council:$L/$1.bps?$(words "$1")&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.19&credit=60&copies=2&counts=now&lent=1&$FIT"; }
