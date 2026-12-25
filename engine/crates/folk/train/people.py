"""From the fitted styles to people nobody is: a smooth distribution over styles, and the file the players use.

    python people.py FIT.pt DATA PEOPLE OUT.bin [--solid 0.25] [--least 50] [--told REPORT]

The mixture is fitted to every person's whole bell curve, not to its middle. No curve of it stands for
fewer than `--least` people. A style is solid if people like that are foretold to break even or better
before the house takes its part.
"""
import argparse
import math

import numpy as np
import torch

from hands import EDGES, Hands, SIZES
from model import Folk

INSIDE = 16


def mixture(mean, wide, weight, count, rounds=60, seed=0, least=50.0):
    """Bell curves over many people each: expectation and maximisation with every person a curve of their own.
    A curve that would stand for fewer than `least` people is dropped.

    A person's fitted curve is what their hands say times where the fit began (0, spread 1). That
    beginning is taken out first, or everybody would be pulled to the middle twice."""
    rng = np.random.default_rng(seed)
    n, d = mean.shape
    at = rng.choice(n, count, replace=False, p=weight / weight.sum())
    mid = mean[at].copy()
    cov = np.repeat((np.cov(mean.T, aweights=weight) + np.diag((np.exp(2 * wide) * weight[:, None]).sum(0) / weight.sum()))[None], count, 0)
    said = np.maximum(np.exp(-2 * wide) - 1.0, 1e-3)
    mean, noise = mean * np.exp(-2 * wide) / said, 1.0 / said
    part = np.full(count, 1.0 / count)
    score = -np.inf
    for step in range(rounds):
        logs = []
        for c in range(len(part)):
            s = cov[c][None] + np.einsum("ni,ij->nij", noise, np.eye(d))
            low = np.linalg.cholesky(s)
            y = np.linalg.solve(low, (mean - mid[c])[:, :, None])[:, :, 0]
            logs.append(math.log(part[c]) - 0.5 * (y ** 2).sum(1) - np.log(np.einsum("nii->ni", low)).sum(1))
        logs = np.stack(logs, 1)
        top = logs.max(1, keepdims=True)
        r = np.exp(logs - top)
        new = float((weight * (top[:, 0] + np.log(r.sum(1)))).sum() / weight.sum())
        r = r / r.sum(1, keepdims=True) * weight[:, None]
        have = r.sum(0)
        if have.min() < least and len(part) > 1:
            keep = np.arange(len(part)) != have.argmin()
            part, mid, cov = part[keep] / part[keep].sum(), mid[keep], cov[keep]
            score = -np.inf
            continue
        part = r.sum(0) / r.sum()
        for c in range(len(part)):
            s = cov[c][None] + np.einsum("ni,ij->nij", noise, np.eye(d))
            gain = np.einsum("ij,njk->nik", cov[c], np.linalg.inv(s))
            m = mid[c] + np.einsum("nij,nj->ni", gain, mean - mid[c])
            v = cov[c][None] - np.einsum("nij,jk->nik", gain, cov[c])
            w = r[:, c] / r[:, c].sum()
            mid[c] = (w[:, None] * m).sum(0)
            dif = m - mid[c]
            cov[c] = np.einsum("n,nij->ij", w, v) + np.einsum("n,ni,nj->ij", w, dif, dif) + 1e-4 * np.eye(d)
        if new - score < 1e-6 and step > 20:
            break
        score = new
    return part, mid, cov, score


def results(hands, rows, place, styles, ridge=2000.0):
    """What people of a style win a hand before the house takes its part: a smooth (quadratic) function of
    style, fitted to what everybody won. Returns the function."""
    def look(z):
        i, j = np.triu_indices(z.shape[1])
        return np.concatenate([np.ones((len(z), 1)), z, z[:, i] * z[:, j]], 1)
    n = np.bincount(place)
    won = np.bincount(place, weights=np.clip(hands.net[rows], -100, 100))
    x = look(styles)
    a = (x * n[:, None]).T @ x + ridge * np.diag(np.r_[0.0, np.ones(x.shape[1] - 1)])
    b = np.linalg.solve(a, x.T @ won)
    return lambda z: look(z) @ b


def main():
    p = argparse.ArgumentParser()
    p.add_argument("fit"), p.add_argument("data"), p.add_argument("people"), p.add_argument("out")
    p.add_argument("--solid", type=float, default=0.25), p.add_argument("--least", type=float, default=50.0)
    p.add_argument("--curves", type=int, default=6), p.add_argument("--weights", default="")
    a = p.parse_args()
    fit = torch.load(a.fit, weights_only=False)
    k = fit["args"]
    hands = Hands(a.data, a.people)
    rows = hands.rows_of(k["group"])
    people, place = np.unique(hands.person[rows], return_inverse=True)
    assert (people == fit["people"]).all()
    mean, wide = fit["mean"].numpy().astype(np.float64), fit["wide"].numpy().astype(np.float64)
    rng = np.random.default_rng(7)
    result = results(hands, rows, place, mean)
    # How far each person is solid: over draws of their own curve, not by their middle alone.
    draws = [mean + np.exp(wide) * rng.standard_normal(mean.shape) for _ in range(64)]
    solid = np.mean([result(z) >= 0 for z in draws], 0)
    natural = solid.mean()
    share = min(natural, a.solid)
    seats = np.bincount(place)
    print(f"solid: {natural:.3f} of the people by themselves ({(solid * seats).sum() / seats.sum():.3f} of the hands), {share:.3f} of the seats here")
    if a.weights:  # every real person's part of the seats, for `folk habits --weights` (never pushed)
        w = np.zeros(len(hands.group))
        w[people] = (1 - solid) / (1 - solid).sum() * (1 - share) + solid / solid.sum() * share
        np.savetxt(a.weights, w * len(people), fmt="%.6f")
    # Do unseen people of a solid style really win, and the others lose?
    groups = []
    for name, w in (("weak", 1 - solid), ("solid", solid)):
        best = max((mixture(mean, wide, w, c, seed=s, least=a.least) for c in (1, 2, 3, 4, 6) if c <= a.curves for s in range(1)), key=lambda m: m[3] - 0.5 * len(m[0]) * (1 + mean.shape[1] * (mean.shape[1] + 3) / 2) * math.log(w.sum()) / w.sum())
        print(name, "people", round(w.sum()), "bell curves", len(best[0]), "parts", best[0].round(2), "people behind the smallest", round(best[0].min() * w.sum()))
        groups.append(best)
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
            first = side.first.weight.numpy()
            if not net.moods:
                first = np.concatenate([first, np.zeros((first.shape[0], moods), dtype=np.float32)], 1)
            out += [first, side.first.bias.numpy(), side.who.weight.numpy()]
            for layer in (side.second, side.move, side.size):
                out += [layer.weight.numpy(), layer.bias.numpy()]
        out += [net.start_table().numpy(), net.kind_table().numpy(), used]
    for (part, mid, cov, _), s in zip(groups, (1 - share, share)):
        low = np.linalg.cholesky(cov)
        i, j = np.tril_indices(d)
        out += [np.array([s, len(part)], dtype=np.float32), part, mid, low[:, i, j]]
    with open(a.out, "wb") as f:
        f.write(b"FOLK 01\n")
        for x in out:
            f.write(np.ascontiguousarray(x).astype("<f4").tobytes())
    print("written", a.out)


if __name__ == "__main__":
    main()
