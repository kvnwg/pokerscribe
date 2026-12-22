"""N1's instability flags and 2.8's progress rules (docs/research/runs/n1/PREREG.md, section 9),
read from a run's scored checkpoints. E is the series of the rolling late mixture's measure (t = 0
first), H the entropy series. Push-or-fold uses N0's rules exactly (floor None). The full game's
E is a loss in bb/100 that can be near 0 or below it, so its relative tests are taken against
max(., T), T = 10 bb/100 (floor T)."""
from __future__ import annotations

import math
from typing import Dict, List, Optional, Sequence

from tools.n0.flags import slope


def _scale(x: float, floor: Optional[float]) -> float:
    return x if floor is None else max(x, floor)


def has_nan(E: Sequence[float]) -> bool:
    return any(not math.isfinite(e) for e in E)


def diverges(E: Sequence[float], floor: Optional[float] = None) -> bool:
    """At two scored checkpoints in a row, E_k > m + 0.5 max(m, T), m the best E before k
    (push-or-fold: E_k > 1.5 m)."""
    best = math.inf
    run = 0
    for k, e in enumerate(E):
        if k > 0 and e > best + 0.5 * _scale(best, floor):
            run += 1
            if run >= 2:
                return True
        else:
            run = 0
        best = min(best, e)
    return False


def collapses(E: Sequence[float], H: Sequence[float], target: float) -> bool:
    """At any scored checkpoint, H_k < 0.05 H_0 while E_k > 3 times the target (T)."""
    if not H:
        return False
    h0 = H[0]
    return any(h < 0.05 * h0 and e > 3.0 * target for e, h in zip(E, H))


def cycles(E: Sequence[float], floor: Optional[float] = None) -> bool:
    """Over the last four scored checkpoints: max - min > 0.30 max(mean, T) and the slope
    against the index is not negative."""
    if len(E) < 4:
        return False
    last = list(E[-4:])
    mean = sum(last) / 4.0
    return (max(last) - min(last)) > 0.30 * _scale(mean, floor) and slope(last) >= 0.0


def improvement(before: float, after: float, floor: Optional[float] = None) -> float:
    """By how much the measure fell from before to after, as a share of max(before, T)."""
    s = _scale(before, floor)
    return (before - after) / s if s > 0 else 0.0


def progress(checkpoints: List[dict], key: str, length_k: int, target: float,
             floor: Optional[float] = None) -> Dict[str, Optional[bool]]:
    """2.8 at A (checkpoint index length_k): undertrained (improved by at least 10% of max(E, T)
    from A / 2 to A) and stalled (short of the target and under 5% over each of A / 4 to A / 2
    and A / 2 to A)."""
    by_k = {c["k"]: c for c in checkpoints}
    ks = [length_k // 4, length_k // 2, length_k]
    if any(k not in by_k for k in ks):
        return {"undertrained": None, "stalled": None}
    e = [by_k[k][key] for k in ks]
    last = improvement(e[1], e[2], floor)
    prev = improvement(e[0], e[1], floor)
    return {"undertrained": last >= 0.10, "stalled": e[2] > target and last < 0.05 and prev < 0.05}


def run_flags(checkpoints: List[dict], key: str, entropy_key: str, target: float,
              floor: Optional[float] = None) -> Dict[str, bool]:
    E = [c[key] for c in checkpoints]
    H = [c[entropy_key] for c in checkpoints]
    return {"nan": has_nan(E), "diverges": diverges(E, floor), "collapses": collapses(E, H, target),
            "cycles": cycles(E, floor)}


def gate_flags(runs: List[Dict[str, bool]]) -> Dict[str, bool]:
    """Over the gate's seeds: divergence in 2 of 3 seeds or a NaN in any; collapse in any;
    cycling (at the final checkpoint) in any."""
    return {"divergence": sum(r["diverges"] for r in runs) >= 2 or any(r["nan"] for r in runs),
            "collapse": any(r["collapses"] for r in runs),
            "cycling": any(r["cycles"] for r in runs)}
