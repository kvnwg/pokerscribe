"""The rules by which the runs of docs/research/runs/lean_on_several are read, tried on made-up rows: what is a yes, a no, and what goes to the owner."""
import importlib.util
import json
import pathlib
import random

import pytest

HERE = pathlib.Path(__file__).resolve().parents[3] / "docs/research/runs/lean_on_several/brake_read.py"
SPEC = importlib.util.spec_from_file_location("brake_read", HERE)
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)
LEVEL = [(0.1, 0.1)] * 3


def test_the_rule_of_the_brake():
    assert R.answer((-9, 1), (0.1, 0.1), LEVEL) == "YES"
    assert R.answer((-9, 1), (-0.9, 0.1), [(-0.9, 0.2)] * 3).startswith("NO: we lose")
    assert R.answer((-1.5, 0.1), (0.1, 0.1), LEVEL).startswith("NO: the enemy")
    assert R.answer((-9, 4), (0.1, 0.1), LEVEL).startswith("BETWEEN")      # three errors are asked
    assert R.answer((-9, 1), (0.1, 0.1), [(0.8, 0.1), (0.8, 0.1), (-1.3, 0.1)]).startswith("BETWEEN")      # one table far behind


def test_the_rule_for_leaning_more():
    assert R.go_on((-3, 1), (1.2, 0.2), [(1.2, 0.3)] * 3) == "YES"
    assert R.go_on((-1.9, 1), (1.2, 0.2), [(1.2, 0.3)] * 3).startswith("NOT SURE")
    assert R.go_on((2.1, 1), (1.2, 0.2), [(1.2, 0.3)] * 3).startswith("the owner's")
    assert R.go_on((-3, 1), (0.4, 0.2), [(0.4, 0.3)] * 3).startswith("NO")      # not 2.5 errors
    assert R.go_on((-3, 1), (1.2, 0.2), [(2.0, 0.3), (2.0, 0.3), (-0.7, 0.3)]).startswith("NO")      # behind at one table


def rows(folder, ways, shift):
    folder.mkdir()
    for t in R.TABLES:
        rng, lines = random.Random(t), []
        for number in range(2):
            rivers = []
            for deal in range(0, 1000, 9):
                base, beats = rng.gauss(0, 900), rng.gauss(300, 300)
                rivers.append({"deal": deal, "values": [base + 100 * shift.get(w, (0, 0))[1] for w in ways], "attack": [[beats + 100 * shift.get(w, (0, 0))[0], 0, 0] for w in ways]})
            lines.append(json.dumps({"number": number, "hands": 1000, "failed": 0, "seconds": 9, "rivers": rivers}))
        (folder / f"{t}-0.jsonl").write_text("\n".join(lines) + "\n")
    return str(folder)


def test_more_is_held_against_both_forms_river_by_river(tmp_path, capsys):
    # 112 rivers in 1,000 hands: a blind a river is 11.2 in 100 hands, and without noise the errors come from the hands that have no river
    inside = rows(tmp_path / "inside", R.INSIDE, {"a": (0.2, 0.1), "g": (-1, 0.1)})
    more = rows(tmp_path / "more", R.MORE, {"j": (-1, 0.1), "k": (-0.5, 0.3), "l": (1, 0.4)})
    R.more(more, inside, False)
    said = capsys.readouterr().out
    part = {x[:4].strip(): x for x in said.split("lean ")[1:]}
    assert part["0.65"].count("NO: it doesn't win more") == 2
    assert part["0.75"].count(": YES") == 2 and "W less g: +2.2" in part["0.75"]
    assert part["0.9:"].count("the owner's") == 2
    R.more(more, inside, True)
    assert "YES" not in (quiet := capsys.readouterr().out) and "+" not in quiet
    with pytest.raises(AssertionError, match="today's thinking came out otherwise"):
        R.more(rows(tmp_path / "other", R.MORE, {"today": (0, 0.5)}), inside, False)
