"""What a strategy file doesn't say, filled in from a file whose real numbers are known. Works in pieces, so that a large file fits in memory.
 numbers.py like_b X.bps X.num HOLES OUT.bps SHAPE            X stored as the outside bot's file is: 255ths, and nothing for the least met situations, HOLES (0.055) of the decisions met
 numbers.py fit X.bps X.num HOLD.num T TABLE.npy SHAPE        learn: what the real regrets are, by the move's chance, what the hold says about it (times T), and how often the hold came by
 numbers.py use X.bps HOLD.num T TABLE.npy OUT.num SHAPE [REAL.num]   the regrets that table gives for X, and X's sums (chance x the hold's visits x T). Situations with nothing stored keep the hold's own numbers
 numbers.py scale X.num F OUT.num                             X's real regrets times F (one hand a deal gives about 1/14 of what 128 hands give)"""
import struct, sys
import numpy as np, xxhash

P = np.array([1e-9, 1e-4, 1e-3, 3e-3, 1e-2, .03, .08, .2, .35, .5, .7, .9, .99, .9999]); Z = np.array([-3e5, -1e5, -3e4, -1e4, -3e3, -300, 300, 3e3, 1e4, 3e4, 1e5]); H = np.array([.5, 10, 100, 1000])
SHRINK, FLOOR, PIECE = 200, -3.1e6, 1 << 24

class Piece:
    def __init__(self, rows, start):
        _, actions, groups = rows.T
        self.actions = np.repeat(actions, groups); self.first = np.concatenate([[0], np.cumsum(self.actions)[:-1]]); self.n = len(self.actions); self.slots = int(self.actions.sum())
        self.of = np.repeat(np.arange(self.n), self.actions); self.at = slice(start, start + self.slots)
    def total(self, x): return np.add.reduceat(x, self.first)
    def each(self, x): return x[self.of]

def pieces(shape):
    rows = np.loadtxt(shape, delimiter=",", dtype=np.int64, ndmin=2); size = rows[:, 1] * rows[:, 2]; edge = np.concatenate([[0], np.cumsum(size)]); a = 0
    while a < len(rows):
        b = max(a + 1, int(np.searchsorted(edge, edge[a] + PIECE, side="right")) - 1); yield Piece(rows[a:b], int(edge[a])); a = b

def slots(shape): r = np.loadtxt(shape, delimiter=",", dtype=np.int64, ndmin=2); return int((r[:, 1] * r[:, 2]).sum())
class Num:
    def __init__(self, path, n): self.x = np.memmap(path, "<f4", "r"); self.k = n; assert len(self.x) == 2 * n
    def r(self, q): return self.x[q.at].astype(np.float64)
    def s(self, q): return self.x[q.at.start + self.k: q.at.stop + self.k].astype(np.float64)
class File:
    def __init__(self, path, n):
        with open(path, "rb") as f: self.head = f.read(16); h = struct.unpack("<I", self.head[12:])[0]; self.head += f.read(h)
        self.q = np.memmap(path, "<u2", "r", offset=len(self.head), shape=(n,)); self.path = path
    def play(self, q):
        x = self.q[q.at].astype(np.float64); t = q.total(x); hole = t == 0
        return np.where(q.each(hole), 0, x / np.maximum(q.each(t), 1)), hole

def cells(p, h, visits, T): return np.digitize(p, P) * 100 + np.digitize(T * h, Z) * 5 + np.digitize(visits, H)

def like_b(X, NUM, HOLES, OUT, SHAPE):
    n = slots(SHAPE); f, num = File(X, n), Num(NUM, n); HOLES = float(HOLES)
    met = np.concatenate([q.total(num.s(q)).astype(np.float32) for q in pieces(SHAPE)]); every = met.sum(dtype=np.float64); cut = -1.0
    if HOLES: met.sort(); cut = met[max(0, int(np.searchsorted(np.cumsum(met, dtype=np.float64), HOLES * every)) - 1)]
    del met; h = xxhash.xxh64(f.head, seed=0); lost = gone_n = all_n = 0
    with open(OUT, "wb") as o:
        o.write(f.head)
        for q in pieces(SHAPE):
            p, hole = f.play(q); v = q.total(num.s(q)); x = np.floor(255 * p); rest = 255 * p - x; short = np.rint(255 - q.total(x)).astype(int)
            order = np.lexsort((-rest, q.of)); rank = np.empty(q.slots, int); rank[order] = np.arange(q.slots) - np.repeat(q.first, q.actions); x += rank < q.each(short)
            gone = v.astype(np.float32) <= cut if HOLES else np.zeros(q.n, bool); x[q.each(gone | hole)] = 0
            b = (x * 257).astype("<u2").tobytes(); h.update(b); o.write(b); lost += v[gone].sum(); gone_n += gone.sum(); all_n += q.n
        o.write(h.digest()[::-1])
    print(f"{OUT}: nothing stored for {gone_n / all_n:.1%} of the situations, {lost / every:.2%} of the decisions met; at most {cut:.1f} visits")

def fit(X, NUM, HOLD, T, TABLE, SHAPE):
    n = slots(SHAPE); f, num, hold = File(X, n), Num(NUM, n), Num(HOLD, n); cnt, tot = np.zeros(2000), np.zeros(2000)
    for q in pieces(SHAPE):
        p, hole = f.play(q); r, h = num.r(q), hold.r(q); c = cells(p, h, q.each(q.total(hold.s(q))), float(T)); ok = q.each((q.total(num.s(q)) > 0) & ~hole)
        cnt += np.bincount(c[ok], minlength=2000); tot += np.bincount(c[ok], np.arcsinh(r[ok] / 1000), minlength=2000)
    band = np.arange(2000) // 100; mean = np.bincount(band, tot, 20) / np.maximum(np.bincount(band, cnt, 20), 1)
    np.save(TABLE, (tot + SHRINK * mean[band]) / (cnt + SHRINK))

def use(X, HOLD, T, TABLE, OUT, SHAPE, REAL=None):
    n = slots(SHAPE); f, hold, table, T = File(X, n), Num(HOLD, n), 1000 * np.sinh(np.load(TABLE)), float(T); real = REAL and Num(REAL, n); m = np.zeros(7)
    out = np.memmap(OUT, "<f4", "w+", shape=(2 * n,))
    for q in pieces(SHAPE):
        p, hole = f.play(q); h, hs = hold.r(q), hold.s(q); v = q.total(hs); hole_ = q.each(hole)
        R = np.where(hole_, h, table[cells(p, h, q.each(v), T)]); out[q.at] = np.maximum(R, FLOOR)
        out[q.at.start + n: q.at.stop + n] = np.where(hole_, hs, p * q.each(T * v + 1e-3))
        if real:
            r, w = real.r(q), q.total(real.s(q)); ok = (w > 0) & ~hole; y, g, ww = np.arcsinh(r / 1000), np.arcsinh(R / 1000), q.each(w * ok)
            def rm(x): x = np.maximum(x, 0); t = q.each(q.total(x)); return np.where(t > 0, x / np.maximum(t, 1e-30), 1 / q.each(q.actions))
            a, b = rm(r), rm(R); m += [ww.sum(), (ww * y).sum(), (ww * y * y).sum(), (ww * (y - g) ** 2).sum(), (ww * abs(a - p)).sum() / 2, (ww * abs(b - p)).sum() / 2, (ww * abs(a - b)).sum() / 2]
            sits = (w * ok).sum(); m[4:] += 0; use.sits = getattr(use, "sits", 0) + sits
    if real: print(f"R2 {1 - m[3] / (m[2] - m[1] ** 2 / m[0]):.3f}  play apart, by visits: real and X {m[4] / use.sits:.3f}, filled in and X {m[5] / use.sits:.3f}, filled in and real {m[6] / use.sits:.3f}")

def scale(NUM, F, OUT):
    x = np.memmap(NUM, "<f4", "r"); k = len(x) // 2
    with open(OUT, "wb") as o:
        for a in range(0, len(x), PIECE):
            y = np.array(x[a:a + PIECE]); m = max(0, min(len(y), k - a)); y[:m] = np.maximum(y[:m] * float(F), FLOOR); y.astype("<f4").tofile(o)

if __name__ == "__main__": {"like_b": like_b, "fit": fit, "use": use, "scale": scale}[sys.argv[1]](*sys.argv[2:])
