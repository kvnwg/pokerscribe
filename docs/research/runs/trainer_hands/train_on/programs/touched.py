import sys, numpy as np
sys.path.insert(0, "/root/on"); import fillin as F
shape = sys.argv[1]
for path in sys.argv[2:]:
    n = F.slots(shape); f = F.File(path, n); sets = met = slots = hit = pts = ptsmet = 0
    rows = np.loadtxt(shape, delimiter=",", dtype=np.int64, ndmin=2); start = np.concatenate([[0], np.cumsum(rows[:, 1] * rows[:, 2])])
    a = 0
    for q in F.pieces(shape):
        x = f.q[q.at]; has = np.add.reduceat(x.astype(np.int64), q.first) > 0
        sets += q.n; met += has.sum()
        b = int(np.searchsorted(start, q.at.stop)); size = rows[a:b, 1] * rows[a:b, 2]; g = rows[a:b, 2]
        per = np.add.reduceat(has.astype(np.int64), np.concatenate([[0], np.cumsum(g)[:-1]])); after = rows[a:b, 0] >= 0
        slots += size.sum(); hit += size[per > 0].sum(); pts += len(g); ptsmet += (per > 0).sum(); a = b
    print(f"{path.split('/')[-1]:18} situations stored {met/sets:6.1%} ({met/1e6:.1f}M)   memory touched {hit/slots:6.1%}   decision points {ptsmet/pts:6.1%}", flush=True)
