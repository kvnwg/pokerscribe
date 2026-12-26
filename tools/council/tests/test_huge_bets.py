"""The arithmetic of docs/research/runs/council/huge_bets/: what the council believed its huge bets would win, and what they won."""

import importlib.util
from pathlib import Path

import numpy as np
import pytest

FOLDER = Path(__file__).resolve().parents[3] / "docs" / "research" / "runs" / "council" / "huge_bets"
spec = importlib.util.spec_from_file_location("huge_bets_read", FOLDER / "read.py")
read = importlib.util.module_from_spec(spec)
spec.loader.exec_module(read)

HEAD = ("arm,session,hand,street,live,pot,bet,ours_in,home,move,beats,file_chance,file_most,bb,at_once,won,won_home,fold,fold_home,gain,error,worth,worth_home,"
        "told_fold,told_fold_home,gain_2,error_2,worth_2,worth_home_2,told_fold_2,told_fold_home_2")


def bet(session, move="R1000", street=1, pot=300, **more):
    """The pot is 3 bb. Believed: called half of the time, for -2 then. True: a quarter of the time, for -13. The file's move brings 0 and truly 1."""
    x = dict(arm=1, session=session, hand=0, street=street, live=1, pot=pot, bet=0, ours_in=0, home="X", move=move, beats=0.9, file_chance=0, file_most=0,
             bb=-2.0, at_once=3.0, won=-1.0, won_home=1.0, fold=0.75, fold_home=0, gain=2.0, error=1, worth=2, worth_home=0,
             told_fold=0.5, told_fold_home=0, gain_2=0.5, error_2=1, worth_2=0.5, worth_home_2=0.0, told_fold_2=0.5, told_fold_home_2=0)
    return ",".join(str(v) for v in (x | more).values())


def write(folder, rows, prefix="huge", kind="diary"):
    for table in read.TABLES:
        for k in read.FROM:
            (folder / f"{prefix}-{table}-{k:03d}.{kind}.csv").write_text("# 0 plain\n" + HEAD + "\n" + "\n".join(rows(k)) + "\n")


def test_the_parts_add_up(tmp_path):
    write(tmp_path, lambda k: [bet(k + i) for i in range(20)] + [bet(k, move="R900"), bet(k, street=0), bet(k, move="C")])
    huge, others = read.moves(tmp_path, "folk")
    assert len(huge["bb"]) == 60 and len(others["bb"]) == 6  # 9 bb into 3 isn't more than three pots, and before the flop nothing counts.
    believed, anew, won, luck, calls, brings, home = read.parts(huge)
    assert (believed, anew, won, luck, home) == pytest.approx((2, 0.5, -2, 1.5, 1))
    # Somebody stays in 0.5 of the time for 5 less than the pot, truly 0.25 of the time for 16 less.
    assert calls == pytest.approx(-0.25 * (5 + 16) / 2) and brings == pytest.approx(0.375 * (16 - 5))
    assert luck + calls + brings + home == pytest.approx(believed - won)
    assert read.when_called(huge) == pytest.approx([-2, -13])
    assert read.gap_and_parts(huge) == pytest.approx([4, luck, calls, brings, home])


def test_the_error_goes_by_session():
    x = {"session": np.repeat([1, 2, 3, 4], 5), "a": np.repeat([1.0, 2, 3, 6], 5)}
    value, error = read.jackknife(x, lambda x: np.array([x["a"].mean()]))
    assert value == [3] and error[0] == pytest.approx(np.std([1, 2, 3, 6], ddof=1) / 2)


def test_the_culprit_is_big_sure_and_nowhere_the_other_way():
    small = np.array([0.5, 0.1, 0.1, 0.1, 0.1])
    luck = (np.array([4.0, 3, 0.2, 0.6, 0.2]), small)
    assert read.PARTS[read.culprit(dict.fromkeys("abcd", luck))] == "the luck of the choice"
    assert read.culprit({"a": luck, "b": luck, "c": luck, "d": (np.array([4.0, -1, 2, 2, 1]), small)}) is None
    even = (np.array([4.0, 1, 1, 1, 1]), small)
    assert read.culprit(dict.fromkeys("abcd", even)) is None
    unsure = (np.array([4.0, 3, 0.2, 0.6, 0.2]), np.array([3, 3, 0.1, 0.3, 0.1]))
    assert read.culprit(dict.fromkeys("abcd", unsure)) is None


def test_the_moves_must_be_the_old_ones(tmp_path):
    rows = lambda k: [bet(k), bet(k + 1), bet(k, arm=2)]
    write(tmp_path, rows)
    write(tmp_path, rows, "chips", "moves")
    assert read.same(tmp_path, tmp_path) == 24
    write(tmp_path, lambda k: [bet(k), bet(k + 1, bb=-2.0001)], "chips", "moves")
    with pytest.raises(AssertionError):
        read.same(tmp_path, tmp_path)


def test_two_runs_are_compared_move_by_move(tmp_path):
    for name, rows in (("a", lambda k: [bet(k), bet(k + 1), bet(k + 2, move="C")]), ("b", lambda k: [bet(k), bet(k + 1, move="R1100"), bet(k + 2, move="C"), bet(k + 3, move="F")])):
        (tmp_path / name).mkdir()
        write(tmp_path / name, rows)
    assert read.not_shared(tmp_path / "a", tmp_path / "b") == dict.fromkeys(read.TABLES, [9, 3, 6, 6, 3, 3])


def test_the_tables_can_be_written(tmp_path, capsys):
    luck = np.random.default_rng(1)
    write(tmp_path, lambda k: [bet(k + i, move=m, gain=luck.uniform(1, 20)) for i in range(40) for m in ("R1000", "R600")])
    read.show_huge(tmp_path)
    out = capsys.readouterr().out
    assert "The culprit: the luck of the choice" in out and "too high at: formula, amateur, learned, folk" in out and "| up to 5 bb |" in out
