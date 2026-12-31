"""The reader of docs/research/runs/council/draws (the word `draws=real` less B without it): what it reads, and the rules that were written before the first hand."""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[3] / "docs/research/runs/council/draws"
spec = importlib.util.spec_from_file_location("false_draws_read", HERE / "read.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
B = "salt=1&home=seat&pays=0.19"


def block(folder, name, first, gain, sessions=100, noise=6.0):
    """`gain` bb/100 more with the word, give or take, in sessions of 300 hands; the columns are big blinds of the whole session."""
    lines = ["arm,session,hands,priced,played"]
    for s in range(first, first + sessions):
        wave = noise if s % 2 else -noise
        lines += [f"plain,{s},300,0,30", f"{B},{s},300,60,{90 + s % 3}", f"{B}&draws=real,{s},300,{60 + 3 * (gain + wave)},{90 + s % 3 + 3 * gain}"]
    (folder / f"{name}-{first}.csv").write_text("\n".join(lines) + "\n")


def tables(folder, three=5.0, folk=0.0, strong=0.0, gut=0.0, mixed=0.0, sessions=100):
    for t in R.THREE:
        block(folder, f"weak5-{t}", 150000, three, sessions)
    for name, gain in (("weak5-folk", folk), ("weak5-gut", gut), ("strong-small", strong), ("strong-second", strong)):
        block(folder, name, 150000, gain)
    for weak in (2, 3):
        block(folder, f"weak{weak}-formula", 150000, mixed)
        (folder / f"weak{weak}-formula-150000.csv").rename(folder / f"weak{weak}-formula-150000-small.csv")


def test_figures_are_bb_a_hundred_hands_on_the_same_cards(tmp_path, capsys):
    tables(tmp_path)
    rows = R.read([tmp_path])
    assert {k: len(v) for k, v in rows.items()} == {**{("5", t): 100 for t in (*R.THREE, "folk", "gut")}, ("0", "small"): 100, ("0", "second"): 100, ("2", "formula"): 100, ("3", "formula"): 100}
    over, chips, word, word_chips = rows["5", "formula"].mean(axis=0)
    assert (over, word, word_chips) == pytest.approx((20, 5, 5)) and chips == pytest.approx(20, abs=1)
    R.main([str(tmp_path)])
    said = capsys.readouterr().out
    assert "the three, five weak                      +5.00 ± 0.35" in said and said.rstrip().endswith("\nWORTH TAKING")


@pytest.mark.parametrize("change, rule", [
    ({"three": 2.9}, "the three"), ({"folk": -0.7}, "the folk"), ({"strong": -0.6}, "five strong"), ({"gut": -1.6}, "nowhere else"), ({"mixed": -1.6}, "nowhere else")])
def test_each_rule_can_stop_it(tmp_path, capsys, change, rule):
    tables(tmp_path, **change)
    R.main([str(tmp_path)])
    said = capsys.readouterr().out.splitlines()
    assert [x for x in said if x.startswith("NO ")][0].startswith(f"NO   {rule}") and said[-1] == "not worth taking by the rules"
    assert sum(x.startswith("NO ") for x in said) == 1


def test_no_figure_before_there_are_enough_sessions(tmp_path, capsys):
    tables(tmp_path, sessions=R.LEAST - 1)
    R.main([str(tmp_path)])
    few = capsys.readouterr().out
    assert "No figure" in few and "±" not in few and "+" not in few


def test_a_block_that_is_there_twice_is_refused(tmp_path):
    for folder in ("a", "b"):
        (tmp_path / folder).mkdir()
        block(tmp_path / folder, "weak5-formula", 150000, 1.0)
    with pytest.raises(AssertionError, match="twice"):
        R.read([tmp_path])
