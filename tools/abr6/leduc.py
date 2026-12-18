"""ABR6 on 3-player Leduc (docs/research/runs/s0/abr6/PREREG.md, sections 2 to 5): the fixed
strategies, the environment in which the learner plays one seat against them, and the exact
values that score it.

The game, its information sets and the exact walk are the engine's (`pokerscribe_engine.ToyGame`,
`ToyEnv`: engine/crates/toygames/src/rl.rs, the same code N0 learns and is scored on). A policy
here is a table over `ToyGame.info_sets()`, `num_actions` columns a row (0 fold, 1 call, 2 raise),
illegal columns 0.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

import numpy as np


def engine():
    import pokerscribe_engine as pe  # noqa: PLC0415 (optional module: imported where used)
    return pe


class Table:
    """A toy game's information sets, read once: keys, owners, tensors and legal masks."""

    def __init__(self, game: str = "leduc", players: int = 3):
        pe = engine()
        self.game = pe.ToyGame(game, players)
        self.name, self.players = game, players
        keys, pl, tens, masks = self.game.info_sets()
        self.keys = np.asarray(keys, dtype=np.uint64)
        self.n = len(keys)
        self.width = self.game.num_actions
        self.dim = self.game.tensor_len
        self.owner = np.frombuffer(pl, np.uint8).astype(np.int64)
        self.obs = np.frombuffer(tens, "<f4").reshape(self.n, self.dim).copy()
        self.mask = np.frombuffer(masks, np.uint8).reshape(self.n, self.width) == 1
        self.row: Dict[int, int] = {int(k): i for i, k in enumerate(keys)}

    # ----- fixed strategies (PREREG section 2)
    def uniform(self) -> np.ndarray:
        return self.mask / self.mask.sum(1, keepdims=True)

    def call(self) -> np.ndarray:
        """Check or call: column 1, legal at every Leduc decision."""
        assert self.mask[:, 1].all()
        t = np.zeros((self.n, self.width))
        t[:, 1] = 1.0
        return t

    def raise_(self) -> np.ndarray:
        """Raise when allowed, else call."""
        t = np.zeros((self.n, self.width))
        can = self.mask[:, 2]
        t[can, 2] = 1.0
        t[~can, 1] = 1.0
        return t

    def dirichlet(self, seed: int) -> np.ndarray:
        """Each set's legal probabilities drawn from Dirichlet(1, ..., 1), sets in key order,
        by numpy's PCG64 from `seed`."""
        gen = np.random.Generator(np.random.PCG64(seed))
        t = np.zeros((self.n, self.width))
        for i in range(self.n):
            legal = np.flatnonzero(self.mask[i])
            t[i, legal] = gen.dirichlet(np.ones(len(legal)))
        return t

    def es_mccfr(self, iterations: int, seed: int) -> np.ndarray:
        raw = self.game.es_mccfr(iterations, seed)
        return np.frombuffer(raw, "<f8").reshape(self.n, self.width).copy()

    def strategy(self, kind: str, arg) -> np.ndarray:
        if kind == "uniform":
            return self.uniform()
        if kind == "call":
            return self.call()
        if kind == "raise":
            return self.raise_()
        if kind == "dirichlet":
            return self.dirichlet(int(arg))
        if kind == "es-mccfr":
            iterations, seed = arg
            return self.es_mccfr(int(iterations), int(seed))
        raise ValueError(f"no fixed strategy {kind!r}")

    # ----- exact values (PREREG section 5)
    def score(self, table: np.ndarray) -> dict:
        t = np.where(self.mask, table, 0.0)
        return self.game.score(np.ascontiguousarray(t, dtype="<f4").tobytes())

    def mixed(self, learner: np.ndarray, fixed: np.ndarray, seat: int) -> np.ndarray:
        """The profile with `learner`'s rows at `seat`'s sets and `fixed`'s elsewhere."""
        own = (self.owner == seat)[:, None]
        return np.where(own, learner, fixed)

    def reference(self, fixed: np.ndarray) -> dict:
        """The fixed strategy's own values v_p (every seat playing it) and the exact best
        response's values b_p = v_p + gain_p, per seat."""
        s = self.score(fixed)
        v = np.asarray(s["values"], dtype=np.float64)
        g = np.asarray(s["gains"], dtype=np.float64)
        return {"values": v.tolist(), "br_values": (v + g).tolist(), "gains": g.tolist(),
                "exploitability": s["exploitability"]}

    def learner_values(self, learner: np.ndarray, fixed: np.ndarray) -> List[float]:
        """a_p: the learner's exact value in seat p, the other seats playing `fixed`."""
        out = []
        for p in range(self.players):
            s = self.score(self.mixed(learner, fixed, p))
            out.append(float(s["values"][p]))
        return out


def ratio(learner_values, ref: dict) -> float:
    """The share of the exact best response's gain the learner reaches, over the seats:
    sum_p (a_p - v_p) / sum_p (b_p - v_p). In a zero-sum game with every seat playing the fixed
    strategy sum_p v_p = 0, so it is also sum_p a_p / sum_p b_p (PREREG section 5)."""
    a = np.asarray(learner_values)
    v = np.asarray(ref["values"])
    b = np.asarray(ref["br_values"])
    return float((a - v).sum() / (b - v).sum())


class LeducBr:
    """The learner in one seat of each game, the other seats played by a fixed table.

    The seats rotate: at the k-th reset game i seats the learner at (i + k) mod players. Only
    the learner's decisions are shown (`observe`); `step` plays them and, in the same step of the
    engine's environment, draws the fixed strategy's actions in every other waiting game (numpy
    PCG64 from the seed and 1). Rewards are the learner's payoff in chips."""

    def __init__(self, table: Table, fixed: np.ndarray, episodes: int, seed: int):
        pe = engine()
        self.t = table
        self.episodes = episodes
        self.env = pe.ToyEnv(table.name, table.players, episodes, seed)
        p = np.where(table.mask, fixed, 0.0)
        p = p / p.sum(1, keepdims=True)
        cum = np.cumsum(p, axis=1)
        # From the last legal column with weight on, a draw u < 1 never passes: the total is
        # set above 1 so rounding can't push a draw into a column of probability 0.
        self.cum = np.where(cum >= cum[:, -1:] - 1e-12, 2.0, cum)
        # The fixed seats' draws: numpy's PCG64 from the run's seed and 1, a stream of its own
        # (the engine's environment and torch use the seed itself, with other generators).
        self.gen = np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed, 1])))
        self.resets = 0
        self.seat = np.zeros(episodes, dtype=np.int64)
        self.dim, self.width = table.dim, table.width
        self.scale = float(table.game.max_payoff)
        self._pending = None

    # ----- saved state
    def state(self) -> dict:
        return {"env_rng": [int(x) for x in self.env.rng_state()],
                "gen": self.gen.bit_generator.state, "resets": self.resets}

    def load(self, st: dict) -> None:
        self.env.set_rng_state([int(x) for x in st["env_rng"]])
        self.gen.bit_generator.state = st["gen"]
        self.resets = st["resets"]

    # ----- the episode
    def reset(self) -> List[Tuple[int, float]]:
        self.env.reset()
        n = self.t.players
        self.seat = (np.arange(self.episodes) + self.resets) % n
        self.resets += 1
        return self._settle([])

    def _read(self):
        idx = np.asarray(self.env.waiting(), dtype=np.int64)
        pl, tens, masks = self.env.observe()
        players = np.frombuffer(pl, np.uint8).astype(np.int64)
        k = len(idx)
        obs = np.frombuffer(tens, "<f4").reshape(k, self.dim)
        mask = np.frombuffer(masks, np.uint8).reshape(k, self.width) == 1
        keys = self.env.keys()
        return idx, players, obs, mask, keys

    def _fixed_actions(self, keys) -> np.ndarray:
        rows = np.fromiter((self.t.row[int(k)] for k in keys), dtype=np.int64, count=len(keys))
        u = self.gen.random(len(rows))
        return (u[:, None] >= self.cum[rows]).sum(1).clip(max=self.width - 1)

    def _step(self, actions: np.ndarray, ended: list) -> None:
        for e, pay in self.env.step([int(a) for a in actions]):
            ended.append((int(e), float(pay[self.seat[e]])))

    def _settle(self, ended: list) -> list:
        """Plays the fixed seats until some waiting game is the learner's (or none waits)."""
        while self.env.num_waiting:
            idx, players, obs, mask, keys = self._read()
            mine = players == self.seat[idx]
            if mine.any():
                self._pending = (idx, mine, obs, mask, keys)
                return ended
            self._step(self._fixed_actions(keys), ended)
        self._pending = None
        return ended

    @property
    def num_waiting(self) -> int:
        return 0 if self._pending is None else int(self._pending[1].sum())

    def observe(self):
        """The learner's waiting decisions: (game indices, tensors, legal masks)."""
        idx, mine, obs, mask, _ = self._pending
        return idx[mine], obs[mine].copy(), mask[mine].copy()

    def step(self, actions) -> List[Tuple[int, float]]:
        """One action column for each of `observe()`'s decisions, in order. Returns the games
        that ended (index, the learner's payoff in chips)."""
        idx, mine, obs, mask, keys = self._pending
        acts = self._fixed_actions(keys)
        a = np.asarray(actions, dtype=np.int64)
        if len(a) != int(mine.sum()):
            raise ValueError(f"{len(a)} actions for {int(mine.sum())} decisions")
        if not mask[mine][np.arange(len(a)), a].all():
            raise ValueError("an illegal action column")
        acts[mine] = a
        ended: list = []
        self._step(acts, ended)
        return self._settle(ended)
