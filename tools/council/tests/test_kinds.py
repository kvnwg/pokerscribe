"""The arithmetic of docs/research/runs/council/kinds/rise.py: what one more kind of model brings."""

import csv
import importlib.util
import os

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "..", "..", "..", "docs", "research", "runs", "council", "kinds", "rise.py")
spec = importlib.util.spec_from_file_location("council_kinds_rise", PATH)
rise = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rise)


def test_a_step_is_the_mean_of_its_choices_session_by_session(tmp_path, capsys):
    columns = ["table", "tables", "seed", "session", "hands", "arm", "played", "priced", "illegal"]
    rows = []
    for maker, kinds in (("formula", "TDR"), ("amateur", "GTD")):
        a, b, c = kinds
        for session, more in enumerate((1, 3)):
            base = "salt=1&home=seat&agree=off"
            wins = {f"{base}&kinds={kinds}": 10 + more, "plain": 0, f"{base}&pull=1:1:0.03&kinds={kinds}": 99, f"{base}&pays=0.06&credit=7.5&kinds={kinds}": 5}
            for pair, win in ((a + b, 4), (a + c, 6), (b + c, 8)):
                wins[f"{base}&deals=1.5&kinds={pair}"] = win
            rows += [[maker, 1, 2, session, 300, arm, 0, 3 * win, 0] for arm, win in wins.items()]
    path = tmp_path / "rows.csv"
    with open(path, "w", newline="") as f:
        csv.writer(f).writerows([columns] + rows)
    read = rise.read([path, path])
    # Three kinds win 11 and 13, the pairs 6 on average: 5 and 7 more.
    assert rise.step(read, "formula", (3,), (2, 1.5)) == pytest.approx((6, 1, 2))
    assert rise.step(read, "formula", (3, 1.0, True), None) == pytest.approx((5, 0, 2))
    assert rise.step(read, "formula", (3,), (2,)) is None, "the pairs with their usual deals weren't played"
    rise.sys.argv = ["rise.py", str(path)]
    rise.main()
    out = capsys.readouterr().out
    assert "together    +6.0 ±  0.7, +8.5 errors" in out and "formula: D    +6.0 ±  1.0 (2)" in out
