"""How good a critic run's action values are: for a run's saved state, the critic's Q(I, a)
against the exact action values of the run's current policy (the exact walk), by the set's
visit rate under self-play; and the exploitability of the policy that is the critic's own
AQRE step (softmax of its advantages at the run's temperature).

    python critic_check.py RUN_FOLDER
"""
import json, os, sys
import numpy as np
import torch
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[os.pardir] * 5)))
from tools.n0 import train  # noqa: E402
from tools.n0.spec import config_from_dict  # noqa: E402

BINS = [0.0, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 2.0]
path = sys.argv[1]
man = json.load(open(os.path.join(path, "manifest.json")))
r = train.Run(man["game"], config_from_dict(man["config"]), man["seed"], man["length"], man["anchor"],
              man["checkpoint_every"], 1.0, "/tmp/critic_check_scratch", log=lambda s: None)
r.load(torch.load(os.path.join(path, "state.pt"), weights_only=True))
g = r.game
with torch.no_grad():
    lp = train.masked_log_probs(r.nets.policy(r.is_obs), r.is_mask).double()
    qn = r.qnet(r.is_obs).double().numpy()
p = lp.exp().numpy()
mask = r.is_mask.numpy()
own, cf, v = g.walk(np.ascontiguousarray(p).tobytes())
own, cf = np.frombuffer(own, "<f8"), np.frombuffer(cf, "<f8")
v = np.frombuffer(v, "<f8").reshape(p.shape)
q = np.where(cf[:, None] > 0, v / np.maximum(cf, 1e-300)[:, None], 0.0) / r.scale
nu = own * cf
adv_t = q - (p * q).sum(1, keepdims=True)
adv_c = qn - (p * qn).sum(1, keepdims=True)
err = np.abs(np.where(mask, adv_c - adv_t, 0.0)).max(1)
rows = [json.loads(l) for l in open(os.path.join(path, "metrics.jsonl"))]
win = [x for x in rows if x["kind"] == "window"][-1]
tau_n = win["alpha"] * win["adv_std"]
print(f"{path} at {r.t / man['anchor']:.3f}A, exploitability {g.score(p.astype('<f4').tobytes())['exploitability']:.4f}, "
      f"alpha {win['alpha']:.4f} sigma {win['adv_std']:.4f} (tau {tau_n * 26:.4f} chips on Leduc 3p)")
print("  nu bin             sets  adv err mean (normalized)  adv err max   |true adv| mean")
for lo, hi in zip(BINS[:-1], BINS[1:]):
    b = (nu >= lo) & (nu < hi)
    if b.any():
        print(f"  [{lo:.0e}, {hi:.0e})  {b.sum():6d}  {err[b].mean():12.4f}  {err[b].max():18.4f}  "
              f"{np.abs(np.where(mask, adv_t, 0)).max(1)[b].mean():12.4f}")
for name, a in (("true", adv_t), ("critic", adv_c)):
    z = np.where(mask, a / tau_n, -np.inf)
    z -= z.max(1, keepdims=True)
    br = np.exp(z); br /= br.sum(1, keepdims=True)
    print(f"  softmax({name} adv / tau): exploitability {g.score(br.astype('<f4').tobytes())['exploitability']:.4f}")
