"""The network: two sides (before and after the flop), each a small network from the spot and the
style to weights on hidden traits of a hand. See DECISIONS.md."""
import math

import numpy as np
import torch
from torch import nn

from hands import DRAWS, KINDS, MADE, MOODS, SIZES, STARTS, spread


def start_traits() -> torch.Tensor:
    """What a starting hand looks like: ranks, suited, pair, gap."""
    out = torch.zeros(STARTS, 13 + 13 + 1 + 13 + 5)
    for i in range(STARTS):
        a, b = divmod(i, 13)
        high, low, suited = max(a, b), min(a, b), a < b
        out[i, high] = 1
        out[i, 13 + low] = 1
        out[i, 26] = suited
        if a == b:
            out[i, 27 + a] = 1
        else:
            out[i, 40 + min(high - low, 5) - 1] = 1
    return out


START_WAYS = torch.tensor([6.0 if a == b else 4.0 if a < b else 12.0 for a in range(13) for b in range(13)])


class Side(nn.Module):
    def __init__(self, spot: int, style: int, wide: int, traits: int, kinds: int):
        super().__init__()
        self.style, self.traits, self.kinds = style, traits, kinds
        self.first = nn.Linear(spot, wide)
        self.who = nn.Linear(style, wide, bias=False) if style else None
        self.mood = nn.Parameter(torch.zeros(MOODS, wide))
        self.second = nn.Linear(wide, wide)
        self.move = nn.Linear(wide, 2 * (traits + 1))
        self.size = nn.Linear(wide, SIZES * (traits + 1))

    def deep(self, spot, z, mood=None):
        h = self.first(spot)
        if mood is not None:
            h = h + mood @ self.mood
        if self.who is not None:
            h = h + self.who(z)
        h = torch.relu(h)
        return h + torch.relu(self.second(h))


class Folk(nn.Module):
    def __init__(self, before: int, after: int, style: int, wide: int = 128, traits: int = 24, moods: bool = False):
        super().__init__()
        self.moods, self.style = moods, style
        self.sides = nn.ModuleList([Side(before, style, wide, traits, STARTS), Side(after, style, wide, traits, KINDS)])
        self.register_buffer("starts", start_traits())
        self.start_of = nn.Linear(self.starts.shape[1], traits, bias=False)
        self.start_own = nn.Parameter(torch.zeros(STARTS, traits))
        self.made_of = nn.Parameter(torch.randn(MADE, traits) * 0.5)
        self.made_on = nn.Parameter(torch.zeros(3, MADE, traits))
        self.draw_of = nn.Parameter(torch.randn(DRAWS, traits) * 0.5)
        self.kind_own = nn.Parameter(torch.zeros(3, KINDS, traits))

    def start_table(self):
        return self.start_of(self.starts) + self.start_own

    def kind_table(self):
        """[3, KINDS, traits]"""
        both = (self.made_of[None, :, None] + self.made_on[:, :, None] + self.draw_of[None, None]).reshape(3, KINDS, -1)
        return both + self.kind_own

    def lean(self):
        """What pulls every kind of hand towards what its parts say."""
        return self.start_own.square().sum() + self.kind_own.square().sum() + self.made_on.square().sum()


def logs(side: Side, table, deep, can, did, bins, raised_too=True):
    """The log chance of what was done, for every kind of hand: [decisions, kinds]. `table` is
    [kinds, traits], or [decisions, kinds, traits] by street through `pick`."""
    n = len(deep)
    m = side.move(deep).view(n, 2, side.traits + 1)
    if table.dim() == 2:
        x = m[:, :, :-1] @ table.T + m[:, :, -1:]
    else:
        x = torch.einsum("nat,nkt->nak", m[:, :, :-1], table) + m[:, :, -1:]
    low = -1e9
    call = x[:, 0].masked_fill((can & 1 == 0)[:, None], low)
    raise_ = x[:, 1].masked_fill((can & 2 == 0)[:, None], low)
    top = torch.stack([torch.zeros_like(call), call, raise_])
    out = torch.gather(top, 0, did.view(1, n, 1).expand(1, n, x.shape[2]))[0] - torch.logsumexp(top, 0)
    r = torch.nonzero(did == 2)[:, 0]
    sized = None
    if raised_too and len(r):
        w = side.size(deep[r]).view(len(r), SIZES, side.traits + 1)
        if table.dim() == 2:
            y = w[:, :, :-1] @ table.T + w[:, :, -1:]
        else:
            y = torch.einsum("nat,nkt->nak", w[:, :, :-1], table[r]) + w[:, :, -1:]
        y = torch.log_softmax(y, 1)
        sized = (r, torch.gather(y, 1, bins[r].view(-1, 1, 1).expand(-1, 1, y.shape[2]))[:, 0])
    return out, sized


class Batches:
    """Rows of the hands as tensors."""

    def __init__(self, hands):
        self.h = hands

    def of(self, rows: np.ndarray) -> dict:
        h, u = self.h, self.h.u[rows]
        out = {"n": len(rows), "moods": torch.from_numpy(h.moods[rows])}
        for k in range(2):
            at, which = spread(u[:, 4 + 2 * k], u[:, 5 + 2 * k])
            a = h.acts[k][at]
            out[k] = {
                "spot": torch.from_numpy(h.spots[k][at]), "row": torch.from_numpy(which),
                "street": torch.from_numpy(a[:, 0].astype(np.int64)), "can": torch.from_numpy(a[:, 1].astype(np.int64)),
                "did": torch.from_numpy(a[:, 2].astype(np.int64)), "bin": torch.from_numpy(h.bin[k][at]),
            }
        at, which = spread(u[:, 8], u[:, 9])
        out["may"] = torch.from_numpy(np.array(h.may[at]).astype(np.int64))
        out["ways"] = torch.from_numpy(np.array(h.ways[at]).astype(np.float32))
        out["may_row"] = torch.from_numpy(which)
        out["early"] = torch.from_numpy(u[:, 9] == u[:, 8])
        out["shown"] = torch.from_numpy(u[:, 3] & 1 == 1)
        return out


def row_logs(net: Folk, b: dict, z, sizes=True, after=True):
    """The log chance of each row's moves (and sizes), over the hands the player may have held.
    `z` is a style for every row. Without `after`, only of the moves before the flop."""
    n = b["n"]
    starts, kinds = net.start_table(), net.kind_table()

    def deep(k):
        x = b[k]
        mood = b["moods"][x["row"]] if net.moods else None
        return net.sides[k].deep(x["spot"], z[x["row"]] if net.style else None, mood)

    x = b[0]
    t0 = torch.zeros(n, STARTS)
    one, sized = logs(net.sides[0], starts, deep(0), x["can"], x["did"], x["bin"], sizes)
    t0 = t0.index_add(0, x["row"], one)
    if sized is not None:
        t0 = t0.index_add(0, x["row"][sized[0]], sized[1])
    x = b[1]
    t1 = None
    if after and len(x["row"]):
        parts, places = [], []
        d = deep(1)
        for s in range(3):
            at = torch.nonzero(x["street"] == s + 1)[:, 0]
            if len(at):
                one, sized = logs(net.sides[1], kinds[s], d[at], x["can"][at], x["did"][at], x["bin"][at], sizes)
                place = x["row"][at] * 3 + s
                parts.append(one), places.append(place)
                if sized is not None:
                    parts.append(sized[1]), places.append(place[sized[0]])
        places, back = torch.unique(torch.cat(places), return_inverse=True)
        t1 = torch.zeros(len(places), KINDS).index_add(0, back, torch.cat(parts))
        where = torch.full((n * 3,), -1, dtype=torch.int64)
        where[places] = torch.arange(len(places))
    out = torch.zeros(n)
    e = torch.nonzero(b["early"])[:, 0]
    out = out.index_add(0, e, torch.logsumexp(t0[e] + START_WAYS.log(), 1) - math.log(1326))
    if len(b["may"]):
        r, m = b["may_row"], b["may"]
        v = t0[r, m[:, 0]]
        if t1 is not None:
            for s in range(3):
                w = where[r * 3 + s]
                at = torch.nonzero(w >= 0)[:, 0]
                v = v.index_add(0, at, t1[w[at], m[at, 1 + s]])
        top = torch.full((n,), -1e30).scatter_reduce(0, r, v.detach(), "amax")
        total = torch.zeros(n).index_add(0, r, b["ways"] * torch.exp(v - top[r]))
        ways = torch.zeros(n).index_add(0, r, b["ways"])
        late = torch.nonzero(~b["early"])[:, 0]
        out = out.index_add(0, late, torch.log(total[late].clamp_min(1e-30)) + top[late] - ways[late].log())
    return out
