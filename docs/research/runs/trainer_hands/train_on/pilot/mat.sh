# how the gain shrinks as X gets better: this morning's three-player files, strategy only (one hand a deal after 45 and 90 minutes, 128 hands after 45 and 90), natural holes, 255ths
cd /root/on; go() { f=$1; T=./train_on2
python3 - $f <<'P'
import sys, numpy as np, struct, xxhash
sys.path.insert(0,"/root/on"); import fillin as F
n=F.slots("shape3.csv"); f=F.File(f"/root/hands/{sys.argv[1]}.bps",n); np.concatenate([np.zeros(n,"<f4"),np.asarray(f.q).astype("<f4")]).tofile(f"/root/on/mat/{sys.argv[1]}.num")
P
python3 fillin.py like_b /root/hands/$f.bps mat/$f.num 0 mat/X-$f.bps shape3.csv
$T hold spec3.json mat/X-$f.bps 128 1317631 300000 mat/$f-hold.num && python3 fillin.py use mat/X-$f.bps mat/$f-hold.num 10 table.npy mat/$f-0.num shape3.csv && LEGS=3 $T on spec3.json mat/$f-0.num 128 1317632 8100000 0.001 mat/D-$f > mat/$f.txt 2>&1; }
export -f go; printf '%s\n' three-one-4 three-128-4 three-one-2 three-128-2 | xargs -P 4 -I{} bash -c 'go {}'; echo mat done
