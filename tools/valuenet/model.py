"""The network in PyTorch: the engine's forward pass (``valuenet::Net::forward``), layer for
layer, so a trained model exports to the engine's file and plays as it trained."""
from __future__ import annotations

import numpy as np
import torch
from torch import nn

from .netfile import INPUTS, OUTPUTS, NetFile


class ValueNet(nn.Module):
    """Linear layers with ReLU between them, then DeepStack's zero-sum layer: half of
    ``sum r0 v0 + sum r1 v1`` (``r`` the input's ranges) taken off every output, so the two
    players' range-weighted values add up to 0."""

    def __init__(self, hidden: list[int]):
        super().__init__()
        self.hidden = list(hidden)
        d = [INPUTS, *hidden, OUTPUTS]
        self.layers = nn.ModuleList(nn.Linear(a, b) for a, b in zip(d, d[1:]))

    def raw(self, x: torch.Tensor) -> torch.Tensor:
        h = x
        last = len(self.layers) - 1
        for i, layer in enumerate(self.layers):
            h = layer(h)
            if i < last:
                h = torch.relu(h)
        return h

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        h = self.raw(x)
        e = (x[:, :OUTPUTS] * h).sum(dim=1, keepdim=True)
        return h - e / 2

    def to_file(self, kind: str, data_sha256: str = "", note: str = "") -> NetFile:
        layers = [(l.weight.detach().cpu().numpy().astype(np.float32),
                   l.bias.detach().cpu().numpy().astype(np.float32)) for l in self.layers]
        return NetFile(kind, self.hidden, layers, data_sha256, note)

    @classmethod
    def from_file(cls, net: NetFile) -> "ValueNet":
        model = cls(net.hidden)
        with torch.no_grad():
            for layer, (w, b) in zip(model.layers, net.layers):
                layer.weight.copy_(torch.from_numpy(np.array(w)))
                layer.bias.copy_(torch.from_numpy(np.array(b)))
        return model


def predict(model: nn.Module, x: np.ndarray, batch: int = 4096) -> np.ndarray:
    """The model's outputs on rows ``x`` (float32), in batches, without gradients."""
    model.eval()
    out = np.empty((x.shape[0], OUTPUTS), dtype=np.float32)
    with torch.no_grad():
        for i in range(0, x.shape[0], batch):
            xb = torch.from_numpy(np.array(x[i:i + batch], dtype=np.float32))  # a writable copy
            out[i:i + batch] = model(xb).numpy()
    return out
