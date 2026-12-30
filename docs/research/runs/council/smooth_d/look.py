"""Which smooth distribution could stand in for the rows of single people in the council's kind D? (README.md here)

    python3 -I look.py engine/crates/council/data/doubles.bin > look.txt        about 2 minutes on one core, needs numpy
    python3 -I look.py engine/crates/council/data/doubles.bin --write           the two shapes that go on, as in data/styles.txt

Only sums over people are printed, never a row and never a smallest or largest value.
"""
import struct
import sys

import numpy as np

STYLE = 44 * 64 + 38 * 64  # where the six numbers' weights begin, in floats
b = open(sys.argv[1], "rb").read()
off = STYLE + 6 * 64 + 64 + 64 * 48 + 48 + 48 * 3 + 3 + 6 * 64
n = struct.unpack_from("<I", b, 4 * off)[0]
rows = np.frombuffer(b, "<f4", offset=4 * off + 4).reshape(n, 7).astype(float)
z, hands = rows[:, :6], rows[:, 6]


# One bell curve: its middle and how the numbers go together.
def bell(x, w, how):
    m = w @ x / w.sum()
    y = x - m
    c = (w[:, None] * y).T @ y / w.sum()
    if how == "own":
        return m, np.diag(np.diag(c))
    if how == "thread":  # one thread through all six: each number hangs on it by its own strength
        s = np.sqrt(np.diag(c))
        r, u = c / np.outer(s, s), np.full(6, 0.3)
        for _ in range(500):
            v, e = np.linalg.eigh(r - np.diag(1 - u))
            l = e[:, -1] * np.sqrt(max(v[-1], 0))
            u = np.clip(l * l, 0, 0.95)
        return m, np.outer(s, s) * (np.outer(l, l) + np.diag(1 - u))
    return m, c


def logp(x, m, c):
    y = np.linalg.solve(np.linalg.cholesky(c), (x - m).T)
    return -0.5 * (y * y).sum(0) - 0.5 * np.linalg.slogdet(c)[1] - 3 * np.log(2 * np.pi)


def together(x, p, f):
    L = np.stack([np.log(q) + logp(x, *g) for q, g in zip(p, f)], 1)
    t = L.max(1, keepdims=True)
    e = np.exp(L - t)
    return t[:, 0] + np.log(e.sum(1)), e / e.sum(1, keepdims=True)


def bells(x, k, how, rounds=200):
    if k == 1:
        return np.ones(1), [bell(x, np.ones(len(x)), how)]
    at = x[np.random.default_rng(0).choice(len(x), k, replace=False)]
    g = -((x[:, None] - at) ** 2 / x.var(0)).sum(2)
    g = np.exp(g - g.max(1, keepdims=True))
    g /= g.sum(1, keepdims=True)
    for _ in range(rounds):
        p = g.mean(0)
        f = [bell(x, g[:, j] + 1e-9, how) for j in range(k)]
        f = [(m, c + 1e-4 * np.diag(x.var(0))) for m, c in f]
        g = together(x, p, f)[1]
    return p, f


# A lopsided number is made even by a logarithm, log(x + shift), with the shift that leaves no lean.
def lean(y):
    y = (y - y.mean()) / y.std()
    return (y**3).mean()


def shift(x):
    if abs(lean(x)) < 0.3:
        return None
    lo, hi = -x.min() + 1e-3, 50.0
    for _ in range(80):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if lean(np.log(x + m)) > 0 else (m, hi)
    return hi


s = [shift(z[:, k]) for k in range(6)]
bent = [k for k in range(6) if s[k] is not None]


def bend(x):
    y, stretch = x.copy(), np.zeros(len(x))
    for k in bent:
        y[:, k] = np.log(np.maximum(x[:, k] + s[k], 1e-6))
        stretch -= y[:, k]
    return y, stretch


def unbend(y):
    x = y.copy()
    for k in bent:
        x[:, k] = np.exp(y[:, k]) - s[k]
    return x


if "--write" in sys.argv:
    row = lambda x: " ".join(f"{v:.2f}" for v in x)
    print("# Two smooth distributions of the six numbers that say how somebody plays (docs/research/runs/council/smooth_d/README.md). No line is about one person:")
    print("# every figure was fitted to over 100 people. A number with a shift is drawn as a logarithm, log(x + shift).")
    x = bend(z)[0]
    lost = {}
    for name, k, how in (("large", 2, "full"), ("small", 1, "thread")):
        p, f = bells(x, k, how)
        share = np.round(p, 2)
        print(f"\nshape {name}\nshift " + " ".join("-" if v is None else f"{v:.2f}" for v in s))
        F = []
        for q, (m, c) in zip([share[0], round(1 - share[0], 2)] if k == 2 else [1.0], f):
            print(f"bell {q:.2f}\nmiddle {row(m)}")
            if how == "full":
                L = np.linalg.cholesky(c)
                for i in range(6):
                    print("pull " + row(L[i, : i + 1]))
            else:
                sd = np.sqrt(np.diag(c))
                r = c / np.outer(sd, sd)
                l = np.array([np.sqrt(abs(r[i, j] * r[i, m] / r[j, m])) for i, j, m in [(0, 1, 4), (1, 0, 4), (2, 1, 4), (3, 0, 1), (4, 0, 1), (5, 0, 1)]])
                l *= [np.sign(r[i, 1]) if i != 1 else 1 for i in range(6)]
                L = np.c_[l * sd, np.diag(sd * np.sqrt(1 - l * l))]
                print("thread " + row(L[:, 0]) + "\nown " + row(np.diag(L[:, 1:])))
            L = np.round(L, 2)
            F.append((np.round(m, 2), L @ L.T + 1e-9 * np.eye(6)))
        lost[name] = (together(x, p, f)[0] - together(x, np.array([share[0], 1 - share[0]]) if k == 2 else p, F)[0]).mean() / np.log(2)
    print("bits a person lost by the two decimals:", {k: round(float(v), 3) for k, v in lost.items()}, file=sys.stderr)
    sys.exit()

print(f"{n} people. Bent: numbers {[k + 1 for k in bent]}, shifts {[round(float(s[k]), 2) for k in bent]}")
print("spread of each number", np.round(z.std(0), 2), "lean", np.round([lean(z[:, k]) for k in range(6)], 1))
W = np.frombuffer(b, "<f4", offset=4 * STYLE, count=6 * 64).reshape(6, 64).astype(float)
print("what one spread moves in the network, the first number = 1:", np.round(np.linalg.norm(W, axis=1) * z.std(0) / (np.linalg.norm(W[0]) * z[:, 0].std()), 2))
d = np.sort((z[:, 5] - z[:, 5].mean()) ** 2)
print("share of the sixth number's variance that comes from ten people:", round(d[-10:].sum() / d.sum(), 2))
lh = np.log(hands)
print("one spread more hands moves the numbers by (spreads)", np.round([np.corrcoef(bend(z)[0][:, k], lh)[0, 1] for k in range(6)], 2))

print("\n-- people left out, ten parts, how well foretold (bits a person, errors over people)")


def left_out(k, how, bend_it, times):
    out = np.zeros(n)
    x, stretch = bend(z) if bend_it else (z, np.zeros(n))
    for t in range(times):
        part = np.random.default_rng(100 + t).permutation(n) % 10
        for j in range(10):
            p, f = bells(x[part != j], k, how)
            out[part == j] += together(x[part == j], p, f)[0] + stretch[part == j]
    return out / times / np.log(2)


base, thrifty = left_out(1, "own", False, 20), left_out(1, "thread", True, 20)
extra = len(bent)
for name, k, how, bend_it, figures, times in (
    ("one bell, one thread", 1, "thread", 0, 18, 20), ("one bell, full", 1, "full", 0, 27, 20),
    ("one bell, one thread, bent", 1, "thread", 1, 18, 20), ("one bell, full, bent", 1, "full", 1, 27, 20),
    ("two bells, own spreads, bent", 2, "own", 1, 25, 6), ("two bells, full", 2, "full", 0, 55, 6), ("two bells, full, bent", 2, "full", 1, 55, 6),
    ("three bells, full, bent", 3, "full", 1, 83, 2)):
    l = left_out(k, how, bend_it, times)
    p, _ = bells(bend(z)[0] if bend_it else z, k, how)
    say = lambda d: f"{d.mean():+.2f} ± {d.std() / np.sqrt(n):.2f}"
    print(f"{name:30}{figures + extra * bend_it:3d} figures: over six numbers on their own {say(l - base)}, over one thread bent {say(l - thrifty)}, people behind each bell {np.sort(np.round(p * n)).astype(int)}")

print("\n-- the sixteen most unlike people of a crowd of", n, "and the whole crowd: the rows' figures against 300 crowds drawn")


def sixteen(x, first):
    kept, near = [first], ((x[:, :5] - x[first, :5]) ** 2).sum(1)
    while len(kept) < 16:
        kept.append(int(near.argmax()))
        near = np.minimum(near, ((x[:, :5] - x[kept[-1], :5]) ** 2).sum(1))
    return x[kept], np.sqrt(near.max())


def figures_of(x, first):
    y, reach = sixteen(x, first)
    d = np.sqrt(((y[:, None, :5] - y[None, :, :5]) ** 2).sum(2)) + 1e9 * np.eye(16)
    return np.r_[d.min(1).mean(), reach, y.std(0), y.mean(0), x.std(0), x.mean(0)]


names = ["nearest other", "nobody farther than"] + [f"{a} {k + 1}" for a in ("the 16: spread", "the 16: middle", "all: spread", "all: middle") for k in range(6)]
now = figures_of(z, int(hands.argmax()))
xb = bend(z)[0]
for name, k, how in (("one bell, one thread, bent", 1, "thread"), ("two bells, full, bent", 2, "full")):
    p, f = bells(xb, k, how)
    L = [np.linalg.cholesky(c) for _, c in f]
    if k == 2:
        F = [(np.round(m, 2), np.round(l, 2) @ np.round(l, 2).T + 1e-9 * np.eye(6)) for (m, _), l in zip(f, L)]
        print("two bells rounded to two decimals lose", round((together(xb, p, f)[0] - together(xb, np.round(p, 2), F)[0]).mean() / np.log(2), 3), "bits a person")
    for cut in (0, 3, 2.5):
        r, got = np.random.default_rng(5), []
        for _ in range(300):
            x = []
            while len(x) < n:
                j = int(r.random() >= p[0])
                y = L[j] @ r.standard_normal(6)
                if not cut or (np.abs(y) <= cut * np.sqrt(np.diag(f[j][1]))).all():
                    x.append(f[j][0] + y)
            x = unbend(np.array(x))
            u = ((x - x.mean(0)) / x.std(0))[:, :5]
            got.append(figures_of(x, int((u * u).sum(1).argmin())))
        lo, hi = np.percentile(got, [2.5, 97.5], axis=0)
        off = [f"{a} {o:.2f} ({l:.2f} to {h:.2f})" for a, o, l, h in zip(names, now, lo, hi) if not l <= o <= h]
        print(f"{name}, {'no cut' if not cut else f'cut at {cut} spreads'}: outside the middle 95%: {len(off)} of {len(names)}. " + "; ".join(off))
