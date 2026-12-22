"""N1's networks (docs/research/runs/n1/PREREG.md, section 5): the feed-forward form (N0's, two
hidden layers of 256, tanh) and a small transformer, each as a policy and a separate value
network of the same form, and the exporter of a policy to the file the Rust forward pass reads
(`engine/crates/policynet/src/net.rs`, PSNET1).

The transformer is written from the papers (Vaswani et al. 2017, arXiv 1706.03762; the
pre-LayerNorm placement of Xiong et al. 2020, arXiv 2002.04745): a learned summary token, a
state token (the 13 state numbers and the 10 hand features through a linear map), a token for
each present card (its 18 numbers through a linear map plus a learned embedding of its slot of
7) and for each present action (its 10 numbers plus a learned embedding of its slot of 24);
blocks of multi-head self-attention over the present tokens and a feed-forward layer with GELU
(the tanh form, which the Rust pass computes exactly), each after a LayerNorm with a residual;
a final LayerNorm on the summary token and a linear head.
"""
from __future__ import annotations

import hashlib
import json
import math
import struct
from typing import List, Tuple

import torch
from torch import nn

OBS_LEN = 389
COLUMNS = 5
CARD_SLOTS, CARD_F = 7, 18
HAND_AT, HAND_F = 126, 10
ACTIONS_AT, ACTION_SLOTS, ACTION_F = 136, 24, 10
STATE_AT, STATE_F = 376, 13
MAGIC = b"PSNET1\n\0"


def mlp(inp: int, hidden: int, layers: int, out: int, out_gain: float) -> nn.Sequential:
    """N0's form: orthogonal initialisation, gain sqrt(2) hidden, zero biases."""
    mods: List[nn.Module] = []
    d = inp
    for _ in range(layers):
        lin = nn.Linear(d, hidden)
        nn.init.orthogonal_(lin.weight, math.sqrt(2.0))
        nn.init.zeros_(lin.bias)
        mods += [lin, nn.Tanh()]
        d = hidden
    head = nn.Linear(d, out)
    nn.init.orthogonal_(head.weight, out_gain)
    nn.init.zeros_(head.bias)
    mods.append(head)
    return nn.Sequential(*mods)


class Block(nn.Module):
    def __init__(self, d: int, heads: int, ff: int):
        super().__init__()
        self.d, self.heads = d, heads
        self.ln1 = nn.LayerNorm(d)
        self.qkv = nn.Linear(d, 3 * d)
        self.proj = nn.Linear(d, d)
        self.ln2 = nn.LayerNorm(d)
        self.ff1 = nn.Linear(d, ff)
        self.ff2 = nn.Linear(ff, d)

    def forward(self, x: torch.Tensor, pad: torch.Tensor = None, first_only: bool = False) -> torch.Tensor:
        """x: (batch, tokens, d). pad marks absent tokens (None: every token present). With
        first_only, only the first token's output is computed (the last block: the head reads
        the summary token alone, and no other token's output is used)."""
        b, t, d = x.shape
        hd = d // self.heads
        q, k, v = self.qkv(self.ln1(x)).split(d, dim=-1)
        if first_only:
            q, x, tq = q[:, :1], x[:, :1], 1
        else:
            tq = t
        q = q.reshape(b, tq, self.heads, hd).transpose(1, 2)
        k = k.reshape(b, t, self.heads, hd).transpose(1, 2)
        v = v.reshape(b, t, self.heads, hd).transpose(1, 2)
        scores = (q @ k.transpose(-1, -2)) / math.sqrt(hd)
        if pad is not None:
            scores = scores.masked_fill(pad[:, None, None, :], float("-inf"))
        att = torch.softmax(scores, dim=-1) @ v
        x = x + self.proj(att.transpose(1, 2).reshape(b, tq, d))
        return x + self.ff2(nn.functional.gelu(self.ff1(self.ln2(x)), approximate="tanh"))


class Transformer(nn.Module):
    """Tokens: [summary, state, 7 card slots, 24 action slots]; absent slots are masked out of
    attention (their tokens are computed and ignored)."""

    def __init__(self, out: int, out_gain: float, d: int = 64, heads: int = 4, ff: int = 128,
                 blocks: int = 2):
        super().__init__()
        self.d, self.heads = d, heads
        self.card = nn.Linear(CARD_F, d)
        self.card_slot = nn.Parameter(torch.randn(CARD_SLOTS, d) * 0.02)
        self.action = nn.Linear(ACTION_F, d)
        self.action_slot = nn.Parameter(torch.randn(ACTION_SLOTS, d) * 0.02)
        self.state = nn.Linear(STATE_F + HAND_F, d)
        self.summary = nn.Parameter(torch.randn(d) * 0.02)
        self.blocks = nn.ModuleList([Block(d, heads, ff) for _ in range(blocks)])
        self.ln_f = nn.LayerNorm(d)
        self.out = nn.Linear(d, out)
        self.packed = True  # False: the plain masked form (the same function; tests compare)
        nn.init.orthogonal_(self.out.weight, out_gain)
        nn.init.zeros_(self.out.bias)

    def forward(self, obs: torch.Tensor) -> torch.Tensor:
        if not self.packed:
            return self.forward_masked(obs)
        # Packed: the same function without the absent tokens. Rows are sorted by their number
        # of present tokens; each row's present tokens are moved to the front in their order
        # (the summary first); rows with the same number run together, so no token is padding.
        # Attention has no positions beyond the slot embeddings already added, so the order of
        # the tokens changes nothing, and only the summary token's output is computed in the
        # last block. The rows go back to their order at the end.
        b, d = obs.shape[0], self.d
        present = self.present(obs)
        count = present.sum(1)
        order = torch.argsort(count, stable=True)
        obs, present, count = obs[order], present[order], count[order]
        cards = obs[:, :HAND_AT].view(b, CARD_SLOTS, CARD_F)
        acts = obs[:, ACTIONS_AT:STATE_AT].view(b, ACTION_SLOTS, ACTION_F)
        state_in = torch.cat([obs[:, STATE_AT:], obs[:, HAND_AT:ACTIONS_AT]], dim=1)
        pc, pa = present[:, 2:2 + CARD_SLOTS], present[:, 2 + CARD_SLOTS:]
        slot_c = torch.arange(CARD_SLOTS).expand(b, CARD_SLOTS)[pc]
        slot_a = torch.arange(ACTION_SLOTS).expand(b, ACTION_SLOTS)[pa]
        n_c, n_a = len(slot_c), len(slot_a)
        # Every present token once, embedded: summaries, states, cards, actions (row-major).
        flat = torch.cat([self.summary.expand(b, d), self.state(state_in),
                          self.card(cards[pc]) + self.card_slot[slot_c],
                          self.action(acts[pa]) + self.action_slot[slot_a]])
        # Where each row's present tokens sit in flat, in slot order (absent: -1).
        src = torch.full((b, 2 + CARD_SLOTS + ACTION_SLOTS), -1, dtype=torch.long)
        rows = torch.arange(b)
        src[:, 0], src[:, 1] = rows, b + rows
        src[:, 2:2 + CARD_SLOTS][pc] = 2 * b + torch.arange(n_c)
        src[:, 2 + CARD_SLOTS:][pa] = 2 * b + n_c + torch.arange(n_a)
        within = torch.argsort((~present).to(torch.uint8), dim=1, stable=True)
        src = src.gather(1, within)
        sizes = torch.bincount(count).tolist()
        outs = []
        at = 0
        for n_tok, r in enumerate(sizes):
            if r == 0:
                continue
            x = flat[src[at:at + r, :n_tok].reshape(-1)].view(r, n_tok, d)
            at += r
            for i, blk in enumerate(self.blocks):
                x = blk(x, None, first_only=(i == len(self.blocks) - 1))
            outs.append(x[:, 0])
        summary = torch.cat(outs)[torch.argsort(order)]
        return self.out(self.ln_f(summary))

    def present(self, obs: torch.Tensor) -> torch.Tensor:
        b = obs.shape[0]
        cards = obs[:, :HAND_AT].view(b, CARD_SLOTS, CARD_F)
        acts = obs[:, ACTIONS_AT:STATE_AT].view(b, ACTION_SLOTS, ACTION_F)
        return torch.cat([torch.ones(b, 2, dtype=torch.bool, device=obs.device),
                          cards[:, :, CARD_F - 1] > 0, acts[:, :, 0] > 0], dim=1)

    def tokens(self, obs: torch.Tensor) -> torch.Tensor:
        """(batch, 33, d): summary, state, the 7 card slots, the 24 action slots."""
        b = obs.shape[0]
        cards = obs[:, :HAND_AT].view(b, CARD_SLOTS, CARD_F)
        acts = obs[:, ACTIONS_AT:STATE_AT].view(b, ACTION_SLOTS, ACTION_F)
        state_in = torch.cat([obs[:, STATE_AT:], obs[:, HAND_AT:ACTIONS_AT]], dim=1)
        return torch.cat([
            self.summary.expand(b, 1, self.d),
            self.state(state_in)[:, None, :],
            self.card(cards) + self.card_slot,
            self.action(acts) + self.action_slot,
        ], dim=1)

    def forward_masked(self, obs: torch.Tensor) -> torch.Tensor:
        """The plain form: every slot a token, absent ones masked out of attention."""
        tok = self.tokens(obs)
        pad = ~self.present(obs)
        for blk in self.blocks:
            tok = blk(tok, pad)
        return self.out(self.ln_f(tok[:, 0]))


class Nets(nn.Module):
    """The policy (logits over the 5 columns) and the value (the acting player's return over
    the stack), separate networks of one form."""

    def __init__(self, form: str, hidden: int = 256, layers: int = 2):
        super().__init__()
        self.form = form
        if form == "ff":
            self.policy = mlp(OBS_LEN, hidden, layers, COLUMNS, 0.01)
            self.value = mlp(OBS_LEN, hidden, layers, 1, 1.0)
        elif form == "tf":
            self.policy = Transformer(COLUMNS, 0.01)
            self.value = Transformer(1, 1.0)
        else:
            raise ValueError(f"unknown form {form!r}")


def policy_tensors(policy: nn.Module, form: str) -> List[Tuple[str, torch.Tensor]]:
    """The policy's tensors under the names the Rust pass reads, in a fixed order."""
    sd = policy.state_dict()
    if form == "ff":
        lin = [k[:-len(".weight")] for k in sd if k.endswith(".weight")]
        if len(lin) != 3:
            raise ValueError("the Rust pass reads feed-forward networks of 2 hidden layers")
        names = ["l1", "l2", "out"]
        return [(f"{n}.{p}", sd[f"{k}.{p}"]) for n, k in zip(names, lin) for p in ("weight", "bias")]
    out = [(k, sd[k]) for k in ("card.weight", "card.bias", "card_slot", "action.weight", "action.bias",
                                "action_slot", "state.weight", "state.bias", "summary")]
    for i in range(len(policy.blocks)):
        for p in ("ln1.weight", "ln1.bias", "qkv.weight", "qkv.bias", "proj.weight", "proj.bias",
                  "ln2.weight", "ln2.bias", "ff1.weight", "ff1.bias", "ff2.weight", "ff2.bias"):
            out.append((f"b{i}.{p}", sd[f"blocks.{i}.{p}"]))
    out += [(k, sd[k]) for k in ("ln_f.weight", "ln_f.bias", "out.weight", "out.bias")]
    return out


def export_policy(policy: nn.Module, form: str, path: str) -> str:
    """Writes the policy as a PSNET1 file (atomically); returns the data's sha256."""
    tensors = policy_tensors(policy, form)
    data = b"".join(t.detach().to(torch.float32).contiguous().numpy().astype("<f4").tobytes()
                    for _, t in tensors)
    sha = hashlib.sha256(data).hexdigest()
    header = {"form": form, "obs_len": OBS_LEN, "columns": COLUMNS,
              "heads": policy.heads if form == "tf" else 0,
              "tensors": [[n, list(t.shape)] for n, t in tensors], "sha256": sha}
    h = json.dumps(header).encode()
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(MAGIC + struct.pack("<Q", len(h)) + h + data)
    import os  # noqa: PLC0415
    os.replace(tmp, path)
    return sha
