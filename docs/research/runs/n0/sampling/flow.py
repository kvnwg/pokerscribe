"""Exact tabular flows for the sampling work: what sampled self-play does in expectation, with no
noise and no network. Each set's logits move by

    d z(I, a) = w(I) * pi(a | I) * (q(I, a) - v(I) - tau * (log pi(a | I) + H(I)))    (form pg)
    d z(I, a) = q(I, a) - tau * z(I, a)                                               (form mmd)
    d z(I, a) = w(I) * (q(I, a) - tau * z(I, a))                                      (form mmdw)

where q and v are the values under pi (the beliefs pi gives), and w(I) is the rate the set is
learned at: its visit rate under the policy that plays, own reach times counterfactual reach.
With --explore e every seat plays mu = (1 - e) pi + e uniform, so w(I) is mu's visit rate (the
corrected exploration of train.py keeps pi's beliefs and values: only the rate changes). With
--set-weight g, w(I) is also multiplied by max(w(I), floor)^-g. The rates are scaled so that
their sum equals the on-policy rates' sum (the same number of decisions an episode), so the
time axis is comparable across forms. The pg form with --explore 0 is fix/flow.py --form pg.

python flow.py --game leduc3 --tau 0.1 --explore 0.1 --init aqre_0168.npy --h 2 --steps 300
"""
import argparse, json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[os.pardir] * 5)))
from tools.n0.aqre import Solver, engine  # noqa: E402
from tools.n0.spec import GAMES  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", required=True)
    ap.add_argument("--tau", type=float, required=True)
    ap.add_argument("--form", default="pg", choices=["pg", "mmd", "mmdw"])
    ap.add_argument("--explore", type=float, default=0.0)
    ap.add_argument("--set-weight", type=float, default=0.0)
    ap.add_argument("--floor", type=float, default=0.0)
    ap.add_argument("--ceiling", type=float, default=0.0)
    ap.add_argument("--trembling", action="store_true",
                    help="with --explore: q from the explored play mu (values and beliefs), uncorrected")
    ap.add_argument("--h", type=float, default=1.0)
    ap.add_argument("--steps", type=int, default=300)
    ap.add_argument("--every", type=int, default=10)
    ap.add_argument("--init", default=None, help="npy of logits to start from (default uniform)")
    ap.add_argument("--save", default=None)
    a = ap.parse_args()
    spec = GAMES[a.game]
    g = engine().ToyGame(spec.game, spec.players)
    s = Solver(g)
    mask = s.mask
    uni = mask / mask.sum(1, keepdims=True)
    z = np.zeros(s.n * s.width) if a.init is None else np.load(a.init)

    def walk(p):
        own, cf, v = g.walk(np.ascontiguousarray(p, dtype="<f8").tobytes())
        return (np.frombuffer(own, "<f8"), np.frombuffer(cf, "<f8"),
                np.frombuffer(v, "<f8").reshape(s.n, s.width))

    def rates(p):
        own, cf, v = walk(p)
        nu_pi = own * cf
        if a.explore > 0.0:
            own_m, cf_m, v_m = walk((1.0 - a.explore) * p + a.explore * uni)
            nu = own_m * cf_m
            if a.trembling:  # the values and beliefs of the explored play itself (no correction)
                cf, v = cf_m, v_m
        else:
            nu = nu_pi
        w = nu.copy()
        if a.set_weight > 0.0:
            w = nu * np.maximum(nu, a.floor) ** -a.set_weight
        if a.ceiling > 0.0:
            w = np.minimum(w, a.ceiling)
        w = w * (nu_pi.sum() / w.sum())
        return own, cf, v, w

    def f(z):
        p = s.probs(z)
        own, cf, v, w = rates(p)
        with np.errstate(divide="ignore", invalid="ignore"):
            q = np.where(cf[:, None] > 0, v / cf[:, None], 0.0)
        if a.form == "mmd":
            d = q - a.tau * z.reshape(s.n, s.width)
        elif a.form == "mmdw":
            d = w[:, None] * (q - a.tau * z.reshape(s.n, s.width))
        else:
            lp = np.log(np.where(mask, p, 1.0))
            H = -(np.where(mask, p * lp, 0.0)).sum(1, keepdims=True)
            vbar = (p * np.where(mask, q, 0.0)).sum(1, keepdims=True)
            d = w[:, None] * p * (q - vbar - a.tau * (lp + H))
        return np.where(mask, d, 0.0).ravel()

    print(json.dumps({"args": vars(a)}), flush=True)
    t0 = time.time()
    for k in range(a.steps + 1):
        if k % a.every == 0:
            p = s.probs(z)
            res, _ = s.residual(z, a.tau)
            sc = g.score(p.astype("<f4").tobytes())
            _, cf, _, w = rates(p)
            lw = np.log10(np.maximum(w, 1e-300))
            row = {"k": k, "time": round(k * a.h, 4), "res": round(res, 6), "expl": sc["exploitability"],
                   "gains": [round(x, 4) for x in sc["gains"]],
                   "rate_share_under_1e-3": round(float(w[w < 1e-3].sum() / w.sum()), 4),
                   "sets_rate_under_1e-4": int((lw < -4).sum()), "s": round(time.time() - t0)}
            print(json.dumps(row), flush=True)
        if k == a.steps:
            break
        k1 = f(z); k2 = f(z + 0.5 * a.h * k1); k3 = f(z + 0.5 * a.h * k2); k4 = f(z + a.h * k3)
        z = z + a.h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        if a.save and k % (a.every * 10) == 0:
            np.save(a.save, z)
    if a.save:
        np.save(a.save, z)


if __name__ == "__main__":
    main()
