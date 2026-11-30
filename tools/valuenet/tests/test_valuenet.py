"""tools/valuenet: the network file both ways between PyTorch and the engine, the engine's
forward pass against PyTorch's on 1,000 fixed inputs to 1e-5 (Phase 9, section 9, item 1),
the zero-sum layer, training on the labelled values only, the validation split, the size rule,
the error measure and the label noise, and the command line end to end.

The engine's side is the ``valuenet`` program (``cargo build --release --bin valuenet`` in
``engine/``, as python.yml does). Without it, or without PyTorch, these tests are skipped,
and the Python workflow fails on a skip.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
from pathlib import Path

import numpy as np
import pytest

torch = pytest.importorskip("torch")

from tools.valuenet import netfile  # noqa: E402
from tools.valuenet.__main__ import main  # noqa: E402
from tools.valuenet.data import META, Rows, label_noise, load, validation_rows, weighted_error  # noqa: E402
from tools.valuenet.model import ValueNet, predict  # noqa: E402
from tools.valuenet.netfile import BOARD_AT, INPUTS, NUM_COMBOS, OUTPUTS, POT_AT  # noqa: E402
from tools.valuenet.train import (  # noqa: E402
    Settings, choose_size, label_weights, masked_huber, train, validation_losses)

REPO = Path(__file__).resolve().parents[3]
BIN = Path(os.environ.get("VALUENET_BIN", REPO / "engine" / "target" / "release" / "valuenet"))
needs_engine = pytest.mark.skipif(not BIN.exists(), reason=f"the engine's valuenet program is not built ({BIN})")


def engine(*args: str) -> str:
    out = subprocess.run([str(BIN), *args], capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    return out.stdout


def combos() -> list[tuple[int, int]]:
    """lbr's numbering: the combo of cards lo < hi is hi * (hi - 1) / 2 + lo."""
    return [(lo, hi) for hi in range(52) for lo in range(hi)]


COMBOS = combos()


def realistic_rows(n: int, seed: int) -> np.ndarray:
    """Rows as the engine makes them: a board of 3 or 4 cards one-hot, each player's range over
    the combos that share no board card (some 0) adding up to 1, the pot's share of the chips."""
    rng = np.random.default_rng(seed)
    x = np.zeros((n, INPUTS), dtype=np.float32)
    lo = np.array([c[0] for c in COMBOS])
    hi = np.array([c[1] for c in COMBOS])
    for r in range(n):
        board = rng.choice(52, size=3 + r % 2, replace=False)
        free = ~(np.isin(lo, board) | np.isin(hi, board))
        for q in range(2):
            w = rng.random(NUM_COMBOS) * (rng.random(NUM_COMBOS) > 0.3) * free
            x[r, q * NUM_COMBOS:(q + 1) * NUM_COMBOS] = w / w.sum()
        x[r, BOARD_AT + board] = 1.0
        x[r, POT_AT] = rng.uniform(0.02, 0.9)
    return x


def test_combos_number_as_the_engine_does():
    assert len(COMBOS) == NUM_COMBOS
    assert COMBOS[0] == (0, 1) and COMBOS[-1] == (50, 51)
    lo, hi = 7, 30
    assert COMBOS[hi * (hi - 1) // 2 + lo] == (lo, hi)


def test_a_network_file_reads_back_as_written_and_damage_is_refused(tmp_path):
    torch.manual_seed(1)
    model = ValueNet([16, 8])
    path = tmp_path / "n.psvnet"
    header = netfile.write(path, model.to_file("turn", data_sha256="ab" * 32, note="a test"))
    assert list(header) == ["format", "kind", "inputs", "outputs", "hidden", "activation",
                            "suit_renaming", "data_sha256", "weights_sha256", "note"]
    back = netfile.read(path)
    assert back.kind == "turn" and back.hidden == [16, 8] and back.data_sha256 == "ab" * 32
    for (w, b), layer in zip(back.layers, model.layers):
        assert np.array_equal(w, layer.weight.detach().numpy())
        assert np.array_equal(b, layer.bias.detach().numpy())
    raw = bytearray(path.read_bytes())
    raw[-3] ^= 1
    path.write_bytes(bytes(raw))
    with pytest.raises(ValueError, match="checksum"):
        netfile.read(path)
    with pytest.raises(ValueError):
        netfile.write(tmp_path / "bad.psvnet", netfile.NetFile("preflop", [4], []))


def test_the_two_players_weighted_values_add_up_to_zero():
    torch.manual_seed(2)
    x = realistic_rows(50, 3)
    out = predict(ValueNet([32]), x)
    e = (x[:, :OUTPUTS].astype(np.float64) * out).sum(axis=1)
    assert np.abs(e).max() < 1e-5


@needs_engine
def test_the_engine_reads_our_file_and_we_read_the_engines(tmp_path):
    torch.manual_seed(3)
    ours = tmp_path / "ours.psvnet"
    header = netfile.write(ours, ValueNet([24, 12]).to_file("flop_end", note="from PyTorch"))
    info = json.loads(engine("info", str(ours)))
    assert info["weights_sha256"] == header["weights_sha256"]
    assert info["kind"] == "flop_end" and info["hidden"] == [24, 12] and info["note"] == "from PyTorch"
    theirs = tmp_path / "theirs.psvnet"
    engine("random", "--kind", "turn", "--hidden", "20,10", "--seed", "4", "--out", str(theirs))
    net = netfile.read(theirs)
    assert net.kind == "turn" and net.hidden == [20, 10] and net.note == "made-up weights"
    # And the engine's network gives the engine's outputs in PyTorch.
    x = realistic_rows(30, 5)
    np.save(tmp_path / "x.npy", x)
    engine("forward", "--net", str(theirs), "--inputs", str(tmp_path / "x.npy"), "--out", str(tmp_path / "y.npy"))
    rust = np.load(tmp_path / "y.npy")
    assert np.abs(predict(ValueNet.from_file(net), x) - rust).max() < 1e-5


@needs_engine
def test_the_engines_forward_pass_is_pytorchs_on_1000_fixed_inputs(tmp_path):
    """Section 9, item 1: the engine's outputs equal PyTorch's on 1,000 fixed inputs to 1e-5.
    A network of PyTorch's own first weights (seed 9), three hidden layers so that every layer
    is cut into several of the engine's blocks of 64 outputs."""
    torch.manual_seed(9)
    model = ValueNet([320, 192, 96])
    path = tmp_path / "net.psvnet"
    netfile.write(path, model.to_file("turn"))
    x = realistic_rows(1000, 10)
    np.save(tmp_path / "x.npy", x)
    for threads in ("1", "3"):
        y = tmp_path / f"y{threads}.npy"
        engine("forward", "--net", str(path), "--inputs", str(tmp_path / "x.npy"), "--out", str(y), "--threads", threads)
    rust = np.load(tmp_path / "y1.npy")
    assert np.array_equal(rust, np.load(tmp_path / "y3.npy")), "the same on any number of threads"
    ours = predict(model, x)
    assert ours.shape == rust.shape == (1000, OUTPUTS)
    # The outputs are of the size the check needs to mean something.
    assert ours.std() > 0.01
    assert np.abs(ours - rust).max() < 1e-5


def synthetic(n: int, seed: int, teacher_seed: int = 11) -> Rows:
    """Rows labelled by a fixed small network, a third of the values unlabelled (and set to
    nonsense there)."""
    torch.manual_seed(teacher_seed)
    teacher = ValueNet([8])
    x = realistic_rows(n, seed)
    y = predict(teacher, x) * 5
    rng = np.random.default_rng(seed + 1)
    m = (rng.random((n, OUTPUTS)) > 0.33).astype(np.uint8)
    y = np.where(m == 1, y, 99.0).astype(np.float32)
    keys = rng.integers(-(2 ** 63), 2 ** 63 - 1, size=n, dtype=np.int64)
    meta = np.zeros((n, 8), dtype=np.int64)
    meta[:, 0] = np.arange(n)
    meta[:, 7] = keys
    return Rows("syn", x, y, m, meta)


def test_the_loss_counts_labelled_values_only():
    pred = torch.zeros(2, 3)
    y = torch.tensor([[1.0, 2.0, 50.0], [0.5, 0.0, -50.0]])
    m = torch.tensor([[1.0, 1.0, 0.0], [1.0, 0.0, 0.0]])
    # Huber with delta 1: 0.5 for 1, 1.5 for 2, 0.125 for 0.5; a mean over the three labels.
    assert float(masked_huber(pred, y, m, 1.0)) == pytest.approx((0.5 + 1.5 + 0.125) / 3)


def test_training_learns_ignores_unlabelled_values_and_repeats():
    rows = synthetic(600, 20)
    val = validation_rows(rows)
    tr, va = rows.take(np.flatnonzero(~val)), rows.take(np.flatnonzero(val))
    s = Settings(hidden=[32], seed=5, batch=64, epochs=12, patience=50, lr_patience=50, threads=1)
    model, report = train(tr, va, s, log=lambda line: None)
    losses = [e["validation_loss"] for e in report.epochs]
    assert losses[-1] < 0.5 * losses[0]
    assert report.best_validation_loss == min(losses)
    # Other nonsense where nothing is labelled changes nothing; the same seed, the same model.
    other = Rows("syn", rows.x, np.where(rows.m == 1, rows.y, -7.0).astype(np.float32), rows.m, rows.meta)
    model2, report2 = train(other.take(np.flatnonzero(~val)), other.take(np.flatnonzero(val)), s,
                            log=lambda line: None)
    assert [e["validation_loss"] for e in report2.epochs] == losses
    for a, b in zip(model.parameters(), model2.parameters()):
        assert torch.equal(a, b)


def with_best_responses(rows: Rows, seed: int, value: float | None = None) -> Rows:
    """``rows`` with a third of the unlabelled values made best responses' labels (code 2):
    the teacher's value, or ``value`` everywhere."""
    rng = np.random.default_rng(seed)
    m = rows.m.copy()
    two = (m == 0) & (rng.random(m.shape) < 0.5)
    m[two] = 2
    y = rows.y.copy()
    y[two] = 0.25 if value is None else value
    return Rows(rows.name, rows.x, y, m, rows.meta)


def test_a_best_responses_label_counts_with_its_weight():
    m = np.array([[1, 2, 0], [2, 0, 1]], dtype=np.uint8)
    assert label_weights(m, 1.0).tolist() == [[1, 1, 0], [1, 0, 1]]
    assert label_weights(m, 0.25).tolist() == [[1, 0.25, 0], [0.25, 0, 1]]
    assert label_weights(m, 0.0).tolist() == [[1, 0, 0], [0, 0, 1]]
    assert label_weights(m, 1.0).dtype == np.float32
    # The validation loss: the labels weighted as in training, and each kind alone.
    rows = with_best_responses(synthetic(120, 50), 51)
    torch.manual_seed(0)
    model = ValueNet([8])
    pred = predict(model, rows.x).astype(np.float64)
    h = np.abs(pred - rows.y)
    h = np.where(h <= 1.0, 0.5 * h * h, h - 0.5)
    s1, n1 = h[rows.m == 1].sum(), (rows.m == 1).sum()
    s2, n2 = h[rows.m == 2].sum(), (rows.m == 2).sum()
    for w in (1.0, 0.25, 0.0):
        v = validation_losses(model, rows, 1.0, w, batch=50)
        assert v["loss"] == pytest.approx((s1 + w * s2) / (n1 + w * n2), rel=1e-5)
        assert v["solved"] == pytest.approx(s1 / n1, rel=1e-5)
        assert v["best_response"] == pytest.approx(s2 / n2, rel=1e-5)
    # The range-weighted error is the solved labels' alone (a best response's has no weight).
    assert np.array_equal(weighted_error(rows.x, pred, rows.y, rows.m),
                          weighted_error(rows.x, pred, rows.y, np.where(rows.m == 2, 0, rows.m)))


def test_training_with_best_responses_at_weight_0_ignores_them():
    base = synthetic(300, 60)
    val = validation_rows(base)
    s = Settings(hidden=[16], seed=7, batch=64, epochs=3, patience=50, lr_patience=50, threads=1,
                 best_response_weight=0.0)

    def fit(rows, settings):
        tr, va = rows.take(np.flatnonzero(~val)), rows.take(np.flatnonzero(val))
        model, report = train(tr, va, settings, log=lambda line: None)
        return [p.detach().clone() for p in model.parameters()], report

    a, ra = fit(with_best_responses(base, 61, 5.0), s)
    b, _ = fit(with_best_responses(base, 61, -5.0), s)
    assert all(torch.equal(x, y) for x, y in zip(a, b))
    assert ra.settings["best_response_weight"] == 0.0
    assert all(math.isfinite(e["validation_loss_best_response"]) for e in ra.epochs)
    # At weight 1 they are learned from.
    s1 = Settings(**{**s.__dict__, "best_response_weight": 1.0})
    c, _ = fit(with_best_responses(base, 61, 5.0), s1)
    d, _ = fit(with_best_responses(base, 61, -5.0), s1)
    assert not all(torch.equal(x, y) for x, y in zip(c, d))


def test_training_stops_early_and_keeps_the_best_epoch():
    rows = synthetic(300, 30)
    val = validation_rows(rows)
    s = Settings(hidden=[64], seed=6, batch=32, lr=0.05, epochs=40, patience=3, lr_patience=1, threads=1)
    model, report = train(rows.take(np.flatnonzero(~val)), rows.take(np.flatnonzero(val)), s, log=lambda line: None)
    assert len(report.epochs) < 40
    assert len(report.epochs) - 1 - report.best_epoch == 3
    from tools.valuenet.train import validation_loss
    assert validation_loss(model, rows.take(np.flatnonzero(val)), 1.0) == pytest.approx(report.best_validation_loss)


def test_the_validation_split_is_one_state_in_ten_by_key():
    rows = synthetic(5000, 40)
    val = validation_rows(rows)
    assert 400 < val.sum() < 600
    # A state is on the same side in any subset.
    sub = rows.take(np.arange(1000, 3000))
    assert np.array_equal(validation_rows(sub), val[1000:3000])


def test_taking_rows_copies_nothing_and_a_batch_reads_the_rows_asked_for(tmp_path):
    rows = synthetic(300, 41)
    for s, a in zip(("x", "y", "m", "meta"), (rows.x, rows.y, rows.m, rows.meta)):
        np.save(tmp_path / f"syn-{s}.npy", a)
    loaded = load(tmp_path, "syn")
    assert isinstance(loaded.x, np.memmap)
    k = np.array([250, 3, 120, 7, 299])
    sub = loaded.take(k)
    assert sub.x is loaded.x and len(sub) == 5                   # no copy, only the rows' numbers
    sub2 = sub.take(np.array([4, 0, 2]))                          # rows 299, 250, 120
    x, y, m = sub2.batch(np.array([2, 0, 1]))                     # 120, 299, 250
    assert np.array_equal(x, rows.x[[120, 299, 250]]) and np.array_equal(y, rows.y[[120, 299, 250]])
    assert np.array_equal(m, rows.m[[120, 299, 250]])
    assert np.array_equal(sub2.col("key"), rows.meta[[299, 250, 120], META.index("key")])
    seen = np.concatenate([b[0] for b in sub.batches(2)])
    assert np.array_equal(seen, np.arange(5))


def test_the_size_rule_prefers_a_smaller_size_within_two_percent():
    order = ["S", "M", "L"]
    assert choose_size({"S": 1.0, "M": 0.9, "L": 0.89}, order) == "M"
    assert choose_size({"S": 0.915, "M": 0.9, "L": 0.95}, order) == "S"
    assert choose_size({"S": 1.0, "M": 0.95, "L": 0.9}, order) == "L"


def test_the_weighted_error_and_the_label_noise():
    x = np.zeros((1, INPUTS), dtype=np.float32)
    x[0, 0], x[0, 1] = 0.25, 0.75          # player 0: two combos
    x[0, NUM_COMBOS + 5] = 1.0             # player 1: one
    y = np.zeros((1, OUTPUTS), dtype=np.float32)
    pred = np.zeros((1, OUTPUTS), dtype=np.float32)
    pred[0, 0], pred[0, 1], pred[0, NUM_COMBOS + 5] = 2.0, 1.0, 3.0
    m = np.zeros((1, OUTPUTS), dtype=np.uint8)
    m[0, [0, 1, NUM_COMBOS + 5]] = 1
    # Player 0: 0.25 * 4 + 0.75 * 1 = 1.75; player 1: 9; half the sum.
    assert weighted_error(x, pred, y, m)[0] == pytest.approx((1.75 + 9) / 2)
    m[0, 1] = 0                             # combo 1 unlabelled: player 0's error is 4
    assert weighted_error(x, pred, y, m)[0] == pytest.approx((4 + 9) / 2)
    meta = np.zeros((1, 8), dtype=np.int64)
    meta[0, 0] = 7
    test = Rows("t-test", x, y, np.ones_like(m), meta)
    noise = Rows("t-noise", x, pred, np.ones_like(m), meta)
    out = label_noise(test, noise)
    assert out["examples"] == 1 and out["mean"] == pytest.approx((1.75 + 9) / 2)


def write_set(folder: Path, name: str, rows: Rows):
    for s, a in zip(("x", "y", "m", "meta"), (rows.x, rows.y, rows.m, rows.meta)):
        np.save(folder / f"{name}-{s}.npy", a)


@needs_engine
def test_the_command_line_trains_a_network_the_engine_plays(tmp_path, capsys):
    rows = synthetic(400, 50)
    write_set(tmp_path, "t-train", rows)
    write_set(tmp_path, "t-test", synthetic(60, 51))
    (tmp_path / "t.json").write_text(json.dumps({"kind": "turn", "data_sha256": "cd" * 32}))
    out = tmp_path / "t.psvnet"
    assert main(["train", "--data", str(tmp_path), "--set", "t-train", "--hidden", "16", "--seed", "3",
                 "--kind", "turn", "--out", str(out), "--epochs", "3", "--threads", "1", "--quiet"]) == 0
    report = json.loads(Path(str(out) + ".json").read_text())
    assert report["net"]["data_sha256"] == __import__("hashlib").sha256((tmp_path / "t.json").read_bytes()).hexdigest()
    assert len(report["epochs"]) == 3 and report["train_rows"] + report["validation_rows"] == 400
    info = json.loads(engine("info", str(out)))
    assert info["kind"] == "turn" and info["hidden"] == [16]
    capsys.readouterr()
    assert main(["evaluate", "--net", str(out), "--data", str(tmp_path), "--set", "t-test"]) == 0
    ev = json.loads(capsys.readouterr().out)
    assert ev["rows"] == 60 and ev["error"] > 0
    # The first 200 rows only (the learning curve's smaller set).
    out2 = tmp_path / "t-first.psvnet"
    assert main(["train", "--data", str(tmp_path), "--set", "t-train", "--hidden", "16", "--seed", "3",
                 "--kind", "turn", "--out", str(out2), "--epochs", "1", "--threads", "1", "--first", "200",
                 "--quiet"]) == 0
    r2 = json.loads(Path(str(out2) + ".json").read_text())
    assert r2["train_rows"] < 200 and r2["validation_rows"] == report["validation_rows"]
    capsys.readouterr()
    assert main(["choose", str(out) + ".json", str(out2) + ".json"]) == 0
    assert json.loads(capsys.readouterr().out)["chosen"] in (str(out), str(out2))
    loaded = load(tmp_path, "t-train")
    assert len(loaded) == 400
