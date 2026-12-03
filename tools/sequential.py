"""Group-sequential gates: the bar at each look, and what a design costs and finds.

For the group-sequential reading in rule 1 of `docs/research/README.md` (idea A2 of `IDEAS.md`,
adopted by Kevin on 3 Dec 2026; the design is `docs/research/runs/sequential/README.md`). Case-A
gates only, on fixed files, with looks over evaluation deals: a comparison of training
configurations (case B, `docs/research/EVALUATION.md`) reads each run on a fixed number of deals
and never uses these bars. A gate reads z (its edge over its SE) at up to K looks,
at fractions t_1 < ... < t_K = 1 of its largest N in deals, and passes at the first look
where z reaches that look's bar. The bars come from an error-spending function (Lan and
DeMets 1983): the chance that a gate with no edge has passed by look k is alpha(t_k), so the
whole run's chance of a false pass is alpha(1), today's "z >= 2.5 once" (0.62%), wherever
the looks fall. O'Brien-Fleming-type spending spends almost nothing early, so the last bar
stays close to 2.5.

A futility bar (stop and fail when z is below it at a look) may be added: rule 1's is z < 0
at looks 2 and 3 (Kevin, 3 Dec 2026), a pre-registration's option. It is non-binding: the
pass bars are computed as if it were never used, so using it or not never raises the
false-pass chance. `decide` reads one look by these rules, for the jobs that stop a run.

The chances are exact (to about 1e-9), by numerical integration over the path of the
score S_k = z_k sqrt(t_k), which has independent normal steps (Armitage, McPherson and Rowe
1969; Jennison and Turnbull 2000, chapter 19). `drift` is the expected z at t = 1: a gate
whose largest N has expected z `drift` at the end. numpy only.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

# One-sided false-pass chance of today's rule, z >= 2.5 read once.
ALPHA = 0.5 * math.erfc(2.5 / math.sqrt(2))

# Rule 1's futility stop (Kevin, 3 Dec 2026): stop and fail if z is below 0 at looks 2 and 3
# (1-based), never at the first look or the last.
FUTILITY_Z = 0.0
FUTILITY_LOOKS = (2, 3)

_erfc = np.vectorize(math.erfc, otypes=[float])


def norm_sf(x):
    """P(Z > x) for a standard normal Z (elementwise)."""
    return 0.5 * _erfc(np.asarray(x, dtype=float) / math.sqrt(2))


def norm_cdf(x):
    return norm_sf(-np.asarray(x, dtype=float))


def norm_ppf(p: float) -> float:
    """The x with P(Z <= x) = p (bisection; scalars only)."""
    if not 0.0 < p < 1.0:
        raise ValueError("p must be in (0, 1)")
    lo, hi = -40.0, 40.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if 0.5 * math.erfc(-mid / math.sqrt(2)) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def obf_spending(t: float, alpha: float = ALPHA) -> float:
    """Lan-DeMets O'Brien-Fleming-type spending: the false-pass chance used up by time t."""
    if t <= 0:
        return 0.0
    return min(alpha, 2.0 * float(norm_sf(norm_ppf(1.0 - alpha / 2) / math.sqrt(t))))


def pocock_spending(t: float, alpha: float = ALPHA) -> float:
    """Lan-DeMets Pocock-type spending (for comparison; spends more early)."""
    if t <= 0:
        return 0.0
    return min(alpha, alpha * math.log(1.0 + (math.e - 1.0) * t))


def _simpson(n: int) -> np.ndarray:
    w = np.ones(n)
    w[1:-1:2] = 4.0
    w[2:-1:2] = 2.0
    return w / 3.0


class _Path:
    """The sub-density of the score S on the continuation region, look by look."""

    def __init__(self, drift: float, points: int = 1001, width: float = 10.0):
        self.drift = drift
        self.points = points | 1  # odd, for Simpson's rule
        self.width = width
        self.t = 0.0
        self.x = None  # grid of S
        self.g = None  # sub-density times the quadrature weights

    def _step_prob(self, bar_s: float, t: float, upper: bool) -> float:
        """Chance of S at time t being above (upper) or below bar_s, staying in so far."""
        dt = t - self.t
        mean_step = self.drift * dt
        if self.x is None:
            z = (bar_s - mean_step) / math.sqrt(dt)
            return float(norm_sf(z) if upper else norm_cdf(z))
        z = (bar_s - self.x - mean_step) / math.sqrt(dt)
        p = norm_sf(z) if upper else norm_cdf(z)
        return float(np.dot(self.g, p))

    def upper(self, bar: float, t: float) -> float:
        return self._step_prob(bar * math.sqrt(t), t, True)

    def lower(self, bar: float, t: float) -> float:
        return self._step_prob(bar * math.sqrt(t), t, False)

    def advance(self, t: float, upper_bar: float, lower_bar: float | None = None) -> None:
        """Move to time t, keeping the paths that stay between the bars."""
        dt = t - self.t
        sd = math.sqrt(dt)
        mean_t = self.drift * t
        hi = upper_bar * math.sqrt(t)
        lo = mean_t - self.width * math.sqrt(t)
        if lower_bar is not None:
            lo = max(lo, lower_bar * math.sqrt(t))
        if hi <= lo:
            self.x = np.array([lo, lo + 1e-12])
            self.g = np.zeros(2)
            self.t = t
            return
        xs = np.linspace(lo, hi, self.points)
        h = (hi - lo) / (self.points - 1)
        w = _simpson(self.points) * h
        if self.x is None:
            dens = np.exp(-0.5 * ((xs - self.drift * dt) / sd) ** 2) / (sd * math.sqrt(2 * math.pi))
        else:
            d = (xs[:, None] - self.x[None, :] - self.drift * dt) / sd
            dens = (np.exp(-0.5 * d * d) / (sd * math.sqrt(2 * math.pi))) @ self.g
        self.x, self.g, self.t = xs, dens * w, t


def spending_bars(
    t: list[float] | np.ndarray,
    alpha: float = ALPHA,
    spending=obf_spending,
    points: int = 1001,
) -> np.ndarray:
    """The pass bar at each look, for looks at fractions t of the largest N (last t = 1)."""
    t = np.asarray(t, dtype=float)
    if not (np.all(np.diff(t) > 0) and abs(t[-1] - 1.0) < 1e-12 and t[0] > 0):
        raise ValueError("looks must rise strictly from above 0 to 1")
    path = _Path(0.0, points)
    bars = []
    spent = 0.0
    for tk in t:
        target = spending(float(tk), alpha) - spent
        lo, hi = -5.0, 40.0
        for _ in range(100):
            mid = (lo + hi) / 2
            if path.upper(mid, tk) > target:
                lo = mid
            else:
                hi = mid
        bar = (lo + hi) / 2
        spent += path.upper(bar, tk)
        bars.append(bar)
        path.advance(tk, bar)
    return np.array(bars)


def obrien_fleming_bars(k: int, alpha: float = ALPHA, points: int = 1001) -> np.ndarray:
    """The classic O'Brien-Fleming bars for k equal looks: c sqrt(k / j), total chance alpha."""
    t = np.arange(1, k + 1) / k
    shape = np.sqrt(1.0 / t)
    lo, hi = 1.0, 10.0
    for _ in range(80):
        c = (lo + hi) / 2
        if run(t, c * shape, 0.0, points=points).passes > alpha:
            lo = c
        else:
            hi = c
    return (lo + hi) / 2 * shape


@dataclass
class Outcome:
    passes: float  # chance of passing at some look
    pass_by_look: np.ndarray
    stop_by_look: np.ndarray  # chance the run ends at each look (pass, futility or the end)
    expected_t: float  # expected deals played, as a share of the largest N


def run(
    t: list[float] | np.ndarray,
    bars: np.ndarray,
    drift: float,
    futility: np.ndarray | None = None,
    points: int = 1001,
) -> Outcome:
    """What a design does when the expected z at the largest N is `drift`. `futility`, if
    given, is a bar per look (None or -inf for none); the last look has none."""
    t = np.asarray(t, dtype=float)
    k = len(t)
    path = _Path(drift, points)
    up = np.zeros(k)
    down = np.zeros(k)
    for j in range(k):
        up[j] = path.upper(bars[j], t[j])
        f = None if futility is None else futility[j]
        if f is not None and np.isfinite(f) and j < k - 1:
            down[j] = path.lower(f, t[j])
        else:
            f = None
        if j < k - 1:
            path.advance(t[j], bars[j], f)
    reach = 1.0 - np.concatenate([[0.0], np.cumsum(up + down)[:-1]])
    stop = up + down
    stop[-1] = reach[-1]
    expected_t = float(np.dot(stop, t))
    return Outcome(float(up.sum()), up, stop, expected_t)


def beyond(
    t: list[float] | np.ndarray,
    bars: np.ndarray,
    drift: float,
    look: int,
    z: float,
    futility: np.ndarray | None = None,
    points: int = 1001,
) -> float:
    """The chance, at expected z `drift`, of a result at least as far up as stopping at
    `look` (0-based) with `z`, in the stage-wise order: a pass at an earlier look counts as
    further up, a stop for futility at an earlier look as further down."""
    t = np.asarray(t, dtype=float)
    path = _Path(drift, points)
    total = 0.0
    for j in range(look):
        total += path.upper(bars[j], t[j])
        f = None if futility is None else futility[j]
        f = f if f is not None and np.isfinite(f) else None
        path.advance(t[j], bars[j], f)
    return total + path.upper(z, t[look])


def median_unbiased(
    t: list[float] | np.ndarray,
    bars: np.ndarray,
    look: int,
    z: float,
    futility: np.ndarray | None = None,
    points: int = 1001,
) -> float:
    """The bias-adjusted edge, as an expected z at the largest N, of a run that stopped at
    `look` (0-based) with `z`: the drift at which a result this far up or further has
    chance 1/2 (median-unbiased, stage-wise ordering; Jennison and Turnbull 2000, 8.3). In
    bb/100 it is this times the SE the largest N would have: the SE at the stop times
    sqrt(t[look]). A single look gives back z itself."""
    lo, hi = -20.0, 40.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if beyond(t, bars, mid, look, z, futility, points) < 0.5:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def fixed_power(drift: float, bar: float = 2.5) -> float:
    """Today's design: z >= bar read once, at expected z `drift`."""
    return float(norm_sf(bar - drift))


def inflation(
    t: list[float] | np.ndarray,
    bars: np.ndarray,
    design_drift: float,
    futility: np.ndarray | None = None,
    points: int = 1001,
) -> float:
    """How much larger the largest N must be than today's fixed N (expected z
    `design_drift` at the edge the gate is sized for) for the same chance of passing there."""
    target = fixed_power(design_drift)
    lo, hi = 1.0, 2.0
    for _ in range(50):
        r = (lo + hi) / 2
        if run(t, bars, design_drift * math.sqrt(r), futility, points).passes < target:
            lo = r
        else:
            hi = r
    return (lo + hi) / 2


def futility_bars(k: int, z: float = FUTILITY_Z) -> np.ndarray:
    """The futility bar at each of k looks: z at looks 2 and 3, -inf (none) elsewhere. The
    last look never has one: it reads as a fixed test does."""
    f = np.full(k, -np.inf)
    for look in FUTILITY_LOOKS:
        if look < k:
            f[look - 1] = z
    return f


def decide(
    z: float,
    look: int,
    bars: np.ndarray,
    futility: np.ndarray | None = None,
    check_passes: bool = True,
) -> str:
    """What a gate does at `look` (0-based) with `z` read there: "pass" if z reaches the
    look's bar, "fail" if it is under the look's futility bar, "continue" otherwise. At the
    last look there is no "continue": z under the bar fails, as a fixed test does. Before the
    last look a look where the measure's own check fails (`check_passes` False) can't stop
    the run either way (rule 1); at the last look the caller reads the measure its rule picks
    and passes that z."""
    k = len(bars)
    if not 0 <= look < k:
        raise ValueError(f"look {look} is not one of the {k} looks")
    if look == k - 1:
        return "pass" if z >= bars[look] else "fail"
    if not check_passes:
        return "continue"
    if z >= bars[look]:
        return "pass"
    if futility is not None and np.isfinite(futility[look]) and z < futility[look]:
        return "fail"
    return "continue"


def plan(
    fixed_n: int, chunk: int, looks: int = 4, growth: float = 1.02, futility: bool = False
) -> dict:
    """A gate's look table: the largest N (growth times the fixed N, whole chunks), the chunk
    after which each look falls (as equal as whole chunks allow), the bar there, and with
    `futility` the futility bar at each look (None where there is none)."""
    chunks = math.ceil(growth * fixed_n / chunk)
    after = sorted(set(max(1, round(chunks * k / looks)) for k in range(1, looks + 1)))
    t = np.array(after) / chunks
    bars = spending_bars(t)
    fut = futility_bars(len(after)) if futility else np.full(len(after), -np.inf)
    return {"fixed_n": fixed_n, "chunk": chunk, "largest_n": chunks * chunk, "chunks": chunks,
            "look_after_chunk": after, "look_deals": [a * chunk for a in after],
            "fractions": [float(x) for x in t], "bars": [float(b) for b in bars],
            "futility": [float(f) if np.isfinite(f) else None for f in fut]}


def main(argv: list[str] | None = None) -> None:
    import argparse
    import json

    p = argparse.ArgumentParser(description="A gate's looks and bars, for its pre-registration.")
    p.add_argument("--deals", type=int, required=True, help="the fixed N today's sizing rule gives")
    p.add_argument("--chunk", type=int, required=True, help="deals a chunk (a look is a whole chunk)")
    p.add_argument("--looks", type=int, default=4)
    p.add_argument("--futility", action="store_true",
                   help="rule 1's futility stop: fail if z < 0 at looks 2 and 3")
    a = p.parse_args(argv)
    print(json.dumps(plan(a.deals, a.chunk, a.looks, futility=a.futility), indent=1))


if __name__ == "__main__":
    main()
