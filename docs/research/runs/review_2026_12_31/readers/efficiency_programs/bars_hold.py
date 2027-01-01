# Do the four looks keep the false-pass rate on the exams' own loud sessions? Bootstrap: each table's session figures with their mean taken away (no lead), drawn with replacement, z at each look with the error seen so far.
import sys, os, math, runpy
import numpy as np
sys.argv = ["looks.py", "/tmp/exam-rows/" + sys.argv[1], sys.argv[1]]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    M = runpy.run_path("docs/research/runs/review_2026_12_31/readers/efficiency_programs/looks.py")
P = M["P"]; rng = np.random.default_rng(7)
WIN, VETO, FR = (5.35, 3.70, 2.96, 2.53), (4.333, 2.963, 2.359, 2.014), (.25, .5, .75, 1.0)
def table(name, arm):
    w = 2 if name.startswith(M["STRONG"]) else 1
    return np.array([r["arms"][arm]["ways"][w] / r["hands"] for r in P[name]])
def rates(names, arm, reps, bars, once):
    X = [table(n, arm) for n in names]; X = [x - x.mean() for x in X]
    ok1 = np.zeros(reps, bool); ok4 = np.zeros(reps, bool); used = np.zeros(reps)
    Z = np.zeros((4, reps))
    num = np.zeros((4, reps)); var = np.zeros((4, reps))
    for x in X:
        n = len(x); d = x[rng.integers(0, n, (reps, n))]
        c1 = np.cumsum(d, 1); c2 = np.cumsum(d * d, 1)
        for i, f in enumerate(FR):
            k = max(2, round(n * f)); m = c1[:, k - 1] / k
            v = (c2[:, k - 1] / k - m * m) * k / (k - 1) / k
            num[i] += m; var[i] += v
    Z = num / np.sqrt(np.maximum(var, 1e-12))
    first = np.full(reps, 9)
    for i in range(3, -1, -1): first[Z[i] >= bars[i]] = i
    kurt = np.mean([((x ** 4).mean() / (x ** 2).mean() ** 2 - 3) for x in X])
    return (Z[3] >= once).mean(), (first < 9).mean(), (first == 0).mean(), kurt, [len(x) for x in X][:3]
def line(title, names, arm, bars, once, reps):
    a, b, c, k, n = rates(names, arm, reps, bars, once); e = math.sqrt(b * (1 - b) / reps)
    print(f"{title}: sessions a table {n}.., excess kurtosis {k:.0f}; one look at {once}: {100 * a:.2f}%; four looks: {100 * b:.2f}% ± {100 * e:.2f} (at the first look {100 * c:.3f}%)")
R = 100000
if sys.argv[2] == "told":
    for x in (1, 2):
        line(f"told, win at the mixed tables, test {x}", [f"{k}-{n}-{t}-{x}" for k in ("formula", "amateur", "learned") for n in (2, 3) for t in ("big-tree", "small", "second", "bot")], 0, WIN, 2.5, R)
    for k in ("formula", "amateur", "learned"): line(f"told, veto at five {k}", [k + "-1", k + "-2"], 0, VETO, 1.96, 20000)
    line("told, veto at the strangers", [f"{t}-{x}" for t in ("small", "second", "bot") for x in (1, 2)], 0, VETO, 1.96, 20000)
else:
    for arm, who in ((0, "A"), (1, "B")):
        for x in (1, 2): line(f"braver {who}, win at the weak tables, test {x}", [f"{k}-{x}" for k in ("formula", "amateur", "learned")], arm, WIN, 2.5, 20000)
        for k in ("formula", "amateur", "learned"): line(f"braver {who}, veto at {k}", [k + "-1", k + "-2"], arm, VETO, 1.96, 10000)
        line(f"braver {who}, veto at the strangers", [f"{t}-{x}" for t in ("small", "second", "bot") for x in (1, 2)], arm, VETO, 1.96, 10000)
