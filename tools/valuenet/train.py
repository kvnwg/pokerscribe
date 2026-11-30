"""Training (``docs/research/runs/phase9/README.md``, sections 1 and 9): Adam, a Huber loss on
the labelled values only (as DeepStack, Supremus and ReBeL), batches of 1,024, the learning rate
halved after ``lr_patience`` epochs without a better validation loss and training stopped after
``patience``; the weights of the best validation epoch are kept.

A label is a solved value (mask code 1) or, for a combo the solve left out, its best response's
(code 2, section 2's amendment of 30 Nov 2026). Each counts with weight 1 and
``best_response_weight`` respectively, in the training loss and the validation loss alike; 0
leaves the best responses out.

Reproducible on one machine with the same number of threads (``torch.use_deterministic_
algorithms``, the seed for the first weights and for the order); another machine or thread
count can differ in the last bits.
"""
from __future__ import annotations

import time
from dataclasses import asdict, dataclass, field

import numpy as np
import torch
import torch.nn.functional as F

from .data import Rows, weighted_error
from .model import ValueNet, predict


@dataclass
class Settings:
    hidden: list[int]
    seed: int
    batch: int = 1024
    lr: float = 1e-3
    epochs: int = 200
    patience: int = 10
    lr_patience: int = 4
    huber_delta: float = 1.0
    best_response_weight: float = 1.0
    threads: int | None = None


@dataclass
class Report:
    settings: dict
    train_rows: int
    validation_rows: int
    parameters: int
    epochs: list[dict] = field(default_factory=list)
    best_epoch: int = -1
    best_validation_loss: float = float("inf")
    validation_error: float = float("nan")
    seconds: float = 0.0

    def as_dict(self) -> dict:
        return asdict(self)


def masked_huber(pred: torch.Tensor, y: torch.Tensor, w: torch.Tensor, delta: float) -> torch.Tensor:
    """The Huber loss over the labelled values, each weighted by ``w`` (0 where a value is no
    label): its weighted mean, 0 when no value has weight."""
    loss = F.huber_loss(pred, y, reduction="none", delta=delta) * w
    return loss.sum() / w.sum().clamp(min=1.0)


def label_weights(m: np.ndarray, best_response_weight: float) -> np.ndarray:
    """Each value's weight in the loss from its mask code: 1 a solved label, ``best_response_
    weight`` a best response's, 0 none (float32)."""
    w = (m == 1).astype(np.float32)
    if best_response_weight:
        w += np.float32(best_response_weight) * (m == 2)
    return w


def _tensors(rows: Rows, k: np.ndarray, best_response_weight: float):
    x, y, m = rows.batch(np.sort(k))  # sorted reads from a memory-mapped file
    return torch.from_numpy(x), torch.from_numpy(y), torch.from_numpy(label_weights(m, best_response_weight))


def validation_losses(model: ValueNet, rows: Rows, delta: float, best_response_weight: float = 1.0,
                      batch: int = 4096) -> dict[str, float]:
    """The Huber loss over every labelled value of ``rows`` (not a mean of batch means):
    ``loss`` with the labels weighted as in training, the one training decides on;
    ``solved`` and ``best_response`` over each kind of label alone."""
    model.eval()
    sums = {1: [0.0, 0.0], 2: [0.0, 0.0]}
    with torch.no_grad():
        for i in range(0, len(rows), batch):
            x, y, m = rows.batch(np.arange(i, min(i + batch, len(rows))))
            loss = F.huber_loss(model(torch.from_numpy(x)), torch.from_numpy(y), reduction="none", delta=delta)
            for code, acc in sums.items():
                on = torch.from_numpy(m == code)
                acc[0] += float(loss[on].sum(dtype=torch.float64))
                acc[1] += float(on.sum())
    (s1, n1), (s2, n2) = sums[1], sums[2]
    w = best_response_weight
    return {"loss": (s1 + w * s2) / max(n1 + w * n2, 1.0), "solved": s1 / max(n1, 1.0),
            "best_response": s2 / max(n2, 1.0) if n2 else float("nan")}


def validation_loss(model: ValueNet, rows: Rows, delta: float, best_response_weight: float = 1.0,
                    batch: int = 4096) -> float:
    """The validation loss training decides on (:func:`validation_losses`' ``loss``)."""
    return validation_losses(model, rows, delta, best_response_weight, batch)["loss"]


def errors(model: ValueNet, rows: Rows, batch: int = 4096) -> np.ndarray:
    """Each row's range-weighted error (:func:`data.weighted_error`) of the model's values,
    a batch at a time."""
    out = np.empty(len(rows))
    for k, x, y, m in rows.batches(batch):
        out[k] = weighted_error(x, predict(model, x, batch), y, m)
    return out


def train(train_rows: Rows, val_rows: Rows, s: Settings, log=print) -> tuple[ValueNet, Report]:
    if len(train_rows) == 0 or len(val_rows) == 0:
        raise ValueError(f"{len(train_rows)} training and {len(val_rows)} validation rows: both are needed")
    if s.threads:
        torch.set_num_threads(s.threads)
    torch.use_deterministic_algorithms(True)
    torch.manual_seed(s.seed)
    rng = np.random.default_rng(s.seed)
    model = ValueNet(s.hidden)
    opt = torch.optim.Adam(model.parameters(), lr=s.lr)
    report = Report(asdict(s), len(train_rows), len(val_rows), sum(p.numel() for p in model.parameters()))
    best_state, since_best, since_cut, lr = None, 0, 0, s.lr
    start = time.time()
    for epoch in range(s.epochs):
        t0 = time.time()
        model.train()
        order = rng.permutation(len(train_rows))
        total, n = 0.0, 0
        for i in range(0, len(order), s.batch):
            k = order[i:i + s.batch]
            x, y, w = _tensors(train_rows, k, s.best_response_weight)
            loss = masked_huber(model(x), y, w, s.huber_delta)
            opt.zero_grad()
            loss.backward()
            opt.step()
            total += loss.item() * len(k)
            n += len(k)
        losses = validation_losses(model, val_rows, s.huber_delta, s.best_response_weight)
        val = losses["loss"]
        line = {"epoch": epoch, "train_loss": total / n, "validation_loss": val,
                "validation_loss_solved": losses["solved"],
                "validation_loss_best_response": losses["best_response"], "lr": lr,
                "seconds": round(time.time() - t0, 3)}
        report.epochs.append(line)
        log(line)
        if val < report.best_validation_loss:
            report.best_validation_loss, report.best_epoch = val, epoch
            best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
            since_best = since_cut = 0
        else:
            since_best += 1
            since_cut += 1
            if since_best >= s.patience:
                break
            if since_cut >= s.lr_patience:
                lr /= 2
                for g in opt.param_groups:
                    g["lr"] = lr
                since_cut = 0
    model.load_state_dict(best_state)
    report.validation_error = float(errors(model, val_rows).mean())
    report.seconds = round(time.time() - start, 3)
    return model, report


def choose_size(losses: dict[str, float], order: list[str], within: float = 0.02) -> str:
    """Section 1's rule: the size with the lowest validation loss, except that a size within
    ``within`` (2%) of the best loses to a smaller one. ``order`` lists the sizes from the
    smallest."""
    best = min(losses[k] for k in order if k in losses)
    for k in order:
        if k in losses and losses[k] <= best * (1 + within):
            return k
    raise ValueError("no size")
