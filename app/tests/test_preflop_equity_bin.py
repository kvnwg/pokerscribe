"""The Rust search crate's preflop equity table (engine/crates/search/data/preflop_equity.bin,
embedded by its preflop search) is app/solver/data/preflop_equity.npz exactly: 169 x 169
little-endian doubles in chart order. Rebuild it with
engine/crates/search/data/make_preflop_equity.py when the npz changes.
"""
import os

import numpy as np

from app.solver.pushfold import CLASSES, DATA_PATH, load_equity

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BIN = os.path.join(ROOT, "engine", "crates", "search", "data", "preflop_equity.bin")


def test_the_rust_table_is_the_npz_bit_for_bit():
    equity, _ = load_equity()
    raw = np.fromfile(BIN, dtype="<f8")
    assert raw.size == 169 * 169
    assert np.array_equal(raw.reshape(169, 169), np.asarray(equity, dtype="<f8"))


def test_the_rust_table_is_in_chart_order():
    # The order abstract_game::preflop_class numbers the classes: AA, AKs ... A2s, AKo, KK ...
    with np.load(DATA_PATH) as data:
        assert [str(c) for c in data["classes"]] == CLASSES
    assert CLASSES[0] == "AA" and CLASSES[1] == "AKs" and CLASSES[13] == "AKo"
    assert CLASSES[168] == "22"
