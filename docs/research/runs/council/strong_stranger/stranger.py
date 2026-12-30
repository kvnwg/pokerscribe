"""A third answer in the notes, read by README.md, step 1. stranger.py ROWS WHERE pick: the practice evenings. stranger.py ROWS WHERE count GUESS KIND LINE: the counted ones, once.
ROWS: the folder of track.sh; WHERE: lab or real; KIND: flat or rise, with LINE added to 2.94 or for every hand."""
import csv, math, os, sys
import numpy as np
KINDS, GATE, RISES = ("folk", "formula", "amateur", "learned", "gut"), math.log(19), (0.02, 0.03, 0.04)

def load(path, weak):
    """By player: his session, and by hand how sure today's notes are and how much better each guess explains him than our file."""
    rows = csv.reader(x for x in open(path) if not x.startswith("#"))
    head = next(rows); at = head.index("file"); names = head[at + 1:]; all_ = {}
    for r in rows:
        if r[3] == weak: all_.setdefault((int(r[1]), int(r[2])), []).append([float(r[5])] + [float(x) - float(r[at]) for x in r[at + 1:]])
    who = sorted(all_); x = np.array([all_[k] for k in who])
    return np.array([k[0] for k in who]), x[:, 1:, 0], {n: x[:, 1:, i + 1] for i, n in enumerate(names)}

def margin(group, guess, kind, line):
    """By player and hand, from the second one on: how far the notes stand above the line."""
    _, sure, guesses = group; n = np.arange(1, sure.shape[1] + 1)
    s = sure - np.maximum(0, guesses[guess]) if guess else sure
    return s - GATE - (line * n if kind == "rise" else line)

def share(group, *form): return (margin(group, *form) >= 0).mean()
def weak(groups, *form): return np.mean([share(groups[k], *form) for k in KINDS])

def fit(groups, guess, kind, target):
    """The highest line of its kind that is open against the weak ones as often as `target`; None if even 2.94 is open less often."""
    if weak(groups, guess, kind, 0.0) < target: return None
    lo, hi = 0.0, 40.0 if kind == "flat" else 0.6
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if weak(groups, guess, kind, mid) >= target else (lo, mid)
    return lo

def boot(groups, one, two, rounds=2000):
    """Open hands against strangers, one form over the other: the middle 95% by session."""
    g = groups["strong"]; ids = np.unique(g[0]); a, b = ((margin(g, *f) >= 0).mean(1) for f in (one, two))
    a, b = (np.array([x[g[0] == s].mean() for s in ids]) for x in (a, b)); rng = np.random.default_rng(1)
    pick = rng.integers(0, len(ids), (rounds, len(ids))); ratio = a[pick].mean(1) / np.maximum(b[pick].mean(1), 1e-9)
    return np.percentile(ratio, [2.5, 97.5])

def line(name, groups, form):
    each = ", ".join(f"{k} {100 * share(groups[k], *form):.0f}" for k in KINDS)
    print(f"{name:34} strangers {100 * share(groups['strong'], *form):5.2f}%, beside weak ones {100 * np.mean([share(groups[k + '+'], *form) for k in KINDS]):5.2f}%, copies {100 * share(groups['copies'], *form):4.2f}% | weak {100 * weak(groups, *form):.1f}% ({each})")

def main():
    folder, where, what = sys.argv[1:4]; which = {"pick": "practice", "count": "counted"}[what]
    path = lambda x: os.path.join(folder, f"{where}-{which}-{x}.csv")
    groups = {k: load(path(k), "1") for k in KINDS} | {k + "+": load(path(k), "0") for k in KINDS} | {k: load(path(k), "0") for k in ("strong", "copies")}
    print(f"{where}, {which}: {len(groups['strong'][0])} strangers, {len(groups['copies'][0])} copies, weak ones {[len(groups[k][0]) for k in KINDS]}; hands 2 to {groups['strong'][1].shape[1] + 1}")
    old = [(None, "flat", 0.0)] + [(None, "rise", r) for r in RISES]
    for f in old: line("today's line" if f[1] == "flat" else f"rise={f[2]}", groups, f)
    if what == "count":
        guess, kind, x = sys.argv[4], sys.argv[5], float(sys.argv[6]); form = (guess, kind, x); line(f"{guess} {kind} {x}", groups, form)
        s, w = (share(groups["strong"], *form) / share(groups["strong"], *old[1]), 100 * (weak(groups, *form) - weak(groups, *old[1]))); lo, hi = boot(groups, form, old[1])
        print(f"against strangers {s:.2f} times as often open as rise=0.02 ({lo:.2f} to {hi:.2f}), against weak ones {w:+.1f} points: {'PASSED' if s <= 0.5 and w >= -2 else 'NOT PASSED'}"); return
    best = []
    for r in RISES:
        target, base = weak(groups, None, "rise", r), share(groups["strong"], None, "rise", r)
        print(f"-- open against the weak ones as often as rise={r}, {100 * target:.1f}%; it is open against strangers in {100 * base:.2f}%:")
        for guess in [None] + list(groups["strong"][2]):
            for kind in ("flat", "rise"):
                x = fit(groups, guess, kind, target)
                if x is None: print(f"  {str(guess):9} {kind}: open less often at 2.94 already, {100 * weak(groups, guess, kind, 0.0):.1f}%, strangers {100 * share(groups['strong'], guess, kind, 0.0):.2f}%"); continue
                got = share(groups["strong"], guess, kind, x); print(f"  {str(guess):9} {kind} {x:6.3f}: strangers {100 * got:5.2f}%, {got / base:.2f} times")
                if r == RISES[0] and guess: best.append((got, guess, kind, x))
    if best: got, guess, kind, x = min(best); print(f"PICKED: {guess} {kind} {x:.4f}"); line(f"{guess} {kind} {x:.3f}", groups, (guess, kind, x))

if __name__ == "__main__": main()
