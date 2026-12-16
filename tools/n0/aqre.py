"""Part A of N0's diagnosis (docs/research/runs/n0/PREREG.md, Addendum 5, section 5.2): the
exact floor of M2's uniform-magnet fixed point.

M2's expected update is stationary where, at every information set I,
pi(a | I) = softmax_a q(I, a) / tau: the logit agent quantal response equilibrium (AQRE) at
temperature tau = alpha x sigma x M chips, q(I, a) the expected payoff of a at I given that I is
reached (the others and chance as they play, pi afterwards). This module computes that
equilibrium exactly on the full tree and scores it with the gate's scorer.

    python -m tools.n0.aqre --game kuhn2                     # the pre-registered grid
    python -m tools.n0.aqre --game leduc2 --taus 0.171 0.168 # and these temperatures too

Method (fixed in the addendum): the unknowns are the logits z of the legal actions; q comes
from one exact walk (`ToyGame.walk`: counterfactual action values over counterfactual reach);
H(z) = z - q(softmax(z)) / tau is solved by Newton's method with a forward-difference Jacobian
and a backtracking line search, along a homotopy from tau = 10 (near uniform) down the grid,
tau falling by at most a factor of 1.1 a step, each step warm-started from the last. The
residual is the largest total-variation distance over information sets between pi(I) and
softmax(q(I) / tau). (A plain damped iteration z <- z + lambda (q / tau - z) would need a
step of order tau squared on these rotational, zero-sum dynamics.) A set whose counterfactual
reach underflows to 0 has no q; its logits are held where they are and the count is reported.
In the 3-player games an AQRE need not be unique: the homotopy follows the branch that starts
near uniform. Leduc 3p has 59,064 logits, too many for a dense Jacobian: there (or with
`--method krylov`) each Newton step's linear solve is done matrix-free by restarted GMRES on
Jacobian-vector products by finite differences, one walk each, to a relative tolerance of 1e-3
(Addendum 5, section 5.11). The equation, the homotopy and the residual test are the same.

Results go to docs/research/runs/n0/diagnosis/aqre_<game>.json.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from typing import List, Optional

import numpy as np

from tools.n0.spec import GAMES

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(REPO, "docs", "research", "runs", "n0", "diagnosis")

GRID = [1.0, 0.5, 0.3, 0.2, 0.15, 0.1, 0.07, 0.05, 0.035, 0.025, 0.017, 0.012, 0.008, 0.005]
START = 10.0
FACTOR = 1.1
EPS = 1e-5
KRYLOV_TOL = 1e-3      # GMRES's relative residual a Newton step stops at
KRYLOV_MAX = 400       # Jacobian-vector products a Newton step may use
KRYLOV_RESTART = 80
DENSE_MAX = 5000       # logits above which the linear solve is matrix-free


def engine():
    import pokerscribe_engine as pe  # noqa: PLC0415 (optional module: imported where used)
    return pe


class Solver:
    """The AQRE of one game at any temperature."""

    def __init__(self, game):
        self.game = game
        _, players, _, masks = game.info_sets()
        self.n = game.num_info_sets
        self.width = game.num_actions
        self.mask = np.frombuffer(masks, np.uint8).reshape(self.n, self.width) == 1
        self.players = np.frombuffer(players, np.uint8).astype(int)
        self.legal = np.flatnonzero(self.mask.ravel())
        self.row_of = self.legal // self.width
        self.z = np.zeros(self.n * self.width)
        self.walks = 0

    # ----- the policy and its values
    def probs(self, z: np.ndarray) -> np.ndarray:
        logits = np.where(self.mask, z.reshape(self.n, self.width), -np.inf)
        logits = logits - logits.max(axis=1, keepdims=True)
        e = np.exp(logits)
        return e / e.sum(axis=1, keepdims=True)

    def q(self, probs: np.ndarray):
        """Conditional action values (chips) and counterfactual reach of every set."""
        _, cf, v = self.game.walk(np.ascontiguousarray(probs, dtype="<f8").tobytes())
        self.walks += 1
        cf = np.frombuffer(cf, "<f8")
        v = np.frombuffer(v, "<f8").reshape(self.n, self.width)
        with np.errstate(divide="ignore", invalid="ignore"):
            q = v / cf[:, None]
        return q, cf

    def target(self, z: np.ndarray, tau: float, zfix: np.ndarray, active: np.ndarray) -> np.ndarray:
        """q / tau on the active sets, the held logits elsewhere (legal columns, flat)."""
        q, cf = self.q(self.probs(z))
        t = (q / tau).ravel()[self.legal]
        ok = active[self.row_of] & (cf[self.row_of] > 0.0) & np.isfinite(t)
        return np.where(ok, t, zfix[self.legal])

    def residual(self, z: np.ndarray, tau: float):
        """The largest total-variation distance between pi(I) and softmax(q(I) / tau) over the
        sets with a counterfactual reach, and how many sets have none."""
        p = self.probs(z)
        q, cf = self.q(p)
        active = cf > 0.0
        zq = np.where(active[:, None], q / tau, 0.0).ravel()
        br = self.probs(zq)
        tv = 0.5 * np.abs(p - br).sum(axis=1)
        return float(tv[active].max()) if active.any() else 0.0, int((~active).sum())

    # ----- Newton
    def newton(self, tau: float, tol: float, max_steps: int = 60, method: str = "dense") -> dict:
        z = self.z.copy()
        _, cf = self.q(self.probs(z))
        active = cf > 0.0
        zfix = z.copy()
        x = z[self.legal]

        def h_of(xv):
            zz = z.copy()
            zz[self.legal] = xv
            return xv - self.target(zz, tau, zfix, active)

        h = h_of(x)
        steps = 0
        res, inactive = self.residual(self._full(x), tau)
        krylov = 0
        while res > tol and steps < max_steps:
            if method == "krylov":
                def jv(v, x=x, h=h):
                    nv = float(np.abs(v).max())
                    if nv == 0.0:
                        return np.zeros_like(v)
                    e = EPS / nv
                    return (h_of(x + e * v) - h) / e
                d, its = gmres(jv, -h, KRYLOV_TOL, KRYLOV_MAX, KRYLOV_RESTART)
                krylov += its
            else:
                m = len(x)
                J = np.empty((m, m))
                for j in range(m):
                    xp = x.copy()
                    xp[j] += EPS
                    J[:, j] = (h_of(xp) - h) / EPS
                try:
                    d = np.linalg.solve(J, -h)
                except np.linalg.LinAlgError:
                    d = np.linalg.lstsq(J, -h, rcond=None)[0]
            s, norm0, moved = 1.0, float(np.abs(h).max()), False
            while s > 1e-4:
                xn = x + s * d
                hn = h_of(xn)
                if float(np.abs(hn).max()) < norm0:
                    x, h, moved = xn, hn, True
                    break
                s *= 0.5
            steps += 1
            res, inactive = self.residual(self._full(x), tau)
            if not moved:
                break
        self.z = self._full(x)
        out = {"residual": res, "newton_steps": steps, "inactive_sets": inactive,
               "converged": res <= tol}
        if method == "krylov":
            out["krylov_products"] = krylov
        return out

    def _full(self, x: np.ndarray) -> np.ndarray:
        z = self.z.copy()
        z[self.legal] = x
        return z

    # ----- reading
    def score(self) -> dict:
        p = self.probs(self.z)
        s = self.game.score(p.astype("<f4").tobytes())
        ent = -(np.where(p > 0, p * np.log(np.where(p > 0, p, 1.0)), 0.0)).sum(axis=1)
        return {"exploitability": s["exploitability"], "nash_conv": s["nash_conv"],
                "gains": list(s["gains"]), "values": list(s["values"]),
                "entropy_info_sets": float(ent.mean())}


def gmres(av, b: np.ndarray, rtol: float, maxiter: int, restart: int):
    """Restarted GMRES for A x = b with A given only as products `av`: stops when the
    residual is at most rtol |b| or after maxiter products. Returns x and the products used."""
    n0 = float(np.linalg.norm(b))
    x = np.zeros_like(b)
    if n0 == 0.0:
        return x, 0
    used = 0
    r = b.copy()
    while True:
        beta = float(np.linalg.norm(r))
        if beta <= rtol * n0 or used >= maxiter:
            return x, used
        V = [r / beta]
        H = np.zeros((restart + 1, restart))
        cs, sn = np.zeros(restart), np.zeros(restart)
        g = np.zeros(restart + 1)
        g[0] = beta
        k = 0
        for j in range(restart):
            w = av(V[j])
            used += 1
            for _ in range(2):  # modified Gram-Schmidt, twice for orthogonality
                for i in range(j + 1):
                    c = float(np.dot(w, V[i]))
                    H[i, j] += c
                    w = w - c * V[i]
            H[j + 1, j] = float(np.linalg.norm(w))
            for i in range(j):
                a, bb = H[i, j], H[i + 1, j]
                H[i, j], H[i + 1, j] = cs[i] * a + sn[i] * bb, -sn[i] * a + cs[i] * bb
            den = math.hypot(H[j, j], H[j + 1, j])
            cs[j], sn[j] = (1.0, 0.0) if den == 0.0 else (H[j, j] / den, H[j + 1, j] / den)
            H[j, j], H[j + 1, j] = den, 0.0
            g[j + 1] = -sn[j] * g[j]
            g[j] = cs[j] * g[j]
            k = j + 1
            happy = float(np.linalg.norm(w)) <= 1e-14 * n0
            if abs(g[k]) <= rtol * n0 or used >= maxiter or happy:
                break
            V.append(w / float(np.linalg.norm(w)))
        y = np.linalg.solve(np.triu(H[:k, :k]) + np.diag(np.where(np.diag(H[:k, :k]) == 0, 1e-300, 0.0)),
                            g[:k])
        x = x + np.column_stack(V[:k]) @ y
        if abs(g[k]) <= rtol * n0 or used >= maxiter:
            return x, used
        r = b - av(x)
        used += 1


def schedule(points: List[float], start: float = START, factor: float = FACTOR) -> List[float]:
    """The homotopy's temperatures: from start down to the smallest point, falling by at most
    `factor` a step, every point in it exactly."""
    pts = sorted(set(points), reverse=True)
    out, cur = [], start
    for p in pts:
        if p >= cur:
            continue
        k = max(1, math.ceil(math.log(cur / p) / math.log(factor) - 1e-12))
        for i in range(1, k + 1):
            out.append(cur * (p / cur) ** (i / k))
        out[-1] = p
        cur = p
    return out


def solve(game_key: str, points: List[float], tol: Optional[float] = None, log=print,
          method: Optional[str] = None) -> dict:
    spec = GAMES[game_key]
    game = engine().ToyGame(spec.game, spec.players)
    tol = tol if tol is not None else (1e-5 if game.num_info_sets > 5000 else 1e-7)
    solver = Solver(game)
    method = method or ("krylov" if len(solver.legal) > DENSE_MAX else "dense")
    want = set(points)
    rows = []
    t0 = time.time()
    for tau in schedule(points):
        fin = tau in want
        r = solver.newton(tau, tol if fin else max(tol, 1e-5), method=method)
        if fin:
            row = {"tau": tau, **r, **solver.score()}
            rows.append(row)
            log(f"[{game_key}] tau {tau:.5g}: exploitability {row['exploitability']:.6g}, residual "
                f"{row['residual']:.2e}, {row['newton_steps']} Newton steps, {time.time() - t0:.0f} s")
    return {"game": game_key, "target": spec.target, "tolerance": tol, "start": START, "factor": FACTOR,
            "fd_eps": EPS, "method": method, "walks": solver.walks, "seconds": round(time.time() - t0, 1),
            "points": sorted(rows, key=lambda r: -r["tau"])}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--game", required=True, choices=sorted(GAMES))
    ap.add_argument("--taus", type=float, nargs="*", default=[], help="temperatures beside the grid")
    ap.add_argument("--no-grid", action="store_true", help="only --taus")
    ap.add_argument("--method", choices=["dense", "krylov"], default=None,
                    help="the linear solve (default: dense up to 5,000 logits, else krylov)")
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    points = ([] if a.no_grid else GRID) + list(a.taus)
    r = solve(a.game, points, log=lambda s: print(s, flush=True), method=a.method)
    out = a.out or os.path.join(OUT, f"aqre_{a.game}.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    old = []
    if os.path.exists(out):
        with open(out) as f:
            old = [p for p in json.load(f)["points"] if p["tau"] not in {q["tau"] for q in r["points"]}]
    r["points"] = sorted(old + r["points"], key=lambda p: -p["tau"])
    with open(out, "w") as f:
        json.dump(r, f, indent=1)
        f.write("\n")
    print(f"written {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
