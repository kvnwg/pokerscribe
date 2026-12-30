"""floors.py ROWS WHICH: README.md's rule on the evenings of track.sh. floors.py ROWS counted FORM KIND LINE: one form with its line, once."""
import csv, math, os, sys
import numpy as np
KINDS, STRONG, GATE = ("folk", "formula", "amateur", "learned", "gut"), ("strong-second", "strong-small"), math.log(19)

def load(path, weak):
    """By form the players' sureness before hands 2 to 300, and by player the session."""
    heads, all_ = {}, {}
    for r in csv.reader(open(path)):
        if r[0].startswith("# "): heads[r[0].split()[1]] = r[0].split("level=")[-1]; continue
        if r[0] != "arm" and r[3] == weak: all_.setdefault(heads[r[0]], {}).setdefault((int(r[1]), int(r[2])), {})[int(r[4])] = float(r[5])
    who = sorted(next(iter(all_.values())))
    out = {}
    for form, x in all_.items():
        assert sorted(x) == who and all(len(x[k]) == 300 for k in who), (path, form)
        out[form] = np.array([[x[k][h] for h in range(1, 300)] for k in who])
    return np.array([k[0] for k in who]), out

N = np.arange(1, 300)
def need(x, kind):
    """By player and hand: the largest line under which the notes are still open; below 0 they aren't at 2.94."""
    return x - GATE if kind == "flat" else (x - GATE) / N

class Look:
    """Tables in one form and kind of line, as sorted lists with weights, so that a line can be set by a share."""
    def __init__(self, G, names, form, kind, counts=None):
        v, w = [], []
        for t in names:
            who, forms = G[t]; x = need(forms[form], kind); c = np.ones(len(who)) if counts is None else counts[t]
            v.append(x.ravel()); w.append(np.repeat(c, x.shape[1]) / (c.sum() * x.shape[1] * len(names)))
        v, w = np.concatenate(v), np.concatenate(w); at = np.argsort(-v); self.v, self.up = v[at], np.cumsum(w[at])
    def share(self, line):
        k = np.searchsorted(-self.v, -line, side="right"); return self.up[k - 1] if k else 0.0
    def line(self, share):
        """The lowest line, 0 or more, that is open at most so often. None: even 0 is open less often."""
        if self.share(0.0) < share: return None
        return self.v[max(np.searchsorted(self.up, share, side="right") - 1, 0)]

def rule(G, form, kind, counts=None):
    base = Look(G, STRONG, "off:1e-3", "rise", counts).share(0.02), Look(G, KINDS, "off:1e-3", "rise", counts).share(0.02)
    s, w = Look(G, STRONG, form, kind, counts), Look(G, KINDS, form, kind, counts)
    a, b = s.line(base[0]), w.line(base[1] - 0.02)
    at_a, at_b = a if a is not None else 0.0, b if b is not None else 0.0
    return base, a, 100 * (w.share(at_a) - base[1]), b, s.share(at_b) / max(base[0], 1e-9), 100 * (w.share(at_b) - base[1])

def draw(G, rng):
    out = {}
    for t, (who, _) in G.items():
        ids = np.unique(who); n = np.bincount(rng.integers(0, len(ids), len(ids)), minlength=len(ids)); out[t] = n[np.searchsorted(ids, who)].astype(float)
    return out

def table(G, form, kind, line):
    of = lambda t: 100 * Look(G, (t,), form, kind).share(line)
    s, w = [of(t) for t in STRONG], [of(t) for t in KINDS]
    return f"second {s[0]:5.2f} small {s[1]:5.2f} mean {np.mean(s):5.2f} | weak {np.mean(w):5.1f} (" + ", ".join(f"{k} {x:.0f}" for k, x in zip(KINDS, w)) + f") | copies {of('copies'):.3f}"

def main():
    folder, which = sys.argv[1:3]; path = lambda t: os.path.join(folder, f"{which}-{t}.csv")
    G = {t: load(path(t), "0") for t in STRONG + ("copies",)} | {t: load(path(t), "1") for t in KINDS}
    print(f"{which}: players {dict((t, len(G[t][0])) for t in G)}. Open hands of 100, hands 2 to 300.")
    print("today, flat line      ", table(G, "off:1e-3", "flat", 0.0)); print("today, rise 0.02 (B)  ", table(G, "off:1e-3", "rise", 0.02))
    if which == "counted":
        form, kind, line = sys.argv[3], sys.argv[4], float(sys.argv[5]); print(f"{form} {kind} {line}", table(G, form, kind, line))
        def verdict(c=None):
            old, new = (lambda names: Look(G, names, "off:1e-3", "rise", c).share(0.02)), (lambda names: Look(G, names, form, kind, c).share(line))
            return new(STRONG) / max(old(STRONG), 1e-9), 100 * (new(KINDS) - old(KINDS))
        r = np.random.default_rng(2); many = np.array([verdict(draw(G, r)) for _ in range(1000)]); lo, hi = np.percentile(many, [2.5, 97.5], axis=0); times, points = verdict()
        one = lambda t, *f: Look(G, (t,), *f[:2]).share(f[2]); worse = [t for t in STRONG if one(t, form, kind, line) > one(t, "off:1e-3", "rise", 0.02)]
        ok = times <= 0.5 and points >= -2 and not worse and one("copies", form, kind, line) <= one("copies", "off:1e-3", "flat", 0.0)
        print(f"THE BAR: against strangers {times:.2f} times as often open as B ({lo[0]:.2f} to {hi[0]:.2f}), against weak ones {points:+.2f} points ({lo[1]:+.1f} to {hi[1]:+.1f}): {'PASSED' if ok else 'NOT PASSED'}")
        print("What follows decides nothing: every form with a line fitted to these evenings.")
    rng = np.random.default_rng(1); draws = [draw(G, rng) for _ in range(300)]; passed = []
    for form in G["folk"][1]:
        print(f"-- {form}; at B's line of 0.02 a hand: {table(G, form, 'rise', 0.02)}")
        for kind in ("flat", "rise"):
            _, a, gain, b, times, left = rule(G, form, kind); got = [rule(G, form, kind, c) for c in draws]
            ga, gb = np.percentile([x[2] for x in got], [2.5, 97.5]), np.percentile([x[4] for x in got], [2.5, 97.5])
            word = lambda x: "2.94 (open less often already)" if x is None else f"{x:.4f}"
            print(f"   {kind}: A, line {word(a)}: weak ones {gain:+.1f} points ({ga[0]:+.1f} to {ga[1]:+.1f}). B, line {word(b)}: strangers {times:.2f} times ({gb[0]:.2f} to {gb[1]:.2f}), weak ones {left:+.1f}")
            two = all(Look(G, (t,), form, kind).share(b or 0.0) <= Look(G, (t,), "off:1e-3", "rise").share(0.02) for t in STRONG)
            safe = lambda x: Look(G, ("copies",), form, kind).share(x or 0.0) <= Look(G, ("copies",), "off:1e-3", "flat").share(0.0)
            if (form, kind) == ("off:1e-3", "rise"): continue      # today's floors: only what a steeper line does by itself
            if gain >= 3 and safe(a): passed.append((gain, form, kind, a or 0.0, "A"))      # open less often against strangers already at 2.94, and still 3 points more: that passes too
            if times <= 0.5 and left >= -2.05 and two and safe(b): passed.append((1 / max(times, 1e-9), form, kind, b or 0.0, "B"))
    if which == "practice": print("PASSED: " + "; ".join(f"{f} {k} {x:.4f} by {r}" for _, f, k, x, r in sorted(passed, reverse=True)) if passed else "NOTHING PASSES: NO")

main()
