"""Capacity check: fit the policy MLP (train.py's architecture) to a target policy table over every
information set by full-batch KL, then score the fit exactly. How close to the target's
exploitability can the network get?

python distill.py --game leduc3 --target l3_0.168.npy --hidden 256 --layers 2 --steps 20000
"""
import argparse, sys, time, json
import numpy as np
import torch
import os; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[os.pardir] * 5)))
from tools.n0.aqre import Solver, engine
from tools.n0.spec import GAMES, CONFIGS
from tools.n0.train import mlp, masked_log_probs
from dataclasses import replace

ap = argparse.ArgumentParser()
ap.add_argument("--game", required=True)
ap.add_argument("--target", required=True)
ap.add_argument("--hidden", type=int, default=256)
ap.add_argument("--layers", type=int, default=2)
ap.add_argument("--steps", type=int, default=20000)
ap.add_argument("--lr", type=float, default=1e-3)
ap.add_argument("--weight", default="uniform", choices=["uniform", "reach"])
ap.add_argument("--seed", type=int, default=1304501)
ap.add_argument("--every", type=int, default=2000)
a = ap.parse_args()
torch.set_num_threads(1)
torch.manual_seed(a.seed)
spec = GAMES[a.game]
g = engine().ToyGame(spec.game, spec.players)
s = Solver(g)
_, _, tens, masks = g.info_sets()
n, w, dim = g.num_info_sets, g.num_actions, g.tensor_len
obs = torch.from_numpy(np.frombuffer(tens, "<f4").reshape(n, dim).copy())
mask = torch.from_numpy(np.frombuffer(masks, np.uint8).reshape(n, w) == 1)
z = np.load(a.target)
P = s.probs(z)
tgt = torch.from_numpy(P)
ts = g.score(P.astype("<f4").tobytes())
print("target exploitability", ts["exploitability"], flush=True)
if a.weight == "reach":
    own, cf, v = g.walk(np.ascontiguousarray(P, dtype="<f8").tobytes())
    wt = np.frombuffer(own, "<f8") * np.frombuffer(cf, "<f8")
    wt = torch.from_numpy(wt / wt.sum()).float()
else:
    wt = torch.full((n,), 1.0 / n)
net = mlp(dim, a.hidden, a.layers, w, 0.01)
opt = torch.optim.Adam(net.parameters(), lr=a.lr, eps=1e-5)
tl = torch.log(torch.where(mask, tgt, torch.ones_like(tgt))).float()
tp = tgt.float()
t0 = time.time()
for k in range(a.steps + 1):
    lp = masked_log_probs(net(obs), mask)
    kl = (torch.where(mask, tp * (tl - lp), torch.zeros_like(lp)).sum(1) * wt).sum()
    if k % a.every == 0 or k == a.steps:
        with torch.no_grad():
            p = lp.exp().double().numpy()
            sc = g.score(p.astype("<f4").tobytes())
            tv = 0.5 * np.abs(p - P).sum(1)
        print(json.dumps({"step": k, "kl": float(kl), "expl": sc["exploitability"], "tv_mean": float(tv.mean()), "tv_max": float(tv.max()), "s": round(time.time() - t0)}), flush=True)
    if k == a.steps:
        break
    opt.zero_grad()
    kl.backward()
    opt.step()
