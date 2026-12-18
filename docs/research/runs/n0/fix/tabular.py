"""The ablation of PREREG Addendum 7's diagnosis: tools/n0/train.py's run with the policy
network replaced by a table of logits (one row per information set), everything else
unchanged (the sampled self-play rollouts, the MMD objective with its schedules, the value
network, the advantage normalization, the optimizer, the averages and the exact scoring).
With --optimizer adam the table is trained by Adam with the run's learning rate, as the
network is; with --optimizer sgd by plain gradient steps of --sgd-lr times the run's learning
rate schedule's factor. Development seeds only.

    python docs/research/runs/n0/fix/tabular.py --optimizer adam --tables DIR <train.py's arguments>
"""
import os
import sys

import numpy as np
import torch
from torch import nn

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[os.pardir] * 5))
sys.path.insert(0, REPO)

from tools.n0 import train  # noqa: E402


class TablePolicy(nn.Module):
    """Logits by information set: the row is found from the observation tensor (every set has
    its own tensor, tested in tools/n0/tests), by two exact float64 keys of its 0/1 entries."""

    def __init__(self, tensors: torch.Tensor, width: int):
        super().__init__()
        self.logits = nn.Parameter(torch.zeros(tensors.shape[0], width))
        d = tensors.shape[1]
        half = (d + 1) // 2
        self.half = half
        self.w1 = torch.tensor([2.0 ** i for i in range(half)], dtype=torch.float64)
        self.w2 = torch.tensor([2.0 ** i for i in range(d - half)], dtype=torch.float64)
        k = self.keys(tensors)
        self.lookup = {tuple(r): i for i, r in enumerate(k.tolist())}
        assert len(self.lookup) == tensors.shape[0]

    def keys(self, obs: torch.Tensor) -> torch.Tensor:
        o = obs.double()
        return torch.stack([o[:, :self.half] @ self.w1, o[:, self.half:] @ self.w2], 1)

    def forward(self, obs: torch.Tensor) -> torch.Tensor:
        rows = torch.tensor([self.lookup[tuple(r)] for r in self.keys(obs).tolist()], dtype=torch.long)
        return self.logits[rows]


class _Group(dict):
    """A param group seen by train.py: setting its lr sets the value network's Adam to it and
    the table's SGD to it times the factor."""

    def __init__(self, pair):
        super().__init__(lr=pair.adam.param_groups[0]["lr"])
        self.pair = pair

    def __setitem__(self, key, value):
        super().__setitem__(key, value)
        if key == "lr":
            self.pair.adam.param_groups[0]["lr"] = value
            self.pair.sgd.param_groups[0]["lr"] = value * self.pair.factor


class Pair:
    """Adam for the value network, plain SGD for the policy table, as one optimizer."""

    def __init__(self, adam, sgd, factor):
        self.adam, self.sgd, self.factor = adam, sgd, factor
        self.param_groups = [_Group(self)]

    def zero_grad(self, set_to_none=True):
        self.adam.zero_grad(set_to_none=set_to_none)
        self.sgd.zero_grad(set_to_none=set_to_none)

    def step(self):
        self.adam.step()
        self.sgd.step()

    def state_dict(self):
        return {"adam": self.adam.state_dict(), "sgd": self.sgd.state_dict()}

    def load_state_dict(self, st):
        self.adam.load_state_dict(st["adam"])
        self.sgd.load_state_dict(st["sgd"])


def main() -> int:
    argv = sys.argv[1:]

    def take(flag, cast=str, default=None):
        if flag not in argv:
            return default
        j = argv.index(flag)
        v = cast(argv[j + 1])
        del argv[j:j + 2]
        return v

    opt = take("--optimizer", str, "adam")
    sgd_lr = take("--sgd-lr", float, 100.0)
    tables = take("--tables")
    base_init = train.Run.__init__

    def init(self, *a, **kw):
        base_init(self, *a, **kw)
        self.nets.policy = TablePolicy(self.is_obs, self.width)
        if opt == "adam":
            self.opt = torch.optim.Adam(self.nets.parameters(), lr=self.cfg.lr, eps=self.cfg.adam_eps)
        else:
            self.opt = Pair(torch.optim.Adam(self.nets.value.parameters(), lr=self.cfg.lr, eps=self.cfg.adam_eps),
                            torch.optim.SGD([self.nets.policy.logits], lr=self.cfg.lr * sgd_lr), sgd_lr)

    train.Run.__init__ = init
    if tables:
        os.makedirs(tables, exist_ok=True)
        base = train.Run.score

        def score(self, k):
            row = base(self, k)
            np.save(os.path.join(tables, f"k{k:03d}.npy"), self.current_table().astype(np.float32))
            return row
        train.Run.score = score
    return train.main(argv)


if __name__ == "__main__":
    sys.exit(main())
