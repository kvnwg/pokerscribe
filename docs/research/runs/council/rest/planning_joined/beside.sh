S=/tmp/claude-0/s/218286063982/scratchpad; X=$S/join/target/release/examples/trust_beside; R='read=never-all-in+near-all-in&map=1'
F="$S/lab/mwi-1.bps?tables=$S/lab/k60&$R"; H="$S/lab2/lean-1.bps?tables=$S/lab2/k30&$R"
B='salt=1&home=seat&agree=off&pays=0.19&credit=60&copies=2&counts=now&lent=1&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02'; T='salt=1&home=seat&agree=off&pays=0.19&credit=60&copies=2&counts=now&lent=1&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.04&shared=off&door=0.02&fits=10:0.3'; cd $S/join
go() { $X "$F" "$H" "$2" "$3" "$4" "$5" 1321779 $6 $7 > beside-$1.txt 2>&1; echo "$(date -u +%T) beside $1 $?" >> steps.txt; }
