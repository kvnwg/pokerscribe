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
from typing import Dict, Optional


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
    gae_lambda: float = 1.0         # 1: Monte Carlo returns; below 1, GAE (gamma 1) over the
                                    # learner's own decisions in a hand
    explore: float = 0.0            # the chance a decision explores (a random legal action);
                                    # it and the hand's earlier decisions are not trained on
    # The fix's options (docs/research/runs/s0/abr6/PREREG_FIX.md); their defaults are the
    # registered L2 and T2, which run exactly as before.
    explore_learn: bool = False     # True: a hand's exploring decision also enters the policy's
                                    # clipped surrogate, with its GAE advantage, weighted by
                                    # w = clip(pi_old(a) / mu(a), floor, 1), mu(a) = 1 / (legal
                                    # actions); it stays out of the value loss, the entropy term
                                    # and the advantages' normalization
    explore_floor: float = 1.0      # w's lower clip when the (normalized) advantage is above 0
    explore_floor_down: Optional[float] = None  # w's lower clip when it is 0 or below
                                    # (None: explore_floor's)
    explore_floor_end: float = 0.0  # above 0: explore_floor falls linearly to 0 at this share
                                    # of the run's length, 0 after (0: it stays constant)
    entropy_floor: float = 0.0      # the entropy bonus never falls below this

    def to_dict(self) -> dict:
        return asdict(self)


def config_from_dict(d: dict) -> Config:
    return Config(**d)


def entropy_coef(cfg: Config, t: int, length: int) -> float:
    """alpha(t) = alpha_0 (1 - t / L), 0 from L on; never below the configuration's floor."""
    alpha = cfg.entropy * max(0.0, 1.0 - t / float(length))
    return max(alpha, cfg.entropy_floor) if cfg.entropy_floor > 0.0 else alpha


def explore_floor(cfg: Config, t: int, length: int) -> float:
    """The explored weight's lower clip where the advantage is above 0, at decision t."""
    if cfg.explore_floor_end <= 0.0:
        return cfg.explore_floor
    return cfg.explore_floor * max(0.0, 1.0 - t / (cfg.explore_floor_end * float(length)))


def learning_rate(cfg: Config, t: int, length: int) -> float:
    """lr(t) = lr_0 (1 - t / L), with a floor of 1% of lr_0 so the last updates still move."""
    return cfg.lr * max(0.01, 1.0 - t / float(length))


# ------------------------------------------------------------------ the 3-player Leduc check

# The learner's settings (PREREG section 3), chosen by the pilots on pilot strategies and seeds
# (PREREG section 7): a larger step, a larger entropy bonus and more hands an update than PPO's
# usual defaults (Config's), advantages by GAE at lambda 0.9, and exploring decisions at 0.1.
LEDUC = Config("L2", lr=1e-3, entropy=0.03, episodes=4096, gae_lambda=0.9, explore=0.1)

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
    "es-mccfr": ("es-mccfr", (10_000, 1300555)),
}

# Reported, never deciding (PREREG section 5): a near-equilibrium strategy, where the exact
# best response gains so little that the ratio says little; its shortfall is reported in chips.
LEDUC_REPORTED: Dict[str, tuple] = {
    "es-mccfr-1e6": ("es-mccfr", (1_000_000, 1300556)),
}

# The three training seeds of every strategy (PREREG section 4); the reported strategy's run
# uses the first.
LEDUC_SEEDS = (1300551, 1300552, 1300553)

# The pilots' strategies (never counted; PREREG section 7): the same kinds on other seeds.
LEDUC_PILOT: Dict[str, tuple] = {
    "pilot-dirichlet": ("dirichlet", 1300584),
    "pilot-es-mccfr": ("es-mccfr", (1_000_000, 1300585)),
    "pilot-es-mccfr-1e4": ("es-mccfr", (10_000, 1300586)),
}
LEDUC_PILOT_SEEDS = (1300581, 1300582)

# The pass rule (PREREG section 5).
LEDUC_PASS_RATIO = 0.80


# The fix's learner (docs/research/runs/s0/abr6/PREREG_FIX.md): L2 with the exploring decision
# learned from (the asymmetric weight, its floor falling from 1 to 0 over the run). Chosen by the
# screen on development seeds (PREREG_FIX section 3).
LEDUC_FIX = Config("L3", lr=1e-3, entropy=0.03, episodes=4096, gae_lambda=0.9, explore=0.1,
                   explore_learn=True, explore_floor=1.0, explore_floor_down=0.0,
                   explore_floor_end=1.0)


def leduc_config(**changes) -> Config:
    return replace(LEDUC, **changes)


def leduc_strategies() -> Dict[str, tuple]:
    """Every Leduc strategy a run may name: the five, the reported one and the pilots'."""
    return {**LEDUC_STRATEGIES, **LEDUC_REPORTED, **LEDUC_PILOT}


# ---------------------------------------------------------------- the lab six-max check

# The learner's settings at the table (PREREG section 3): the Leduc check's.
TABLE = Config("T2", lr=1e-3, entropy=0.03, episodes=4096, gae_lambda=0.9, explore=0.1)

# The lab check's length in learner decisions (PREREG section 6), and its checkpoint spacing.
TABLE_LENGTH = 2 ** 25
TABLE_EVERY = TABLE_LENGTH // 16

# The lab files (PREREG section 6): six_max_lab's six-max 100bb files, the less trained first.
LAB_FILES = ("strategy-1000000.bps", "strategy-16000000.bps")
LAB_PILOT_FILE = "strategy-4000000.bps"

# ABR6's grids on them: wide-t (LBR6-wide-T's sizes, standing in for LBR6-wide-H's, which is
# held back for gates) decides; menu (the file's own menu, BR6's actions) is reported.
LAB_GRIDS = ("wide-t", "menu")

# The fix's learner at the table (PREREG_FIX): L3's settings, as T2 is L2's.
TABLE_FIX = replace(LEDUC_FIX, name="T3")

# The fix's counted seeds (PREREG_FIX section 6), from the allocation's seeds held for reruns:
# the Leduc check's training seeds (the reported strategy's run uses the first), and the lab
# rerun's ABR6 training, ABR6 evaluation, LBR6, BR6 MCCFR and BR6 valuation seeds.
FIX_LEDUC_SEEDS = (1300591, 1300592, 1300593)
FIX_TABLE_SEED = 1300594
FIX_EVAL_SEED = 1300595
FIX_LBR6_SEED = 1300596
FIX_BR6_SEED = 1300597
FIX_BR6_VALUE_SEED = 1300598

# Seeds (PREREG section 8).
TABLE_SEED = 1300561          # every ABR6 training run at the table
EVAL_SEED = 1300571           # every ABR6 evaluation match (paired by deal across the files)
LBR6_SEED = 1300572           # LBR6 fcpa6 and LBR6-wide-T (paired by deal across the files)
BR6_SEED = 1300573            # BR6's MCCFR
BR6_VALUE_SEED = 1300574      # BR6's valuation hands
TABLE_PILOT_SEED = 1300582

# The matches (PREREG section 6).
EVAL_DEALS = 100_000
LBR6_FCPA6_DEALS = 48_000
LBR6_WIDE_T_DEALS = 4_800
BR6_ITERATIONS = 64_000_000
BR6_VALUE_HANDS = 1_000_000

# Agreement (PREREG section 6): a difference between the files ranks them when it is at least
# this many standard errors from 0.
RANK_Z = 2.5
