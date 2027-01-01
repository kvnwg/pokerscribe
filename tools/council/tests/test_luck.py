"""The reading of docs/research/runs/council/rest/LUCK.md: what is left of a gain's spread once the luck that other figures know is taken off."""
import importlib.util, os, random

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
spec = importlib.util.spec_from_file_location("read_luck", os.path.join(ROOT, "docs/research/runs/council/rest/luck/read.py"))
read = importlib.util.module_from_spec(spec); spec.loader.exec_module(read)


def spreads(rows):
    n, q = len(rows), len(rows[0])
    means = [sum(r[i] for r in rows) / n for i in range(q)]
    return [[sum((r[i] - means[i]) * (r[j] - means[j]) for r in rows) / (n - 1) for j in range(q)] for i in range(q)]


def made(n=4000):
    """A gain of which the last bets of the two moves tell three quarters, and the same gain with half its own noise."""
    dice, rows = random.Random(1), []
    for _ in range(n):
        a, b, noise = dice.gauss(0, 1), dice.gauss(0, 1), dice.gauss(0, 1)
        told = (a - b) * (1.5 ** 0.5)
        rows.append([told + noise, a, 0.0, 0.0, b, 0.0, 0.0, told + noise / 2])
    return spreads(rows)


def test_the_weight_is_fitted_and_its_price_is_paid():
    c = made()
    last, boards, both = read.WAYS.values()
    assert abs(read.left(c, last, cheap=None) / c[0][0] - 0.25) < 0.02
    assert read.left(c, last, cheap=None) < read.left(c, last) < read.left(c, last, cheap=500)
    assert read.left(c, boards) == c[7][7] < c[0][0]
    assert abs(read.left(c, both, cheap=None) / c[0][0] - 0.25 / 4) < 0.01


def test_a_figure_that_never_changes_tells_nothing():
    c = [[float(i == j == 0) * 4 for j in range(8)] for i in range(8)]
    assert abs(read.left(c, read.WAYS["1. the last bet"]) / 4 - 1) < 0.02


def test_no_figure_before_all_evenings_are_there(tmp_path, capsys, monkeypatch):
    (tmp_path / "formula-300.csv").write_text("")
    monkeypatch.setattr("sys.argv", ["read.py", str(tmp_path)])
    read.main()
    assert capsys.readouterr().out == "NOT YET: 1 of 40 evenings\n"
