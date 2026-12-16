"""N0's fixed numbers (docs/research/runs/n0/PREREG.md): the games with their targets, planned
lengths, caps and seeds (sections 2, 5, 9), and arm (a)'s twelve screen configurations with
their schedules (section 4)."""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field
from typing import Dict, Optional


@dataclass(frozen=True)
class GameSpec:
    """One of N0's four games."""

    key: str            # kuhn2, kuhn3, leduc2, leduc3
    game: str           # the bindings' name: kuhn or leduc
    players: int
    target: float       # exploitability target (section 2)
    length: int         # planned length L, decisions (section 5)
    cap_hours: float    # CPU core-hours a gate run (section 5)
    screen_first: int   # first screen seed (section 9)
    gate_seeds: tuple   # the 3 gate seeds (section 9)


GAMES: Dict[str, GameSpec] = {
    "kuhn2": GameSpec("kuhn2", "kuhn", 2, 0.005, 2 ** 24, 4.0, 1304201, (1304001, 1304002, 1304003)),
    "kuhn3": GameSpec("kuhn3", "kuhn", 3, 0.01, 2 ** 24, 4.0, 1304251, (1304011, 1304012, 1304013)),
    "leduc2": GameSpec("leduc2", "leduc", 2, 0.10, 2 ** 26, 40.0, 1304301, (1304021, 1304022, 1304023)),
    # 5 times the median of tabular ES-MCCFR at 10^7 iterations (Addendum 1: 1.377e-2).
    "leduc3": GameSpec("leduc3", "leduc", 3, 0.0688, 2 ** 27, 100.0, 1304351, (1304031, 1304032, 1304033)),
}


@dataclass(frozen=True)
class Config:
    """Arm (a)'s settings. The fixed ones (section 4's table) have defaults; the screen varies
    the entropy, the reverse KL and the learning rate."""

    name: str
    form: str                       # "ppo" or "mmd"
    entropy: float                  # alpha: the constant, or alpha_end when annealed
    entropy_annealed: bool
    kl: float = 0.0                 # beta: the constant, or beta_end when annealed (MMD only)
    kl_annealed: bool = False
    lr: float = 2.5e-4
    hidden: int = 256
    layers: int = 2
    episodes: int = 1024            # complete episodes an update
    epochs: int = 4
    minibatches: int = 4
    clip: float = 0.2
    vf_coef: float = 0.5
    max_grad_norm: float = 0.5
    norm_adv: bool = True
    adam_eps: float = 1e-5

    def to_dict(self) -> dict:
        return asdict(self)


def _ppo(name, entropy, annealed, lr):
    return Config(name, "ppo", entropy, annealed, lr=lr)


def _mmd(name, entropy, annealed, kl, kl_annealed, lr):
    return Config(name, "mmd", entropy, annealed, kl=kl, kl_annealed=kl_annealed, lr=lr)


# Section 4's grid, in its order (configuration i of section 9's seed rule is its index + 1).
CONFIGS: Dict[str, Config] = {c.name: c for c in [
    _ppo("P1", 0.05, False, 2.5e-4),
    _ppo("P2", 0.02, False, 2.5e-4),
    _ppo("P3", 0.01, True, 2.5e-4),
    _ppo("P4", 0.003, True, 2.5e-4),
    _ppo("P5", 0.01, True, 1e-3),
    _ppo("P6", 0.003, True, 1e-3),
    _mmd("M1", 0.05, False, 0.05, False, 2.5e-4),
    _mmd("M2", 0.05, True, 20.0, True, 2.5e-4),
    _mmd("M3", 0.01, True, 20.0, True, 2.5e-4),
    _mmd("M4", 0.003, True, 20.0, True, 2.5e-4),
    _mmd("M5", 0.01, True, 20.0, True, 1e-3),
    _mmd("M6", 0.003, True, 20.0, True, 1e-3),
]}

ORDER = list(CONFIGS)


def screen_seeds(game: str, config: str) -> tuple:
    """Section 9: configuration i (1 to 12) takes the game's first seed + 2(i - 1) and the
    next."""
    i = ORDER.index(config) + 1
    first = GAMES[game].screen_first + 2 * (i - 1)
    return (first, first + 1)


def floor_t(t: int, anchor: int) -> float:
    """t' = max(t, A / 1024): the annealed schedules' start is at most 32 times their end."""
    return max(float(t), anchor / 1024.0)


def entropy_coef(cfg: Config, t: int, anchor: int) -> float:
    """alpha(t): alpha_end sqrt(A / t') when annealed, else the constant."""
    if not cfg.entropy_annealed:
        return cfg.entropy
    return cfg.entropy * math.sqrt(anchor / floor_t(t, anchor))


def kl_coef(cfg: Config, t: int, anchor: int) -> float:
    """beta(t): beta_end sqrt(t' / A) when annealed (Sokota et al.'s 1 / eta_t), else the
    constant; 0 for PPO."""
    if cfg.form != "mmd":
        return 0.0
    if not cfg.kl_annealed:
        return cfg.kl
    return cfg.kl * math.sqrt(floor_t(t, anchor) / anchor)


def config_from_dict(d: dict) -> Config:
    return Config(**d)
