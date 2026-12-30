"""The accounts of docs/research/runs/council/alone/among_strangers/read.py, against sums done by hand."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

AT = Path(__file__).parents[3] / "docs/research/runs/council/alone/among_strangers/read.py"
spec = importlib.util.spec_from_file_location("among_strangers", AT)
read = importlib.util.module_from_spec(spec)
spec.loader.exec_module(read)


def share(form, many, hands=100, gave=0.0, most=5):
    return read.struck(form, np.full((1, hands), gave), np.full((1, hands), many), most, 0.0)[0] * hands


def test_a_credit_lasts_as_many_hands_as_it_pays():
    # 7.5 at 0.06 for each council counted, and 60 / many at 0.19 for each, squared
    assert share("today", 5) == 25
    assert share("lent-rise-0.02", 5) == 2      # 12 at 4.75
    assert share("lent-rise-0.02", 1, 1000) == 315  # 60 at 0.19
    assert share("today", 5, most=4) == 0


def test_gifts_open_it_again():
    assert share("lent-rise-0.02", 5, gave=4.75) == 100
    assert share("today", 5, gave=0.30) == 100


def test_both_strangers_count_the_same():
    middle, error = read.both({"3": [1.0, 3.0], "4": [0.0] * 50})
    assert middle == pytest.approx(1.0) and error == pytest.approx(0.5)
