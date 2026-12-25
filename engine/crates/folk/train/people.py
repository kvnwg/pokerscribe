"""From the fitted styles to people nobody is: a smooth distribution over styles, and the file the players use.

    python people.py FIT.pt DATA PEOPLE OUT.bin [--solid 0.25] [--least 100] [--stretch 1.2]

The mixture is fitted to draws from every person's whole bell curve, not to its middle. No curve of it stands for
fewer than `--least` people. A style is solid if people like that are foretold to break even or better
before the house takes its part.

Who isn't well known is fitted closer to the middle than they are. `--stretch` moves everybody away from it, as
much as makes the spread between people real (`folk habits`, tuning people).
"""
import argparse
import math

import numpy as np
import torch

from hands import EDGES, Hands, SIZES
from model import Folk

INSIDE = 16


def logs_of(x, curves):
    """The log chance of every row of `x` under every curve, all but a constant."""
    out = []
    for part, mid, cov in zip(*curves):
        low = np.linalg.cholesky(cov)
        y = np.linalg.solve(low, (x - mid).T)
        out.append(math.log(part + 1e-300) - 0.5 * (y ** 2).sum(0) - np.log(np.diag(low)).sum())
    return np.stack(out, 1)


def mixture(x, count, rounds=60, seed=0):
    """`count` bell curves: expectation and maximisation on `x`, some draws from everybody's own curve, so that
    who isn't well known counts with all they may be. The network was fitted so that all these curves together
    make up the common beginning (0, spread 1). So nothing has to be taken out or put in here."""
    part, cov = np.full(count, 1.0 / count), np.repeat(np.cov(x.T)[None], count, 0)
    mid = x[np.random.default_rng(seed).choice(len(x), count, replace=False)] * (count > 1)
    for _ in range(rounds if count > 1 else 1):
        logs = logs_of(x, (part, mid, cov))
        r = np.exp(logs - logs.max(1, keepdims=True))
        r /= r.sum(1, keepdims=True)
        have = r.sum(0)
        part, mid = have / have.sum(), (r.T @ x) / have[:, None]
        cov = np.stack([(r[:, c, None] * (x - mid[c])).T @ (x - mid[c]) / have[c] + 1e-4 * np.eye(x.shape[1]) for c in range(count)])
    return part, mid, cov


def population(mean, wide, most, least, told=print, draws=8):
    """The smooth distribution: as many curves as foretell best the styles of people left out (five parts), none
    with fewer than `least` people behind it."""
    rng = np.random.default_rng(3)
    x = np.stack([mean + np.exp(wide) * rng.standard_normal(mean.shape) for _ in range(draws)], 1)
    n, d = mean.shape
    fold, best = rng.permutation(n) % 5, None
    for count in range(1, most + 1):
        score = np.zeros(n)
        for k in range(5):
            logs = logs_of(x[fold == k].reshape(-1, d), mixture(x[fold != k].reshape(-1, d), count))
            top = logs.max(1)
            score[fold == k] = (top + np.log(np.exp(logs - top[:, None]).sum(1))).reshape(-1, draws).mean(1)
        curves = mixture(x.reshape(-1, d), count)
        behind = curves[0].min() * n
        told(f"bell curves {count}: {score.mean():.3f} nats for people left out, {behind:.0f} people behind the smallest")
        if behind >= least and (best is None or score.mean() > best[0]):
            best = score.mean(), curves
    return best[1]


def results(hands, rows, place, styles, told=print):
    """What people of a style win a hand before the house takes its part: a straight line through the styles.
    One person's result is mostly luck, so the line is pulled to flat, as much as foretells best what people
    win who were left out of it (ten parts, by person). Returns the constant and a weight for each number."""
    n = np.bincount(place).astype(np.float64)
    won = np.bincount(place, weights=np.clip(hands.net[rows], -100, 100))
    x = np.c_[np.ones(len(styles)), styles]

    def line(who, pull):
        a = (x[who] * n[who, None]).T @ x[who] + pull * np.diag(np.r_[0.0, np.ones(styles.shape[1])])
        return np.linalg.solve(a, x[who].T @ won[who])

    part = np.random.default_rng(1).permutation(len(n)) % 10
    tries = []
    for pull in 1e4 * 2.0 ** np.arange(11):
        out = np.zeros(len(n))
        for k in range(10):
            out[part == k] = x[part == k] @ line(part != k, pull)
        tries.append(((n * (won / n - out) ** 2).sum(), pull, out))
    _, pull, out = min(tries, key=lambda t: t[0])
    for name, who in (("solid", out >= 0), ("weak", out < 0)):
        mean = won[who].sum() / n[who].sum()
        error = np.sqrt(((won[who] - mean * n[who]) ** 2).sum()) / n[who].sum()
        told(f"left out and foretold {name}: {who.sum()} people, they won {100 * mean:+.1f} ± {100 * error:.1f} big blinds a hundred hands")
    b = line(np.ones(len(n), dtype=bool), pull)
    return b


def main():
    p = argparse.ArgumentParser()
    p.add_argument("fit"), p.add_argument("data"), p.add_argument("people"), p.add_argument("out")
    p.add_argument("--solid", type=float, default=0.25), p.add_argument("--least", type=float, default=100.0)
    p.add_argument("--curves", type=int, default=3), p.add_argument("--weights", default="")
    p.add_argument("--stretch", type=float, default=1.2)
    a = p.parse_args()
    fit = torch.load(a.fit, weights_only=False)
    k = fit["args"]
    hands = Hands(a.data, a.people)
    rows = hands.rows_of(k["group"])
    people, place = np.unique(hands.person[rows], return_inverse=True)
    assert (people == fit["people"]).all()
    mean, wide = fit["mean"].numpy().astype(np.float64), fit["wide"].numpy().astype(np.float64)
    rng = np.random.default_rng(7)
    wins = results(hands, rows, place, mean)
    # How far each person is solid: over draws of their own curve, not by their middle alone.
    draws = [mean + np.exp(wide) * rng.standard_normal(mean.shape) for _ in range(64)]
    solid = np.mean([wins[0] + z @ wins[1:] >= 0 for z in draws], 0)
    part, mid, cov = population(mean, wide, a.curves, a.least)
    middle = part @ mid / part.sum()
    mid, cov = middle + a.stretch * (mid - middle), a.stretch ** 2 * cov
    low = np.linalg.cholesky(cov)
    at = rng.choice(len(part), 200_000, p=part / part.sum())
    drawn = mid[at] + np.einsum("nij,nj->ni", low[at], rng.standard_normal((len(at), mean.shape[1])))
    natural = float((wins[0] + drawn @ wins[1:] >= 0).mean())
    share = min(natural, a.solid)
    keep = share * (1 - natural) / (natural * (1 - share))
    seats = np.bincount(place)
    print(f"solid: {solid.mean():.3f} of the people ({(solid * seats).sum() / seats.sum():.3f} of the hands), {natural:.3f} of the invented ones, {share:.3f} of the seats here")
    if a.weights:  # every real person's part of the seats, for `folk habits --weights` (never pushed)
        w = np.zeros(len(hands.group))
        real = min(solid.mean(), a.solid)
        w[people] = (1 - solid) / (1 - solid).sum() * (1 - real) + solid / solid.sum() * real
        np.savetxt(a.weights, w * len(people), fmt="%.6f")
    # The sizes people used, by kind.
    used = np.zeros((4, SIZES, INSIDE), dtype=np.float32)
    mine = np.zeros(len(hands.person), dtype=bool)
    mine[rows] = True
    for side in range(2):
        u = hands.u
        owner = np.repeat(np.arange(len(u)), u[:, 5 + 2 * side] - u[:, 4 + 2 * side])
        ok = mine[owner] & (hands.acts[side][:, 2] == 2)
        for q in (2 * side, 2 * side + 1):
            for b in range(SIZES):
                x = hands.size[side][ok & (hands.acts[side][:, 3] == q) & (hands.bin[side] == b)]
                x = x if len(x) else np.array([np.r_[EDGES[q], EDGES[q][-1] * 1.3][b]])
                used[q, b] = np.quantile(x, (np.arange(INSIDE) + 0.5) / INSIDE, method="nearest")
    net = Folk(hands.shape["BEFORE"], hands.shape["AFTER"], k["style"], k["wide"], k["traits"], bool(k["moods"]))
    net.load_state_dict(fit["net"])
    d, moods = k["style"], 6
    out = [np.array([hands.shape["BEFORE"], hands.shape["AFTER"], moods, SIZES, INSIDE, d, k["wide"], k["traits"]], dtype=np.float32)]
    with torch.no_grad():
        for side in net.sides:
            first = np.concatenate([side.first.weight.numpy(), side.mood.numpy().T * float(net.moods)], 1)
            out += [first, side.first.bias.numpy(), side.who.weight.numpy()]
            for layer in (side.second, side.move, side.size):
                out += [layer.weight.numpy(), layer.bias.numpy()]
        out += [net.start_table().numpy(), net.kind_table().numpy(), used]
    i, j = np.tril_indices(d)
    out += [np.array([len(part)], dtype=np.float32), part, mid, low[:, i, j], wins, np.array([keep, share])]
    with open(a.out, "wb") as f:
        f.write(b"FOLK 02\n")
        for x in out:
            f.write(np.ascontiguousarray(x).astype("<f4").tobytes())
    print("written", a.out)


if __name__ == "__main__":
    main()
