"""ABR6's fixed numbers (docs/research/runs/s0/abr6/PREREG.md): the learner's settings, the
3-player Leduc check (its five fixed strategies, seeds and length) and the lab six-max check
(its files, grids, seeds and length).

ABR6 is a learned best response (Timbers et al., IJCAI 2022, arXiv 2004.09677): a policy
trained by reinforcement learning against a frozen target, the target's seats all played by
the target. Here the learner is PPO (Schulman et al., arXiv 1707.06347), N0's objective with
no reverse KL (tools/n0/train.py), its entropy bonus and learning rate falling linearly to 0
so the policy can end deterministic, as a best response may.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from typing import Dict


@dataclass(frozen=True)
class Config:
    """The learner's settings. The names are N0's where they mean the same (tools/n0/spec.py),
    so N0's networks and objective read them."""

    name: str
    lr: float = 2.5e-4              # Adam's learning rate at t = 0, linear to 0 at the length
    entropy: float = 0.01           # the entropy bonus at t = 0, linear to 0 at the length
    hidden: int = 256
    layers: int = 2
    episodes: int = 1024            # complete episodes (hands) an update
    epochs: int = 4
    minibatches: int = 4
    clip: float = 0.2
    vf_coef: float = 0.5
    max_grad_norm: float = 0.5
    norm_adv: bool = True
    adam_eps: float = 1e-5

    def to_dict(self) -> dict:
        return asdict(self)


def config_from_dict(d: dict) -> Config:
    return Config(**d)


def entropy_coef(cfg: Config, t: int, length: int) -> float:
    """alpha(t) = alpha_0 (1 - t / L), 0 from L on."""
    return cfg.entropy * max(0.0, 1.0 - t / float(length))


def learning_rate(cfg: Config, t: int, length: int) -> float:
    """lr(t) = lr_0 (1 - t / L), with a floor of 1% of lr_0 so the last updates still move."""
    return cfg.lr * max(0.01, 1.0 - t / float(length))


# ------------------------------------------------------------------ the 3-player Leduc check

# The learner's settings for the toy games (PREREG section 3).
LEDUC = Config("L1")

# The check's length in learner decisions, and its checkpoint spacing (PREREG section 3).
LEDUC_LENGTH = 2 ** 24
LEDUC_EVERY = LEDUC_LENGTH // 16

# The five fixed strategies (PREREG section 2): name -> (kind, argument).
#   uniform: every legal action alike; call: check or call; raise: raise when allowed, else
#   call; dirichlet: each information set's probabilities drawn from Dirichlet(1, ..., 1) by
#   numpy's PCG64 from the seed; es-mccfr: plain external-sampling MCCFR's average policy
#   after the iterations, from the seed (ToyGame.es_mccfr).
LEDUC_STRATEGIES: Dict[str, tuple] = {
    "uniform": ("uniform", None),
    "call": ("call", None),
    "raise": ("raise", None),
    "dirichlet": ("dirichlet", 1300554),
    "es-mccfr": ("es-mccfr", (1_000_000, 1300555)),
}

# The three training seeds of every strategy (PREREG section 4).
LEDUC_SEEDS = (1300551, 1300552, 1300553)

# The pilot's strategies (never counted; PREREG section 7): the same kinds on other seeds.
LEDUC_PILOT: Dict[str, tuple] = {
    "pilot-dirichlet": ("dirichlet", 1300584),
    "pilot-es-mccfr": ("es-mccfr", (1_000_000, 1300585)),
    "pilot-es-mccfr-1e4": ("es-mccfr", (10_000, 1300586)),
}
LEDUC_PILOT_SEEDS = (1300581, 1300582)

# The pass rule (PREREG section 5).
LEDUC_PASS_RATIO = 0.80


def leduc_config(**changes) -> Config:
    return replace(LEDUC, **changes)


# ---------------------------------------------------------------- the lab six-max check

# The learner's settings at the table (PREREG section 3): the toy games' with more hands an
# update (a six-max hand gives the learner about one decision, against Leduc's two or three).
TABLE = Config("T1", episodes=4096)

# The lab check's length in learner decisions (PREREG section 6).
TABLE_LENGTH = 8_000_000
