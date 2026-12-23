"""Diagnostic only (never a candidate): the critic form of train.py with the learned critic
replaced by the exact action values of the current policy (the exact walk, refreshed every
--refresh updates). Separates the two parts of the critic form: if the uniform-pace MMD fit
converges with exact values, what is left is the critic's accuracy.

    python oracle.py CONFIG.json SEED LENGTH OUT [--refresh K]
"""
import argparse, json, math, os, sys
import numpy as np
import torch
from torch import nn
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[os.pardir] * 5)))
from tools.n0 import train  # noqa: E402
from tools.n0.spec import config_from_dict  # noqa: E402
from tools.n0.train import centered, entropy, masked_log_probs, mmd_logit_target, reverse_kl  # noqa: E402


class Oracle(train.Run):
    refresh = 4

    tabular = 0.0  # > 0: per-set sample means instead of the exact values, half-life in updates

    def table_q(self, obs, actions, returns, omega, post, sets):
        """Each (set, action)'s running mean of rho_post G with weight omega (the corrected
        returns of rollout_sampled), forgetting with half-life `tabular` updates: an ideal
        sample-average critic, with no network."""
        if not hasattr(self, "_num"):
            self._num = np.zeros(self.is_mask.shape)
            self._den = np.zeros(self.is_mask.shape)
        d = 0.5 ** (1.0 / self.tabular)
        self._num *= d
        self._den *= d
        np.add.at(self._num, (sets, actions), omega * post * returns)
        np.add.at(self._den, (sets, actions), omega)
        q = np.where(self._den > 0, self._num / np.maximum(self._den, 1e-300), 0.0)
        # an action never sampled at a set takes the set's mean over its sampled actions
        seen = self._den > 0
        fill = np.where(seen.any(1), (q * seen).sum(1) / np.maximum(seen.sum(1), 1), 0.0)
        return torch.from_numpy(np.where(seen, q, fill[:, None]).astype(np.float32))

    def exact_q(self):
        if getattr(self, "_q_at", -1) >= 0 and self.updates - self._q_at < self.refresh:
            return self._q
        with torch.no_grad():
            p = masked_log_probs(self.nets.policy(self.is_obs), self.is_mask).double().exp().numpy()
        _, cf, v = self.game.walk(np.ascontiguousarray(p).tobytes())
        cf = np.frombuffer(cf, "<f8")
        q = np.where(cf[:, None] > 0, np.frombuffer(v, "<f8").reshape(p.shape) / np.maximum(cf, 1e-300)[:, None], 0.0)
        self._q = torch.from_numpy((q / self.scale).astype(np.float32))
        self._q_at = self.updates
        return self._q

    def critic_update(self, alpha, beta, lr):
        cfg = self.cfg
        for group in self.opt.param_groups:
            group["lr"] = lr
        (obs, mask, actions, _, lp_old, returns, values), _, _, fac = self.rollout_sampled()
        adv = fac * (returns - values)
        sigma = float(adv.std()) + 1e-8
        n = obs.shape[0]
        if self.tabular > 0.0:
            qt = self.table_q(obs, actions.numpy(), returns.numpy().astype(np.float64), self.last_omega,
                              self.last_post, self.last_sets)
        else:
            qt = self.exact_q()
        seen = np.flatnonzero(self.set_stats.seen)
        draw = torch.from_numpy(seen)[torch.randint(len(seen), (cfg.policy_sets,), generator=self.gen)]
        s_obs, s_mask = self.is_obs[draw], self.is_mask[draw]
        with torch.no_grad():
            s_lp = masked_log_probs(self.nets.policy(s_obs), s_mask)
            q = qt[draw]
            s_adv = (q - (s_lp.exp() * q).masked_fill(~s_mask, 0.0).sum(-1, keepdim=True)).masked_fill(~s_mask, 0.0)
            target = mmd_logit_target(s_adv, sigma, alpha, beta, s_lp, s_mask)
            step = float((target - centered(s_lp, s_mask)).abs().max())
        pol = list(self.nets.policy.parameters())
        p_sum, k = 0.0, 0
        for _ in range(cfg.epochs):
            perm = torch.randperm(cfg.policy_sets, generator=self.gen)
            for mb in torch.tensor_split(perm, cfg.minibatches):
                z = centered(self.nets.policy(s_obs[mb]), s_mask[mb])
                loss = 0.5 * ((z - target[mb]) ** 2).sum(-1).mean()
                self.opt.zero_grad(set_to_none=True)
                loss.backward()
                nn.utils.clip_grad_norm_(pol, cfg.max_grad_norm)
                self.opt.step()
                p_sum += float(loss.detach()); k += 1
        with torch.no_grad():
            lp_new = masked_log_probs(self.nets.policy(obs), mask)
            kl_after = float(reverse_kl(lp_new, lp_old, mask).mean())
        self.t += n
        self.updates += 1
        return {"decisions": n, "alpha": alpha, "beta": beta, "lr": lr,
                "rollout_entropy": float(entropy(lp_old, mask).mean()), "adv_std": sigma, "kl_magnet": 0.0,
                "pg": p_sum / k, "v_loss": 0.0, "clipped": 0.0, "kl_minibatch": 0.0, "kl_after": kl_after,
                "grad_policy_mean": 0.0, "grad_value_mean": 0.0, "grad_policy_max": 0.0, "grad_value_max": 0.0,
                "nan": not math.isfinite(kl_after), "s_target_step_max": step}


ap = argparse.ArgumentParser()
ap.add_argument("config"); ap.add_argument("seed", type=int); ap.add_argument("length", type=int); ap.add_argument("out")
ap.add_argument("--game", default="leduc3"); ap.add_argument("--anchor", type=int, default=2 ** 27)
ap.add_argument("--refresh", type=int, default=4)
ap.add_argument("--tabular", type=float, default=0.0, help="half-life (updates) of the sample-mean critic; 0: exact")
a = ap.parse_args()
Oracle.tabular = a.tabular
cfg = config_from_dict({k: v for k, v in json.load(open(a.config)).items()})
Oracle.refresh = a.refresh
os.makedirs(a.out, exist_ok=True)
r = Oracle(a.game, cfg, a.seed, a.length, a.anchor, a.anchor // 16, 100.0, a.out)
sys.exit(r.train())
