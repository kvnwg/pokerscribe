"""Exact tabular MMD flow with a moving magnet: z' = q(pi) + tau log rho - tau z, RK4.
--rule copy: rho <- pi every --period time units. --rule avg: rho = reach-weighted running
average of pi (uniform or linear in time). Reports exploitability of pi and of the average."""
import argparse, json, sys, time
import numpy as np
import os; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[os.pardir] * 5)))
from tools.n0.aqre import Solver, engine
from tools.n0.spec import GAMES
ap = argparse.ArgumentParser()
ap.add_argument("--game", required=True); ap.add_argument("--tau", type=float, required=True)
ap.add_argument("--h", type=float, default=0.1); ap.add_argument("--steps", type=int, default=2000)
ap.add_argument("--every", type=int, default=50); ap.add_argument("--rule", default="copy", choices=["copy", "avg", "none"])
ap.add_argument("--period", type=float, default=20.0); ap.add_argument("--weights", default="linear")
ap.add_argument("--init", default=None)
a = ap.parse_args()
spec = GAMES[a.game]; g = engine().ToyGame(spec.game, spec.players); s = Solver(g)
mask = s.mask
z = np.zeros(s.n * s.width) if a.init is None else np.load(a.init)
logrho = np.where(mask, np.log(np.where(mask, 1.0 / mask.sum(1, keepdims=True), 1.0)), 0.0).ravel()
S = np.zeros((s.n, s.width)); tnow = 0.0
def walk(p):
    own, cf, v = g.walk(np.ascontiguousarray(p, dtype="<f8").tobytes())
    return np.frombuffer(own, "<f8"), np.frombuffer(cf, "<f8"), np.frombuffer(v, "<f8").reshape(s.n, s.width)
def f(z):
    p = s.probs(z); own, cf, v = walk(p)
    q = np.where(cf[:, None] > 0, v / np.where(cf > 0, cf, 1)[:, None], 0.0)
    d = q - a.tau * z.reshape(s.n, s.width) + a.tau * logrho.reshape(s.n, s.width)
    return np.where(mask, d, 0.0).ravel(), p, own
def avgpol():
    tot = S.sum(1, keepdims=True)
    u = mask / mask.sum(1, keepdims=True)
    return np.where(tot > 0, S / np.where(tot > 0, tot, 1), u)
t0 = time.time(); last_copy = 0.0
for k in range(a.steps + 1):
    k1, p, own = f(z)
    w = 1.0 if a.weights == "uniform" else max(tnow, a.h)
    S += w * a.h * own[:, None] * np.where(mask, p, 0)
    if k % a.every == 0:
        sc = g.score(p.astype("<f4").tobytes()); sa = g.score(avgpol().astype("<f4").tobytes())
        print(json.dumps({"k": k, "time": round(tnow, 2), "expl": round(sc["exploitability"], 5), "avg": round(sa["exploitability"], 5),
                          "rho": round(g.score(s.probs(logrho).astype("<f4").tobytes())["exploitability"], 5)}), f"{time.time()-t0:.0f}s", flush=True)
    if k == a.steps: break
    k2, _, _ = f(z + 0.5 * a.h * k1); k3, _, _ = f(z + 0.5 * a.h * k2); k4, _, _ = f(z + a.h * k3)
    z = z + a.h / 6 * (k1 + 2 * k2 + 2 * k3 + k4); tnow += a.h
    if a.rule == "copy" and tnow - last_copy >= a.period - 1e-9:
        pp = s.probs(z); logrho = np.where(mask, np.log(np.where(mask, np.maximum(pp, 1e-300), 1.0)), 0.0).ravel(); last_copy = tnow
    elif a.rule == "avg":
        pa = avgpol(); logrho = np.where(mask, np.log(np.where(mask, np.maximum(pa, 1e-300), 1.0)), 0.0).ravel()
