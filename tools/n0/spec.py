"""N0's fixed numbers (docs/research/runs/n0/PREREG.md): the games with their targets, planned
lengths, caps and seeds (sections 2, 5, 9), arm (a)'s twelve screen configurations with their
schedules (section 4), the diagnosis's five arms D0 to D4 with their seeds (Addendum 5), and the
gate on the linear average: each game's arm, read length and seeds (Addendum 6)."""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field, replace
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
    # Addendum 5 (the diagnosis); the defaults are the registered behaviour.
    lr_decay_from: float = 0.0      # > 0: lr x min(1, lr_decay_from A / t), the late 1/t decay
    magnet: str = "uniform"         # "checkpoint": the magnet is the policy as last scored
    # The sampling development of 18 Dec 2026 (docs/research/runs/n0/sampling/); the defaults
    # are the registered behaviour. set_weight > 0 weights each sample's policy terms by
    # max(nu(I), count_floor)^(-set_weight), nu(I) its information set's visits an episode
    # (a running count, half-life count_halflife updates). explore > 0 plays every seat's
    # actions from (1 - explore) pi + explore uniform, with the beliefs, the action and the
    # play after it weighted back to pi (importance weights, the belief part normalized per
    # information set by its running mean, half-life belief_halflife updates).
    # update "critic": the policy is not trained on the sampled decisions' surrogate; each
    # update it is fitted, on policy_sets information sets drawn uniformly from those seen so
    # far, to MMD's step in logit space computed from a learned action-value network (the
    # critic), which is trained on the sampled decisions with their exploration weights. Every
    # set then moves at the same pace, whatever its visit rate (train.py, critic_update). In
    # this form the set weights weight the critic's regression instead of the policy terms.
    set_weight: float = 0.0
    count_halflife: float = 256.0
    count_floor: float = 0.0
    explore: float = 0.0
    belief_halflife: float = 64.0
    update: str = "surrogate"
    policy_sets: int = 1024

    def to_dict(self) -> dict:
        d = asdict(self)
        # Configurations that use none of the sampling options keep the dictionary they had
        # before them, so their saved states, manifests and readings are unchanged.
        for key, default in SAMPLING_DEFAULTS.items():
            if d[key] == default:
                del d[key]
        return d

    @property
    def sampled(self) -> bool:
        """Whether the run needs each sample's information set (set weights, exploration or
        the critic update)."""
        return self.set_weight > 0.0 or self.explore > 0.0 or self.update != "surrogate"


SAMPLING_DEFAULTS = {"set_weight": 0.0, "count_halflife": 256.0, "count_floor": 0.0, "explore": 0.0,
                     "belief_halflife": 64.0, "update": "surrogate", "policy_sets": 1024}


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


def learning_rate(cfg: Config, t: int, anchor: int) -> float:
    """The learning rate at t: constant, or (Addendum 5, D1 and D4) constant up to
    lr_decay_from x A, then falling as 1/t."""
    if cfg.lr_decay_from <= 0.0:
        return cfg.lr
    start = cfg.lr_decay_from * anchor
    return cfg.lr * min(1.0, start / max(float(t), 1.0))


def config_from_dict(d: dict) -> Config:
    return Config(**d)


# Addendum 5: the diagnosis's arms, each M2 with one or two changes (section 5.3).
DIAG: Dict[str, Config] = {c.name: c for c in [
    replace(CONFIGS["M2"], name="D0"),
    replace(CONFIGS["M2"], name="D1", lr_decay_from=1.0 / 16.0),
    replace(CONFIGS["M2"], name="D2", episodes=4096),
    replace(CONFIGS["M2"], name="D3", magnet="checkpoint"),
    replace(CONFIGS["M2"], name="D4", lr_decay_from=1.0 / 16.0, magnet="checkpoint"),
]}

DIAG_ORDER = list(DIAG)
GAME_INDEX = {"kuhn2": 0, "kuhn3": 1, "leduc2": 2, "leduc3": 3}
DIAG_FIRST = 1304401    # n0-diagnosis in docs/research/seeds.json


def diag_seeds(game: str, arm: str) -> tuple:
    """Addendum 5, section 5.5: game g and arm i take 1,304,401 + 20 g + 2 i and the next."""
    first = DIAG_FIRST + 20 * GAME_INDEX[game] + 2 * DIAG_ORDER.index(arm)
    return (first, first + 1)


ALL_CONFIGS: Dict[str, Config] = {**CONFIGS, **DIAG}


@dataclass(frozen=True)
class GateAvg:
    """Addendum 6: one game's gate on the linear average."""

    game: str
    arm: str            # a diagnosis arm (DIAG), chosen by Addendum 6, 6.2
    length: int         # the read length R (6.3); the schedules' anchor stays the game's L
    seeds: tuple        # gate-n0's repeat span (6.4)


GATE_AVG: Dict[str, GateAvg] = {g.game: g for g in [
    GateAvg("kuhn2", "D3", 2 ** 24, (1304051, 1304052, 1304053)),
    GateAvg("kuhn3", "D1", 2 ** 26, (1304061, 1304062, 1304063)),
    GateAvg("leduc2", "D0", 2 ** 28, (1304071, 1304072, 1304073)),
    GateAvg("leduc3", "D1", 2 ** 29, (1304081, 1304082, 1304083)),
]}
GATE_AVG_SCORED = "linear"  # the average the gate scores (Addendum 6, 6.1): avg_linear

# Addendum 7: a new gate on the linear average for the games Addendum 6 failed, read as 6.5
# reads, on fresh seeds of gate-n0, under results/gate_a7/.
GATE_A7: Dict[str, GateAvg] = {g.game: g for g in [
    GateAvg("kuhn2", "D1", 2 ** 27, (1304054, 1304055, 1304056)),
]}
GATE_SETS: Dict[str, Dict[str, GateAvg]] = {"gate_avg": GATE_AVG, "gate_a7": GATE_A7}  # results folder -> gate
