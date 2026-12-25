"""Numbers files of train_on, strategy files and what can be said about the missing regrets."""
import json, struct, sys
import numpy as np

class Shape:
    """One entry a situation (decision point x card group) and a slot an action, in the layout's order."""
    def __init__(self, path):
        rows = np.loadtxt(path, delimiter=",", dtype=np.int64)
        street, actions, groups = rows.T
        self.street, self.actions, self.point = np.repeat(street, groups), np.repeat(actions, groups), np.repeat(np.arange(len(rows)), groups)
        self.first = np.concatenate([[0], np.cumsum(self.actions)[:-1]]); self.n = len(self.actions); self.slots = int(self.actions.sum())
        self.of = np.repeat(np.arange(self.n), self.actions)
    def total(self, x): return np.add.reduceat(x, self.first)
    def most(self, x): return np.maximum.reduceat(x, self.first)
    def each(self, x): return x[self.of]

def load(path, sh):
    x = np.fromfile(path, dtype="<f4").astype(np.float64); assert len(x) == 2 * sh.slots, (len(x), sh.slots)
    return x[:sh.slots], x[sh.slots:]

def save(path, regrets, sums): np.concatenate([regrets, sums]).astype("<f4").tofile(path)

def play(path, sh):
    """X's chances, and which situations have nothing stored."""
    b = open(path, "rb").read(); h = struct.unpack("<I", b[12:16])[0]
    q = np.frombuffer(b[16 + h: 16 + h + 2 * sh.slots], dtype="<u2").astype(np.float64); t = sh.total(q); hole = t == 0
    return np.where(sh.each(hole), 1 / sh.each(sh.actions), q / np.maximum(sh.each(t), 1)), hole
