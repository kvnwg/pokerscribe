"""Push-or-fold for N1 (docs/research/runs/n1/PREREG.md, sections 4, 8, 9, 11.1).

- `PF`: the exact score of a policy over the 169 starting hands of each seat, with card removal
  (`app/solver/pushfold.py`'s game and exploitability: big blinds a hand, NashConv / 2), and the
  observations the network reads for each hand (`pokerscribe_engine.pf_observations`: the
  observation is the same for every hand of a class, suits being renamed to a standard form).
- `aqre(tau)`: the logit agent quantal response equilibrium at temperature tau (big blinds),
  where each class of each seat plays action a with probability proportional to
  exp(value(a) / tau), solved by Newton steps along a homotopy from a large tau (residual at
  most 1e-9), the method of N0's `tools/n0/aqre.py`; `floor_table` gives B(tau), its exact
  exploitability, on section 4's grid.
"""
from __future__ import annotations

import math
from functools import lru_cache
from typing import Dict, List, Sequence, Tuple

import numpy as np

from app.solver.pushfold import CLASSES, _Game, solve_push_fold
from tools.n1.spec import ALPHA_LADDER, PF_TARGET, TAU_GRID


def engine():
    import pokerscribe_engine as pe  # noqa: PLC0415
    return pe


class PF:
    """One push-or-fold game (stack in big blinds), blinds 0.5 and 1."""

    def __init__(self, game: str, stack_bb: int):
        self.key = game
        self.stack_bb = stack_bb
        self.g = _Game(float(stack_bb), 0.5, 1.0)
        names, sb, bb, masks = engine().pf_observations(game)
        if list(names) != CLASSES:
            raise ValueError("the engine's starting hands are not in the chart order")
        self.sb_obs = np.frombuffer(sb, "<f4").reshape(169, -1).copy()
        self.bb_obs = np.frombuffer(bb, "<f4").reshape(169, -1).copy()
        m = np.frombuffer(masks, np.uint8).reshape(338, 5) == 1
        self.sb_mask, self.bb_mask = m[:169], m[169:]
        # Columns: the small blind folds (0) or jams (4); the big blind folds (0) or calls (1).
        assert self.sb_mask[:, [0, 4]].all() and self.sb_mask.sum(1).max() == 2
        assert self.bb_mask[:, [0, 1]].all() and self.bb_mask.sum(1).max() == 2

    def observations(self) -> Tuple[np.ndarray, np.ndarray]:
        """(obs 338 x 389, legal masks 338 x 5): the small blind's 169, then the big blind's."""
        return np.concatenate([self.sb_obs, self.bb_obs]), np.concatenate([self.sb_mask, self.bb_mask])

    @staticmethod
    def split(table: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """A 338 x 5 policy table (rows as `observations`) -> (jam, call) per class."""
        return table[:169, 4].astype(float), table[169:, 1].astype(float)

    def exploitability(self, jam: np.ndarray, call: np.ndarray) -> float:
        return float(self.g.exploitability(np.asarray(jam, float), np.asarray(call, float)))

    def score_table(self, table: np.ndarray) -> Dict[str, float]:
        jam, call = self.split(table)
        return {"exploitability": self.exploitability(jam, call),
                "value_sb": float(self.g.value_sb(jam, call)),
                "entropy_info_sets": mean_entropy(table)}

    # ----- the logit equilibrium
    def deltas(self, jam: np.ndarray, call: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Per class, the value of jamming minus folding (small blind) and of calling minus
        folding (big blind facing a jam), each per hand of the class, big blinds."""
        v = self.g.sb_values(call)
        d_sb = (v[:, 1] - v[:, 0]) / self.g.dealt
        w = self.g.bb_values(jam)
        reach = self.g.n.T @ jam  # the weight of each big blind class facing a jam
        with np.errstate(invalid="ignore", divide="ignore"):
            d_bb = np.where(reach > 0, (w[:, 1] - w[:, 0]) / np.where(reach > 0, reach, 1.0), 0.0)
        return d_sb, d_bb

    def aqre(self, tau: float, start: Tuple[np.ndarray, np.ndarray] = None,
             tol: float = 1e-9) -> Tuple[np.ndarray, np.ndarray, float]:
        """The logit AQRE at tau (big blinds): Newton on x = sigmoid(delta(x) / tau) over the
        338 probabilities. Returns (jam, call, residual)."""
        jam, call = (np.full(169, 0.5), np.full(169, 0.5)) if start is None else (start[0].copy(), start[1].copy())
        n, S, dealt = self.g.n, self.g.showdown, self.g.dealt
        bb, sb = self.g.bb, self.g.sb
        # d_sb is affine in call: d_sb = (A_sb @ call + b_sb) / dealt.
        A_sb = (S - bb * n) / dealt[:, None]
        b_sb = (bb * n.sum(1) + sb * dealt) / dealt
        res = math.inf
        for _ in range(200):
            reach = n.T @ jam
            # d_bb = (-S^T jam + bb n^T jam) / (n^T jam): a ratio in jam.
            num = -(S.T @ jam) + bb * reach
            d_bb = num / reach
            d_sb = A_sb @ call + b_sb
            f_sb = jam - _sig(d_sb / tau)
            f_bb = call - _sig(d_bb / tau)
            res = float(max(np.abs(f_sb).max(), np.abs(f_bb).max()))
            if res <= tol:
                break
            # Jacobian of F = [jam - s(d_sb/tau), call - s(d_bb/tau)].
            s1 = _dsig(d_sb / tau) / tau
            s2 = _dsig(d_bb / tau) / tau
            # d d_bb / d jam: (-S^T + bb n^T) / reach - num / reach^2 n^T
            D_bb = (-S.T + bb * n.T) / reach[:, None] - (num / reach ** 2)[:, None] * n.T
            J = np.block([[np.eye(169), -s1[:, None] * A_sb],
                          [-s2[:, None] * D_bb, np.eye(169)]])
            step = np.linalg.solve(J, np.concatenate([f_sb, f_bb]))
            x = np.concatenate([jam, call]) - step
            x = np.clip(x, 1e-300, 1 - 1e-16)
            jam, call = x[:169], x[169:]
        return jam, call, res

    def floor_table(self, grid: Sequence[float] = TAU_GRID) -> List[dict]:
        """B(tau) on the grid, from the largest tau down, each solve started from the last."""
        out = []
        start = None
        for tau in sorted(grid, reverse=True):
            jam, call, res = self.aqre(tau, start)
            if res > 1e-9:
                raise RuntimeError(f"{self.key}: the AQRE at tau {tau} did not converge ({res:.2e})")
            start = (jam, call)
            out.append({"tau": tau, "exploitability": self.exploitability(jam, call), "residual": res})
        return out

    def equilibrium(self) -> dict:
        sol = solve_push_fold(float(self.stack_bb))
        return {"exploitability": sol.exploitability, "value_sb": sol.value_sb, "iterations": sol.iterations}


def _sig(x: np.ndarray) -> np.ndarray:
    return 0.5 * (1.0 + np.tanh(0.5 * x))


def _dsig(x: np.ndarray) -> np.ndarray:
    s = _sig(x)
    return s * (1.0 - s)


def mean_entropy(table: np.ndarray) -> float:
    p = np.asarray(table, dtype=np.float64)
    terms = np.where(p > 0.0, p * np.log(np.where(p > 0.0, p, 1.0)), 0.0)
    return float(-terms.sum(axis=1).mean())


def interpolate(table: List[dict], tau: float) -> float:
    """B(tau), log-log between the grid's points (clamped at its ends)."""
    pts = sorted((r["tau"], r["exploitability"]) for r in table)
    if tau <= pts[0][0]:
        return pts[0][1]
    if tau >= pts[-1][0]:
        return pts[-1][1]
    for (t0, b0), (t1, b1) in zip(pts, pts[1:]):
        if t0 <= tau <= t1:
            w = (math.log(tau) - math.log(t0)) / (math.log(t1) - math.log(t0))
            return math.exp(math.log(b0) + w * (math.log(b1) - math.log(b0)))
    raise AssertionError


def choose_alpha_end(table: List[dict], sigma_m_chips: float, big_blind: float = 100.0,
                     margin: float = 1.1, target: float = PF_TARGET) -> dict:
    """Section 4, rule 1: the largest alpha_end of the ladder with B(1.1 alpha_end sigma M) at
    most half the target; 0.003 if none."""
    rows = []
    pick = None
    for a in ALPHA_LADDER:
        tau = margin * a * sigma_m_chips / big_blind
        b = interpolate(table, tau)
        rows.append({"alpha_end": a, "tau_bb": tau, "floor": b, "ok": b <= target / 2})
        if pick is None and b <= target / 2:
            pick = a
    return {"alpha_end": pick if pick is not None else ALPHA_LADDER[-1], "ladder": rows}


@lru_cache(maxsize=4)
def game(key: str) -> PF:
    return PF(key, {"pf20": 20, "pf10": 10}[key])
