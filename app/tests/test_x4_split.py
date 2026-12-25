"""Route L's x4 split (docs/research/runs/s1b/limp_review/design/x4_split.py): the split's rules
on synthetic rows, and a round trip through compare.py whose every hand the replay reproduces."""

import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SCRIPT = os.path.join(ROOT, "docs", "research", "runs", "s1b", "limp_review", "design", "x4_split.py")


def load():
    spec = importlib.util.spec_from_file_location("x4_split", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_the_split_on_synthetic_rows():
    assert load().selftest() == 0


def test_the_replay_reproduces_a_saved_comparison():
    assert load().selftest_replay() == 0


def test_an_own_limp_from_utg_is_off_l2s_tree_and_from_the_button_on_it():
    x = load()
    folds = [("UTG", "bot", "fold"), ("HJ", "bot", "fold"), ("CO", "bot", "fold")]
    utg = x._row("UTG", [], "preflop", "first in", ("fold", 0), ("call", 1), 1.0)
    btn = x._row("BTN", folds, "preflop", "first in", ("raise", 2.5), ("call", 1), 1.0)
    assert x.group(utg) == "Route L's own limp parts them, off L2's tree"
    assert x.group(btn) == "Route L's own limp parts them, on L2's tree"
