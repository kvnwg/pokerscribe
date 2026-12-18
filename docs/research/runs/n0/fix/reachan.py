"""Per-reach comparison of policy tables against a reference (AQRE) table on Leduc 3p."""
import json, os, sys
import numpy as np
import os; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[os.pardir] * 5)))
import pokerscribe_engine as pe
from tools.n0.spec import GAMES

BINS = [0.0, 1e-4, 1e-3, 1e-2, 1e-1, 1.01]

def load_table(path, game):
    if path.endswith(".npy"):
        return np.load(path).astype(np.float64)
    # a run folder: rebuild the network from state.pt
    from tools.n0 import train
    from tools.n0.spec import config_from_dict
    man = json.load(open(os.path.join(path, "manifest.json")))
    cfg = config_from_dict(man["config"])
    r = train.Run(man["game"], cfg, man["seed"], man["length"], man["anchor"], man["checkpoint_every"], 1.0, path, log=lambda s: None)
    import torch; r.load(torch.load(os.path.join(path, "state.pt"), weights_only=True))
    return r.current_table().astype(np.float64)

def ent(p):
    return -(np.where(p > 0, p * np.log(np.where(p > 0, p, 1)), 0)).sum(1)

def main():
    gname = sys.argv[1]; ref = np.load(sys.argv[2]).astype(np.float64); paths = sys.argv[3:]
    spec = GAMES[gname]; g = pe.ToyGame(spec.game, spec.players)
    n, w = g.num_info_sets, g.num_actions
    _, players, _, masks = g.info_sets()
    mask = np.frombuffer(masks, np.uint8).reshape(n, w) == 1
    def norm(t):
        p = np.where(mask, t, 0.0); return p / p.sum(1, keepdims=True)
    ref = norm(ref)
    for path in paths:
        p = norm(load_table(path, g))
        own, cf, v = g.walk(np.ascontiguousarray(p, dtype="<f8").tobytes())
        own = np.frombuffer(own, "<f8"); cf = np.frombuffer(cf, "<f8"); v = np.frombuffer(v, "<f8").reshape(n, w)
        r = np.maximum(np.where(mask, v, -np.inf).max(1) - (p * v).sum(1), 0)
        s = g.score(p.astype("<f4").tobytes())
        e, er = ent(p), ent(ref)
        l1 = np.abs(p - ref).sum(1)
        print(f"{os.path.basename(path.rstrip('/'))}: exploitability {s['exploitability']:.4f}, mean entropy {e.mean():.3f} (reference {er.mean():.3f})")
        for name, x in (("cf reach", cf), ("own reach", own)):
            print(f"  by {name}:  bin  sets  regret  H(table)  H(ref)  L1(table, ref)")
            for lo, hi in zip(BINS[:-1], BINS[1:]):
                sel = (x >= lo) & (x < hi)
                if sel.sum() == 0: continue
                print(f"    [{lo:g},{hi:g}) {sel.sum():6d} {r[sel].sum():8.4f} {e[sel].mean():7.3f} {er[sel].mean():7.3f} {l1[sel].mean():7.3f}")

main()
