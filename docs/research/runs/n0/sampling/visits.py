"""Where a policy's self-play visits go on a toy game, and where its exploitability sits.

For a run's saved state (or a .npy table), every information set's visit rate under
self-play, nu(I) = own reach x counterfactual reach (visits an episode, from the exact walk),
grouped by nu: the number of sets, their share of the visits (the share of an on-policy
update), the share a set weight nu^-gamma would give them (gamma 0.5 and 1, floor 1e-4), and
their immediate counterfactual regret (the most the owner gains by changing play there alone,
weighted by how often the others lead there).

    python visits.py GAME RUN_FOLDER_OR_TABLE.npy ...
"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[os.pardir] * 5)))
import pokerscribe_engine as pe  # noqa: E402
from tools.n0.spec import GAMES  # noqa: E402

BINS = [0.0, 1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 2.0]


def table(path, game):
    if path.endswith(".npy"):
        return np.load(path).astype(np.float64)
    import torch
    from tools.n0 import train
    from tools.n0.spec import config_from_dict
    man = json.load(open(os.path.join(path, "manifest.json")))
    r = train.Run(man["game"], config_from_dict(man["config"]), man["seed"], man["length"], man["anchor"],
                  man["checkpoint_every"], 1.0, "/tmp/visits_scratch", log=lambda s: None)
    r.load(torch.load(os.path.join(path, "state.pt"), weights_only=True))
    return r.current_table().astype(np.float64), r.t / man["anchor"]


def main():
    gname, paths = sys.argv[1], sys.argv[2:]
    spec = GAMES[gname]
    g = pe.ToyGame(spec.game, spec.players)
    n, w = g.num_info_sets, g.num_actions
    _, _, _, masks = g.info_sets()
    mask = np.frombuffer(masks, np.uint8).reshape(n, w) == 1
    for path in paths:
        p, at = table(path, g)
        own, cf, v = g.walk(np.ascontiguousarray(p).tobytes())
        own, cf = np.frombuffer(own, "<f8"), np.frombuffer(cf, "<f8")
        v = np.frombuffer(v, "<f8").reshape(n, w)
        regret = np.maximum(np.where(mask, v, -np.inf).max(1) - (p * np.where(mask, v, 0)).sum(1), 0)
        nu = own * cf
        s = g.score(p.astype("<f4").tobytes())
        print(f"{path} at {at:.3f}A: exploitability {s['exploitability']:.4f}, visits an episode {nu.sum():.3f}")
        print("  nu bin            sets  visit share  w(0.5) share  w(1, floor 1e-4) share  regret")
        w5 = nu * np.maximum(nu, 1e-12) ** -0.5
        w1 = nu / np.maximum(nu, 1e-4)
        for lo, hi in zip(BINS[:-1], BINS[1:]):
            b = (nu >= lo) & (nu < hi)
            print(f"  [{lo:.0e}, {hi:.0e})  {b.sum():6d}  {nu[b].sum() / nu.sum():10.4f}  {w5[b].sum() / w5.sum():11.4f}"
                  f"  {w1[b].sum() / w1.sum():21.4f}  {regret[b].sum():7.4f}")


if __name__ == "__main__":
    main()
