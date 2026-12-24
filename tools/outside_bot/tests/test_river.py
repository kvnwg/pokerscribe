"""The reading of docs/research/runs/outside_bot/river/PLAN.md: its rule, and what it does with parts of a run."""
import importlib.util
import os

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "..", "..", "..", "docs", "research", "runs", "outside_bot", "river", "read.py")
spec = importlib.util.spec_from_file_location("river_read", PATH)
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)


def got(ours=(3.0, 0.5), copies=(1.0, 0.5), formula=(1.0, 0.5), amateur=(1.0, 0.5), learned=(1.0, 0.5), **more):
    figures = {"ours": ours, "copies": copies, "formula": formula, "amateur": amateur, "learned": learned}
    out = {t: {"n": {**R.STRONG, **R.WEAK}[t], "d": d, "se": se, "file": 0.0, "illegal": 0} for t, (d, se) in figures.items()}
    for t, fields in more.items():
        out[t.rstrip("_")].update(fields)
    return out


@pytest.mark.parametrize("figures, word, why", [
    ({}, "passes", None),
    ({"ours": (0.8, 0.5), "copies": (0.8, 0.5)}, "fails", "strong"),        # 0.80 is less than 2.5 errors of 0.354
    ({"ours": (-0.1, 0.5), "copies": (6.0, 0.5)}, "fails", "copies"),       # a win among copies only
    ({"amateur": (0.1, 0.5)}, "passes", None),
    ({"amateur": (0.0, 0.5)}, "fails", "amateur"),
    ({"ours_": {"n": 2199}}, "not finished", "ours"),
    ({"learned_": {"illegal": 1}}, "stopped", "illegal"),
])
def test_the_rule(figures, word, why):
    said, reasons = R.verdict(got(**figures))
    assert said == word and (why is None) == (not reasons) and (why is None or any(why in r for r in reasons))


def test_parts_are_put_together_session_by_session():
    def line(first, a, b):
        return {"round": f"ours-{first}", "table": "ours", "first": first, "sessions": len(a), "kept": [a, b], "illegal": [0, 0]}
    parts = [line(0, [1.0, 2.0], [2.0, 5.0]), line(2, [0.0], [-1.0])]
    t = R.tables(parts)["ours"]
    assert (t["n"], t["d"], t["file"]) == (3, 1.0, 1.0) and abs(t["se"] - (4 / 3) ** 0.5) < 1e-12
    assert R.tables(parts + parts[:1])["ours"]["d"] == 1.0                   # the same line twice counts once
    with pytest.raises(ValueError, match="twice"):
        R.tables(parts + [line(2, [0.0], [7.0])])
    with pytest.raises(ValueError, match="kept"):
        R.tables([{**line(0, [1.0], [2.0]), "sessions": 2}])
