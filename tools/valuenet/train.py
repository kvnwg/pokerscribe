"""Training (``docs/research/runs/phase9/README.md``, sections 1 and 9): Adam, a Huber loss on
the labelled values only (as DeepStack, Supremus and ReBeL), batches of 1,024, the learning rate
halved after ``lr_patience`` epochs without a better validation loss and training stopped after
``patience``; the weights of the best validation epoch are kept.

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


def masked_huber(pred: torch.Tensor, y: torch.Tensor, m: torch.Tensor, delta: float) -> torch.Tensor:
    """The mean Huber loss over the labelled values (``m`` 1); 0 when none is."""
    loss = F.huber_loss(pred, y, reduction="none", delta=delta) * m
    return loss.sum() / m.sum().clamp(min=1.0)


def _batches(rows: Rows, idx: np.ndarray, batch: int):
    for i in range(0, len(idx), batch):
        k = np.sort(idx[i:i + batch])  # sorted reads from a memory-mapped file
        yield (torch.from_numpy(np.ascontiguousarray(rows.x[k], dtype=np.float32)),
               torch.from_numpy(np.ascontiguousarray(rows.y[k], dtype=np.float32)),
               torch.from_numpy(np.ascontiguousarray(rows.m[k], dtype=np.float32)))


def validation_loss(model: ValueNet, rows: Rows, delta: float, batch: int = 4096) -> float:
    """The Huber loss over every labelled value of ``rows`` (not a mean of batch means)."""
    model.eval()
    total, count = 0.0, 0.0
    with torch.no_grad():
        for x, y, m in _batches(rows, np.arange(len(rows)), batch):
            loss = F.huber_loss(model(x), y, reduction="none", delta=delta) * m
            total += float(loss.sum(dtype=torch.float64))
            count += float(m.sum(dtype=torch.float64))
    return total / max(count, 1.0)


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
            k = np.sort(order[i:i + s.batch])
            x = torch.from_numpy(np.ascontiguousarray(train_rows.x[k], dtype=np.float32))
            y = torch.from_numpy(np.ascontiguousarray(train_rows.y[k], dtype=np.float32))
            m = torch.from_numpy(np.ascontiguousarray(train_rows.m[k], dtype=np.float32))
            loss = masked_huber(model(x), y, m, s.huber_delta)
            opt.zero_grad()
            loss.backward()
            opt.step()
            total += loss.item() * len(k)
            n += len(k)
        val = validation_loss(model, val_rows, s.huber_delta)
        line = {"epoch": epoch, "train_loss": total / n, "validation_loss": val, "lr": lr,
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
    pred = predict(model, val_rows.x)
    report.validation_error = float(weighted_error(np.asarray(val_rows.x), pred, np.asarray(val_rows.y),
                                                   np.asarray(val_rows.m)).mean())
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
