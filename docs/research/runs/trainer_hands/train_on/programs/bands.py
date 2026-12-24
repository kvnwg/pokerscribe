import numpy as np
from num import *
sh = Shape("shape3.csv"); p, hole = play("XA.bps", sh); r, s = load("XA.num", sh); h, hs = load("XA-hold.num", sh); T = 20
n = sh.each(sh.total(s)); hn = sh.each(sh.total(hs)); act = sh.each(sh.actions)
st = sh.each(sh.street)
print("real regrets by how often X makes the move, weighted by visits; n = visits of the situation (sum)")
bands = [0, 1e-6, 1e-3, 1e-2, .05, .2, .5, .9, .999, 1.01]
for lo_n, hi_n in ((30, 300), (300, 3000), (3000, 1e9)):
    print(f"-- visits {lo_n} to {hi_n}, {((sh.total(s) >= lo_n) & (sh.total(s) < hi_n)).sum()} situations")
    for a, b in zip(bands, bands[1:]):
        m = (p >= a) & (p < b) & (n >= lo_n) & (n < hi_n) & (hn > 0)
        if m.sum() < 50: continue
        q = np.percentile(r[m], [10, 25, 50, 75, 90]); g = np.percentile(h[m] * T, [10, 25, 50, 75, 90])
        c = np.corrcoef(r[m], h[m])[0, 1]
        print(f"p {a:7.0e} to {b:5.3f}: {m.sum():8d} moves  real {q.round().astype(int)}  positive {(r[m] > 0).mean():.2f}   hold x20 {g.round().astype(int)} positive {(h[m] > 0).mean():.2f}  corr {c:.2f}")
