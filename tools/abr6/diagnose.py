"""Where a Leduc run's learner falls short of the best response (exploratory, read after the
counted check; docs/research/runs/s0/abr6/README.md, "Why call and es-mccfr fail"):

    python -m tools.abr6.diagnose RUN [RUN ...] [--top 10] [--json OUT]

For each seat, the learner's final policy (RUN/state.pt) is put in that seat against the fixed
strategy and the tree walked exactly (ToyGame.walk). At each of the learner's information sets
the immediate counterfactual regret is max_a q(a) - sum_a pi(a) q(a), q the counterfactual action
values (already weighted by the chance the others and chance reach the set): what switching that
set alone to its best action would gain. Reported: the regret by round, the largest sets (seat,
card, board, betting), and on the second round the learner's reach-weighted chance of raising
when its card pairs the board and when it doesn't, split by whether raising is the better action.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import sys
from typing import List

import numpy as np
import torch

from tools.abr6 import spec
from tools.abr6.leduc import Table
from tools.n0.train import Nets, masked_log_probs

RANKS = "JQKA"
ACTIONS = "fcr"


def describe(tb: Table, i: int) -> dict:
    """Seat, own card's rank, the board's rank (None before it) and the betting by round."""
    o = tb.obs[i]
    n, deck = tb.players, 2 * (tb.players + 1)
    slots = 3 * n - 2
    seat = int(o[:n].argmax())
    card = int(o[n:n + deck].argmax()) // 2
    pub = o[n + deck:n + 2 * deck]
    board = int(pub.argmax()) // 2 if pub.any() else None
    base = n + 2 * deck
    hist = ["", ""]
    for r in range(2):
        for s in range(slots):
            seg = o[base + (r * slots + s) * 3: base + (r * slots + s) * 3 + 3]
            if seg.any():
                hist[r] += ACTIONS[int(seg.argmax())]
    return {"seat": seat, "card": RANKS[card], "board": RANKS[board] if board is not None else None,
            "betting": "/".join(hist) if board is not None else hist[0]}


def diagnose(run: str, top: int = 10) -> dict:
    st = torch.load(os.path.join(run, "state.pt"), weights_only=False)
    name = st["target"]["strategy"]
    strategies = {**spec.leduc_strategies(), **spec.LEDUC_REPORTED}
    tb = Table("leduc", 3)
    fixed = tb.strategy(*strategies[name])
    nets = Nets(tb.dim, tb.width, spec.Config(**st["config"]))
    nets.load_state_dict(st["nets"])
    with torch.no_grad():
        probs = masked_log_probs(nets.policy(torch.from_numpy(tb.obs)),
                                 torch.from_numpy(tb.mask)).double().exp().numpy()
    rows = []
    for p in range(tb.players):
        prof = np.where(tb.mask, tb.mixed(probs, fixed, p), 0.0)
        own, cf, q = tb.game.walk(np.ascontiguousarray(prof, dtype="<f8").tobytes())
        own = np.frombuffer(own, "<f8")
        cf = np.frombuffer(cf, "<f8")
        q = np.frombuffer(q, "<f8").reshape(tb.n, tb.width)
        for i in np.flatnonzero(tb.owner == p):
            qi = np.where(tb.mask[i], q[i], 0.0)
            best = float(np.where(tb.mask[i], q[i], -np.inf).max())
            regret = best - float((probs[i] * qi).sum())
            given = (q[i] / cf[i]).round(4).tolist() if cf[i] > 0 else None
            rows.append({"regret": regret, "own_reach": float(own[i]), "cf_reach": float(cf[i]),
                         **describe(tb, i), "probs": probs[i].round(4).tolist(),
                         "values_given_set": given})
    by_round = {"first": sum(r["regret"] for r in rows if r["board"] is None),
                "second": sum(r["regret"] for r in rows if r["board"] is not None)}
    raises = collections.defaultdict(lambda: [0.0, 0.0, 0])
    for r in rows:
        if r["board"] is None or r["own_reach"] <= 0 or r["values_given_set"] is None:
            continue
        v = r["values_given_set"]
        key = (("pair" if r["card"] == r["board"] else "no pair") + ", "
               + ("raise better" if v[2] > v[1] else "check or call better"))
        w = r["own_reach"] * r["cf_reach"]
        a = raises[key]
        a[0] += w * r["probs"][2]
        a[1] += w
        a[2] += 1
    rows.sort(key=lambda r: -r["regret"])
    return {"run": os.path.basename(run.rstrip("/")), "strategy": name,
            "regret": by_round["first"] + by_round["second"], "regret_by_round": by_round,
            "second_round_raise": {k: {"sets": n, "p_raise": (num / den if den > 0 else None)}
                                   for k, (num, den, n) in sorted(raises.items())},
            "top": rows[:top]}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    out: List[dict] = []
    for run in a.runs:
        d = diagnose(run, a.top)
        out.append(d)
        rr = d["regret_by_round"]
        print(f"{d['run']}: immediate regret {d['regret']:.4f} (first round {rr['first']:.4f}, "
              f"second {rr['second']:.4f})")
        for k, v in d["second_round_raise"].items():
            p = "n/a" if v["p_raise"] is None else f"{v['p_raise']:.3f}"
            print(f"  second round, {k}: {v['sets']} sets, chance of raising {p}")
        for r in d["top"][:5]:
            print(f"  {r['regret']:.4f} seat {r['seat']} card {r['card']} board {r['board']} "
                  f"{r['betting']!r} probs {r['probs']} values {r['values_given_set']}")
    if a.json:
        with open(a.json, "w") as f:
            json.dump(out, f, indent=1)
            f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
