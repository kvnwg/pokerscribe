"""What `folk read` wrote, as arrays: rows (a person in a hand), decisions, and the hands they may have held."""
import json
import os

import numpy as np

STARTS, MADE, DRAWS = 169, 29, 7
KINDS = MADE * DRAWS
SIZES = 8  # kinds of size for each of the four kinds of bet
EDGES = np.array([
    [2.05, 2.7, 3.2, 3.75, 4.25, 5.5, 9.0],
    [1.9, 2.3, 2.8, 3.2, 3.6, 4.3, 6.5],
    [0.2, 0.36, 0.47, 0.56, 0.75, 0.92, 1.1],
    [2.05, 2.4, 2.8, 3.3, 4.0, 5.5, 9.0],
], dtype=np.float32)
MOODS = 6


def groups(people: str) -> np.ndarray:
    """0 tuning, 1 sealed, 2 unseen, by the hash of the name."""
    with open(people, encoding="ascii") as f:
        first = np.array([int(line[:8], 16) for line in f])
    return np.array([0, 0, 1, 1, 2])[first % 5]


def moods(past: np.ndarray) -> np.ndarray:
    """Numbers for the network from `Past::numbers` (src/read.rs); the player does the same."""
    n, total, _, _, _, worst, best, folds = past.T
    return np.stack([
        np.clip(-worst / 50, 0, 2), np.clip(best / 50, 0, 2), np.clip(-total / 100, 0, 2),
        np.clip(total / 100, 0, 2), np.minimum(n, 150) / 150, np.minimum(folds, 20) / 20,
    ], axis=1).astype(np.float32)


class Hands:
    def __init__(self, folder: str, people: str):
        def load(name, kind, width):
            return np.memmap(os.path.join(folder, name), dtype=kind, mode="r").reshape(-1, width)
        with open(os.path.join(folder, "shape.json"), encoding="ascii") as f:
            self.shape = json.load(f)
        self.u = np.array(load("rows.u32", np.uint32, 10)).astype(np.int64)
        self.f = np.array(load("rows.f32", np.float32, 10))
        self.person, self.time, self.seat, self.seen = self.u[:, 0], self.u[:, 1], self.u[:, 2], self.u[:, 3]
        self.net, self.all_in, self.past = self.f[:, 0], self.f[:, 1], self.f[:, 2:]
        self.moods = moods(self.past)
        self.spots = [np.array(load("before.f32", np.float32, self.shape["BEFORE"])), np.array(load("after.f32", np.float32, self.shape["AFTER"]))]
        self.acts = [np.array(load("before.u8", np.uint8, 4)), np.array(load("after.u8", np.uint8, 4))]
        self.size = [np.array(load(n, np.float32, 1))[:, 0] for n in ("before.size", "after.size")]
        self.bin = [(s[:, None] > EDGES[a[:, 3]]).sum(1).astype(np.int64) for s, a in zip(self.size, self.acts)]
        self.may = load("may.u8", np.uint8, 4)
        self.ways = load("may.u32", np.uint32, 1)[:, 0]
        self.group = groups(people)
        self.short = self.short_stackers(folder)

    def short_stackers(self, folder: str) -> np.ndarray:
        """People who were all in for less than 40 big blinds at least four times, and in three of five all-ins."""
        u = np.memmap(os.path.join(folder, "all.u32"), dtype=np.uint32, mode="r").reshape(-1, 5)
        x = np.memmap(os.path.join(folder, "all.f32"), dtype=np.float32, mode="r").reshape(-1, 10)[:, 1]
        p, n = np.array(u[:, 0]), len(self.group)
        low, any_ = np.bincount(p[(x > 0) & (x < 40)], minlength=n), np.bincount(p[x > 0], minlength=n)
        return (low >= 4) & (low >= 0.6 * any_)

    def rows_of(self, group: int) -> np.ndarray:
        """The rows of a group's people, short stackers left out, in order of person and time."""
        at = np.flatnonzero((self.group[self.person] == group) & ~self.short[self.person])
        return at[np.lexsort((self.time[at], self.person[at]))]


def spread(start: np.ndarray, end: np.ndarray):
    """All the places of some ranges one after the other, and which range each belongs to."""
    n = end - start
    which = np.repeat(np.arange(len(n)), n)
    first = np.repeat(np.cumsum(n) - n, n)
    return np.arange(n.sum()) - first + np.repeat(start, n), which


def nth(person: np.ndarray) -> np.ndarray:
    """Which of the person's rows each is (rows sorted by person)."""
    first = np.r_[True, person[1:] != person[:-1]]
    at = np.arange(len(person))
    return at - np.maximum.accumulate(np.where(first, at, 0))
