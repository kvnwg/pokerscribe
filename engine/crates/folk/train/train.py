"""Fits the network and a style for every person of a group.

    python train.py DATA PEOPLE GROUP OUT [--style 32] [--rounds 20] [--moods 1] [--hold 1]

Moods are fitted last, on top of a finished network and finished styles, so that what they add can be seen.
"""
import argparse
import math
import time

import numpy as np
import torch

from hands import Hands, nth
from model import Batches, Folk, row_logs

BIT = math.log(2)


def spread_of(person: np.ndarray, x: np.ndarray):
    """The mean over rows and its standard error by person."""
    _, at = np.unique(person, return_inverse=True)
    n, s = np.bincount(at), np.bincount(at, weights=x)
    mean = s.sum() / n.sum()
    return mean, math.sqrt(((s - mean * n) ** 2).sum()) / n.sum()


def bits(net, batches, rows, z_of, sizes=False, size=8192, after=True):
    """Bits needed for every row, with the style `z_of(rows)` or the mean chance over several."""
    out = []
    with torch.no_grad():
        for i in range(0, len(rows), size):
            part = rows[i:i + size]
            b = batches.of(part)
            zs = z_of(part)
            v = torch.stack([row_logs(net, b, z, sizes, after) for z in zs])
            out.append((torch.logsumexp(v, 0) - math.log(len(zs))).numpy())
    return -np.concatenate(out) / BIT


class Styles(torch.nn.Module):
    """A bell curve over styles for each person."""

    def __init__(self, people: int, style: int):
        super().__init__()
        self.mean = torch.nn.Parameter(torch.zeros(people, style))
        self.wide = torch.nn.Parameter(torch.full((people, style), -0.7))

    def draw(self, who, noise=True):
        m = self.mean[who]
        return m + torch.exp(self.wide[who]) * torch.randn_like(m) if noise else m

    def cost(self):
        """How far each person's curve is from everybody's (the usual distance, in nats)."""
        return (0.5 * (torch.exp(2 * self.wide) + self.mean ** 2 - 1) - self.wide).sum(1)


def fit(net, styles, batches, rows, who, rounds, size, rate, only="", told=print, seed=1, slow=0.0, decay=0.0):
    """`who[i]` is the place in `styles` of the person of row i. The styles' cost comes in slowly over the
    first part `slow` of the rounds, so that the network finds a use for all of them first. `decay` pulls the
    network's weights to 0, but not what a style does: that would pull people together. `only`: "styles" or
    "moods" fits nothing else."""
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)
    count = np.bincount(who[rows], minlength=len(styles.mean)).clip(1)
    share = torch.from_numpy(1.0 / count).float()
    named = dict(net.named_parameters())
    mood = [n for n in named if n.endswith(".mood")]
    free = [n for n in named if n.endswith(".bias") or n.endswith("who.weight")]
    groups = []
    if only != "moods" and styles.mean.shape[1]:
        groups.append({"params": list(styles.parameters()), "lr": 0.03, "weight_decay": 0.0})
    if only == "moods":
        groups.append({"params": [named[n] for n in mood], "lr": rate, "weight_decay": decay})
    if not only:
        groups.append({"params": [named[n] for n in free], "lr": rate, "weight_decay": 0.0})
        groups.append({"params": [p for n, p in named.items() if n not in free + mood], "lr": rate, "weight_decay": decay})
    learnt = {id(p) for g in groups for p in g["params"]}
    for p in (*net.parameters(), *styles.parameters()):
        p.requires_grad_(id(p) in learnt)
    opt = torch.optim.AdamW(groups, betas=(0.9, 0.99))
    steps = rounds * math.ceil(len(rows) / size)
    plan = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1.0, (s + 1) / 50) * (0.02 + 0.98 * 0.5 * (1 + math.cos(math.pi * min(1, s / steps)))))
    for round_ in range(rounds):
        order, began, total = rng.permutation(rows), time.time(), 0.0
        for i in range(0, len(order), size):
            part = order[i:i + size]
            at = torch.from_numpy(who[part])
            b = batches.of(part)
            v = row_logs(net, b, styles.draw(at))
            now = round_ + i / len(order)
            cost = min(1.0, 0.05 + now / (slow * rounds)) if slow else 1.0
            loss = -v.sum() + cost * (styles.cost()[at] * share[at]).sum()
            loss = loss / len(part)
            if not only:
                loss = loss + 3e-5 * net.lean() / 24
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            plan.step()
            total += float(loss.detach()) * len(part)
        told(f"round {round_ + 1}: {total / len(order) / BIT:.4f} bits with sizes and styles' cost, {time.time() - began:.0f} s", flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("data"), p.add_argument("people"), p.add_argument("group", type=int), p.add_argument("out")
    p.add_argument("--style", type=int, default=32), p.add_argument("--rounds", type=int, default=20)
    p.add_argument("--moods", type=int, default=1), p.add_argument("--hold", type=int, default=1)
    p.add_argument("--wide", type=int, default=128), p.add_argument("--traits", type=int, default=24)
    p.add_argument("--batch", type=int, default=4096), p.add_argument("--threads", type=int, default=4)
    p.add_argument("--people-most", type=int, default=0), p.add_argument("--seed", type=int, default=1)
    p.add_argument("--slow", type=float, default=0.4), p.add_argument("--decay", type=float, default=1.0)
    a = p.parse_args()
    torch.set_num_threads(a.threads)
    hands = Hands(a.data, a.people)
    rows = hands.rows_of(a.group)
    if a.people_most:
        rows = rows[np.isin(hands.person[rows], np.unique(hands.person[rows])[:a.people_most])]
    people, place = np.unique(hands.person[rows], return_inverse=True)
    who = np.zeros(len(hands.person), dtype=np.int64)
    who[rows] = place
    held = (nth(hands.person[rows]) // 20 + place) % 5 == 4 if a.hold else np.zeros(len(rows), dtype=bool)
    print(f"{len(people)} people, {len(rows)} rows, {held.sum()} held back")
    torch.manual_seed(a.seed)
    net = Folk(hands.shape["BEFORE"], hands.shape["AFTER"], a.style, a.wide, a.traits)
    print("numbers in the network", sum(p.numel() for p in net.parameters()))
    styles, batches = Styles(len(people), a.style), Batches(hands)
    fit(net, styles, batches, rows[~held], who, a.rounds, a.batch, 3e-3, seed=a.seed, slow=a.slow, decay=a.decay)

    def look(sizes):
        torch.manual_seed(5)
        return bits(net, batches, rows[held], lambda r: [styles.draw(torch.from_numpy(who[r])) for _ in range(8 if a.style else 1)], sizes)

    pp = hands.person[rows[held]]
    if a.hold:
        plain = look(False)
        print("held back: %.4f bits a hand (error by person %.4f)" % spread_of(pp, plain))
        print("with the sizes: %.4f (%.4f)" % spread_of(pp, look(True)))
        np.save(a.out + ".held.npy", plain)
    if a.moods:
        net.moods = True
        fit(net, styles, batches, rows[~held], who, 4, a.batch, 3e-3, only="moods", seed=a.seed, decay=a.decay)
        if a.hold:
            print("held back, with moods: %.4f; less than without: %+.5f ± %.5f" % (look(False).mean(), *spread_of(pp, plain - look(False))))
    torch.save({"net": net.state_dict(), "args": vars(a), "people": people, "mean": styles.mean.data, "wide": styles.wide.data}, a.out)


if __name__ == "__main__":
    main()
