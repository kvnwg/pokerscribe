"""N1's trainer (docs/research/runs/n1/PREREG.md): arm (a) (MMD self-play as N0 carried it) on one
heads-up short-stack game, a checkpoint every A / 16 decisions, saved and resumed like N0's runs.

    python -m tools.n1.train --game hu20 --form ff --alpha-end 0.006 --seed 1305007 \\
        --length 268435456 --cap-hours 20 --out docs/research/runs/n1/results/gate/hu20/1305007 \\
        --blueprint /root/n1/bp/hu20/strategy-64000000.bps

One run, one seed, one PyTorch thread. The policy and value networks are shared by both seats
(self-play); every decision trains them. The objective is N0's (`tools.n0.train.losses`, written
from Schulman et al. 2017 and Sokota et al. 2023). The game is the engine's
(`pokerscribe_engine.HuEnv`, engine/crates/policynet): the same observation and legal actions
the Rust agent plays with.

At each checkpoint k (t = k A / 16, and t = 0) the policy is saved (`ckpt-<k>.pt` and the Rust
file `ckpt-<k>.psnet`) and the rolling late mixture (checkpoints k - 7 to k, weights t_j) is
scored:
- push-or-fold: exactly (`tools.n1.pushfold`), with the last iterate and N0's linear average of
  snapshots every A / 1024 decisions beside it;
- the full game: duplicate against the tabular blueprint on the checkpoint deals
  (`policynet h2h`, 20,000 deals, one thread; E_k is the mixture's loss in bb/100), the last
  iterate on the same deals beside it.

Files in --out: manifest.json, metrics.jsonl ("checkpoint" rows and "window" rows every
A / 128 decisions), log.txt (when run by tools.n1.queue), the checkpoint weights, state.pt
(written atomically at every checkpoint, every 10 minutes and on SIGTERM) and done.json.

Exit status: 0 when the run has ended, 75 when it stopped on SIGTERM with its state saved
(start it again to resume), 1 on an error.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import platform
import resource
import signal
import subprocess
import sys
import time
from typing import Dict, List, Optional

import numpy as np
import torch

from tools.n0.spec import entropy_coef, kl_coef, learning_rate
from tools.n0.train import entropy, git_commit, losses, masked_log_probs, reverse_kl, write_json
from tools.n1.nets import Nets, export_policy
from tools.n1.spec import (CHECKPOINT_DEALS, GAMES, Config, arm, config_from_dict, game_arm,
                           mixture_checkpoints)

SAVED = 75
SAVE_EVERY_S = 600.0
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
POLICYNET = os.environ.get("N1_POLICYNET", os.path.join(REPO, "engine", "target", "release", "policynet"))


def engine():
    import pokerscribe_engine as pe  # noqa: PLC0415
    return pe


def children_cpu() -> float:
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime + r.ru_stime


def run_json(cmd: List[str]) -> dict:
    out = subprocess.run(cmd, capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd)}: {out.stderr.strip()}")
    return json.loads(out.stdout.strip().splitlines()[-1])


class Run:
    """One training run, fresh or resumed from --out/state.pt."""

    def __init__(self, game: str, cfg: Config, seed: int, length: int, every: int, cap_hours: float,
                 out: str, blueprint: Optional[str] = None, checkpoint_deals: int = CHECKPOINT_DEALS,
                 log=print):
        self.spec = GAMES[game]
        self.cfg = cfg
        self.seed = seed
        self.length = length
        self.anchor = length
        self.every = every
        self.cap_s = cap_hours * 3600.0
        self.out = out
        self.log = log
        self.blueprint = blueprint
        self.checkpoint_deals = checkpoint_deals
        if not self.spec.push_fold and blueprint is None:
            raise ValueError("the full game's checkpoints play the tabular blueprint: --blueprint")
        pe = engine()
        torch.set_num_threads(1)
        torch.manual_seed(seed)
        self.env = pe.HuEnv(game, cfg.episodes, seed)
        self.width = self.env.num_actions
        self.dim = self.env.tensor_len
        self.scale = self.env.max_payoff
        self.nets = Nets(cfg.net, cfg.hidden, cfg.layers)
        self.opt = torch.optim.Adam(self.nets.parameters(), lr=cfg.lr, eps=cfg.adam_eps)
        self.gen = torch.Generator().manual_seed(seed)
        if self.spec.push_fold:
            from tools.n1.pushfold import game as pf_game  # noqa: PLC0415
            self.pf = pf_game(game)
            o, m = self.pf.observations()
            self.is_obs = torch.from_numpy(o)
            self.is_mask = torch.from_numpy(m)
        # Push-or-fold: each checkpoint's policy table, and N0's linear average (a snapshot
        # every A / 1024 decisions, weight t; every information set is its player's first, so
        # the reach-weighted average is the plain weighted one).
        self.tables: Dict[int, np.ndarray] = {}
        self.snap_every = max(length // 1024, 1)
        self.next_snap = 1
        self.lin_sum: Optional[np.ndarray] = None
        self.lin_w = 0.0
        self.last_entropy = float("nan")
        self.t = 0
        self.updates = 0
        self.next_ckpt = 0
        self.cpu_prior = 0.0
        self.wall_prior = 0.0
        self.window: Dict[str, float] = {}
        self.next_window = 0
        self.stop = False
        self.cpu0 = time.process_time()
        self.child0 = children_cpu()
        self.wall0 = time.time()

    # ----- accounting
    def cpu_s(self) -> float:
        return self.cpu_prior + (time.process_time() - self.cpu0) + (children_cpu() - self.child0)

    def wall_s(self) -> float:
        return self.wall_prior + (time.time() - self.wall0)

    def path(self, name: str) -> str:
        return os.path.join(self.out, name)

    # ----- state
    def state(self) -> dict:
        return {
            "nets": self.nets.state_dict(), "opt": self.opt.state_dict(),
            "gen": self.gen.get_state(), "torch_rng": torch.get_rng_state(),
            "env_rng": int(self.env.rng_state()),
            "t": self.t, "updates": self.updates, "next_ckpt": self.next_ckpt,
            "next_window": self.next_window, "window": dict(self.window),
            "cpu": self.cpu_s(), "wall": self.wall_s(),
            "length": self.length, "every": self.every,
            "config": self.cfg.to_dict(), "game": self.spec.key, "seed": self.seed,
            "next_snap": self.next_snap, "lin_w": self.lin_w,
            "lin_sum": None if self.lin_sum is None else torch.from_numpy(self.lin_sum.copy()),
            "tables": {int(k): torch.from_numpy(v.copy()) for k, v in self.tables.items()},
            "last_entropy": self.last_entropy,
        }

    def save(self) -> None:
        tmp = self.path("state.pt.tmp")
        torch.save(self.state(), tmp)
        os.replace(tmp, self.path("state.pt"))

    def load(self, st: dict) -> None:
        if st["game"] != self.spec.key or st["seed"] != self.seed or st["config"] != self.cfg.to_dict():
            raise ValueError(f"{self.out}: the saved state is another run's")
        if st["every"] != self.every or st["length"] != self.length:
            raise ValueError(f"{self.out}: the saved state has another length or checkpoint spacing")
        self.nets.load_state_dict(st["nets"])
        self.opt.load_state_dict(st["opt"])
        self.gen.set_state(st["gen"])
        torch.set_rng_state(st["torch_rng"])
        self.env.set_rng_state(int(st["env_rng"]))
        self.t, self.updates = st["t"], st["updates"]
        self.next_ckpt, self.next_window = st["next_ckpt"], st["next_window"]
        self.window = dict(st["window"])
        self.next_snap, self.lin_w = st["next_snap"], st["lin_w"]
        self.lin_sum = None if st["lin_sum"] is None else st["lin_sum"].numpy().copy()
        self.tables = {int(k): v.numpy().copy() for k, v in st["tables"].items()}
        self.last_entropy = st["last_entropy"]
        self.cpu_prior, self.wall_prior = st["cpu"], st["wall"]
        self.cpu0, self.child0, self.wall0 = time.process_time(), children_cpu(), time.time()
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

    # ----- push-or-fold tables
    def current_table(self) -> np.ndarray:
        with torch.no_grad():
            logp = masked_log_probs(self.nets.policy(self.is_obs), self.is_mask)
        return logp.double().exp().numpy()

    def snapshot(self) -> None:
        table = self.current_table()
        if not np.isfinite(table).all():
            return
        w = float(self.t)
        self.lin_sum = table * w if self.lin_sum is None else self.lin_sum + table * w
        self.lin_w += w

    # ----- scoring
    def mixture_spec(self, k: int) -> str:
        nets = [{"file": f"ckpt-{j}.psnet", "weight": w} for j, w in mixture_checkpoints(k, self.every)]
        path = self.path(f"mixture-{k}.json")
        write_json(path, {"game": self.spec.key, "networks": nets})
        return path

    def h2h(self, candidate: str) -> dict:
        cmd = [POLICYNET, "h2h", "--candidate", candidate, "--game", self.spec.key,
               "--opponent", self.blueprint, "--deals", str(self.checkpoint_deals),
               "--seed", str(self.spec.checkpoint_deals), "--threads", "1"]
        return run_json(cmd)

    def probe_entropy(self) -> float:
        """H_0 on the full game: the policy's mean entropy over the decisions of one rollout
        on its own deals (a separate environment, so the run's deals are untouched)."""
        env = engine().HuEnv(self.spec.key, self.cfg.episodes, self.seed ^ 0x5A5A5A5A)
        env.reset()
        ents = []
        g = torch.Generator().manual_seed(self.seed ^ 0x5A5A5A5A)
        while env.num_waiting:
            pl, tens, masks = env.observe()
            n = len(pl)
            obs = torch.from_numpy(np.frombuffer(tens, "<f4").reshape(n, self.dim).copy())
            mask = torch.from_numpy(np.frombuffer(masks, np.uint8).reshape(n, self.width) == 1)
            with torch.no_grad():
                logp = masked_log_probs(self.nets.policy(obs), mask)
                a = torch.multinomial(logp.exp(), 1, generator=g).squeeze(1)
            ents.append(entropy(logp, mask))
            env.step(a.tolist())
        return float(torch.cat(ents).double().mean())

    def score(self, k: int) -> dict:
        sd = {key: v.clone() for key, v in self.nets.policy.state_dict().items()}
        torch.save(sd, self.path(f"ckpt-{k}.pt"))
        export_policy(self.nets.policy, self.cfg.net, self.path(f"ckpt-{k}.psnet"))
        row = {"kind": "checkpoint", "k": k, "t": self.t, "updates": self.updates,
               "alpha": entropy_coef(self.cfg, self.t, self.anchor),
               "beta": kl_coef(self.cfg, self.t, self.anchor),
               "lr": learning_rate(self.cfg, self.t, self.anchor)}
        if self.spec.push_fold:
            table = self.current_table()
            self.tables[k] = table
            mix = mixture_checkpoints(k, self.every)
            total = sum(w for _, w in mix)
            mixed = sum(self.tables[j] * w for j, w in mix) / total
            try:
                s = self.pf.score_table(mixed)
                last = self.pf.score_table(table)
            except ValueError:
                s = last = {"exploitability": float("nan"), "entropy_info_sets": float("nan"), "value_sb": float("nan")}
            row.update({"E": s["exploitability"], "H": s["entropy_info_sets"],
                        "exploitability": s["exploitability"], "entropy_info_sets": s["entropy_info_sets"],
                        "value_sb": s["value_sb"], "last_exploitability": last["exploitability"],
                        "last_entropy": last["entropy_info_sets"], "mixture": [j for j, _ in mix]})
            if self.lin_sum is not None and self.lin_w > 0:
                avg = self.lin_sum / self.lin_w
                row["avg_linear"] = self.pf.exploitability(*self.pf.split(avg))
                from tools.n1.pushfold import mean_entropy  # noqa: PLC0415
                row["avg_linear_entropy"] = mean_entropy(avg)
            else:
                row["avg_linear"] = None
                row["avg_linear_entropy"] = None
            # Only the last 8 checkpoints' tables are needed again.
            for j in [j for j in self.tables if j <= k - 8]:
                del self.tables[j]
        else:
            mix = mixture_checkpoints(k, self.every)
            t0 = time.time()
            m = self.h2h(self.mixture_spec(k))
            last = self.h2h(self.path(f"ckpt-{k}.psnet"))
            h = self.probe_entropy() if k == 0 else self.last_entropy
            row.update({"E": -m["bb_per_100"], "H": h, "loss": -m["bb_per_100"], "loss_se": m["se"],
                        "mixture_bb_per_100": m["bb_per_100"], "last_bb_per_100": last["bb_per_100"],
                        "last_se": last["se"], "entropy": h, "mixture": [j for j, _ in mix],
                        "illegal": m["illegal_actions"] + last["illegal_actions"],
                        "h2h_seconds": round(time.time() - t0, 2)})
        row["cpu_s"] = round(self.cpu_s(), 3)
        row["wall_s"] = round(self.wall_s(), 3)
        self.emit(row)
        self.log(f"[{self.spec.key} {self.cfg.name} {self.seed}] checkpoint {k} t {self.t:,} "
                 f"E {row['E']:.5g} H {row['H']:.4f} cpu {self.cpu_s() / 3600:.3f} h")
        return row

    # ----- one update
    def rollout(self):
        env, cfg = self.env, self.cfg
        env.reset()
        obs_l, mask_l, act_l, lpa_l, lp_l, val_l, env_l, pl_l = [], [], [], [], [], [], [], []
        payoffs = np.zeros((cfg.episodes, 2))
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
        n = obs.shape[0]
        adv_all = returns - values
        with torch.no_grad():
            rollout_entropy = float(entropy(lp_old, mask).mean())
        sums = {"pg": 0.0, "v_loss": 0.0, "clipped": 0.0, "kl_mb": 0.0, "adv_std": 0.0}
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
                             lp_old[mb], returns[mb], adv_all[mb])
                self.opt.zero_grad(set_to_none=True)
                out["total"].backward()
                gp = float(torch.nn.utils.clip_grad_norm_(pol_params, cfg.max_grad_norm))
                gv = float(torch.nn.utils.clip_grad_norm_(val_params, cfg.max_grad_norm))
                if not (math.isfinite(gp) and math.isfinite(gv) and math.isfinite(float(out["total"].detach()))):
                    nan = True
                    break
                self.opt.step()
                steps += 1
                for key in ("pg", "v_loss", "clipped"):
                    sums[key] += float(out[key].detach())
                sums["kl_mb"] += float(out["kl"].detach())
                sums["adv_std"] += float(out["adv_std"])
                for key, g in (("grad_policy", gp), ("grad_value", gv)):
                    gsum[key] += g
                    gmax[key] = max(gmax[key], g)
            if nan:
                break
        with torch.no_grad():
            lp_new = masked_log_probs(self.nets.policy(obs), mask)
            kl_after = float(reverse_kl(lp_new, lp_old, mask).mean())
            entropy_after = float(entropy(lp_new, mask).double().mean())
        if not (math.isfinite(kl_after) and math.isfinite(entropy_after)):
            nan = True
        self.last_entropy = entropy_after
        self.t += n
        self.updates += 1
        steps = max(steps, 1)
        return {"decisions": n, "alpha": alpha, "beta": beta, "lr": lr, "rollout_entropy": rollout_entropy,
                "entropy_after": entropy_after,
                "adv_std": sums["adv_std"] / steps, "pg": sums["pg"] / steps, "v_loss": sums["v_loss"] / steps,
                "clipped": sums["clipped"] / steps, "kl_minibatch": sums["kl_mb"] / steps,
                "kl_after": kl_after, "grad_policy_mean": gsum["grad_policy"] / steps,
                "grad_value_mean": gsum["grad_value"] / steps, "grad_policy_max": gmax["grad_policy"],
                "grad_value_max": gmax["grad_value"], "nan": nan,
                "return_mean": float(returns.mean())}

    MEANS = ("rollout_entropy", "entropy_after", "pg", "v_loss", "clipped", "kl_minibatch", "kl_after",
             "grad_policy_mean", "grad_value_mean", "adv_std")

    def add_window(self, u: dict) -> None:
        w = self.window
        w["updates"] = w.get("updates", 0) + 1
        w["decisions"] = w.get("decisions", 0) + u["decisions"]
        for key in self.MEANS:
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
        for key in self.MEANS:
            row[key] = w[key] / k
        # Section 4's sigma M: the advantage scale in chips.
        row["sigma_m_chips"] = row["adv_std"] * self.scale
        self.emit(row)
        self.window = {}

    # ----- the loop
    def manifest(self) -> dict:
        return {"game": self.spec.key, "form": self.cfg.net, "config": self.cfg.to_dict(), "seed": self.seed,
                "length": self.length, "checkpoint_every": self.every, "cap_hours": self.cap_s / 3600.0,
                "blueprint": self.blueprint, "checkpoint_deals": self.checkpoint_deals,
                "checkpoint_deal_seed": self.spec.checkpoint_deals,
                "git": git_commit(), "torch": torch.__version__, "numpy": np.__version__,
                "python": platform.python_version(), "engine": engine().__version__,
                "tensor_len": self.dim, "max_payoff": self.scale,
                "parameters": {"policy": sum(p.numel() for p in self.nets.policy.parameters()),
                               "value": sum(p.numel() for p in self.nets.value.parameters())}}

    def finish(self, status: str, last: Optional[dict]) -> dict:
        self.flush_window()
        self.save()
        done = {"status": status, "t": self.t, "updates": self.updates, "length": self.length,
                "cpu_hours": self.cpu_s() / 3600.0, "wall_hours": self.wall_s() / 3600.0,
                "final": last if last is not None else self.last_checkpoint()}
        write_json(self.path("done.json"), done)
        return done

    def train(self) -> int:
        os.makedirs(self.out, exist_ok=True)
        if os.path.exists(self.path("done.json")):
            with open(self.path("done.json")) as f:
                done = json.load(f)
            self.log(f"{self.out}: already ended ({done['status']} at t {done['t']:,})")
            return 0
        if os.path.exists(self.path("state.pt")):
            self.load(torch.load(self.path("state.pt"), weights_only=True))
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
                if self.spec.push_fold and self.t >= self.next_snap * self.snap_every:
                    self.snapshot()
                    while self.t >= self.next_snap * self.snap_every:
                        self.next_snap += 1
                if self.t >= self.next_ckpt * self.every:
                    last = self.score(self.next_ckpt)
                    self.next_ckpt += 1
                    self.save()
                    last_save = time.time()
                    if last["E"] != last["E"]:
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
    ap.add_argument("--form", choices=("ff", "tf"), default="ff")
    ap.add_argument("--alpha-end", type=float, required=True)
    ap.add_argument("--arm", choices=("D0", "D1"), help="default: section 4's (D1 push-or-fold, D0 full game)")
    ap.add_argument("--config", help="a JSON file of a Config instead of --form/--alpha-end/--arm")
    ap.add_argument("--seed", required=True, type=int)
    ap.add_argument("--length", required=True, type=int, help="A, decisions")
    ap.add_argument("--every", type=int, help="decisions between checkpoints (default A / 16)")
    ap.add_argument("--cap-hours", required=True, type=float, help="CPU hours (1.25 x the budget)")
    ap.add_argument("--blueprint", help="the tabular blueprint (.bps), full game")
    ap.add_argument("--checkpoint-deals", type=int, default=CHECKPOINT_DEALS)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.config:
        with open(a.config) as f:
            cfg = config_from_dict(json.load(f))
    else:
        cfg = arm(a.arm or game_arm(a.game), a.alpha_end, a.form)
    every = a.every or max(a.length // 16, 1)
    run = Run(a.game, cfg, a.seed, a.length, every, a.cap_hours, a.out, a.blueprint, a.checkpoint_deals,
              log=lambda s: print(s, flush=True))
    return run.train()


if __name__ == "__main__":
    sys.exit(main())
