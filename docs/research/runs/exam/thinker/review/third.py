"""The third draft's table, reckoned again by the reviewer: made-up exams by the kit's rule (100,000 hands a table and test, amateur twice as many, limits 0.75 and 2 against
today's best and against R+, whose distance is known with an error). Normal noise. python3 third.py [REPS]"""
import math, sys
import numpy as np
rng = np.random.default_rng(1319417)
STR = np.array([1.7, 1.3, 1.3, 1.3]); WEAK = np.array([2.6, 3.7, 2.1]); TIMES = np.array([1, 2, 1]); ALONE = np.array([1.4] * 4)
KW = np.array([[17.41, .88], [19.84, 1.02], [10.61, .91]]); KS, KT, KA, KAT = (1.43, .13), (1.22, .15), (-1.28, .15), (-1.07, .19)
Z = 1.96
def run(strong, weak, n, reps, alone=None, wide=1.0, amateur=None, kinds=None):
    """wide: every spread so many times larger. amateur: its spread alone. kinds: the truth at each weak kind, in place of weak."""
    a = -strong if alone is None else alone
    W = WEAK.copy() if amateur is None else np.array([2.6, amateur, 2.1])
    es, ew, ea = 100 * wide * STR / math.sqrt(n), 100 * wide * W / np.sqrt(n * TIMES), 100 * wide * ALONE / math.sqrt(2 * n)
    s = strong + es * rng.normal(size=(reps, 2, 4)); w = (weak if kinds is None else np.array(kinds)) + ew * rng.normal(size=(reps, 2, 3)); o = a + ea * rng.normal(size=(reps, 4))
    m = lambda e: math.sqrt((e ** 2).sum()) / len(e)
    r2 = math.sqrt(2)
    str_ = s[:, :, 1:].mean((1, 2)); e_str = m(es[1:]) / r2
    win_s = (s.mean(2) >= 2.5 * m(es)).all(1) & (str_ >= 2 * e_str); win_w = (w.mean(2) >= 2.5 * m(ew)).all(1)
    low = lambda x, e: x - Z * e
    kw = w.mean(1); ok = (low(kw, ew / r2) > -2).all(1) & (low(kw + KW[:, 0], np.hypot(ew / r2, KW[:, 1])) > -2).all(1)
    al = s.mean((1, 2)); ea_ = m(es) / r2
    ok &= (low(al, ea_) > -.75) & (low(str_, e_str) > -.75) & (low(al + KS[0], math.hypot(ea_, KS[1])) > -.75) & (low(str_ + KT[0], math.hypot(e_str, KT[1])) > -.75)
    x, y, ex, ey = o.mean(1), o[:, 1:].mean(1), m(ea), m(ea[1:])
    ok &= (x + Z * ex < .75) & (y + Z * ey < .75) & (x + KA[0] + Z * math.hypot(ex, KA[1]) < .75) & (y + KAT[0] + Z * math.hypot(ey, KAT[1]) < .75)
    return ((win_s | win_w) & ok).mean(), win_s.mean(), win_w.mean(), m(es), m(ew)
if __name__ == "__main__":
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 40000
    cases = [(0, 0), (.5, .5), (1, 1), (2, 2), (0, 2), (0, 3), (1, 0), (2, 0)]
    print("hands a table and test | errors strong, weak | through of 100 at (strong, weak): " + " | ".join(f"{a:g},{b:g}" for a, b in cases))
    for wide in (1, 1.33):
        for n in (50000, 75000, 100000, 150000):
            r = [run(a, b, n, reps, wide=wide) for a, b in cases]
            print(f"spread x{wide} {n:7,} | {r[0][3]:.2f}, {r[0][4]:.2f} | " + " | ".join(f"{100 * x[0]:.1f}" for x in r))
    for am in (4.14, 6.0, 8.0): print(f"amateur's spread {am}, 100,000: " + " | ".join(f"{100 * run(a, b, 100000, reps, amateur=am)[0]:.1f}" for a, b in cases))
    n0 = 20_000_000; got = sum(run(0, 0, 100000, 1_000_000)[0] * 1e6 for _ in range(n0 // 1_000_000))
    print(f"no edge anywhere: {int(got)} of {n0:,} get through, one in {n0 / max(got, 1):,.0f}")
    print("two weak kinds up, one down (truth at formula, amateur, learned), 0 among strong files:")
    for k in ((3, 3, -1), (3, 3, -1.5), (3, -1, 3), (3, -1.5, 3), (5, -1, 5), (6.7, -1.5, 5.4), (6.7, -2, 5.4)): print(k, f"{100 * run(0, 0, 100000, reps, kinds=k)[0]:.0f}")
    print("strong 1 better in the first seating, one stranger wins x more in the other:", {x: round(100 * run(1, 1, 100000, reps, alone=x)[0]) for x in (-1, 0, .3, .5, .75, 1)})
