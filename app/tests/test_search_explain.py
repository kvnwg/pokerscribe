"""The program that reads the rows which decide nothing (docs/research/runs/search_road/programs/explain.py), on made-up rows."""

import datetime
import importlib.util
import json
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("explain", ROOT / "docs/research/runs/search_road/programs/explain.py")
explain = importlib.util.module_from_spec(spec)
spec.loader.exec_module(explain)

LATE = datetime.datetime(2026, 12, 26, 9, 0, 1, tzinfo=datetime.timezone.utc)
HANDS = 20


def lines(means, n=40, first=0, odd=0, chips=0.0):
    """n table numbers. means: an arm's win a hand; all arms share the luck of a table number, so a difference has no error."""
    out = []
    for i in range(first, first + n):
        luck = 3 if i % 2 else -3
        arms = [
            {"ways": [0, 0, (m + luck) * HANDS], "streets": [0, (m + luck) * HANDS, 0, 0], "chips": (m + luck + chips + (1 if i % 4 < 2 else -1)) * HANDS, "odd": odd, "thinking": 40.0, "decisions": 10}
            for m in means
        ]
        out.append(json.dumps({"number": i, "hands": HANDS, "arms": arms, "each": [[[300, 2.0, 0, 0], [300, 0.0, 0, 0]] for _ in means]}))
    return out


def said(tmp_path, capsys, now=LATE, **rows):
    for row, x in rows.items():
        (tmp_path / f"{row.replace('_', '-')}-0-{len(x)}.jsonl").write_text("\n".join(x) + "\n")
    code = explain.main([str(tmp_path)], now)
    return code, capsys.readouterr().out


def test_nothing_is_opened_before_its_time(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(explain, "parse", lambda *a: pytest.fail("a row was opened"))
    code, out = said(tmp_path, capsys, LATE.replace(hour=8), told=lines([5.0]))
    assert code == 2 and "NOT YET" in out and "told 40" in out


def test_told_is_set_beside_full_on_the_numbers_both_have(tmp_path, capsys):
    code, out = said(tmp_path, capsys, outside=lines([2.0, 1.5], n=40), told=lines([5.0], n=30, first=20))
    assert code == 0
    assert "told minus full, the same 400 hands: +3.00 ± 0.00   flop +3.00 ± 0.00" in out
    assert "full minus river" in out and "+0.50 ± 0.00" in out
    assert "4.0 s a decision" in out and "p50 2.0 s" in out and "40 such hands" in out


def test_the_other_ways_to_play_the_turn_and_the_blind_share_stand_beside_full(tmp_path, capsys):
    _, out = said(tmp_path, capsys, slow_turn=lines([2.0, 2.25]), guess=lines([1.0, 2.0, 3.0, 2.5]))
    for x in ["turn to its end minus full", "+0.25 ± 0.00", "blind 0.05 minus full", "-1.00 ± 0.00", "blind 0.5 minus full", "+1.00 ± 0.00"]:
        assert x in out


@pytest.mark.parametrize("wrong, words", [({"odd": 1}, "told: odd is 40"), ({"chips": 9.0}, "told: the chips are")])
def test_a_row_with_a_broken_instrument_is_named_and_not_read(tmp_path, capsys, wrong, words):
    _, out = said(tmp_path, capsys, outside=lines([2.0, 1.5]), told=lines([5.0], **wrong))
    assert "THE INSTRUMENT FIRST" in out and words in out and "told minus full" not in out and "+5.00" not in out
