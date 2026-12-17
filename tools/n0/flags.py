"""N0's instability flags and 2.8's progress rules, read from a run's scored checkpoints
(docs/research/runs/n0/PREREG.md, section 7; ROADMAP.md 5.0 and 2.8, numbers as proposed there).

E is the list of exploitabilities at a run's scored checkpoints in order (t = 0 first), H the
mean policy entropy over information sets at the same checkpoints."""
from __future__ import annotations

import math
from typing import Dict, List, Optional, Sequence


def _nan(x: float) -> bool:
    return not math.isfinite(x)


def has_nan(E: Sequence[float]) -> bool:
    return any(_nan(e) for e in E)


def diverges(E: Sequence[float]) -> bool:
    """At two scored checkpoints in a row, E_k > 1.5 times the best (lowest) E_j, j < k."""
    best = math.inf
    run = 0
    for k, e in enumerate(E):
        if k > 0 and e > 1.5 * best:
            run += 1
            if run >= 2:
                return True
        else:
            run = 0
        best = min(best, e)
    return False


def collapses(E: Sequence[float], H: Sequence[float], target: float) -> bool:
    """At some scored checkpoint, H_k < 0.05 H_0 while E_k > 3 times the target."""
    if not H:
        return False
    h0 = H[0]
    return any(h < 0.05 * h0 and e > 3.0 * target for e, h in zip(E, H))


def slope(y: Sequence[float]) -> float:
    """Least-squares slope of y against 0, 1, ..."""
    n = len(y)
    xm = (n - 1) / 2.0
    ym = sum(y) / n
    num = sum((i - xm) * (v - ym) for i, v in enumerate(y))
    den = sum((i - xm) ** 2 for i in range(n))
    return num / den


def cycles(E: Sequence[float]) -> bool:
    """Over the last four scored checkpoints: (max - min) > 0.30 times their mean, and the
    least-squares slope against the checkpoint index is not negative."""
    if len(E) < 4:
        return False
    last = list(E[-4:])
    mean = sum(last) / 4.0
    return (max(last) - min(last)) > 0.30 * mean and slope(last) >= 0.0


def improvement(before: float, after: float) -> float:
    """The fraction by which the measure fell from before to after."""
    return (before - after) / before if before > 0 else 0.0


def doubling_points(checkpoints: List[dict], every: int, length: int) -> List[dict]:
    """The scored checkpoints at L/4, L/2 and L (and 2L, 4L ... when extended), by index:
    checkpoint k is the first at t >= k * every."""
    want = []
    k = length // every
    while k >= 1 and len(want) < 64:
        want.append(k)
        if k % 2:
            break
        k //= 2
    by_k = {c["k"]: c for c in checkpoints}
    return [by_k[k] for k in sorted(want) if k in by_k]


def progress(checkpoints: List[dict], every: int, length: int, target: float) -> Dict[str, Optional[bool]]:
    """2.8 at the run's length: undertrained (improved by at least 10% over the last
    doubling) and stalled (short of the target and under 5% over each of the last two)."""
    pts = doubling_points(checkpoints, every, length)
    if len(pts) < 3:
        return {"undertrained": None, "stalled": None}
    e = [p["exploitability"] for p in pts[-3:]]
    last = improvement(e[1], e[2])
    prev = improvement(e[0], e[1])
    return {"undertrained": last >= 0.10,
            "stalled": e[2] > target and last < 0.05 and prev < 0.05}


def run_flags(checkpoints: List[dict], target: float) -> Dict[str, bool]:
    """One run's flags. Divergence is judged across the gate's seeds (2 of 3); the rest per
    run."""
    E = [c["exploitability"] for c in checkpoints]
    H = [c["entropy_info_sets"] for c in checkpoints]
    return {"nan": has_nan(E), "diverges": diverges(E), "collapses": collapses(E, H, target),
            "cycles": cycles(E)}


def gate_flags(runs: List[Dict[str, bool]]) -> Dict[str, bool]:
    """The gate's flags over its seeds (section 7): divergence in 2 of 3 seeds or a NaN in
    any; collapse in any seed; cycling (at the final checkpoint) in any seed."""
    return {"divergence": sum(r["diverges"] for r in runs) >= 2 or any(r["nan"] for r in runs),
            "collapse": any(r["collapses"] for r in runs),
            "cycling": any(r["cycles"] for r in runs)}
