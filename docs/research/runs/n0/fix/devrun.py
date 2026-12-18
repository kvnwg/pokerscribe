"""A development run of tools/n0/train.py that also saves the network's policy table (every
information set's action probabilities, float32) at each scored checkpoint, for the analysis of
PREREG Addendum 7's diagnosis. Training is train.py's, unchanged; only the extra file is
written. Development seeds only (n0-fix-development, 1,304,501 to 1,304,600).

    python docs/research/runs/n0/fix/devrun.py --tables DIR <train.py's arguments>
    python docs/research/runs/n0/fix/devrun.py --tables DIR --fork FROM/state.pt <arguments>

--hold-alpha-from T holds the entropy coefficient at its value at T decisions from T on, and
--hold-lr-from T the learning rate (development variations, not configurations of the arm).

--fork starts the run from another run's saved state (a development fork: the networks,
optimizer, generators, counters and averages of that run at its last save) under the
configuration given here, so a change can be tried from the same point. The copied state is
the --out folder's state.pt; the source run is untouched.
"""
import json
import os
import sys

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[os.pardir] * 5))
sys.path.insert(0, REPO)

from tools.n0 import train  # noqa: E402


def main() -> int:
    argv = sys.argv[1:]
    i = argv.index("--tables")
    tables = argv[i + 1]
    del argv[i:i + 2]
    os.makedirs(tables, exist_ok=True)

    def take(flag):
        if flag not in argv:
            return None
        j = argv.index(flag)
        v = int(argv[j + 1])
        del argv[j:j + 2]
        return v

    hold_alpha, hold_lr = take("--hold-alpha-from"), take("--hold-lr-from")
    if hold_alpha is not None:
        f = train.entropy_coef
        train.entropy_coef = lambda cfg, t, anchor: f(cfg, min(t, hold_alpha), anchor)
    if hold_lr is not None:
        f2 = train.learning_rate
        train.learning_rate = lambda cfg, t, anchor: f2(cfg, min(t, hold_lr), anchor)
    if "--fork" in argv:
        j = argv.index("--fork")
        source = argv[j + 1]
        del argv[j:j + 2]
        out = argv[argv.index("--out") + 1]
        os.makedirs(out, exist_ok=True)
        if not os.path.exists(os.path.join(out, "state.pt")):
            import shutil
            import torch
            st = torch.load(source, weights_only=True)
            shutil.copy(os.path.join(os.path.dirname(source), "metrics.jsonl"), os.path.join(out, "metrics.jsonl"))
            m = json.load(open(os.path.join(os.path.dirname(source), "manifest.json")))
            m["forked_from"] = {"state": source, "t": st["t"], "config": st["config"]}
            json.dump(m, open(os.path.join(out, "manifest.json"), "w"), indent=1)
            torch.save(st, os.path.join(out, "state.pt"))
        base_load = train.Run.load

        def load(self, st):
            st = dict(st)
            st["config"] = self.cfg.to_dict()
            st["seed"] = self.seed
            return base_load(self, st)

        train.Run.load = load
        train.Run.manifest_length = lambda self: self.length
    base = train.Run.score

    def score(self, k):
        row = base(self, k)
        np.save(os.path.join(tables, f"k{k:03d}.npy"), self.current_table().astype(np.float32))
        if self.avg.count:
            np.save(os.path.join(tables, f"k{k:03d}_linear.npy"), self.avg.policy("linear").astype(np.float32))
        return row

    train.Run.score = score
    return train.main(argv)


if __name__ == "__main__":
    sys.exit(main())
