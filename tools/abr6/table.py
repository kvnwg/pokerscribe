"""ABR6 at a No-Limit Hold'em table (docs/research/runs/s0/abr6/PREREG.md, section 6): the
trainer's view of the engine's `TableEnv` (engine/crates/abr6/src/env.rs), with numpy arrays
in place of bytes and its generator's state as a dict for a checkpoint.

The target's seats are played inside the engine; only the learner's decisions come out
(`observe`), and `step` takes one column for each. A hand's reward is the learner's real
chips won or lost.
"""
from __future__ import annotations

from typing import List, Tuple

import numpy as np


def engine():
    import pokerscribe_engine as pe  # noqa: PLC0415 (optional module: imported where used)
    return pe


class TableEnv:
    """`episodes` hands at a time against `against`, the learner choosing among `grid`'s
    columns. `gate` names a gate's registered allocation; only the wide-h grid needs one."""

    def __init__(self, against: str, grid: str, players: int, stack_bb: int, episodes: int,
                 seed: int, gate: str = "", tables: str | None = None, threads: int = 1):
        pe = engine()
        self.env = pe.TableEnv(against, grid, players, stack_bb, episodes, seed, gate,
                               None, tables, *([threads] if threads != 1 else []))
        self.players = self.env.players
        self.stack_bb = self.env.stack_bb
        self.big_blind = self.env.big_blind
        self.tensor_len = self.env.tensor_len
        self.feature_version = self.env.feature_version
        self.dim = self.env.tensor_len
        self.width = self.env.num_columns
        self.scale = float(self.env.scale)

    def column_names(self) -> List[str]:
        return list(self.env.column_names())

    @property
    def illegal_target(self) -> int:
        return int(self.env.illegal_target)

    # ----- saved state
    def state(self) -> dict:
        words, resets = self.env.rng_state()
        return {"rng": [int(x) for x in words], "resets": int(resets)}

    def load(self, st: dict) -> None:
        self.env.set_rng_state([int(x) for x in st["rng"]], int(st["resets"]))

    # ----- the episode
    def reset(self) -> List[Tuple[int, float]]:
        return [(int(e), float(p)) for e, p in self.env.reset()]

    @property
    def num_waiting(self) -> int:
        return int(self.env.num_waiting)

    def observe(self):
        """The learner's waiting decisions: (game indices, tensors, legal masks)."""
        idx, tens, masks = self.env.observe()
        k = len(idx)
        obs = np.frombuffer(tens, "<f4").reshape(k, self.dim).copy()
        mask = np.frombuffer(masks, np.uint8).reshape(k, self.width) == 1
        return np.asarray(idx, dtype=np.int64), obs, mask

    def options(self):
        return self.env.options()

    def step(self, actions) -> List[Tuple[int, float]]:
        return [(int(e), float(p)) for e, p in self.env.step([int(a) for a in actions])]


def policy_probs(path: str, obs: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """The engine's forward pass of the policy file at `path` (what the `abr6` program plays)."""
    pe = engine()
    raw = pe.abr6_policy_probs(path, np.ascontiguousarray(obs, dtype="<f4").tobytes(),
                               np.ascontiguousarray(mask, dtype=np.uint8).tobytes())
    return np.frombuffer(raw, "<f8").reshape(len(obs), mask.shape[1]).copy()
