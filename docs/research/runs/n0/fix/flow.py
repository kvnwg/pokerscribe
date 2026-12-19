"""Exact tabular MMD flow on a toy game: z' = q(softmax z) - tau z (behavioral-form MMD with a
uniform magnet, continuous time), integrated by RK4. Its fixed point is the logit AQRE at tau.
Does the flow converge (AQRE stable) or not?

python flow.py --game leduc3 --tau 0.17 --h 0.1 --steps 600 --every 20
"""
import argparse, json, sys, time
import numpy as np
import os; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[os.pardir] * 5)))
from tools.n0.aqre import Solver, engine
from tools.n0.spec import GAMES


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", required=True)
    ap.add_argument("--tau", type=float, required=True)
    ap.add_argument("--h", type=float, default=0.1)
    ap.add_argument("--steps", type=int, default=500)
    ap.add_argument("--every", type=int, default=10)
    ap.add_argument("--form", default="mmd", choices=["mmd", "pg"])
    ap.add_argument("--init", default=None, help="npy of logits to start from")
    ap.add_argument("--save", default=None)
    ap.add_argument("--noise", type=float, default=0.0)
    ap.add_argument("--move-above", type=float, default=0.0,
                    help="update only the sets whose counterfactual reach under the starting policy is at least this "
                         "(the others keep their starting logits): frequent sets tracking a new tau, rare ones lagging")
    a = ap.parse_args()
    spec = GAMES[a.game]
    g = engine().ToyGame(spec.game, spec.players)
    s = Solver(g)
    z = np.zeros(s.n * s.width) if a.init is None else np.load(a.init)
    rng = np.random.default_rng(0)
    if a.noise:
        z = z + a.noise * rng.standard_normal(z.shape)
    mask = s.mask
    legal = mask.ravel()
    moving = np.ones(s.n, dtype=bool)
    if a.move_above > 0.0:
        _, cf0, _ = g.walk(np.ascontiguousarray(s.probs(z), dtype="<f8").tobytes())
        moving = np.frombuffer(cf0, "<f8") >= a.move_above
        print(json.dumps({"moving_sets": int(moving.sum()), "frozen_sets": int((~moving).sum())}), flush=True)

    def f(z):
        p = s.probs(z)
        own, cf, v = g.walk(np.ascontiguousarray(p, dtype="<f8").tobytes())
        cf = np.frombuffer(cf, "<f8"); v = np.frombuffer(v, "<f8").reshape(s.n, s.width)
        with np.errstate(divide="ignore", invalid="ignore"):
            q = np.where(cf[:, None] > 0, v / cf[:, None], 0.0)
        if a.form == "mmd":
            d = q - a.tau * z.reshape(s.n, s.width)
        else:
            own = np.frombuffer(own, "<f8")
            reach = own * cf
            lp = np.log(np.where(mask, p, 1.0))
            H = -(np.where(mask, p * lp, 0.0)).sum(1, keepdims=True)
            vbar = (p * np.where(mask, q, 0)).sum(1, keepdims=True)
            d = reach[:, None] * p * (q - vbar - a.tau * (lp + H))
        d = np.where(mask & moving[:, None], d, 0.0)
        # remove the per-set mean (gauge) for mmd so logits stay centred
        return d.ravel()

    t0 = time.time()
    hist = []
    for k in range(a.steps + 1):
        if k % a.every == 0:
            res, inact = s.residual(z, a.tau)
            sc = g.score(s.probs(z).astype("<f4").tobytes())
            p = s.probs(z)
            ent = float(-(np.where(p > 0, p * np.log(np.where(p > 0, p, 1)), 0)).sum(1).mean())
            row = {"k": k, "time": k * a.h, "res": res, "expl": sc["exploitability"], "gains": [round(x, 4) for x in sc["gains"]], "H": ent}
            hist.append(row)
            print(json.dumps(row), f"{time.time()-t0:.0f}s", flush=True)
        if k == a.steps:
            break
        k1 = f(z); k2 = f(z + 0.5 * a.h * k1); k3 = f(z + 0.5 * a.h * k2); k4 = f(z + a.h * k3)
        z = z + a.h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    if a.save:
        np.save(a.save, z)


if __name__ == "__main__":
    main()
