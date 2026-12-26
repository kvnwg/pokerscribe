# Attack c with the plan's own files: the bookkeeper strikes at open councils with frozen notes, the same cards at every form. $0.
# FORM: plain, V0, V2, T-FILE, V-FILE, two-FILE (the second file alone, the council never open)
cd /root/run/planner/two/same3; X=/root/two-target/release/examples; P=/root/weak-lab/pilot; D=/home/user/pokerscribe/docs/research/runs/council
F="$P/e0-time.bps?tables=/root/weak-lab/k20&read=never-all-in+near-all-in&map=1"
words() { local f=${1%%-*} x=${1#*-} s; s="&second=$P/$x-time.bps&second-pays=0.05"; case $f in V0) echo "salt=1&home=seat&pays=0.06&credit=900";; V2) echo "salt=1&home=seat&pays=0.06&credit=900&agree=off&bluffs=agree";; T) echo "salt=1&home=seat&pays=0.06&credit=900$s";; V) echo "salt=1&home=seat&pays=0.06&credit=900&agree=off&bluffs=agree$s";; two) echo "salt=1&home=seat&pays=1000&credit=900$s";; esac; }
notes() { local n=$1 w; [ -s slots_$n.txt ] && return; [ $n = base ] && w=$(words V2) || w=$(words V-$n)
  $X/warm --file "$F" --council "$w" --weak small:1 --tables 1316627 --seed 1318576 --sessions 16 --hands 5,10,20,40 --write 16 --odds odds_$n.txt --threads 4 --out notes_$n.txt > warm_$n.log 2>&1 && python3 $D/room_safety/read.py choose odds_$n.txt 16 > slots_$n.txt; echo "$(date -u +%H:%M) notes $n, $(wc -l < slots_$n.txt) slots"; }
N=${N:-4}; WHO=trap6,books:trap6:0.5,books:trap6:1
for k in ${SLOTS:?}; do for f in ${FORMS:-plain V0 V2 T-gr10 V-gr10 T-td20 V-td20 two-gr10 two-td20}; do
    to=$f/$k; [ -s $to/done ] && continue; mkdir -p $to; case $f in plain) c=(--books 0);; *) n=${f#*-}; [[ $f = V[02] ]] && n=base; notes $n; read -r _ s h <<< "$(sed -n "$((k+1))p" slots_$n.txt)"; [ -n "$h" ] || { echo "$to: no slot"; continue; }; c=(--council "$(words $f)" --notes notes_$n.txt --slot "$s@$h");; esac
    t=$(date +%s); $X/planner --file "$F" "${c[@]}" --who $WHO --seed 1318577 --first $((k*N)) --sessions $N --hands ${HANDS:-300} --threads 4 --to $to > $to/log 2>&1 && date -u +%H:%M > $to/done || echo "$to FAILED $(tail -c 200 $to/log)"
    echo "$to $(( $(date +%s)-t )) s"
done; done
