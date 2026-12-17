"""N0's trainer (docs/research/runs/n0/PREREG.md): arm (a), self-play PPO or MMD on one toy game,
scored exactly at fixed checkpoints, saved and resumed like the tools/cloud jobs.

    python -m tools.n0.train --game kuhn2 --config M3 --seed 1304221 --length 4194304 \\
        --out docs/research/runs/n0/results/screen/kuhn2/M3-1304221

One run, one seed, one PyTorch thread. The policy and value networks are shared by every seat
(self-play); every seat's decisions train them. The algorithms are written from the papers:
PPO's clipped objective (Schulman et al. 2017, arXiv 1707.06347) and MMD as PPO's objective
with a reverse KL to the previous policy and an entropy term (Sokota et al., ICLR 2023, arXiv
2206.05825, appendices J and L). The games and the exact evaluation are the engine's
(`pokerscribe_engine.ToyEnv`, `ToyGame`: engine/crates/toygames/src/rl.rs).

Files in --out:
- manifest.json: the game, configuration, seed, lengths, cap, git commit and versions.
- metrics.jsonl: a "checkpoint" line at every scored checkpoint (t = 0 and every L/16
  decisions: exploitability, NashConv, gains, values, mean entropy over information sets, and
  the exploitability of the three reach-weighted averages of the run's policies, Addendum 5,
  and their mean entropy over information sets, Addendum 6)
  and a "window" line every L/128 decisions (training statistics averaged over the updates in
  it).
- state.pt: everything needed to continue (networks, optimizer, every generator, counters, the
  averages, the moving magnet), written atomically at every scored checkpoint, every 10 minutes
  and on SIGTERM.

The diagnosis's additions (PREREG Addendum 5) change nothing for the registered
configurations: every A/1024 decisions a snapshot (the policy at every information set and its
own reach, no random numbers drawn) feeds the averages; a configuration may decay its learning
rate late (`lr_decay_from`) or move its magnet to the policy at every scored checkpoint
(`magnet`: the regularizer alpha KL(pi, rho) in place of -alpha H(pi)).
- done.json: written when the run ends (its length reached, its cap reached, or a NaN).

Exit status: 0 when the run has ended, 75 when it stopped on SIGTERM with its state saved
(start it again to resume), 1 on an error.
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import os
import platform
import signal
import subprocess
import sys
import time
from typing import Dict, List, Optional

import numpy as np
import torch
from torch import nn

from tools.n0.average import KINDS, Averages
from tools.n0.spec import (ALL_CONFIGS, GAMES, Config, config_from_dict, entropy_coef, kl_coef,
                           learning_rate)

SAVED = 75
NEG = -1e9
SAVE_EVERY_S = 600.0
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def engine():
    import pokerscribe_engine as pe  # noqa: PLC0415 (optional module: imported where used)
    return pe


# ----------------------------------------------------------------------------- networks

def mlp(inp: int, hidden: int, layers: int, out: int, out_gain: float) -> nn.Sequential:
    mods: List[nn.Module] = []
    d = inp
    for _ in range(layers):
        lin = nn.Linear(d, hidden)
        nn.init.orthogonal_(lin.weight, math.sqrt(2.0))
        nn.init.zeros_(lin.bias)
        mods += [lin, nn.Tanh()]
        d = hidden
    head = nn.Linear(d, out)
    nn.init.orthogonal_(head.weight, out_gain)
    nn.init.zeros_(head.bias)
    mods.append(head)
    return nn.Sequential(*mods)


class Nets(nn.Module):
    """The policy (logits over every action column) and the value (the acting player's
    return in units of the game's largest payoff), separate networks."""

    def __init__(self, obs: int, actions: int, cfg: Config):
        super().__init__()
        self.policy = mlp(obs, cfg.hidden, cfg.layers, actions, 0.01)
        self.value = mlp(obs, cfg.hidden, cfg.layers, 1, 1.0)


def masked_log_probs(logits: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
    """log pi over the action columns, illegal columns at (numerically) zero probability."""
    return torch.log_softmax(logits.masked_fill(~mask, NEG), dim=-1)


def entropy(logp: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
    return -(logp.exp() * logp).masked_fill(~mask, 0.0).sum(-1)


def mean_entropy(table: np.ndarray) -> float:
    """The mean over information sets of a policy table's entropy (nats), each set weighted
    equally: the measure the checkpoints log for the network (`entropy_info_sets`)."""
    p = np.asarray(table, dtype=np.float64)
    terms = np.where(p > 0.0, p * np.log(np.where(p > 0.0, p, 1.0)), 0.0)
    return float(-terms.sum(axis=1).mean())


def reverse_kl(logp_new: torch.Tensor, logp_old: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
    """KL(pi_new, pi_old) = sum pi_new (log pi_new - log pi_old), exact over the legal actions."""
    return (logp_new.exp() * (logp_new - logp_old)).masked_fill(~mask, 0.0).sum(-1)


def losses(nets: Nets, cfg: Config, alpha: float, beta: float, obs, mask, actions, logp_old_a,
           logp_old, returns, adv, logp_magnet=None) -> Dict[str, torch.Tensor]:
    """The minibatch objective of section 4: PPO's clipped surrogate, minus alpha times the
    entropy, plus beta times the reverse KL to the rollout's policy (MMD; beta 0 for PPO),
    plus vf_coef times half the value's squared error. With a moving magnet (Addendum 5,
    logp_magnet the magnet's log-probabilities at the rollout), alpha times the reverse KL to
    the magnet replaces minus alpha times the entropy (the same thing, up to a constant, for a
    uniform magnet)."""
    logp = masked_log_probs(nets.policy(obs), mask)
    logp_a = logp.gather(1, actions[:, None]).squeeze(1)
    ratio = torch.exp(logp_a - logp_old_a)
    adv_std = adv.detach().std() if adv.numel() > 1 else torch.zeros(())
    if cfg.norm_adv and adv.numel() > 1:
        adv = (adv - adv.mean()) / (adv.std() + 1e-8)
    surrogate = torch.min(ratio * adv, torch.clamp(ratio, 1.0 - cfg.clip, 1.0 + cfg.clip) * adv)
    pg = -surrogate.mean()
    ent = entropy(logp, mask).mean()
    kl = reverse_kl(logp, logp_old, mask).mean()
    v = nets.value(obs).squeeze(1)
    v_loss = 0.5 * ((v - returns) ** 2).mean()
    if logp_magnet is None:
        policy_loss = pg - alpha * ent + beta * kl
        kl_magnet = None
    else:
        kl_magnet = reverse_kl(logp, logp_magnet, mask).mean()
        policy_loss = pg + alpha * kl_magnet + beta * kl
    total = policy_loss + cfg.vf_coef * v_loss
    out = {"total": total, "pg": pg, "entropy": ent, "kl": kl, "v_loss": v_loss,
           "clipped": ((ratio - 1.0).abs() > cfg.clip).float().mean(), "adv_std": adv_std}
    if kl_magnet is not None:
        out["kl_magnet"] = kl_magnet
    return out


# ------------------------------------------------------------------------------ the run

def git_commit() -> dict:
    try:
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True,
                              text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=REPO,
                               capture_output=True, text=True, check=True).stdout.strip() != ""
        return {"commit": head, "dirty": dirty}
    except (OSError, subprocess.CalledProcessError):
        return {"commit": None, "dirty": None}


def write_json(path: str, obj) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=1, sort_keys=True)
        f.write("\n")
    os.replace(tmp, path)


class Run:
    """One training run, fresh or resumed from --out/state.pt."""

    def __init__(self, game: str, cfg: Config, seed: int, length: int, anchor: int,
                 every: int, cap_hours: float, out: str, log=print):
        self.spec = GAMES[game]
        self.cfg = cfg
        self.seed = seed
        self.length = length
        self.anchor = anchor
        self.every = every
        self.cap_s = cap_hours * 3600.0
        self.out = out
        self.log = log
        pe = engine()
        torch.set_num_threads(1)
        torch.manual_seed(seed)
        self.game = pe.ToyGame(self.spec.game, self.spec.players)
        self.env = pe.ToyEnv(self.spec.game, self.spec.players, cfg.episodes, seed)
        self.width = self.game.num_actions
        self.dim = self.game.tensor_len
        self.scale = self.game.max_payoff
        self.nets = Nets(self.dim, self.width, cfg)
        self.opt = torch.optim.Adam(self.nets.parameters(), lr=cfg.lr, eps=cfg.adam_eps)
        self.gen = torch.Generator().manual_seed(seed)
        _, _, tens, masks = self.game.info_sets()
        n = self.game.num_info_sets
        self.is_obs = torch.from_numpy(np.frombuffer(tens, "<f4").reshape(n, self.dim).copy())
        self.is_mask = torch.from_numpy(np.frombuffer(masks, np.uint8).reshape(n, self.width) == 1)
        # Addendum 5: the averages (a snapshot every A / 1024 decisions, the exponential one
        # halving every A / 16, that is 64 snapshots) and the moving magnet (None: uniform).
        self.snap_every = max(anchor // 1024, 1)
        self.next_snap = 1
        self.avg = Averages(self.is_mask.numpy(), half_life=64.0)
        self.magnet_net: Optional[nn.Module] = None
        self.t = 0
        self.updates = 0
        self.next_ckpt = 0
        self.cpu_prior = 0.0
        self.wall_prior = 0.0
        self.window: Dict[str, float] = {}
        self.next_window = 0
        self.stop = False
        self.cpu0 = time.process_time()
        self.wall0 = time.time()

    # ----- accounting
    def cpu_s(self) -> float:
        return self.cpu_prior + (time.process_time() - self.cpu0)

    def wall_s(self) -> float:
        return self.wall_prior + (time.time() - self.wall0)

    def path(self, name: str) -> str:
        return os.path.join(self.out, name)

    # ----- state
    def state(self) -> dict:
        return {
            "nets": self.nets.state_dict(), "opt": self.opt.state_dict(),
            "gen": self.gen.get_state(), "torch_rng": torch.get_rng_state(),
            "env_rng": [int(x) for x in self.env.rng_state()],
            "t": self.t, "updates": self.updates, "next_ckpt": self.next_ckpt,
            "next_window": self.next_window, "window": dict(self.window),
            "cpu": self.cpu_s(), "wall": self.wall_s(),
            "length": self.length, "anchor": self.anchor, "every": self.every,
            "config": self.cfg.to_dict(), "game": self.spec.key, "seed": self.seed,
            "next_snap": self.next_snap,
            "avg": {"count": self.avg.count, "decay": self.avg.decay,
                    "sums": {k: torch.from_numpy(v.copy()) for k, v in self.avg.sums.items()}},
            "magnet": None if self.magnet_net is None else self.magnet_net.state_dict(),
        }

    def save(self) -> None:
        tmp = self.path("state.pt.tmp")
        torch.save(self.state(), tmp)
        os.replace(tmp, self.path("state.pt"))

    def load(self, st: dict) -> None:
        if st["game"] != self.spec.key or st["seed"] != self.seed or st["config"] != self.cfg.to_dict():
            raise ValueError(f"{self.out}: the saved state is another run's")
        if st["anchor"] != self.anchor or st["every"] != self.every:
            raise ValueError(f"{self.out}: the saved state has another schedule anchor or checkpoint spacing")
        self.nets.load_state_dict(st["nets"])
        self.opt.load_state_dict(st["opt"])
        self.gen.set_state(st["gen"])
        torch.set_rng_state(st["torch_rng"])
        self.env.set_rng_state([int(x) for x in st["env_rng"]])
        self.t, self.updates = st["t"], st["updates"]
        self.next_ckpt, self.next_window = st["next_ckpt"], st["next_window"]
        self.window = dict(st["window"])
        self.next_snap = st["next_snap"]
        self.avg.load({"count": st["avg"]["count"], "decay": st["avg"]["decay"],
                       "sums": {k: v.numpy() for k, v in st["avg"]["sums"].items()}})
        if st["magnet"] is not None:
            self.magnet_net = self.copy_policy()
            self.magnet_net.load_state_dict(st["magnet"])
        self.cpu_prior, self.wall_prior = st["cpu"], st["wall"]
        self.cpu0, self.wall0 = time.process_time(), time.time()
        # Lines written after the state was saved (a kill without SIGTERM) are dropped.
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

    # ----- the averages and the magnet (Addendum 5)
    def copy_policy(self) -> nn.Module:
        net = copy.deepcopy(self.nets.policy)
        for prm in net.parameters():
            prm.requires_grad_(False)
        return net

    def current_table(self) -> np.ndarray:
        """The policy at every information set, float64 (sets x action columns)."""
        with torch.no_grad():
            logp = masked_log_probs(self.nets.policy(self.is_obs), self.is_mask)
        return logp.double().exp().numpy()

    def snapshot(self) -> None:
        probs = self.current_table()
        if not np.isfinite(probs).all():
            return  # a NaN ends the run at its next check; the averages keep what they had
        own, _, _ = self.game.walk(np.ascontiguousarray(probs, dtype="<f8").tobytes())
        self.avg.add(probs, np.frombuffer(own, "<f8"), self.t)

    def score_averages(self) -> dict:
        """Each average's exploitability and (Addendum 6, for the collapse flag on a scored
        average) its mean entropy over information sets, each set weighted equally."""
        out = {"avg_snapshots": self.avg.count}
        for kind in KINDS:
            if self.avg.count == 0:
                out[f"avg_{kind}"] = None
                out[f"avg_{kind}_entropy"] = None
                continue
            table = self.avg.policy(kind)
            s = self.game.score(table.astype("<f4").tobytes())
            out[f"avg_{kind}"] = s["exploitability"]
            out[f"avg_{kind}_entropy"] = mean_entropy(table)
        return out

    # ----- scoring
    def score(self, k: int) -> dict:
        with torch.no_grad():
            logp = masked_log_probs(self.nets.policy(self.is_obs), self.is_mask)
            ent = float(entropy(logp, self.is_mask).double().mean())
            probs = logp.exp().numpy().astype("<f4")
        try:
            s = self.game.score(probs.tobytes())
        except ValueError as e:  # a NaN in the policy
            s = {"exploitability": float("nan"), "nash_conv": float("nan"), "gains": [], "values": [],
                 "error": str(e)}
        row = {"kind": "checkpoint", "k": k, "t": self.t, "updates": self.updates,
               "cpu_s": round(self.cpu_s(), 3), "wall_s": round(self.wall_s(), 3),
               "entropy_info_sets": ent,
               "alpha": entropy_coef(self.cfg, self.t, self.anchor),
               "beta": kl_coef(self.cfg, self.t, self.anchor),
               "lr": learning_rate(self.cfg, self.t, self.anchor),
               "magnet": "uniform" if self.magnet_net is None else "copy",
               **s, **self.score_averages()}
        self.emit(row)
        av = row.get("avg_linear")
        self.log(f"[{self.spec.key} {self.cfg.name} {self.seed}] checkpoint {k} t {self.t:,} "
                 f"exploitability {row['exploitability']:.5g} entropy {ent:.4f} "
                 + (f"linear average {av:.5g} " if av is not None else "")
                 + f"cpu {self.cpu_s() / 3600:.3f} h")
        return row

    # ----- one update
    def rollout(self):
        env, cfg = self.env, self.cfg
        env.reset()
        obs_l, mask_l, act_l, lpa_l, lp_l, val_l, env_l, pl_l = [], [], [], [], [], [], [], []
        lpm_l = []
        payoffs = np.zeros((cfg.episodes, self.spec.players))
        while env.num_waiting:
            idx = np.asarray(env.waiting(), dtype=np.int64)
            pl, tens, masks = env.observe()
            n = len(idx)
            obs = torch.from_numpy(np.frombuffer(tens, "<f4").reshape(n, self.dim).copy())
            mask = torch.from_numpy(np.frombuffer(masks, np.uint8).reshape(n, self.width) == 1)
            with torch.no_grad():
                logp = masked_log_probs(self.nets.policy(obs), mask)
                a = torch.multinomial(logp.exp(), 1, generator=self.gen).squeeze(1)
                v = self.nets.value(obs).squeeze(1)
                if self.magnet_net is not None:
                    lpm_l.append(masked_log_probs(self.magnet_net(obs), mask))
            for e, pay in env.step(a.tolist()):
                payoffs[e] = pay
            obs_l.append(obs)
            mask_l.append(mask)
            act_l.append(a)
            lpa_l.append(logp.gather(1, a[:, None]).squeeze(1))
            lp_l.append(logp)
            val_l.append(v)
            env_l.append(idx)
            pl_l.append(np.frombuffer(pl, np.uint8).astype(np.int64))
        envs = np.concatenate(env_l)
        players = np.concatenate(pl_l)
        returns = torch.from_numpy((payoffs[envs, players] / self.scale).astype(np.float32))
        self.last_payoffs = payoffs
        self.last_magnet = torch.cat(lpm_l) if lpm_l else None
        return (torch.cat(obs_l), torch.cat(mask_l), torch.cat(act_l), torch.cat(lpa_l),
                torch.cat(lp_l), returns, torch.cat(val_l))

    def update(self) -> dict:
        cfg = self.cfg
        alpha = entropy_coef(cfg, self.t, self.anchor)
        beta = kl_coef(cfg, self.t, self.anchor)
        lr = learning_rate(cfg, self.t, self.anchor)
        for group in self.opt.param_groups:
            group["lr"] = lr
        obs, mask, actions, lpa_old, lp_old, returns, values = self.rollout()
        lp_mag = self.last_magnet
        n = obs.shape[0]
        adv_all = returns - values
        with torch.no_grad():
            rollout_entropy = float(entropy(lp_old, mask).mean())
        sums = {"pg": 0.0, "v_loss": 0.0, "clipped": 0.0, "kl_mb": 0.0, "adv_std": 0.0, "kl_magnet": 0.0}
        gmax = {"grad_policy": 0.0, "grad_value": 0.0}
        gsum = {"grad_policy": 0.0, "grad_value": 0.0}
        steps = 0
        nan = False
        pol_params = list(self.nets.policy.parameters())
        val_params = list(self.nets.value.parameters())
        for _ in range(cfg.epochs):
            perm = torch.randperm(n, generator=self.gen)
            for mb in torch.tensor_split(perm, cfg.minibatches):
                out = losses(self.nets, cfg, alpha, beta, obs[mb], mask[mb], actions[mb], lpa_old[mb],
                             lp_old[mb], returns[mb], adv_all[mb],
                             None if lp_mag is None else lp_mag[mb])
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
                sums["adv_std"] += float(out["adv_std"])
                if "kl_magnet" in out:
                    sums["kl_magnet"] += float(out["kl_magnet"].detach())
                for key, g in (("grad_policy", gp), ("grad_value", gv)):
                    gsum[key] += g
                    gmax[key] = max(gmax[key], g)
            if nan:
                break
        with torch.no_grad():
            lp_new = masked_log_probs(self.nets.policy(obs), mask)
            kl_after = float(reverse_kl(lp_new, lp_old, mask).mean())
        if not math.isfinite(kl_after):
            nan = True
        self.t += n
        self.updates += 1
        steps = max(steps, 1)
        return {"decisions": n, "alpha": alpha, "beta": beta, "lr": lr, "rollout_entropy": rollout_entropy,
                "adv_std": sums["adv_std"] / steps, "kl_magnet": sums["kl_magnet"] / steps,
                "pg": sums["pg"] / steps, "v_loss": sums["v_loss"] / steps,
                "clipped": sums["clipped"] / steps, "kl_minibatch": sums["kl_mb"] / steps,
                "kl_after": kl_after, "grad_policy_mean": gsum["grad_policy"] / steps,
                "grad_value_mean": gsum["grad_value"] / steps, "grad_policy_max": gmax["grad_policy"],
                "grad_value_max": gmax["grad_value"], "nan": nan}

    def add_window(self, u: dict) -> None:
        w = self.window
        w["updates"] = w.get("updates", 0) + 1
        w["decisions"] = w.get("decisions", 0) + u["decisions"]
        for key in ("rollout_entropy", "pg", "v_loss", "clipped", "kl_minibatch", "kl_after",
                    "grad_policy_mean", "grad_value_mean", "adv_std", "kl_magnet"):
            w[key] = w.get(key, 0.0) + u[key]
        for key in ("grad_policy_max", "grad_value_max"):
            w[key] = max(w.get(key, 0.0), u[key])
        w["nan"] = w.get("nan", 0) + int(u["nan"])
        w["alpha"], w["beta"], w["lr"] = u["alpha"], u["beta"], u["lr"]

    def flush_window(self) -> None:
        w = self.window
        if not w:
            return
        k = w["updates"]
        row = {"kind": "window", "t": self.t, "updates": self.updates, "window_updates": k,
               "window_decisions": w["decisions"], "alpha": w["alpha"], "beta": w["beta"], "lr": w["lr"],
               "nan": w["nan"], "grad_policy_max": w["grad_policy_max"], "grad_value_max": w["grad_value_max"],
               "cpu_s": round(self.cpu_s(), 3)}
        for key in ("rollout_entropy", "pg", "v_loss", "clipped", "kl_minibatch", "kl_after",
                    "grad_policy_mean", "grad_value_mean", "adv_std", "kl_magnet"):
            row[key] = w[key] / k
        self.emit(row)
        self.window = {}

    # ----- the loop
    def manifest(self) -> dict:
        return {"game": self.spec.key, "players": self.spec.players, "target": self.spec.target,
                "config": self.cfg.to_dict(), "seed": self.seed, "length": self.length,
                "anchor": self.anchor, "checkpoint_every": self.every, "cap_hours": self.cap_s / 3600.0,
                "git": git_commit(), "torch": torch.__version__, "numpy": np.__version__,
                "python": platform.python_version(), "engine": engine().__version__,
                "info_sets": self.game.num_info_sets, "tensor_len": self.dim}

    def finish(self, status: str, last: Optional[dict]) -> dict:
        if last is None:
            last = self.last_checkpoint()
        self.flush_window()
        self.save()
        done = {"status": status, "t": self.t, "updates": self.updates, "length": self.length,
                "cpu_hours": self.cpu_s() / 3600.0, "wall_hours": self.wall_s() / 3600.0,
                "final": last}
        write_json(self.path("done.json"), done)
        return done

    def train(self) -> int:
        os.makedirs(self.out, exist_ok=True)
        done_path = self.path("done.json")
        if os.path.exists(done_path):
            with open(done_path) as f:
                done = json.load(f)
            if done["status"] != "done" or done["length"] >= self.length:
                self.log(f"{self.out}: already ended ({done['status']} at t {done['t']:,})")
                return 0
            os.remove(done_path)  # extended: continue from the saved state
        if os.path.exists(self.path("state.pt")):
            self.load(torch.load(self.path("state.pt"), weights_only=True))
            self.log(f"{self.out}: resumed at t {self.t:,} (update {self.updates})")
        else:
            write_json(self.path("manifest.json"), self.manifest())
            self.score(0)
            self.next_ckpt = 1
            self.next_window = 1
            self.save()
        if self.length != self.manifest_length():
            m = self.read_manifest()
            m.setdefault("extensions", []).append({"from": m["length"], "to": self.length, "at_t": self.t,
                                                   "git": git_commit()})
            m["length"] = self.length
            write_json(self.path("manifest.json"), m)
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
                if self.t >= self.next_snap * self.snap_every:
                    self.snapshot()
                    while self.t >= self.next_snap * self.snap_every:
                        self.next_snap += 1
                if self.t >= self.next_ckpt * self.every:
                    last = self.score(self.next_ckpt)
                    self.next_ckpt += 1
                    if self.cfg.magnet == "checkpoint" and last["exploitability"] == last["exploitability"]:
                        self.magnet_net = self.copy_policy()
                    self.save()
                    last_save = time.time()
                    if last["exploitability"] != last["exploitability"]:
                        return self._end("nan", last)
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
        done = self.finish(status, last)
        self.log(f"{self.out}: {status} at t {self.t:,}, {done['cpu_hours']:.3f} CPU hours")
        return 0

    def _on_term(self, signum, frame) -> None:
        self.stop = True

    def last_checkpoint(self) -> Optional[dict]:
        rows = read_metrics(self.out)
        ckpts = [r for r in rows if r["kind"] == "checkpoint"]
        return ckpts[-1] if ckpts else None

    def read_manifest(self) -> dict:
        with open(self.path("manifest.json")) as f:
            return json.load(f)

    def manifest_length(self) -> int:
        return self.read_manifest()["length"]


def read_metrics(out: str) -> List[dict]:
    path = os.path.join(out, "metrics.jsonl")
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return [json.loads(ln) for ln in f if ln.strip()]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--game", required=True, choices=sorted(GAMES))
    ap.add_argument("--config", required=True, help="a name from tools/n0/spec.py (P1 to P6, M1 to M6, "
                    "D0 to D4) or a JSON file of a Config")
    ap.add_argument("--seed", required=True, type=int)
    ap.add_argument("--length", type=int, help="planned length in decisions (default: the game's L)")
    ap.add_argument("--anchor", type=int, help="the schedules' anchor A (default: the length)")
    ap.add_argument("--every", type=int, help="decisions between scored checkpoints (default: A / 16)")
    ap.add_argument("--cap-hours", type=float, help="CPU hours (default: the game's gate cap)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    spec = GAMES[a.game]
    if a.config in ALL_CONFIGS:
        cfg = ALL_CONFIGS[a.config]
    else:
        with open(a.config) as f:
            cfg = config_from_dict(json.load(f))
    length = a.length or spec.length
    anchor = a.anchor or length
    every = a.every or max(anchor // 16, 1)
    cap = a.cap_hours if a.cap_hours is not None else spec.cap_hours
    run = Run(a.game, cfg, a.seed, length, anchor, every, cap, a.out,
              log=lambda s: print(s, flush=True))
    return run.train()


if __name__ == "__main__":
    sys.exit(main())
