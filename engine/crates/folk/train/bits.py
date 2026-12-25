"""Bits needed to foretell the second half of the hands of people who are in no fit, from their first half.

    python bits.py DATA EXAM_DATA PEOPLE --folk FIT.pt[,FIT.pt] --types FILE.bin[,FILE.bin]

Counted as the exam's scorer counts: fold (or check), call or raise in every spot, the hand they held
averaged over all it can have been. Every model sees the same rows. Errors by person.
"""
import argparse
import math
import struct

import numpy as np
import torch

from hands import Hands, nth
from model import Batches, Folk
from train import BIT, Styles, bits, fit, spread_of

PRE, POST, KINDS, STARTS = 62, 57, 25, 169
ROWS = PRE * STARTS + POST * KINDS


def types_of(path: str):
    """The exam's file of types (`exam::people`): shares and chances of folding, calling and raising."""
    with open(path, "rb") as f:
        raw = f.read()
    assert raw[:8] == b"PEOPLE1\n"
    n, at = struct.unpack("<I", raw[8:12])[0], 12
    weight, chance = [], []
    for _ in range(n):
        weight.append(struct.unpack("<f", raw[at:at + 4])[0])
        c = np.frombuffer(raw, np.uint8, 2 * ROWS, at + 4).reshape(ROWS, 2) / 255.0
        chance.append(np.stack([np.maximum(1 - c.sum(1), 0), c[:, 0], c[:, 1]], 1))
        at += 4 + 2 * ROWS
    return np.array(weight, dtype=np.float64), torch.from_numpy(np.stack(chance)).float()


def type_logs(hands, chance, rows, size=16384):
    """The log chance of every row under every type: [rows, types]."""
    ways = torch.tensor([6.0 if a == b else 4.0 if a < b else 12.0 for a in range(13) for b in range(13)])
    pre = chance[:, :PRE * STARTS].reshape(-1, PRE, STARTS, 3)
    post = chance[:, PRE * STARTS:].reshape(-1, POST, KINDS, 3)
    batches, out = Batches(hands), []

    def table(t, cell, can, did):
        p = t[cell] * torch.stack([torch.ones(len(can)), (can & 1).float(), (can >> 1 & 1).float()], 1)[:, None]
        p = p / p.sum(2, keepdim=True).clamp_min(1e-9)
        return torch.gather(p, 2, did.view(-1, 1, 1).expand(-1, p.shape[1], 1))[:, :, 0].clamp_min(1e-4).log()

    for i in range(0, len(rows), size):
        b = batches.of(rows[i:i + size])
        n, one = b["n"], []
        for z in range(len(chance)):
            x = b[0]
            t0 = torch.zeros(n, STARTS).index_add(0, x["row"], table(pre[z], x["spot"][:, 0].long(), x["can"], x["did"]))
            x = b[1]
            t1 = torch.zeros(3 * n, KINDS)
            if len(x["row"]):
                t1 = t1.index_add(0, x["row"] * 3 + x["street"] - 1, table(post[z], x["spot"][:, 0].long() - PRE, x["can"], x["did"]))
            v = torch.logsumexp(t0 + ways.log(), 1) - math.log(1326)
            r, m = b["may_row"], b["may"]
            u = t0[r, m[:, 0]] + sum(t1[r * 3 + s, m[:, 1 + s].clamp_max(KINDS - 1)] for s in range(3))
            top = torch.full((n,), -1e30).scatter_reduce(0, r, u, "amax")
            total = torch.zeros(n).index_add(0, r, b["ways"] * torch.exp(u - top[r]))
            all_ = torch.zeros(n).index_add(0, r, b["ways"])
            one.append(torch.where(b["early"], v, torch.log(total) + top - torch.log(all_)))
        out.append(torch.stack(one, 1).double().numpy())
    return np.concatenate(out)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("data"), p.add_argument("exam_data"), p.add_argument("people")
    p.add_argument("--folk", default=""), p.add_argument("--types", default="")
    p.add_argument("--group", type=int, default=2), p.add_argument("--threads", type=int, default=4)
    a = p.parse_args()
    torch.set_num_threads(a.threads)
    hands = Hands(a.data, a.people)
    rows = hands.rows_of(a.group)
    people, place, count = np.unique(hands.person[rows], return_inverse=True, return_counts=True)
    late = nth(hands.person[rows]) >= count[place] / 2
    who = np.zeros(len(hands.person), dtype=np.int64)
    who[rows] = place
    print(f"{len(people)} people in no fit, {late.sum()} hands foretold from {(~late).sum()}")
    names, all_ = [], []
    for path in filter(None, a.folk.split(",")):
        f = torch.load(path, weights_only=False)
        k = f["args"]
        net = Folk(hands.shape["BEFORE"], hands.shape["AFTER"], k["style"], k["wide"], k["traits"], bool(k["moods"]))
        net.load_state_dict(f["net"])
        styles, batches = Styles(len(people), k["style"]), Batches(hands)
        if k["style"]:
            for q in net.parameters():
                q.requires_grad_(False)
            fit(net, styles, batches, rows[~late], who, 12, 4096, 0, only_styles=True, told=lambda *_, **__: None)
        torch.manual_seed(5)
        draws = 16 if k["style"] else 1
        all_.append(bits(net, batches, rows[late], lambda r: [styles.draw(torch.from_numpy(who[r])) for _ in range(draws)]))
        names.append(f"folk, {k['style']} numbers a style, moods {k['moods']} ({path.split('/')[-1]})")
    if a.types:
        theirs = Hands(a.exam_data, a.people)
        assert (theirs.u[:, [0, 1, 2, 3, 4, 5, 6, 7]] == hands.u[:, [0, 1, 2, 3, 4, 5, 6, 7]]).all()
        for path in a.types.split(","):
            weight, chance = types_of(path)
            v = type_logs(theirs, chance, rows)
            post = np.zeros((len(people), len(weight)))
            np.add.at(post, place[~late], v[~late])
            post += np.log(weight.clip(1e-9))
            post = np.exp(post - post.max(1, keepdims=True))
            post /= post.sum(1, keepdims=True)
            all_.append(-np.log((np.exp(v[late]) * post[place[late]]).sum(1)) / BIT)
            names.append(f"{len(weight)} types ({path.split('/')[-1]})")
    street = np.where(hands.u[rows[late], 6] == hands.u[rows[late], 7], 0, 1)
    print("| Model | bits a hand | hands that ended before the flop | the others | more than the first |\n| --- | --- | --- | --- | --- |")
    pp = hands.person[rows[late]]
    for n, x in zip(names, all_):
        cells = ["%.4f ± %.4f" % spread_of(pp[m], x[m]) for m in (street >= 0, street == 0, street == 1)]
        print(f"| {n} | {' | '.join(cells)} | {'%+.4f ± %.4f' % spread_of(pp, x - all_[0])} |")


if __name__ == "__main__":
    main()
