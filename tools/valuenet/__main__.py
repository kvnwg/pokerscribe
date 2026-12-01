"""Phase 9's value networks: train, evaluate and report (README.md).

    python -m tools.valuenet train --data DIR --set t-train --size M --seed 5252 --kind turn \\
                                   --out t-M.psvnet [--first 20000] [--epochs 200] [--threads 64]
    python -m tools.valuenet evaluate --net t-M.psvnet --data DIR --set t-test
    python -m tools.valuenet noise --data DIR                  (t-test against t-noise)
    python -m tools.valuenet choose t-S.psvnet.json t-M.psvnet.json t-L.psvnet.json
    python -m tools.valuenet stage1 --plan PLAN --work WORK --out OUT   (Stage 1, stage1.py)

The arrays come from ``search netdata`` (T's: ``t-train``, ``t-test``, ``t-noise``) and
``search netvalues`` (F's labels from T, under the name it is given).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

from . import netfile
from .data import label_noise, load, validation_rows


def info_file(data: Path, name: str) -> Path:
    """The description of a set's arrays: ``NAME.json`` (``search netvalues``) or, for
    ``t-train`` and its siblings, ``t.json`` (``search netdata``)."""
    for candidate in (data / f"{name}.json", data / f"{name.split('-')[0]}.json"):
        if candidate.exists():
            return candidate
    raise FileNotFoundError(f"no {name}.json or {name.split('-')[0]}.json in {data}")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def cmd_train(a) -> int:
    from .model import ValueNet  # noqa: F401  (torch is needed from here on)
    from .train import Settings, train

    data = Path(a.data)
    rows = load(data, a.set)
    info = info_file(data, a.set)
    val = validation_rows(rows)
    idx = np.arange(len(rows))
    train_idx = idx[~val]
    if a.first:
        train_idx = train_idx[train_idx < a.first]
    hidden = netfile.SIZES[a.size] if a.size else [int(h) for h in a.hidden.split(",")]
    s = Settings(hidden=hidden, seed=a.seed, batch=a.batch, lr=a.lr, epochs=a.epochs,
                 patience=a.patience, lr_patience=a.lr_patience, huber_delta=a.huber_delta,
                 best_response_weight=a.best_response_weight, threads=a.threads)
    log = (lambda line: print(json.dumps(line), flush=True)) if not a.quiet else (lambda line: None)
    model, report = train(rows.take(train_idx), rows.take(idx[val]), s, log=log)
    note = (f"{a.kind} {a.size or a.hidden}, seed {a.seed}, {len(train_idx)} training rows"
            f"{f' (the first {a.first})' if a.first else ''} of {data / a.set}")
    out = Path(a.out)
    header = netfile.write(out, model.to_file(a.kind, data_sha256=sha256_file(info), note=note))
    summary = {"net": header, "file": str(out), "data": str(data), "set": a.set, "info": str(info),
               "size": a.size, "first": a.first, **report.as_dict()}
    netfile.write_text(Path(str(out) + ".json"), json.dumps(summary, indent=1))
    print(json.dumps({"best_validation_loss": report.best_validation_loss,
                      "validation_error": report.validation_error, "best_epoch": report.best_epoch,
                      "out": str(out)}))
    return 0


def cmd_evaluate(a) -> int:
    from .model import ValueNet
    from .train import errors

    net = netfile.read(a.net)
    err = errors(ValueNet.from_file(net), load(Path(a.data), a.set))
    n = len(err)
    out = {"net": str(a.net), "set": a.set, "rows": n, "error": float(err.mean()) if n else None,
           "se": float(err.std(ddof=1) / np.sqrt(n)) if n > 1 else None}
    print(json.dumps(out))
    return 0


def cmd_noise(a) -> int:
    data = Path(a.data)
    print(json.dumps(label_noise(load(data, "t-test"), load(data, "t-noise"))))
    return 0


def cmd_choose(a) -> int:
    from .train import choose_size

    reports = [json.loads(Path(p).read_text()) for p in a.reports]
    reports.sort(key=lambda r: r["parameters"])
    names = [r["file"] for r in reports]
    losses = {r["file"]: r["best_validation_loss"] for r in reports}
    print(json.dumps({"chosen": choose_size(losses, names), "losses": losses}))
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["stage1"]:
        from . import stage1
        return stage1.main(argv[1:])
    p = argparse.ArgumentParser(prog="python -m tools.valuenet", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("train", help="train a network on a set of arrays")
    t.add_argument("--data", required=True)
    t.add_argument("--set", required=True)
    size = t.add_mutually_exclusive_group(required=True)
    size.add_argument("--size", choices=sorted(netfile.SIZES))
    size.add_argument("--hidden", help="hidden widths, such as 64,64")
    t.add_argument("--seed", type=int, required=True)
    t.add_argument("--kind", required=True, choices=sorted(netfile.KINDS))
    t.add_argument("--out", required=True)
    t.add_argument("--first", type=int, default=0, help="train on the set's first N rows only")
    t.add_argument("--batch", type=int, default=1024)
    t.add_argument("--lr", type=float, default=1e-3)
    t.add_argument("--huber-delta", type=float, default=1.0)
    t.add_argument("--best-response-weight", type=float, default=1.0,
                   help="the weight of a best response's label (mask 2) against a solved one's (1)")
    t.add_argument("--epochs", type=int, default=200)
    t.add_argument("--patience", type=int, default=10)
    t.add_argument("--lr-patience", type=int, default=4)
    t.add_argument("--threads", type=int)
    t.add_argument("--quiet", action="store_true")
    t.set_defaults(func=cmd_train)
    e = sub.add_parser("evaluate", help="a network's range-weighted error on a set")
    e.add_argument("--net", required=True)
    e.add_argument("--data", required=True)
    e.add_argument("--set", required=True)
    e.set_defaults(func=cmd_evaluate)
    n = sub.add_parser("noise", help="the label noise (t-test against t-noise)")
    n.add_argument("--data", required=True)
    n.set_defaults(func=cmd_noise)
    c = sub.add_parser("choose", help="the size to keep, from the training reports")
    c.add_argument("reports", nargs="+")
    c.set_defaults(func=cmd_choose)
    a = p.parse_args(argv)
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main())
