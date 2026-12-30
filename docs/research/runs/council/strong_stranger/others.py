"""Step 1b of README.md: other strong files as the third answer. others.py ROWS pick; others.py ROWS count FORM KIND LINE (once). FORM: plain or slip."""
import sys, os
import numpy as np
argv, sys.argv = sys.argv, ["stranger.py"]
import importlib.util
spec = importlib.util.spec_from_file_location("stranger", os.path.join(os.path.dirname(os.path.abspath(__file__)), "stranger.py")); S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
KINDS, GATE, RISES = S.KINDS, S.GATE, S.RISES
ALL, STRONG = ("big", "second", "out"), {"strong": "second", "strong-out": "out", "strong-big": "big"}

def margin(group, files, form, kind, line):
    _, sure, g = group; n = np.arange(1, sure.shape[1] + 1)
    names = [f if form == "plain" else f"{f}-1:0.02" for f in files]
    s = sure - np.maximum(0, np.max([g[x] for x in names], axis=0)) if names else sure
    return s - GATE - (line * n if kind == "rise" else line)

def share(*x): return (margin(*x) >= 0).mean()
def weak(G, files, *f): return np.mean([share(G[k], files, *f) for k in KINDS])
def strangers(G, files, *f):
    """At each strong table without the file that sits there."""
    return [share(G[k], [x for x in files if x != own], *f) for k, own in STRONG.items()]

def fit(G, files, form, kind, target):
    if weak(G, files, form, kind, 0.0) < target: return None
    lo, hi = 0.0, 40.0 if kind == "flat" else 0.6
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if weak(G, files, form, kind, mid) >= target else (lo, mid)
    return lo

def boot(G, one, two, rounds=2000):
    """The mean of the three strong tables, one form over the other: the middle 95% by session."""
    rng = np.random.default_rng(1); means = []
    for files, *f in (one, two):
        by = []
        for k, own in STRONG.items():
            g = G[k]; m = (margin(g, [x for x in files if x != own], *f) >= 0).mean(1); by.append(np.array([m[g[0] == s].mean() for s in np.unique(g[0])]))
        means.append(by)
    picks = [rng.integers(0, len(x), (rounds, len(x))) for x in means[0]]
    a, b = (np.mean([x[p].mean(1) for x, p in zip(by, picks)], axis=0) for by in means)
    return np.percentile(a / np.maximum(b, 1e-9), [2.5, 97.5])

def line(name, G, files, *f):
    s = strangers(G, files, *f); each = ", ".join(f"{k} {100 * share(G[k], files, *f):.0f}" for k in KINDS)
    print(f"{name:30} strangers: second {100 * s[0]:5.2f}%, outside {100 * s[1]:5.2f}%, big {100 * s[2]:5.2f}%, mean {100 * np.mean(s):5.2f}% | copies {100 * share(G['copies'], files, *f):4.2f}% | weak {100 * weak(G, files, *f):.1f}% ({each})")

def main():
    folder, what = argv[1:3]; which = {"pick": "practice", "count": "counted"}[what]
    path = lambda x: os.path.join(folder, f"others-{which}-{x}.csv")
    G = {k: S.load(path(k), "1") for k in KINDS} | {k: S.load(path(k), "0") for k in list(STRONG) + ["copies"]}
    print(f"others, {which}: strangers {[len(G[k][0]) for k in STRONG]}, copies {len(G['copies'][0])}, weak ones {[len(G[k][0]) for k in KINDS]}")
    none = ([], "plain")
    line("today's line", G, *none, "flat", 0.0)
    for r in RISES: line(f"rise={r}", G, *none, "rise", r)
    old = np.mean(strangers(G, *none, "rise", 0.02))
    if what == "count":
        form, kind, x = argv[3], argv[4], float(argv[5]); line(f"files, {form} {kind} {x}", G, ALL, form, kind, x)
        s, base = strangers(G, ALL, form, kind, x), strangers(G, *none, "rise", 0.02); w = 100 * (weak(G, ALL, form, kind, x) - weak(G, *none, "rise", 0.02))
        lo, hi = boot(G, (ALL, form, kind, x), ([], "plain", "rise", 0.02))
        ok = np.mean(s) <= 0.5 * old and all(a <= b for a, b in zip(s, base)) and w >= -2
        print(f"against strangers {np.mean(s) / old:.2f} times as often open as rise=0.02 ({lo:.2f} to {hi:.2f}), against weak ones {w:+.1f} points: {'PASSED' if ok else 'NOT PASSED'}"); return
    best = []
    for r in RISES:
        target, base = weak(G, *none, "rise", r), np.mean(strangers(G, *none, "rise", r))
        print(f"-- at the weak share of rise={r}, {100 * target:.1f}%; it is open against strangers in {100 * base:.2f}%:")
        for form in ("plain", "slip"):
            for kind in ("flat", "rise"):
                x = fit(G, ALL, form, kind, target); at = 0.0 if x is None else x
                s = strangers(G, ALL, form, kind, at); note = "" if x is not None else f" (open less often against weak ones at 2.94 already, {100 * weak(G, ALL, form, kind, 0.0):.1f}%)"
                print(f"  all files, {form} {kind} {at:.4f}: mean {100 * np.mean(s):.2f}%, {np.mean(s) / base:.2f} times; {', '.join(f'{100 * v:.2f}' for v in s)}{note}")
                if r == RISES[0] and x is not None: best.append((np.mean(s), form, kind, x))
        for k, own in STRONG.items():   # the ceiling, and each other file by itself
            for f in ALL:
                x = fit(G, [f], "slip", "flat", target)
                if x is not None: print(f"  strangers {own}, guess {f}{' (HIS OWN, the ceiling)' if f == own else ''}, slip flat {x:.3f}: {100 * share(G[k], [f], 'slip', 'flat', x):.2f}% (rise={r}: {100 * share(G[k], *none, 'rise', r):.2f}%)")
    if best: got, form, kind, x = min(best); print(f"PICKED: {form} {kind} {x:.4f}"); line(f"files, {form} {kind} {x:.4f}", G, ALL, form, kind, x)
    else: print("PICKED: nothing, every form is open less often against weak players at 2.94 already")

main()
