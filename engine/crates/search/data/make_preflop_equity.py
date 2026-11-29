"""Writes preflop_equity.bin from app/solver/data/preflop_equity.npz (the exact all-in
equity of every starting hand against every other, built by tools/build_preflop_equity.py).

    python engine/crates/search/data/make_preflop_equity.py

The file is 169 x 169 little-endian f64, row-major in chart order (the order of
abstract_game::preflop_class and app/solver/pushfold.py): entry [i][j] is the chance class i
beats class j all in before the flop, a split counting half. The search crate embeds it for
the preflop search's all-in showdowns; app/tests/test_preflop_equity_bin.py checks that it
matches the npz.
"""
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
DATA_PATH = os.path.join(ROOT, "app", "solver", "data", "preflop_equity.npz")
OUT = os.path.join(HERE, "preflop_equity.bin")
RANKS = "AKQJT98765432"


def chart_order() -> list:
    """The 169 starting hands in chart order (app/solver/pushfold.py's CLASSES)."""
    out = []
    for i, a in enumerate(RANKS):
        for j, b in enumerate(RANKS):
            out.append(a + b if i == j else (a + b + "s" if i < j else b + a + "o"))
    return out


def main() -> None:
    with np.load(DATA_PATH) as data:
        if [str(c) for c in data["classes"]] != chart_order():
            raise SystemExit("the npz's classes are not in chart order")
        equity = np.asarray(data["equity"], dtype="<f8")
    if equity.shape != (169, 169):
        raise SystemExit(f"equity has shape {equity.shape}")
    with open(OUT, "wb") as f:
        f.write(equity.tobytes(order="C"))
    print(f"wrote {OUT}: {os.path.getsize(OUT)} bytes")


if __name__ == "__main__":
    main()
