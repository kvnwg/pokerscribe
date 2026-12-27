"""ABR6's learner (docs/research/runs/s0/abr6/PREREG.md, section 3): PPO in one seat against a
frozen target, saved and resumed like N0's runs and the tools/cloud jobs.

    python -m tools.abr6.train leduc --strategy es-mccfr --seed 1300551 \\
        --out docs/research/runs/s0/abr6/leduc/es-mccfr-1300551
    python -m tools.abr6.train table --against blueprint:LAB/strategy-1000000.bps \\
        --grid wide-t --seed 1300561 --length 8000000 --out RUN

One run, one seed, one PyTorch thread. The target is frozen: its seats are played by its own
strategy inside the environment (Leduc: tools/abr6/leduc.py; six-max: the engine's TableEnv,
engine/crates/abr6), and only the learner's decisions reach the network. The networks and the
clipped objective are N0's (tools/n0/train.py: separate policy and value networks, orthogonal
initialization, per-minibatch advantage normalization, gradient clipping) with no reverse KL;
the entropy bonus and the learning rate fall linearly (tools/abr6/spec.py). The return of a
decision is the learner's payoff at the end of its hand, divided by the game's scale; the
advantages are GAE's over the hand's learner decisions (gamma 1, the configuration's lambda).
With the configuration's `explore` above 0, a hand's first exploring decision (a uniformly
random legal column) and the decisions before it are left out of the update. The fix's options
(docs/research/runs/s0/abr6/PREREG_FIX.md, off in L2 and T2): with `explore_learn` the exploring
decision itself enters the policy's surrogate (`fix_losses`), and `entropy_floor` keeps the
entropy bonus from falling below a floor.

Files in --out:
- manifest.json: the target, configuration, seed, length, git commit and versions.
- metrics.jsonl: a "checkpoint" line every --every decisions (Leduc: the learner's exact value
  in every seat and the share of the exact best response's gain; six-max: the mean training
  payoff since the last checkpoint over the hands without an exploring decision, their number
  as "hands", and the policy saved for the arena), and a "window" line every eighth of that
  (training statistics).
- policy-<k>.json (six-max): the policy network at checkpoint k, as engine/crates/abr6 reads it.
- state.pt: everything needed to continue, written at every checkpoint, every 10 minutes and on
  SIGTERM (exit 75). A resumed run ends bit for bit where an uninterrupted one does (tested).
- done.json when the run ends.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import platform
import signal
import sys
import time
from typing import Dict, List, Optional

import numpy as np
import torch
from torch import nn

from tools.abr6 import spec
from tools.abr6.spec import Config, config_from_dict, entropy_coef, learning_rate
from tools.n0.train import Nets, entropy, git_commit, losses, masked_log_probs, reverse_kl, write_json

SAVED = 75
SAVE_EVERY_S = 600.0


def engine():
    import pokerscribe_engine as pe  # noqa: PLC0415
    return pe


# ------------------------------------------------------------------------- the policy file

def policy_json(policy: nn.Sequential, meta: dict) -> dict:
    """The policy network as engine/crates/abr6 reads it (`Mlp::from_json`): dense layers in
    order, each `rows` x `cols` weights (row-major, out x in) and biases, tanh between them,
    none after the last."""
    layers = []
    for m in policy:
        if isinstance(m, nn.Linear):
            w = m.weight.detach().double().numpy()
            layers.append({"rows": int(w.shape[0]), "cols": int(w.shape[1]),
                           "weights": [float(x) for x in w.reshape(-1)],
                           "bias": [float(x) for x in m.bias.detach().double().numpy()]})
        elif not isinstance(m, nn.Tanh):
            raise ValueError(f"a layer the engine doesn't read: {m}")
    return {"format": "pokerscribe-abr6-policy/1", "activation": "tanh", "layers": layers, **meta}


# ------------------------------------------------------------------------------- targets

class LeducTarget:
    """3-player Leduc against a fixed table, scored exactly at each checkpoint."""

    kind = "leduc"

    def __init__(self, strategy: str, cfg: Config, seed: int, strategies: Optional[dict] = None):
        from tools.abr6.leduc import LeducBr, Table, ratio  # noqa: PLC0415
        strategies = strategies or spec.leduc_strategies()
        if strategy not in strategies:
            raise ValueError(f"no Leduc strategy {strategy!r}: one of {sorted(strategies)}")
        self.strategy = strategy
        self.what = strategies[strategy]
        self.table = Table("leduc", 3)
        self.fixed = self.table.strategy(*self.what)
        self.ref = self.table.reference(self.fixed)
        self.env = LeducBr(self.table, self.fixed, cfg.episodes, seed)
        self._ratio = ratio
        self.is_obs = torch.from_numpy(self.table.obs)
        self.is_mask = torch.from_numpy(self.table.mask)

    def describe(self) -> dict:
        return {"target": "leduc3", "strategy": self.strategy, "what": list(self.what) if
                isinstance(self.what, tuple) else self.what, "reference": self.ref,
                "info_sets": self.table.n}

    def score(self, run: "Run", k: int) -> dict:
        with torch.no_grad():
            logp = masked_log_probs(run.nets.policy(self.is_obs), self.is_mask)
            probs = logp.double().exp().numpy()
            ent = float(entropy(logp, self.is_mask).double().mean())
        if not np.isfinite(probs).all():
            return {"values": None, "ratio": float("nan"), "entropy_info_sets": ent}
        a = self.table.learner_values(probs, self.fixed)
        greedy = np.zeros_like(probs)
        greedy[np.arange(len(probs)), np.where(self.table.mask, probs, -1.0).argmax(1)] = 1.0
        ag = self.table.learner_values(greedy, self.fixed)
        return {"values": a, "ratio": self._ratio(a, self.ref), "greedy_values": ag,
                "greedy_ratio": self._ratio(ag, self.ref), "entropy_info_sets": ent}


class TableTarget:
    """Six-max against a table strategy (a blueprint file), through the engine's TableEnv."""

    kind = "table"

    def __init__(self, against: str, grid: str, cfg: Config, seed: int, gate: Optional[str] = None,
                 players: int = 6, stack_bb: int = 100, tables: Optional[str] = None, threads: int = 1):
        from tools.abr6.table import TableEnv  # noqa: PLC0415
        if grid == "wide-h":
            check_gate(gate)
        self.against, self.grid = against, grid
        self.tables = tables
        self.env = TableEnv(against, grid, players, stack_bb, cfg.episodes, seed, gate or "",
                            tables, threads)
        self.threads = threads
        self.payoff_sum = 0.0
        self.payoff_n = 0

    def describe(self) -> dict:
        e = self.env
        return {"target": "table", "against": self.against, "grid": self.grid,
                "columns": e.column_names(), "players": e.players, "stack_bb": e.stack_bb,
                "tensor_len": e.tensor_len, "features": e.feature_version,
                **({"tables": self.tables} if self.tables else {}),
                **({"side_by_side": True} if self.threads > 1 else {})}

    def record(self, payoffs: np.ndarray) -> None:
        self.payoff_sum += float(payoffs.sum())
        self.payoff_n += len(payoffs)

    def score(self, run: "Run", k: int) -> dict:
        mean = self.payoff_sum / max(self.payoff_n, 1)
        bb = self.env.big_blind
        out = {"hands": self.payoff_n, "train_bb_per_100": 100.0 * mean / bb}
        self.payoff_sum, self.payoff_n = 0.0, 0
        path = run.path(f"policy-{k}.json")
        write_json(path, policy_json(run.nets.policy, {"against": self.against, "grid": self.grid,
                                                        "checkpoint": k, "t": run.t,
                                                        "tensor_len": self.env.tensor_len,
                                                        "features": self.env.feature_version,
                                                        "columns": self.env.column_names()}))
        out["policy"] = os.path.basename(path)
        return out


def fix_losses(nets: Nets, cfg: Config, alpha: float, obs, mask, actions, logp_old_a, logp_old,
               returns, adv, isr, onpol, floor_up: float) -> Dict[str, torch.Tensor]:
    """The fix's minibatch objective (PREREG_FIX section 2): N0's PPO objective (tools/n0/
    train.py, `losses`, no reverse KL) over the on-policy decisions, plus each explored
    decision's clipped surrogate times its weight. `onpol` marks the on-policy decisions, which
    weigh 1; an explored decision weighs w = clip(isr, floor, 1), isr = pi_old(a) / mu(a), the
    floor `floor_up` (spec.explore_floor at the update) when its normalized advantage is above
    0 and explore_floor_down when it is not. With a floor of 0 the weight is the truncated importance weight (unbiased while
    pi_old(a) <= mu(a)); a floor above 0 keeps an abandoned action's surrogate alive.

    The advantages are normalized by the on-policy decisions' mean and SD, and the surrogate
    terms' sum is divided by the on-policy decisions' count, so the on-policy part is exactly
    `losses`'s on those decisions; the entropy term and the value loss are over the on-policy
    decisions only (an explored decision's return is its action's, not the policy's)."""
    logp = masked_log_probs(nets.policy(obs), mask)
    logp_a = logp.gather(1, actions[:, None]).squeeze(1)
    ratio = torch.exp(logp_a - logp_old_a)
    n_on = int(onpol.sum())
    a_on = adv[onpol]
    adv_std = a_on.detach().std() if n_on > 1 else torch.zeros(())
    if cfg.norm_adv and n_on > 1:
        adv = (adv - a_on.mean()) / (a_on.std() + 1e-8)
    surrogate = torch.min(ratio * adv, torch.clamp(ratio, 1.0 - cfg.clip, 1.0 + cfg.clip) * adv)
    down = cfg.explore_floor if cfg.explore_floor_down is None else cfg.explore_floor_down
    w = torch.where(adv > 0, isr.clamp(min=floor_up, max=1.0),
                    isr.clamp(min=down, max=1.0))
    weight = torch.where(onpol, torch.ones_like(w), w).detach()
    pg = -(weight * surrogate).sum() / max(n_on, 1)
    zero = torch.zeros(())
    if n_on:
        ent = entropy(logp[onpol], mask[onpol]).mean()
        kl = reverse_kl(logp[onpol], logp_old[onpol], mask[onpol]).mean()
        v = nets.value(obs[onpol]).squeeze(1)
        v_loss = 0.5 * ((v - returns[onpol]) ** 2).mean()
        clipped = ((ratio[onpol] - 1.0).abs() > cfg.clip).float().mean()
    else:
        ent, kl, v_loss, clipped = zero, zero, zero, zero
    total = pg - alpha * ent + cfg.vf_coef * v_loss
    return {"total": total, "pg": pg, "entropy": ent, "kl": kl, "v_loss": v_loss,
            "clipped": clipped, "adv_std": adv_std}


def gae(envs: np.ndarray, values: np.ndarray, payoffs: np.ndarray, lam: float) -> np.ndarray:
    """Generalized advantage estimation (Schulman et al., arXiv 1506.02438) with gamma 1 over
    each hand's learner decisions, in the order they were taken (`envs[i]` the hand of
    decision i): delta_t = V(next decision) - V(t), or the payoff - V(t) at the hand's last
    decision; A_t = delta_t + lam A_(t+1). lam 1 gives the payoff - V(t)."""
    adv = np.zeros(len(envs))
    next_v: Dict[int, float] = {}
    next_a: Dict[int, float] = {}
    for i in range(len(envs) - 1, -1, -1):
        e = int(envs[i])
        if e in next_v:
            adv[i] = next_v[e] - values[i] + lam * next_a[e]
        else:
            adv[i] = payoffs[e] - values[i]
        next_v[e] = values[i]
        next_a[e] = adv[i]
    return adv


def check_gate(gate: Optional[str]) -> None:
    """LBR6-wide-H's grid is held back for gates (ROADMAP 2.6): ABR6 trains on it only for a
    gate registered beforehand in the seed registry, a `gate-...` allocation."""
    import tools.seeds as seeds  # noqa: PLC0415
    if not gate or not gate.startswith("gate-"):
        raise SystemExit("the wide-h grid is LBR6-wide-H's, held back for gates (ROADMAP 2.6): "
                         "name the gate's registered allocation with --gate gate-...")
    names = {a["name"] for a in seeds.load()["allocations"]}
    if gate not in names:
        raise SystemExit(f"{gate}: no such allocation in docs/research/seeds.json")


# ------------------------------------------------------------------------------- the run

class Run:
    """One training run, fresh or resumed from --out/state.pt."""

    def __init__(self, target, cfg: Config, seed: int, length: int, every: int, cap_hours: float,
                 out: str, log=print):
        self.target = target
        self.env = target.env
        self.cfg = cfg
        self.seed = seed
        self.length = length
        self.every = every
        self.cap_s = cap_hours * 3600.0
        self.out = out
        self.log = log
        if cfg.explore_learn and not cfg.explore > 0.0:
            raise ValueError("explore_learn needs exploring decisions (explore above 0)")
        for floor in (cfg.explore_floor, cfg.explore_floor_down):
            if floor is not None and not 0.0 <= floor <= 1.0:
                raise ValueError("explore_floor and explore_floor_down are a weight's lower "
                                 "clips, in [0, 1]")
        torch.set_num_threads(1)
        torch.manual_seed(seed)
        self.dim, self.width = self.env.dim, self.env.width
        self.scale = self.env.scale
        self.nets = Nets(self.dim, self.width, cfg)
        self.opt = torch.optim.Adam(self.nets.parameters(), lr=cfg.lr, eps=cfg.adam_eps)
        self.gen = torch.Generator().manual_seed(seed)
        self.t = 0
        self.hands = 0
        self.updates = 0
        self.next_ckpt = 0
        self.next_window = 0
        self.window: Dict[str, float] = {}
        self.cpu_prior = 0.0
        self.wall_prior = 0.0
        self.cpu0 = time.process_time()
        self.wall0 = time.time()
        self.stop = False

    def cpu_s(self) -> float:
        return self.cpu_prior + (time.process_time() - self.cpu0)

    def wall_s(self) -> float:
        return self.wall_prior + (time.time() - self.wall0)

    def path(self, name: str) -> str:
        return os.path.join(self.out, name)

    # ----- state
    def state(self) -> dict:
        st = {"nets": self.nets.state_dict(), "opt": self.opt.state_dict(),
              "gen": self.gen.get_state(), "torch_rng": torch.get_rng_state(),
              "env": self.env.state(), "t": self.t, "hands": self.hands, "updates": self.updates,
              "next_ckpt": self.next_ckpt, "next_window": self.next_window,
              "window": dict(self.window), "cpu": self.cpu_s(), "wall": self.wall_s(),
              "length": self.length, "every": self.every, "config": self.cfg.to_dict(),
              "seed": self.seed, "target": self.target.describe()}
        if self.target.kind == "table":
            st["payoff"] = [self.target.payoff_sum, self.target.payoff_n]
        return st

    def save(self) -> None:
        tmp = self.path("state.pt.tmp")
        torch.save(self.state(), tmp)
        os.replace(tmp, self.path("state.pt"))

    def load(self, st: dict) -> None:
        if st["seed"] != self.seed or st["config"] != self.cfg.to_dict() or \
                st["target"] != json.loads(json.dumps(self.target.describe())):
            raise ValueError(f"{self.out}: the saved state is another run's")
        if st["length"] != self.length or st["every"] != self.every:
            raise ValueError(f"{self.out}: the saved state has another length or checkpoint spacing")
        self.nets.load_state_dict(st["nets"])
        self.opt.load_state_dict(st["opt"])
        self.gen.set_state(st["gen"])
        torch.set_rng_state(st["torch_rng"])
        self.env.load(st["env"])
        self.t, self.hands, self.updates = st["t"], st["hands"], st["updates"]
        self.next_ckpt, self.next_window = st["next_ckpt"], st["next_window"]
        self.window = dict(st["window"])
        if self.target.kind == "table":
            self.target.payoff_sum, self.target.payoff_n = st["payoff"]
        self.cpu_prior, self.wall_prior = st["cpu"], st["wall"]
        self.cpu0, self.wall0 = time.process_time(), time.time()
        mpath = self.path("metrics.jsonl")
        if os.path.exists(mpath):
            with open(mpath) as f:
                lines = [ln for ln in f if ln.strip() and json.loads(ln)["t"] <= self.t]
            tmp = mpath + ".tmp"
            with open(tmp, "w") as f:
                f.writelines(lines)
            os.replace(tmp, mpath)

    def emit(self, row: dict) -> None:
        with open(self.path("metrics.jsonl"), "a") as f:
            f.write(json.dumps(row, sort_keys=True) + "\n")

    # ----- scoring
    def score(self, k: int) -> dict:
        s = self.target.score(self, k)
        row = {"kind": "checkpoint", "k": k, "t": self.t, "hands": self.hands,
               "updates": self.updates, "cpu_s": round(self.cpu_s(), 3),
               "wall_s": round(self.wall_s(), 3),
               "alpha": entropy_coef(self.cfg, self.t, self.length),
               "lr": learning_rate(self.cfg, self.t, self.length), **s}
        self.emit(row)
        if self.target.kind == "leduc":
            what = f"ratio {row['ratio']:.4f} (greedy {row.get('greedy_ratio', float('nan')):.4f})"
        else:
            what = f"training {row['train_bb_per_100']:+.1f} bb/100 over {row['hands']:,} hands"
        self.log(f"[{self.out}] checkpoint {k} t {self.t:,} {what} cpu {self.cpu_s() / 3600:.3f} h")
        return row

    # ----- one update
    def rollout(self):
        env = self.env
        ended_all: List = list(env.reset())
        obs_l, mask_l, act_l, lpa_l, lp_l, val_l, env_l = [], [], [], [], [], [], []
        explore = self.cfg.explore
        explored_at = np.full(self.cfg.episodes, -1, dtype=np.int64)
        taken = 0
        while env.num_waiting:
            idx, obs_np, mask_np = env.observe()
            obs = torch.from_numpy(np.ascontiguousarray(obs_np, dtype=np.float32))
            mask = torch.from_numpy(np.ascontiguousarray(mask_np, dtype=bool))
            with torch.no_grad():
                logp = masked_log_probs(self.nets.policy(obs), mask)
                a = torch.multinomial(logp.exp(), 1, generator=self.gen).squeeze(1)
                v = self.nets.value(obs).squeeze(1)
                if explore > 0.0:
                    # Exploring decisions (PREREG section 3): at most one a hand, a uniformly
                    # random legal action; it and the hand's earlier decisions are left out of
                    # the update, the later ones kept.
                    u = torch.rand(len(idx), generator=self.gen)
                    rand = torch.multinomial(mask.float(), 1, generator=self.gen).squeeze(1)
                    now = (u < explore).numpy() & (explored_at[idx] < 0)
                    a = torch.where(torch.from_numpy(now), rand, a)
                    explored_at[np.asarray(idx)[now]] = taken + np.flatnonzero(now)
            taken += len(idx)
            ended_all += env.step(a.numpy())
            obs_l.append(obs)
            mask_l.append(mask)
            act_l.append(a)
            lpa_l.append(logp.gather(1, a[:, None]).squeeze(1))
            lp_l.append(logp)
            val_l.append(v)
            env_l.append(np.asarray(idx, dtype=np.int64))
        payoffs = np.zeros(self.cfg.episodes)
        seen = np.zeros(self.cfg.episodes, dtype=bool)
        for e, pay in ended_all:
            payoffs[e] = pay
            seen[e] = True
        if not seen.all():
            raise RuntimeError("an episode did not end")
        self.hands += self.cfg.episodes
        self.taken = taken
        if self.target.kind == "table":
            self.target.record(payoffs[explored_at < 0])
        if not obs_l:
            return None
        envs = np.concatenate(env_l)
        returns = torch.from_numpy((payoffs[envs] / self.scale).astype(np.float32))
        values = torch.cat(val_l)
        if self.cfg.gae_lambda < 1.0:
            adv = gae(envs, values.numpy().astype(np.float64), payoffs / self.scale,
                      self.cfg.gae_lambda)
            adv = torch.from_numpy(adv.astype(np.float32))
            returns = adv + values
        batch = (torch.cat(obs_l), torch.cat(mask_l), torch.cat(act_l), torch.cat(lpa_l),
                 torch.cat(lp_l), returns, values)
        if explore > 0.0:
            pos = np.arange(len(envs))
            keep_np = pos > explored_at[envs]
            if self.cfg.explore_learn:
                # The fix (PREREG_FIX section 2): the exploring decision is kept as well, with
                # pi_old(a) / mu(a), mu(a) = 1 / legal, for its weight (fix_losses).
                explored = pos == explored_at[envs]
                keep_np = keep_np | explored
                legal = batch[1].sum(1).double()
                isr = (batch[3].double().exp() * legal).float()
                isr = torch.where(torch.from_numpy(explored), isr, torch.ones_like(isr))
                batch = batch + (isr, torch.from_numpy(~explored))
            keep = torch.from_numpy(keep_np)
            batch = tuple(x[keep] for x in batch)
            if len(batch[0]) == 0:
                return None
        return batch

    def update(self) -> dict:
        cfg = self.cfg
        alpha = entropy_coef(cfg, self.t, self.length)
        lr = learning_rate(cfg, self.t, self.length)
        for group in self.opt.param_groups:
            group["lr"] = lr
        batch = self.rollout()
        if batch is None:
            self.t += self.taken
            self.updates += 1
            return {"decisions": 0, "alpha": alpha, "lr": lr, "nan": False}
        fix = cfg.explore_learn
        floor_up = spec.explore_floor(cfg, self.t, self.length)
        if fix:
            obs, mask, actions, lpa_old, lp_old, returns, values, isr, onpol = batch
        else:
            obs, mask, actions, lpa_old, lp_old, returns, values = batch
        n = obs.shape[0]
        adv_all = returns - values
        with torch.no_grad():
            if fix:
                rollout_entropy = float(entropy(lp_old[onpol], mask[onpol]).mean())
            else:
                rollout_entropy = float(entropy(lp_old, mask).mean())
        sums = {"pg": 0.0, "v_loss": 0.0, "clipped": 0.0, "kl_mb": 0.0}
        gmax = {"grad_policy": 0.0, "grad_value": 0.0}
        steps = 0
        nan = False
        pol_params = list(self.nets.policy.parameters())
        val_params = list(self.nets.value.parameters())
        for _ in range(cfg.epochs):
            perm = torch.randperm(n, generator=self.gen)
            for mb in torch.tensor_split(perm, cfg.minibatches):
                if len(mb) == 0:
                    continue
                if fix:
                    out = fix_losses(self.nets, cfg, alpha, obs[mb], mask[mb], actions[mb],
                                     lpa_old[mb], lp_old[mb], returns[mb], adv_all[mb],
                                     isr[mb], onpol[mb], floor_up)
                else:
                    out = losses(self.nets, cfg, alpha, 0.0, obs[mb], mask[mb], actions[mb],
                                 lpa_old[mb], lp_old[mb], returns[mb], adv_all[mb])
                self.opt.zero_grad(set_to_none=True)
                out["total"].backward()
                gp = float(nn.utils.clip_grad_norm_(pol_params, cfg.max_grad_norm))
                gv = float(nn.utils.clip_grad_norm_(val_params, cfg.max_grad_norm))
                if not (math.isfinite(gp) and math.isfinite(gv) and math.isfinite(float(out["total"].detach()))):
                    nan = True
                    break
                self.opt.step()
                steps += 1
                for key in ("pg", "v_loss", "clipped"):
                    sums[key] += float(out[key].detach())
                sums["kl_mb"] += float(out["kl"].detach())
                gmax["grad_policy"] = max(gmax["grad_policy"], gp)
                gmax["grad_value"] = max(gmax["grad_value"], gv)
            if nan:
                break
        with torch.no_grad():
            lp_new = masked_log_probs(self.nets.policy(obs), mask)
            if fix:
                kl_after = float(reverse_kl(lp_new[onpol], lp_old[onpol], mask[onpol]).mean())
            else:
                kl_after = float(reverse_kl(lp_new, lp_old, mask).mean())
        if not math.isfinite(kl_after):
            nan = True
        self.t += self.taken
        self.updates += 1
        steps = max(steps, 1)
        u = {"decisions": n, "alpha": alpha, "lr": lr, "rollout_entropy": rollout_entropy,
             "pg": sums["pg"] / steps, "v_loss": sums["v_loss"] / steps,
             "clipped": sums["clipped"] / steps, "kl_minibatch": sums["kl_mb"] / steps,
             "kl_after": kl_after, "grad_policy_max": gmax["grad_policy"],
             "grad_value_max": gmax["grad_value"],
             "return_mean": float(returns[onpol].mean() if fix else returns.mean()), "nan": nan}
        if fix:
            off = ~onpol
            u["explored"] = int(off.sum())
            u["explore_weight_sum"] = float(isr[off].clamp(max=1.0).sum())
            u["explore_floor"] = floor_up
        return u

    def add_window(self, u: dict) -> None:
        w = self.window
        if u["decisions"] == 0:
            return
        w["updates"] = w.get("updates", 0) + 1
        w["decisions"] = w.get("decisions", 0) + u["decisions"]
        for key in ("rollout_entropy", "pg", "v_loss", "clipped", "kl_minibatch", "kl_after",
                    "return_mean"):
            w[key] = w.get(key, 0.0) + u[key]
        for key in ("grad_policy_max", "grad_value_max"):
            w[key] = max(w.get(key, 0.0), u[key])
        w["nan"] = w.get("nan", 0) + int(u["nan"])
        w["alpha"], w["lr"] = u["alpha"], u["lr"]
        if "explored" in u:
            w["explored"] = w.get("explored", 0) + u["explored"]
            w["explore_weight_sum"] = w.get("explore_weight_sum", 0.0) + u["explore_weight_sum"]
            w["explore_floor"] = u["explore_floor"]

    def flush_window(self) -> None:
        w = self.window
        if not w:
            return
        k = w["updates"]
        row = {"kind": "window", "t": self.t, "hands": self.hands, "updates": self.updates,
               "window_updates": k, "window_decisions": w["decisions"], "alpha": w["alpha"],
               "lr": w["lr"], "nan": w["nan"], "grad_policy_max": w["grad_policy_max"],
               "grad_value_max": w["grad_value_max"], "cpu_s": round(self.cpu_s(), 3)}
        for key in ("rollout_entropy", "pg", "v_loss", "clipped", "kl_minibatch", "kl_after",
                    "return_mean"):
            row[key] = w[key] / k
        if "explored" in w:
            row["explored"] = w["explored"]
            row["explore_weight_mean"] = w["explore_weight_sum"] / max(w["explored"], 1)
            row["explore_floor"] = w["explore_floor"]
        self.emit(row)
        self.window = {}

    # ----- the loop
    def manifest(self) -> dict:
        return {"target": self.target.describe(), "config": self.cfg.to_dict(), "seed": self.seed,
                "length": self.length, "checkpoint_every": self.every,
                "cap_hours": self.cap_s / 3600.0, "git": git_commit(), "torch": torch.__version__,
                "numpy": np.__version__, "python": platform.python_version(),
                "engine": engine().__version__, "tensor_len": self.dim, "columns": self.width}

    def train(self) -> int:
        os.makedirs(self.out, exist_ok=True)
        if os.path.exists(self.path("done.json")):
            self.log(f"{self.out}: already ended")
            return 0
        if os.path.exists(self.path("state.pt")):
            self.load(torch.load(self.path("state.pt"), weights_only=False))
            self.log(f"{self.out}: resumed at t {self.t:,} (update {self.updates})")
        else:
            write_json(self.path("manifest.json"), self.manifest())
            self.score(0)
            self.next_ckpt = 1
            self.next_window = 1
            self.save()
        previous = signal.signal(signal.SIGTERM, self._on_term)
        try:
            last_save = time.time()
            window_every = max(self.every // 8, 1)
            last = None
            while self.t < self.length:
                if self.cpu_s() >= self.cap_s:
                    last = self.score(self.next_ckpt)
                    return self._end("cap", last)
                u = self.update()
                self.add_window(u)
                if u["nan"]:
                    last = self.score(self.next_ckpt)
                    return self._end("nan", last)
                if self.t >= self.next_window * window_every:
                    self.flush_window()
                    while self.t >= self.next_window * window_every:
                        self.next_window += 1
                if self.t >= self.next_ckpt * self.every:
                    last = self.score(self.next_ckpt)
                    self.next_ckpt += 1
                    self.save()
                    last_save = time.time()
                elif time.time() - last_save > SAVE_EVERY_S:
                    self.save()
                    last_save = time.time()
                if self.stop:
                    self.save()
                    self.log(f"{self.out}: stopped on SIGTERM at t {self.t:,}, state saved")
                    return SAVED
            return self._end("done", last)
        finally:
            signal.signal(signal.SIGTERM, previous)

    def _end(self, status: str, last: Optional[dict]) -> int:
        self.flush_window()
        self.save()
        done = {"status": status, "t": self.t, "hands": self.hands, "updates": self.updates,
                "length": self.length, "cpu_hours": self.cpu_s() / 3600.0,
                "wall_hours": self.wall_s() / 3600.0, "final": last}
        write_json(self.path("done.json"), done)
        self.log(f"{self.out}: {status} at t {self.t:,}, {done['cpu_hours']:.3f} CPU hours")
        return 0

    def _on_term(self, signum, frame) -> None:
        self.stop = True


def read_metrics(out: str) -> List[dict]:
    path = os.path.join(out, "metrics.jsonl")
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return [json.loads(ln) for ln in f if ln.strip()]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", choices=["leduc", "table"])
    ap.add_argument("--strategy", help="leduc: a name from tools/abr6/spec.py")
    ap.add_argument("--against", help="table: the target, as the lbr6 program names it "
                    "(blueprint:FILE)")
    ap.add_argument("--grid", default="wide-t", help="table: wide-t, fcpa, menu (the target's "
                    "own menu) or wide-h (refused unless --gate names a registered gate)")
    ap.add_argument("--gate", help="table, wide-h only: the gate's allocation in docs/research/seeds.json")
    ap.add_argument("--tables", help="table: the directory of a real-bucket file's bucket tables "
                    "(as the lbr6 and abr6 programs take it)")
    ap.add_argument("--seed", required=True, type=int)
    ap.add_argument("--config", help="a JSON file of a Config (default: the kind's registered one)")
    ap.add_argument("--episodes", type=int, help="overrides the configuration's episodes an update")
    ap.add_argument("--length", type=int, help="learner decisions (default: the registered length)")
    ap.add_argument("--every", type=int, help="decisions between checkpoints (default: length / 16)")
    ap.add_argument("--cap-hours", type=float, default=100.0)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.config:
        with open(a.config) as f:
            cfg = config_from_dict(json.load(f))
    else:
        cfg = spec.LEDUC if a.kind == "leduc" else spec.TABLE
    if a.episodes:
        cfg = spec.replace(cfg, episodes=a.episodes)
    if a.kind == "leduc":
        if not a.strategy:
            ap.error("leduc: --strategy")
        target = LeducTarget(a.strategy, cfg, a.seed)
        length = a.length or spec.LEDUC_LENGTH
    else:
        if not a.against:
            ap.error("table: --against")
        target = TableTarget(a.against, a.grid, cfg, a.seed, a.gate, tables=a.tables)
        length = a.length or spec.TABLE_LENGTH
    every = a.every or max(length // 16, 1)
    run = Run(target, cfg, a.seed, length, every, a.cap_hours, a.out,
              log=lambda s: print(s, flush=True))
    return run.train()


if __name__ == "__main__":
    sys.exit(main())
