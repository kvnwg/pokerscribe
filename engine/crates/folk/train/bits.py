"""Bits needed to foretell the second half of the hands of people who are in no fit, from their first half.

    python bits.py DATA EXAM_DATA PEOPLE --folk FIT.pt[,FIT.pt] --types FILE.bin[,FILE.bin]

Counted as the exam's scorer counts: fold (or check), call or raise in every spot, the hand they held
averaged over all it can have been. Every model sees the same rows. Errors by person. The bits after the flop
are those of the moves there, given the moves before it. One process for each model.
"""
import argparse
import math
import multiprocessing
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


def type_logs(hands, chance, rows, after=True, size=16384):
    """The log chance of every row's moves under every type: [rows, types]. Without `after`, only before the flop."""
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
            if after and len(x["row"]):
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


def folk_bits(path: str):
    hands, _, rows, late, who, people, _ = WORK
    f = torch.load(path, weights_only=False)
    k = f["args"]
    net = Folk(hands.shape["BEFORE"], hands.shape["AFTER"], k["style"], k["wide"], k["traits"], bool(k["moods"]))
    net.load_state_dict(f["net"])
    styles, batches = Styles(people, k["style"]), Batches(hands)
    if k["style"]:
        fit(net, styles, batches, rows[~late], who, 12, 4096, 0, only="styles", told=lambda *_, **__: None)
    out = []
    for after in (True, False):
        torch.manual_seed(5)
        draws = 16 if k["style"] else 1
        out.append(bits(net, batches, rows[late], lambda r: [styles.draw(torch.from_numpy(who[r])) for _ in range(draws)], after=after))
    return f"folk, {k['style']} numbers a style, moods {k['moods']} ({path.split('/')[-1]})", *out


def type_bits(path: str):
    _, theirs, rows, late, _, people, place = WORK
    weight, chance = types_of(path)
    all_, first = type_logs(theirs, chance, rows), type_logs(theirs, chance, rows[late], after=False)
    post = np.zeros((people, len(weight)))
    np.add.at(post, place[~late], all_[~late])
    post += np.log(weight.clip(1e-9))
    post = np.exp(post - post.max(1, keepdims=True))
    post /= post.sum(1, keepdims=True)
    return f"{len(weight)} types ({path.split('/')[-1]})", *(-np.log((np.exp(v) * post[place[late]]).sum(1)) / BIT for v in (all_[late], first))


def one(job):
    torch.set_num_threads(1)
    return (folk_bits if job[0] == "folk" else type_bits)(job[1])


WORK = None


def main():
    global WORK
    p = argparse.ArgumentParser()
    p.add_argument("data"), p.add_argument("exam_data"), p.add_argument("people")
    p.add_argument("--folk", default=""), p.add_argument("--types", default="")
    p.add_argument("--group", type=int, default=2), p.add_argument("--jobs", type=int, default=4)
    a = p.parse_args()
    hands = Hands(a.data, a.people)
    theirs = Hands(a.exam_data, a.people) if a.types else None
    assert theirs is None or (theirs.u[:, :8] == hands.u[:, :8]).all()
    rows = hands.rows_of(a.group)
    people, place, count = np.unique(hands.person[rows], return_inverse=True, return_counts=True)
    late = nth(hands.person[rows]) >= count[place] / 2
    who = np.zeros(len(hands.person), dtype=np.int64)
    who[rows] = place
    print(f"{len(people)} people in no fit, {late.sum()} hands foretold from {(~late).sum()}", flush=True)
    WORK = (hands, theirs, rows, late, who, len(people), place)
    jobs = [("folk", x) for x in a.folk.split(",") if x] + [("types", x) for x in a.types.split(",") if x]
    with multiprocessing.get_context("fork").Pool(min(a.jobs, len(jobs))) as pool:
        done = pool.map(one, jobs, chunksize=1)
    flop = hands.u[rows[late], 7] > hands.u[rows[late], 6]
    pp, best = hands.person[rows[late]], done[0][1]
    print(f"{flop.sum()} of the foretold hands have moves after the flop\n")
    print("| Model | bits a hand | before the flop | after it, a hand with moves there | more than the first |\n| --- | --- | --- | --- | --- |")
    for name, x, first in done:
        cells = ["%.4f ± %.4f" % spread_of(p, v) for p, v in ((pp, x), (pp, first), (pp[flop], (x - first)[flop]))]
        print(f"| {name} | {' | '.join(cells)} | {'%+.4f ± %.4f' % spread_of(pp, x - best)} |")


if __name__ == "__main__":
    main()
