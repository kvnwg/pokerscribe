"""Where a policy table is exploitable (PREREG Addendum 7's diagnosis): each information set's
immediate counterfactual regret, r(I) = max_a v(I, a) - sum_a pi(a | I) v(I, a), v the
counterfactual action values of one exact walk (`ToyGame.walk`), grouped by the set's
self-play reach d(I) (its owner's own reach times its counterfactual reach: how often the
policy's own play visits it). The sum of the positive r(I) over a player's sets bounds that
player's best-response gain (Zinkevich et al. 2007), so the grouping shows whether the gain sits
in sets the policy visits often or rarely.

    python docs/research/runs/n0/fix/regret.py --game leduc3 TABLE.npy [TABLE.npy ...]
"""
import argparse
import json
import os
import sys

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[os.pardir] * 5))
sys.path.insert(0, REPO)

from tools.n0.spec import GAMES  # noqa: E402

BINS = [0.0, 1e-5, 1e-4, 1e-3, 1e-2, 1.01]


def analyse(game, table: np.ndarray) -> dict:
    n, w = game.num_info_sets, game.num_actions
    _, players, _, masks = game.info_sets()
    mask = np.frombuffer(masks, np.uint8).reshape(n, w) == 1
    owner = np.frombuffer(players, np.uint8).astype(int)
    p = np.where(mask, table.astype(np.float64), 0.0)
    p /= p.sum(1, keepdims=True)
    own, cf, v = game.walk(np.ascontiguousarray(p, dtype="<f8").tobytes())
    own = np.frombuffer(own, "<f8")
    cf = np.frombuffer(cf, "<f8")
    v = np.frombuffer(v, "<f8").reshape(n, w)
    vbar = (p * v).sum(1)
    best = np.where(mask, v, -np.inf).max(1)
    r = np.maximum(best - vbar, 0.0)
    d = own * cf
    s = game.score(p.astype("<f4").tobytes())
    out = {"exploitability": s["exploitability"], "gains": [round(g, 5) for g in s["gains"]],
           "regret_sum": [float(r[owner == i].sum()) for i in range(game.num_players if hasattr(game, "num_players") else owner.max() + 1)],
           "by_reach": []}
    for lo, hi in zip(BINS[:-1], BINS[1:]):
        sel = (d >= lo) & (d < hi)
        out["by_reach"].append({"reach": f"[{lo:g}, {hi:g})", "sets": int(sel.sum()), "regret": float(r[sel].sum()),
                                "own_reach_zero": int((sel & (own == 0)).sum())})
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", required=True, choices=sorted(GAMES))
    ap.add_argument("tables", nargs="+")
    a = ap.parse_args()
    import pokerscribe_engine as pe
    spec = GAMES[a.game]
    g = pe.ToyGame(spec.game, spec.players)
    for t in a.tables:
        res = analyse(g, np.load(t))
        res["table"] = t
        print(json.dumps(res))
    return 0


if __name__ == "__main__":
    sys.exit(main())
