"""The training arrays ``search netdata`` and ``search netvalues`` write, and the error measure
the reports and O1 use.

A set ``NAME`` in a folder is four ``.npy`` files, one row per state: ``NAME-x`` (float32, the
2,705 inputs in the network's standard naming of the suits), ``NAME-y`` (float32, the 2,652
values), ``NAME-m`` (uint8, 1 where a value is a label) and ``NAME-meta`` (int64, the columns
of :data:`META`). They are opened with ``mmap_mode="r"``: a set larger than memory is read as
it is used.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .netfile import INPUTS, NUM_COMBOS, OUTPUTS

#: ``search::netdata::META``.
META = ["index", "set", "source", "turn", "iterations", "exploitability_ppm", "origin", "key"]
MASK64 = (1 << 64) - 1


@dataclass
class Rows:
    name: str
    x: np.ndarray
    y: np.ndarray
    m: np.ndarray
    meta: np.ndarray

    def __len__(self) -> int:
        return self.x.shape[0]

    def col(self, name: str) -> np.ndarray:
        return self.meta[:, META.index(name)]

    def take(self, idx: np.ndarray) -> "Rows":
        return Rows(self.name, self.x[idx], self.y[idx], self.m[idx], self.meta[idx])


def load(folder: Path | str, name: str) -> Rows:
    folder = Path(folder)
    arrays = [np.load(folder / f"{name}-{s}.npy", mmap_mode="r") for s in ("x", "y", "m", "meta")]
    x, y, m, meta = arrays
    n = x.shape[0]
    want = {"x": (n, INPUTS), "y": (n, OUTPUTS), "m": (n, OUTPUTS), "meta": (n, len(META))}
    for s, a in zip(("x", "y", "m", "meta"), arrays):
        if a.shape != want[s]:
            raise ValueError(f"{folder / f'{name}-{s}.npy'}: shape {a.shape}, expected {want[s]}")
    if x.dtype != np.float32 or y.dtype != np.float32 or m.dtype != np.uint8 or meta.dtype != np.int64:
        raise ValueError(f"{folder}/{name}: unexpected types {x.dtype} {y.dtype} {m.dtype} {meta.dtype}")
    return Rows(name, x, y, m, meta)


def splitmix64(z: np.ndarray) -> np.ndarray:
    """SplitMix64 (the engine's ``mix``) on unsigned 64-bit integers."""
    z = z.astype(np.uint64)
    with np.errstate(over="ignore"):
        z = z + np.uint64(0x9E3779B97F4A7C15)
        z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
        z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
        return z ^ (z >> np.uint64(31))


def validation_rows(rows: Rows, share: int = 10) -> np.ndarray:
    """Whether each row is in the validation part: one state in ``share`` by a hash of its key
    (``mix(key) % share == 0``), so the split needs no seed and a state is on the same side in
    every run and every subset."""
    keys = np.ascontiguousarray(rows.col("key")).view(np.uint64)  # the i64 holds the u64's bits
    return (splitmix64(keys) % np.uint64(share)) == 0


def weighted_error(x: np.ndarray, pred: np.ndarray, y: np.ndarray, m: np.ndarray) -> np.ndarray:
    """Each row's error, as ``search::netdata::weighted_error``: for each player the mean
    squared error over the labelled combos weighted by the player's range there (the input's,
    normalized over them), and half the sum over the two players (a player with no labelled
    weight adds 0)."""
    out = np.zeros(x.shape[0])
    for q in range(2):
        sl = slice(q * NUM_COMBOS, (q + 1) * NUM_COMBOS)
        w = np.asarray(x[:, sl], dtype=np.float64) * (np.asarray(m[:, sl]) == 1)
        d = np.asarray(pred[:, sl], dtype=np.float64) - np.asarray(y[:, sl], dtype=np.float64)
        s = (w * d * d).sum(axis=1)
        tot = w.sum(axis=1)
        out += np.where(tot > 0, s / np.where(tot > 0, tot, 1.0), 0.0) / 2
    return out


def label_noise(test: Rows, noise: Rows) -> dict:
    """The label noise: each test example solved again to a tighter target (``noise``) against
    its first solve, by :func:`weighted_error` (the first solve as the prediction), on the
    combos both label."""
    where = {int(i): k for k, i in enumerate(test.col("index"))}
    pairs = [(where[int(i)], k) for k, i in enumerate(noise.col("index")) if int(i) in where]
    if not pairs:
        return {"examples": 0}
    a = np.array([p[0] for p in pairs])
    b = np.array([p[1] for p in pairs])
    m = np.asarray(test.m[a]) & np.asarray(noise.m[b])
    err = weighted_error(np.asarray(test.x[a]), np.asarray(test.y[a]), np.asarray(noise.y[b]), m)
    return {"examples": len(pairs), "mean": float(err.mean()), "max": float(err.max())}
