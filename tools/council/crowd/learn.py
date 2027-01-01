#!/usr/bin/env python3
"""Learns a crowd's table (engine/crates/council/src/crowd.rs) from what our chair saw on some earlier evenings (the rows of engine/crates/council/examples/lesson.rs).

    python3 tools/council/crowd/learn.py ROWS OUT [EVENINGS]

Each EVENINGS evenings of ROWS (10 if nothing is said), in their order, make one line of OUT: 6 times 37 numbers and the two biggest bets, as `crowd=FILE` reads them.

Six questions, three after the flop and the same three before it: does somebody stay in against a bet, does he raise it if he stays, does he bet when nobody has. Each is a logistic
sum on top of what the blank average of the council's four kinds says of that kind of hand. The hidden hand is averaged over the average's own range (EM); a hand that was turned up
counts as itself. A ridge pulls every number back to "the average is right", and how hard it pulls is chosen for each question by foretelling a fifth of the people from the others;
if nothing foretells them better than the average, the question stays empty. No correction is stretched beyond the biggest bet that was answered SEEN times.

Why this form, and what it was worth: docs/research/runs/council/crowd/README.md. The rows hold sums over all hands of a kind, and a table sums over all people of its evenings."""
import os
import sys

for threads in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(threads, "1")
import numpy as np  # noqa: E402

KINDS, FOUR, EACH = 25, 4, 327
WORDS, OWN = 37, 33
RIDGES = (.1, .2, .35, .6, 1.)
SEEN = 60
# Nothing, a weak pair, top pair (each without a draw, with a gutshot, with a strong draw), two pair or trips, a straight or better: KIND_OF of crowd.rs.
KIND_OF = np.array([0, 1, 2, 0, 1, 2, 0, 1, 2, 3, 4, 5, 3, 4, 5, 6, 7, 8, 6, 7, 8, 9, 9, 10, 10])


def soft(x):
    return 1 / (1 + np.exp(-np.clip(x, -30, 30)))


def odds(p):
    p = np.clip(p, .005, .995)
    return np.log(p / (1 - p))


def of_those(fold, raises):
    """how often somebody raises if he doesn't fold"""
    return np.clip(raises / np.maximum(1 - fold, 1e-6), 0, 1)


class Rows:
    """One row a decision of somebody else: `council::crowd::Lesson::EACH` numbers."""

    def __init__(self, x):
        x = np.asarray(x, dtype=float)
        self.evening, self.who, self.did = x[:, 0], x[:, 2].astype(int), x[:, 3].astype(int)
        cells = x[:, 27:].reshape(-1, KINDS, 4 + 2 * FOUR)
        self.spot, kind = x[:, 16:27].copy(), x[:, 4].astype(int)
        self.weight, self.place, self.fold, self.raises = (cells[..., i].copy() for i in range(4))
        self.by_kind = cells[..., 4:].reshape(-1, KINDS, FOUR, 2).copy()
        # A hand that was turned up is the only one of its row.
        up = np.flatnonzero(kind >= 0)
        self.weight[up] = 0
        self.weight[up, kind[up]] = 1
        self.place[up, kind[up]], self.fold[up, kind[up]], self.raises[up, kind[up]] = x[up, 5], x[up, 6], x[up, 7]
        self.by_kind[up, kind[up]] = x[up, 8:16].reshape(-1, FOUR, 2)


def words(spot, z, kind, base):
    """The 33 numbers that a question's own 33 are multiplied by; the order of `Line::of` in crowd.rs."""
    street, bet, allin, _, live, bets, own, led = (spot[:, i] for i in range(8))
    dear = np.where(bet > 0, np.clip(np.log(np.clip(bet, .1, 12) / .6), -1.5, 2.5), 0)
    early = street == 0
    flop, turn, river = ((street == 1) | early) * 1., ((street == 2) | early & (bets >= 1)) * 1., (street == 3) * 1.
    many, again = (live >= 3) * 1., (bets >= 2) * 1.
    top = np.clip(.5 * np.log((1.02 + z) / (1.02 - z)), -1.5, 2.3)
    very = np.maximum(top - 1, 0)
    all_of_them = [flop, turn, river, dear, dear * flop, dear * river, many, again, own, led, allin, base * .5]
    all_of_them += [top, top * dear, top * turn, top * river, top * many, top * again, very, very * dear, dear * dear * .5, top * dear * dear * .3]
    return np.stack(all_of_them + [(KIND_OF[kind] == i) * ~early for i in range(11)], -1)


class Question:
    def __init__(self, rows, which):
        """which: 0 staying in, 1 raising, 2 betting when nobody has. `rows` are all of one half of the hand, before the flop or after it."""
        r, can = rows, rows.spot[:, 3] > 0
        weight = r.weight
        if which == 0:
            k, yes, base, by_kind = r.did < 3, r.did > 0, odds(1 - r.fold), odds(1 - r.by_kind[..., 0])
        elif which == 1:
            k, yes, base, by_kind = (r.did == 1) | (r.did == 2), r.did == 2, odds(of_those(r.fold, r.raises)), odds(of_those(r.by_kind[..., 0], r.by_kind[..., 1]))
            k, weight = k & can, weight * (1 - r.fold)
        else:
            k, yes, base, by_kind = (r.did >= 3) & can, r.did == 4, odds(r.raises), odds(r.by_kind[..., 1])
        weight = weight[k] / np.maximum(weight[k].sum(1, keepdims=True), 1e-300)
        # Only kinds of hand that count, one line each.
        self.row, c = np.nonzero(weight > 1e-3)
        self.n, self.fifth = len(weight), r.who[k] % 5
        self.weight, self.yes = weight[self.row, c].astype("f4"), yes[k][self.row].astype("f4")
        self.base = base[k][self.row, c].astype("f4")
        own = words(r.spot[k][self.row], r.place[k][self.row, c], c, base[k][self.row, c]).astype("f4")
        self.x = np.concatenate([own, .5 * (by_kind[k][self.row, c] - self.base[:, None])], 1).astype("f4")

    def of(self, keep):
        k = keep[self.row]
        row = self.row[k]
        first = np.flatnonzero(np.r_[True, row[1:] != row[:-1]]) if len(row) else np.zeros(0, int)
        return first, np.diff(np.r_[first, len(row)]), self.weight[k], self.yes[k], self.base[k], self.x[k]

    def fit(self, ridge, keep, rounds):
        first, each, weight, yes, base, x = self.of(keep)
        b, pull = np.zeros(WORDS), np.eye(WORDS) / ridge ** 2
        if not len(first):
            return b
        for _ in range(rounds):
            q = soft(base + x @ b.astype("f4"))
            p = .01 + .98 * q
            after = weight * np.where(yes > 0, p, 1 - p)
            after /= np.repeat(np.maximum(np.add.reduceat(after, first), 1e-30), each)
            h = after * q * (1 - q)
            move = np.linalg.solve(((x * h[:, None]).T @ x).astype(float) + pull, ((after * (yes - q)) @ x).astype(float) - pull @ b)
            b = b + move
            if np.abs(move).max() < .005:
                break
        return b

    def told(self, b, keep):
        """how well these numbers foretell the rows, as a logarithm"""
        first, _, weight, yes, base, x = self.of(keep)
        if not len(first):
            return 0.
        p = .01 + .98 * soft(base + x @ b.astype("f4"))
        return float(np.log(np.maximum(np.add.reduceat(weight * np.where(yes > 0, p, 1 - p), first), 1e-9)).sum())

    def chosen(self):
        if self.n < 30:
            return np.zeros(WORDS)
        def on_others(fit):
            return sum(self.told(fit(f), self.fifth == f) for f in range(5))
        none = on_others(lambda f: np.zeros(WORDS))
        told = [on_others(lambda f, ridge=ridge: self.fit(ridge, self.fifth != f, 6)) for ridge in RIDGES]
        best = int(np.argmax(told))
        return self.fit(RIDGES[best], np.full(self.n, True), 10) if told[best] > none else np.zeros(WORDS)


def table(x, seen=SEEN):
    """The numbers of one table, from the rows of some evenings."""
    out, caps = [], []
    for early in (False, True):
        r = Rows(x[(x[:, 16] == 0) == early])
        faced = r.did < 3
        bets = np.sort(r.spot[faced, 1])[::-1]
        caps.append(max(float(bets[min(seen, len(bets)) - 1]), .5) if len(bets) else 99.)
        r.spot[faced, 1] = np.minimum(r.spot[faced, 1], caps[-1])
        out += [Question(r, which).chosen() for which in range(3)]
    return np.concatenate(out + [caps])


def pools(x, evenings):
    """The rows of each so many evenings, in their order. What is left over at the end is left out."""
    all_of_them = np.unique(x[:, 0])
    for i in range(0, len(all_of_them) - evenings + 1, evenings):
        yield x[np.isin(x[:, 0], all_of_them[i:i + evenings])]


def main():
    rows, out = sys.argv[1:3]
    evenings = int(sys.argv[3]) if len(sys.argv) > 3 else 10
    x = np.fromfile(rows, dtype="<f4").reshape(-1, EACH)
    lines = [" ".join(f"{v:.5g}" for v in table(part)) for part in pools(x, evenings)]
    with open(out, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"{out}: {len(lines)} tables of {evenings} evenings each, {len(x)} decisions")


if __name__ == "__main__":
    main()
