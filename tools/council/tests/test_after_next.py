"""The rule of docs/research/runs/council/after_next/PLAN.md, as its reader applies it."""
import importlib.util
import math
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[3] / "docs/research/runs/council/after_next/read.py"


@pytest.fixture()
def reader(monkeypatch):
    """The reader under a name of its own. It loads a `read`, a `chips` and a `pays` of the folders beside it, which other tests know by the same names."""
    monkeypatch.setattr(sys, "path", list(sys.path))
    for name in ("read", "chips", "pays"):
        monkeypatch.delitem(sys.modules, name, raising=False)
    spec = importlib.util.spec_from_file_location("after_next_read", HERE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    yield module
    for name in ("read", "chips", "pays"):
        sys.modules.pop(name, None)


def leads(reader, x1, x2, more, worst=(0.0, 1.0), v1=1.0):
    """`x1` and `x2`: how many errors ahead of V1b, `more`: X2 ahead of X1. `worst`: a cell of X1's at one place. `v1`: both ahead of V1."""
    flat = {p: (0.0, 1.0) for p in reader.PLACES}
    return {("X1", "V1b"): ((x1, 1.0), flat | {"gut": worst}), ("X2", "V1b"): ((x2, 1.0), flat), ("X2", "X1"): ((more, 1.0), flat)} | {
        (x, v): ((v1 if v == "V1" else 1.0, 1.0), flat) for x in ("X1", "X2") for v in ("V1", "V0")}


def test_the_figure_is_half_the_folk_and_half_the_other_four(reader):
    cells = {"folk": (10.0, 2.0), "formula": (4.0, 1.0), "amateur": (0.0, 1.0), "learned": (0.0, 0.0), "gut": (4.0, 1.0)}
    figure, its = reader.choose(cells)
    assert figure == pytest.approx(6.0)
    assert its == pytest.approx(math.hypot(2.0, math.sqrt(3) / 4) / 2)


@pytest.mark.parametrize("x1, x2, more, worst, says", [
    (2.4, 2.4, 0.5, (0.0, 1.0), "neither"),
    (2.6, 2.4, 0.5, (0.0, 1.0), "X1"),
    (2.6, 3.0, 0.9, (0.0, 1.0), "X1"),
    (2.6, 3.0, 1.0, (0.0, 1.0), "X2"),
    (1.0, 2.6, 1.2, (0.0, 1.0), "X2"),
    (1.0, 2.6, 0.9, (0.0, 1.0), "neither"),
    (3.0, 1.0, -1.0, (-2.5, 1.0), "neither"),
    (3.0, 3.0, 0.0, (-2.4, 1.0), "X1"),
])
def test_the_rule(reader, x1, x2, more, worst, says):
    assert reader.answer(leads(reader, x1, x2, more, worst)).startswith(says)


def test_who_is_below_v1_stays_out(reader):
    assert reader.answer(leads(reader, 3.0, 3.0, 1.5, v1=-0.1)).startswith("neither")
    assert reader.answer(leads(reader, 3.0, 3.0, 1.5)) == "X2 goes on, if its trick is safe; else X1, if its own is"


def test_every_arm_is_known_by_its_words(reader, monkeypatch):
    monkeypatch.setattr(reader, "price", lambda folder, who: {"V1b": 0.17, "X1": 0.2, "X2": 0.21}[who])
    words = lambda who, place: "&".join(sorted(reader.expected("", who, place) - {"salt=1", "home=seat", "credit=7.5"}))
    assert words("V0", "folk") == "pays=0.06"
    assert words("V1", "formula") == "agree=off&bluffs=off&kinds=TDR&pays=0.15"
    assert words("X1", "gut") == "agree=off&bluffs=agree&kinds=GTDRP&pays=0.20"
    assert words("X1", "learned") == "agree=off&bluffs=agree&kinds=GR&pays=0.20"
    assert words("X2", "amateur") == "agree=off&bluffs=agree&kinds=GTDP&pays=0.21&pull=1:1:0.03"
