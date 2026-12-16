"""Reach-weighted averages of a run's policies (docs/research/runs/n0/PREREG.md, Addendum 5,
section 5.4).

A snapshot k is the policy pi_k over every information set and each set's own reach x_k(I),
the product of the owner's own action probabilities on the path to I (`ToyGame.walk`). The
average with weights w_k,

    avg(a | I) = sum_k w_k x_k(I) pi_k(a | I) / sum_k w_k x_k(I),

is the behavioral form of mixing the snapshots' sequence-form strategies with weights w_k (the
average CFR reports). A plain average of the probabilities at each set is not: it would weigh
a set the owner had stopped reaching like one it reached every time.

Three weightings are kept: uniform (w_k = 1), linear (w_k = t_k, the decisions at the
snapshot) and exponential (weights halving every `half_life` snapshots). Only the numerators
are stored: a row's sum is its denominator, since every pi_k(. | I) sums to 1. A set no snapshot
reached (all its weights zero) plays uniformly over its legal actions; no one can reach it while
the owner plays the average, so it doesn't change the average's exploitability.

Only numpy.
"""
from __future__ import annotations

from typing import Dict

import numpy as np

KINDS = ("uniform", "linear", "exp")


class Averages:
    """The three running averages of one run."""

    def __init__(self, mask: np.ndarray, half_life: float = 64.0):
        self.mask = np.asarray(mask, dtype=bool)
        self.decay = 0.5 ** (1.0 / half_life)
        self.sums: Dict[str, np.ndarray] = {k: np.zeros(self.mask.shape) for k in KINDS}
        self.count = 0

    def add(self, probs: np.ndarray, own_reach: np.ndarray, t: int) -> None:
        """One snapshot: probs (sets x actions, each row summing to 1 over its legal
        actions), own_reach (sets), taken after t decisions."""
        xp = np.where(self.mask, probs, 0.0) * own_reach[:, None]
        self.sums["uniform"] += xp
        self.sums["linear"] += float(t) * xp
        self.sums["exp"] *= self.decay
        self.sums["exp"] += xp
        self.count += 1

    def policy(self, kind: str) -> np.ndarray:
        """The average as a table (sets x actions, rows summing to 1 over the legal actions)."""
        s = self.sums[kind]
        tot = s.sum(axis=1)
        uniform = self.mask / self.mask.sum(axis=1, keepdims=True)
        out = np.where(tot[:, None] > 0.0, s / np.where(tot > 0.0, tot, 1.0)[:, None], uniform)
        return np.where(self.mask, out, 0.0)

    def state(self) -> dict:
        return {"count": self.count, "decay": self.decay,
                "sums": {k: v.copy() for k, v in self.sums.items()}}

    def load(self, st: dict) -> None:
        if st["sums"].keys() != self.sums.keys() or st["decay"] != self.decay:
            raise ValueError("the saved averages are another kind's")
        self.count = int(st["count"])
        self.sums = {k: np.array(v, dtype=np.float64) for k, v in st["sums"].items()}
        for v in self.sums.values():
            if v.shape != self.mask.shape:
                raise ValueError("the saved averages are another game's")
