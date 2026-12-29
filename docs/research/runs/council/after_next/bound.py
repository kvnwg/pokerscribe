"""What ../planner/read.py shapes would say for another strike, from its printed reading (reading-shapes.txt), because the payers' rows aren't in the repo.

    python3 bound.py reading-shapes.txt STRIKE ERROR

The shares of hands that each plan opens don't depend on the strike, so they are worked back from the printed bounds. A share that wasn't printed follows
a + b / price from those that were. Good to about 0.1 bb/100, so to a cent at most. Standard library only.
"""
import re
import sys

OLD = (0.623, 0.077)
COST = {"trap6": (0.0, 0.0), "M=0.5": (0.025, 0.007), "M=1": (0.097, 0.012)}


def bound(share, plan, strike, error):
    cost, wrong = COST[plan]
    return 100 * (share * strike - cost + 1.96 * ((share * error) ** 2 + wrong ** 2) ** 0.5)


def solve(top, plan):
    low, high = 0.0, 1.0
    for _ in range(60):
        mid = (low + high) / 2
        low, high = (mid, high) if bound(mid, plan, *OLD) < top else (low, mid)
    return low


def line(points):
    """share = a + b / price through the points, by least squares."""
    xs, ys = [1 / p for p in points], list(points.values())
    n, mx, my = len(xs), sum(xs) / len(xs), sum(ys) / len(ys)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (sum((x - mx) ** 2 for x in xs) or 1)
    return lambda p: my + b * (1 / p - mx)


def shares(text, beyond=()):
    """By form and price: the share of hands each plan opens. `beyond`: prices that weren't printed, from the same lines."""
    out = {}
    for name, body in re.findall(r"^(\S[^\n]*?): the lowest cent that holds: [^\n]*\n((?:    [^\n]*\n?)+)", text, re.M):
        cells = [(int(c) / 100, float(m), float(t), w) for c, m, t, _, w in re.findall(r"0\.(\d\d) \+([\d.]+) \(\+([\d.]+); (\d+)% ([^)]+)\)", body)]
        assert len(cells) == 20, name
        known = {w: {p: solve(t, w) for p, _, t, who in cells if who == w} for w in COST}
        # where paying isn't the best plan on the mean, the mean is trap6's: its share times the strike
        known["trap6"] |= {p: m / 100 / OLD[0] for p, m, _, _ in cells if p >= 0.18}
        half = known["M=0.5"]
        fits = {"trap6": line(known["trap6"]), "M=1": line({p: s for p, s in known["M=1"].items() if p >= 0.12})}
        more = sum(s / fits["trap6"](p) for p, s in half.items()) / len(half) if half else 1.45
        out[name] = {p: {"trap6": known["trap6"].get(p, fits["trap6"](p)), "M=0.5": half.get(p, more * fits["trap6"](p)), "M=1": known["M=1"].get(p, fits["M=1"](p))} for p in [c[0] for c in cells] + list(beyond)}
        for p, _, t, _ in cells:
            again = max(bound(s, w, *OLD) for w, s in out[name][p].items())
            if p >= 0.12 and abs(again - t) > 0.15:
                print(f"  ({name} at {p:.2f}: worked back {again:+.1f}, printed {t:+.1f})")
    assert len(out) == 4
    return out


if __name__ == "__main__":
    strike, error = float(sys.argv[2]), float(sys.argv[3])
    for name, by in shares(open(sys.argv[1]).read()).items():
        tops = {p: max((bound(s, w, strike, error), w) for w, s in x.items()) for p, x in by.items()}
        holds = next((p for p in tops if all(tops[q][0] < 5 for q in tops if q >= p)), None)
        print(f"{name}: the lowest cent that holds: about {holds:.2f}; " + ", ".join(f"{p:.2f} {t:+.1f} ({w})" for p, (t, w) in tops.items() if 0.14 <= p) if holds else f"{name}: none up to 0.25 holds")
