"""How much of the memory an old-way training touches, against the share of situations it stores: from the visits per decision point of a six-player lab file with 20 groups.
Every visit of a decision point falls on one group, taken as equally likely; the rounds are scaled up and down by a factor. Expected stored share with 200 groups, and share of slots at points with anything stored."""
import sys, numpy as np
sys.path.insert(0, "/root/on"); import fillin as F
num, shape = sys.argv[1], sys.argv[2]
rows = np.loadtxt(shape, delimiter=",", dtype=np.int64, ndmin=2); size = rows[:, 1] * rows[:, 2]; edge = np.concatenate([[0], np.cumsum(size)]); n = int(edge[-1])
N = F.Num(num, n); v = np.concatenate([np.add.reduceat(N.s(q), np.searchsorted(np.arange(0), 0) + (edge[a:b] - edge[a])) for a, b, q in ((int(np.searchsorted(edge, q.at.start)), int(np.searchsorted(edge, q.at.stop)), q) for q in F.pieces(shape))])
g20 = rows[:, 2]; real = np.where(rows[:, 0] == 0, 169, 200); slots = rows[:, 1] * real
print(f"{len(v):,} decision points, met {np.mean(v > 0):.1%}, visits in all {v.sum():,.0f}, largest {v.max():,.0f}")
for k in [.01, .03, .1, .2, .3, .5, 1, 2, 4, 8, 16, 32, 64, 128, 333]:
    x = v * k; stored = (real * -np.expm1(x * np.log1p(-1 / real))).sum() / real.sum(); hit = (slots * -np.expm1(-x)).sum() / slots.sum()
    print(f"rounds x {k:<6} stored {stored:6.2%}   memory touched {hit:6.1%}")
