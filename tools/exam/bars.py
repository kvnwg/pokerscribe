"""The bars of ``tools/sequential.py`` for looks at any times, in the standard library alone: the free machines that play an exam have no numpy, and after the look at the noise
(``sizing.py``) the looks no longer lie at equal shares of the hands. A test holds every figure here against that program (``tests/test_looks.py``)."""
import math
from functools import lru_cache

POINTS, WIDTH = 401, 9.0


def above(x):
    """The chance that a standard normal lies above x."""
    return 0.5 * math.erfc(x / math.sqrt(2))


def turned(p):
    """The x that a standard normal lies above with the chance p."""
    lo, hi = -40.0, 40.0
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if above(mid) > p else (lo, mid)
    return (lo + hi) / 2


def spent(t, alpha):
    """How much of the chance of a false pass may be used up by the share t of the largest size (Lan and DeMets, in the way of O'Brien and Fleming)."""
    return min(alpha, 2 * above(turned(alpha / 2) / math.sqrt(t))) if t > 0 else 0.0


class Path:
    """How the sum is spread over the runs that are still going, look by look. ``drift``: the lead in errors of the largest size."""

    def __init__(self, drift=0.0, points=POINTS):
        self.drift, self.points, self.t, self.at, self.weight = drift, points | 1, 0.0, [0.0], [1.0]

    def over(self, bar, t):
        """The chance to be still going and above ``bar`` errors at the time t."""
        step = math.sqrt(t - self.t)
        ask = bar * math.sqrt(t) - self.drift * (t - self.t)
        return sum(w * 0.5 * math.erfc((ask - x) / step / math.sqrt(2)) for x, w in zip(self.at, self.weight) if w)

    def go_on(self, bar, t, floor=None):
        """To the time t, with the runs that stay under ``bar`` and not under ``floor``."""
        step, root = math.sqrt(t - self.t), math.sqrt(t)
        high, low = bar * root, self.drift * t - WIDTH * root
        low = low if floor is None else max(low, floor * root)
        gap = (high - low) / (self.points - 1)
        at = [low + i * gap for i in range(self.points)]
        move, thin = self.drift * (t - self.t), gap / 3 / (step * math.sqrt(2 * math.pi))
        old = [(x + move, w) for x, w in zip(self.at, self.weight) if w]
        weight = []
        for i, y in enumerate(at):
            simpson = 1 if i in (0, self.points - 1) else 4 if i % 2 else 2
            weight.append(thin * simpson * sum(w * math.exp(-0.5 * ((y - x) / step) ** 2) for x, w in old if abs(y - x) < 9 * step))
        self.at, self.weight, self.t = at, weight, t


@lru_cache(maxsize=None)
def spending(times, alpha, points=POINTS):
    """The bar at each look, for looks at the shares ``times`` (a tuple that rises to 1) of the largest size. Without any lead a run passes with the chance ``alpha`` in all."""
    if not times or abs(times[-1] - 1) > 1e-9 or times[0] <= 0 or any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError(f"looks rise from above 0 to 1, not {times}")
    path, used, out = Path(points=points), 0.0, []
    for t in times:
        want, lo, hi = spent(t, alpha) - used, -5.0, 40.0
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if path.over(mid, t) > want else (lo, mid)
        out.append((lo + hi) / 2)
        used += path.over(out[-1], t)
        if t < 1:
            path.go_on(out[-1], t)
    return tuple(out)


def corrected(times, bars, look, z, floors=None, points=201):
    """The lead without the flattery of an early stop, in errors of the largest size: the one at which a result at least this good has an even chance (median-unbiased, a stop at an
    earlier look counts as better). ``look``: which one stopped, from 0. As ``median_unbiased`` in tools/sequential.py."""
    def chance(drift):
        path, total = Path(drift, points), 0.0
        for j in range(look):
            total += path.over(bars[j], times[j])
            path.go_on(bars[j], times[j], floors[j] if floors else None)
        return total + path.over(z, times[look])
    lo, hi = -20.0, max(40.0, 2 * z / math.sqrt(times[look]))
    for _ in range(30):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if chance(mid) < 0.5 else (lo, mid)
    return (lo + hi) / 2
