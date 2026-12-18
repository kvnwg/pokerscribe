"""N1's fixed numbers (docs/research/runs/n1/PREREG.md): the games, their targets and units
(section 3), arm (a)'s settings carried from N0 (section 4), the checkpoint spacing (section 9),
the seeds (section 15) and the late linear mixture's checkpoints (section 7)."""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass, replace
from typing import Dict, List, Tuple

from tools.n0.spec import DIAG
from tools.n0.spec import Config as N0Config


@dataclass(frozen=True)
class GameSpec:
    key: str            # pf20, pf10, hu20, hu10 (the engine's names)
    stack_bb: int
    push_fold: bool
    gate_seeds: tuple   # section 15
    checkpoint_deals: int  # the seed of section 9's E_k deals (full game)
    h2h_deals: int      # the gate's head-to-head deal seed (full game)
    lbr_deals: int      # the gate's LBR deal seed (full game)
    pilot_deals: tuple  # the pilot's two deal seeds (full game)


GAMES: Dict[str, GameSpec] = {
    "pf20": GameSpec("pf20", 20, True, (1305001, 1305002, 1305003), 0, 0, 0, ()),
    "pf10": GameSpec("pf10", 10, True, (1305004, 1305005, 1305006), 0, 0, 0, ()),
    "hu20": GameSpec("hu20", 20, False, (1305007, 1305008, 1305009), 1305301, 1305021, 1305023,
                     (1305025, 1305026)),
    "hu10": GameSpec("hu10", 10, False, (1305010, 1305011, 1305012), 1305302, 1305022, 1305024,
                     (1305027, 1305028)),
}

SCREEN_SEEDS = {"ff": (1305201, 1305202), "tf": (1305203, 1305204)}
SCREEN_H2H_DEALS = 1305211
DEVELOPMENT = (1305901, 1305999)

# Targets: push-or-fold 5 mbb a hand (in big blinds); the full game's tolerance T, bb/100.
PF_TARGET = 0.005
FULL_T = 10.0
CHECKPOINT_DEALS = 20_000
GATE_H2H_DEALS = 100_000
SCREEN_H2H_DEALS_N = 100_000

# Section 4's ladder of alpha_end, and the AQRE grid of tau in big blinds.
ALPHA_LADDER = (0.05, 0.035, 0.025, 0.018, 0.0125, 0.009, 0.006, 0.0045, 0.003)
TAU_GRID = (2, 1, 0.5, 0.3, 0.2, 0.15, 0.1, 0.07, 0.05, 0.035, 0.025, 0.017, 0.012, 0.008, 0.005)


@dataclass(frozen=True)
class Config(N0Config):
    """N0's Config (M2's column: MMD, alpha annealed to alpha_end, beta 20 annealed, 2.5e-4)
    with the network form."""

    net: str = "ff"


def arm(name: str, alpha_end: float, net: str) -> Config:
    """D0 (M2 unchanged) or D1 (M2 with the learning rate falling as 1/t from A / 16), with
    alpha_end and the form."""
    base: N0Config = DIAG[name]
    return Config(**{**asdict(replace(base, entropy=alpha_end)), "name": f"{name}-{net}-a{alpha_end:g}",
                     "net": net})


def config_from_dict(d: dict) -> Config:
    return Config(**d)


def game_arm(game: str) -> str:
    """Section 4: D1 on push-or-fold, D0 on the full game."""
    return "D1" if GAMES[game].push_fold else "D0"


def mixture_checkpoints(k: int, every: int, size: int = 8) -> List[Tuple[int, float]]:
    """Section 7 and 9: the rolling late mixture at checkpoint k: checkpoints k - 7 to k (1 to
    k while k < 8), weights proportional to t_j = j x every. At k = 0, the network at t = 0
    alone."""
    if k == 0:
        return [(0, 1.0)]
    first = max(1, k - size + 1)
    return [(j, float(j * every)) for j in range(first, k + 1)]


def round_length(rate_per_hour: float, budget_hours: float, push_fold: bool) -> int:
    """Section 13: A = measured decisions per core-hour x budget, rounded down to a multiple
    of 2^20 (push-or-fold: the largest power of 2 that fits, at most 2^27)."""
    a = rate_per_hour * budget_hours
    if push_fold:
        return min(2 ** int(math.floor(math.log2(a))), 2 ** 27)
    return int(a // 2 ** 20) * 2 ** 20
