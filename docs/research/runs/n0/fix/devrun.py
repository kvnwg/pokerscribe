"""A development run of tools/n0/train.py that also saves the network's policy table (every
information set's action probabilities, float32) at each scored checkpoint, for the analysis of
PREREG Addendum 7's diagnosis. Training is train.py's, unchanged; only the extra file is
written. Development seeds only (n0-fix-development, 1,304,501 to 1,304,600).

    python docs/research/runs/n0/fix/devrun.py --tables DIR <train.py's arguments>
    python docs/research/runs/n0/fix/devrun.py --tables DIR --fork FROM/state.pt <arguments>

--hold-alpha-from T holds the entropy coefficient at its value at T decisions from T on, and
--hold-lr-from T the learning rate (development variations, not configurations of the arm).

--set-weight GAMMA weights each sample of a minibatch's policy terms (the clipped surrogate, the
entropy or magnet term and the KL to the rollout's policy) by n^(-GAMMA), n the number of
samples of its information set in that minibatch, normalized to mean 1 (GAMMA 1: every set
visited in the minibatch counts equally, whatever its reach; the value loss is unweighted).
On-policy samples of a set come from its counterfactual distribution, so the weights change how
fast each set moves, not the stationary point. A development variation, not a configuration.

--explore EPS samples every seat's actions from (1 - EPS) pi + EPS u (u uniform over the legal
actions) and weights each sample's advantage by pi(a) / mu(a), so a set the opponents rarely
lead to is visited more often. The beliefs and the play after the action are the explored
ones (no correction), so its fixed point is the perturbed game's: a test of whether coverage
is what holds the policy up, never a configuration.

--fork starts the run from another run's saved state (a development fork: the networks,
optimizer, generators, counters and averages of that run at its last save) under the
configuration given here, so a change can be tried from the same point. The copied state is
the --out folder's state.pt; the source run is untouched.
"""
import json
import os
import sys

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[os.pardir] * 5))
sys.path.insert(0, REPO)

from tools.n0 import train  # noqa: E402


def set_weighted_losses(gamma: float):
    """train.losses with each sample's policy terms weighted by n(I)^(-gamma), normalized to
    mean 1 over the minibatch (see --set-weight)."""
    import torch
    from tools.n0.train import entropy, masked_log_probs, reverse_kl

    def losses(nets, cfg, alpha, beta, obs, mask, actions, logp_old_a, logp_old, returns, adv,
               logp_magnet=None):
        _, inv, counts = torch.unique(obs, dim=0, return_inverse=True, return_counts=True)
        w = counts[inv].double().pow(-gamma)
        w = (w / w.mean()).float()
        logp = masked_log_probs(nets.policy(obs), mask)
        logp_a = logp.gather(1, actions[:, None]).squeeze(1)
        ratio = torch.exp(logp_a - logp_old_a)
        adv_std = adv.detach().std() if adv.numel() > 1 else torch.zeros(())
        if cfg.norm_adv and adv.numel() > 1:
            adv = (adv - adv.mean()) / (adv.std() + 1e-8)
        surrogate = torch.min(ratio * adv, torch.clamp(ratio, 1.0 - cfg.clip, 1.0 + cfg.clip) * adv)
        pg = -(w * surrogate).mean()
        ent = (w * entropy(logp, mask)).mean()
        kl = (w * reverse_kl(logp, logp_old, mask)).mean()
        v = nets.value(obs).squeeze(1)
        v_loss = 0.5 * ((v - returns) ** 2).mean()
        if logp_magnet is None:
            policy_loss = pg - alpha * ent + beta * kl
            kl_magnet = None
        else:
            kl_magnet = (w * reverse_kl(logp, logp_magnet, mask)).mean()
            policy_loss = pg + alpha * kl_magnet + beta * kl
        out = {"total": policy_loss + cfg.vf_coef * v_loss, "pg": pg, "entropy": ent, "kl": kl,
               "v_loss": v_loss, "clipped": ((ratio - 1.0).abs() > cfg.clip).float().mean(),
               "adv_std": adv_std}
        if kl_magnet is not None:
            out["kl_magnet"] = kl_magnet
        return out

    return losses


def explored_rollout(eps: float):
    """train.Run.rollout with every action sampled from mu = (1 - eps) pi + eps u; the returned
    values are shifted so that returns - values = (pi(a) / mu(a)) (returns - V), the advantage
    weighted back to pi's action (the weight is positive, so it commutes with PPO's min)."""
    import torch
    from tools.n0.train import masked_log_probs

    def rollout(self):
        env, cfg = self.env, self.cfg
        env.reset()
        obs_l, mask_l, act_l, lpa_l, lp_l, val_l, env_l, pl_l, rho_l = [], [], [], [], [], [], [], [], []
        payoffs = np.zeros((cfg.episodes, self.spec.players))
        assert self.magnet_net is None, "--explore is written for the uniform magnet"
        while env.num_waiting:
            idx = np.asarray(env.waiting(), dtype=np.int64)
            pl, tens, masks = env.observe()
            n = len(idx)
            obs = torch.from_numpy(np.frombuffer(tens, "<f4").reshape(n, self.dim).copy())
            mask = torch.from_numpy(np.frombuffer(masks, np.uint8).reshape(n, self.width) == 1)
            with torch.no_grad():
                logp = masked_log_probs(self.nets.policy(obs), mask)
                pi = logp.exp()
                u = mask.float() / mask.float().sum(1, keepdim=True)
                mu = (1.0 - eps) * pi + eps * u
                a = torch.multinomial(mu, 1, generator=self.gen).squeeze(1)
                v = self.nets.value(obs).squeeze(1)
                rho = pi.gather(1, a[:, None]).squeeze(1) / mu.gather(1, a[:, None]).squeeze(1)
            for e, pay in env.step(a.tolist()):
                payoffs[e] = pay
            obs_l.append(obs)
            mask_l.append(mask)
            act_l.append(a)
            lpa_l.append(logp.gather(1, a[:, None]).squeeze(1))
            lp_l.append(logp)
            val_l.append(v)
            rho_l.append(rho)
            env_l.append(idx)
            pl_l.append(np.frombuffer(pl, np.uint8).astype(np.int64))
        envs = np.concatenate(env_l)
        players = np.concatenate(pl_l)
        returns = torch.from_numpy((payoffs[envs, players] / self.scale).astype(np.float32))
        values = torch.cat(val_l)
        rho = torch.cat(rho_l)
        self.last_payoffs = payoffs
        self.last_magnet = None
        return (torch.cat(obs_l), torch.cat(mask_l), torch.cat(act_l), torch.cat(lpa_l),
                torch.cat(lp_l), returns, returns - rho * (returns - values))

    return rollout


def main() -> int:
    argv = sys.argv[1:]
    i = argv.index("--tables")
    tables = argv[i + 1]
    del argv[i:i + 2]
    os.makedirs(tables, exist_ok=True)

    def take(flag):
        if flag not in argv:
            return None
        j = argv.index(flag)
        v = int(argv[j + 1])
        del argv[j:j + 2]
        return v

    hold_alpha, hold_lr = take("--hold-alpha-from"), take("--hold-lr-from")
    if "--explore" in argv:
        j = argv.index("--explore")
        eps = float(argv[j + 1])
        del argv[j:j + 2]
        train.Run.rollout = explored_rollout(eps)
    if "--set-weight" in argv:
        j = argv.index("--set-weight")
        gamma = float(argv[j + 1])
        del argv[j:j + 2]
        train.losses = set_weighted_losses(gamma)
    if hold_alpha is not None:
        f = train.entropy_coef
        train.entropy_coef = lambda cfg, t, anchor: f(cfg, min(t, hold_alpha), anchor)
    if hold_lr is not None:
        f2 = train.learning_rate
        train.learning_rate = lambda cfg, t, anchor: f2(cfg, min(t, hold_lr), anchor)
    if "--fork" in argv:
        j = argv.index("--fork")
        source = argv[j + 1]
        del argv[j:j + 2]
        out = argv[argv.index("--out") + 1]
        os.makedirs(out, exist_ok=True)
        if not os.path.exists(os.path.join(out, "state.pt")):
            import shutil
            import torch
            st = torch.load(source, weights_only=True)
            shutil.copy(os.path.join(os.path.dirname(source), "metrics.jsonl"), os.path.join(out, "metrics.jsonl"))
            m = json.load(open(os.path.join(os.path.dirname(source), "manifest.json")))
            m["forked_from"] = {"state": source, "t": st["t"], "config": st["config"]}
            json.dump(m, open(os.path.join(out, "manifest.json"), "w"), indent=1)
            torch.save(st, os.path.join(out, "state.pt"))
        base_load = train.Run.load

        def load(self, st):
            st = dict(st)
            st["config"] = self.cfg.to_dict()
            st["seed"] = self.seed
            return base_load(self, st)

        train.Run.load = load
        train.Run.manifest_length = lambda self: self.length
    base = train.Run.score

    def score(self, k):
        row = base(self, k)
        np.save(os.path.join(tables, f"k{k:03d}.npy"), self.current_table().astype(np.float32))
        if self.avg.count:
            np.save(os.path.join(tables, f"k{k:03d}_linear.npy"), self.avg.policy("linear").astype(np.float32))
        return row

    train.Run.score = score
    return train.main(argv)


if __name__ == "__main__":
    sys.exit(main())
