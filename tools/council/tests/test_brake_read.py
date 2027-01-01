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


EVE = importlib.util.spec_from_file_location("evenings_read", HERE.parent / "evenings/read.py")
E = importlib.util.module_from_spec(EVE)
EVE.loader.exec_module(E)


def evenings(ahead, noise=1.0, seed=1):
    """An arm's figures: `ahead` of a shared run of luck at each of the four tables."""
    luck, own = random.Random(7), random.Random(seed)
    return {k: {e: (luck.gauss(0, 9) + ahead[i] + own.gauss(0, noise), 0, 0, 0) for e in range(1000, 1080)} for i, k in enumerate(E.panel.TABLES)}


def test_the_rule_of_the_whole_evenings():
    base = evenings([1.5] * 4, seed=2)
    goes = lambda **arms: E.goes_on({"lean-half": base, **{a.replace("_", "-"): x for a, x in arms.items()}})[0]
    level, more, less = evenings([1.5] * 4, seed=3), evenings([2.5] * 4, seed=4), evenings([0.5] * 4, seed=5)
    assert goes(half_inside=level) == "half-inside"      # the brake inside need only not be behind
    assert goes(half_inside=less) == "lean-half"
    assert goes(most_inside=level) == "lean-half"      # more trust has to win more
    assert goes(half_inside=level, most_inside=more) == "most-inside"
    assert goes(most_inside=more, nearly_inside=evenings([2.5] * 4, seed=6)) == "most-inside"      # level with each other: the smaller share
    assert goes(half_inside=level, half_all=evenings([1.5] * 4, seed=8)) == "half-all"      # level: the brake on the flop too
    assert goes(half_inside=level, half_ends=evenings([1.5] * 4, seed=10)) == "half-inside"      # level: without the round's end
    assert goes(half_inside=level, most_ends=more) == "most-ends"
    assert goes(most_inside=evenings([4, 4, 4, -1], seed=9)) == "lean-half"      # behind at one table
    said = E.goes_on({"lean-half": base, "most-inside": more})[1]
    assert any("MAY" in x for x in said) and said[-1] == "most-inside GOES ON"


TURN = importlib.util.spec_from_file_location("turn_read", HERE.parent / "turn_read.py")
T = importlib.util.module_from_spec(TURN)
TURN.loader.exec_module(T)


def test_the_rule_of_the_turn(tmp_path, capsys):
    assert T.yes((0.3, 0.1), [(0.3, 0.17)] * 3) == "YES"
    assert T.yes((0.3, 0.1), [(0.9, 0.17), (0.6, 0.17), (-0.6, 0.17)]) == "NO"      # behind at one table
    assert T.yes((0.0, 0.07), [(0.0, 0.12)] * 3) == "NO"                            # too little to care
    assert T.yes((0.1, 0.1), [(0.1, 0.17)] * 3) == "NOT SURE"
    assert T.brake((0.0, 0.05), [(0.0, 0.09)] * 3) == "IT COSTS NOTHING"
    assert T.brake((-0.5, 0.1), [(-0.5, 0.17)] * 3) == "IT COSTS"
    assert T.brake((-0.2, 0.1), [(-0.2, 0.17)] * 3) == "NOT SURE"
    # Rows as strong_map writes them: two hands of 100 with a turn decision, where the second move pays 2 blinds more; today never makes it, a half of the time, b always.
    for t in T.TABLES:
        rows = [{"hand": h, "street": 2, "b": [1, 0], "v": [0, 2], "c": [[0.5, 0.5], [0, 1], [0.5, 0.5], [0, 1], [0, 1]]} for h in (3, 7)] + [{"done": True, "hands": 100, "seconds": 1}]
        (tmp_path / f"{t}-0.jsonl").write_text("\n".join(json.dumps(r) for r in rows))
    T.main(str(tmp_path), "1")
    said = capsys.readouterr().out
    assert "| a: half, today's brake | +2.00" in said and "| b: a, and he goes on from the end as our file does | +4.00" in said and "| the round's end: b less a | +2.00" in said
    T.main(str(tmp_path), "1", "noise")
    assert "+2.00" not in capsys.readouterr().out


BEFORE = importlib.util.spec_from_file_location("before_read", HERE.parents[1] / "strong_map/before_read.py")
B = importlib.util.module_from_spec(BEFORE)
BEFORE.loader.exec_module(B)


def test_the_rule_before_the_flop(tmp_path, capsys):
    say = lambda every, raised, less: B.verdict({"all": every, "raised": raised, "all less raised": less})[0]
    good, little, none, behind = [(1.0, 0.2)] * 3, [(0.6, 0.5)] * 3, [(0.0, 0.1)] * 3, [(2.0, 0.2), (2.0, 0.2), (-0.5, 0.2)]
    assert say(good, good, none) == "raised GOES ON"
    assert say([(2.0, 0.2)] * 3, good, good) == "all GOES ON"
    assert say(behind, good, good) == "raised GOES ON"      # behind at one table
    assert say(none, none, none) == "NOTHING GOES ON"
    assert say(none, little, none).startswith("NOT SURE")
    # One spot that comes in every second hand facing a raise, one in every fourth where nobody has raised; folding is the file's way, and a call or a limp is worth a blind more.
    row = lambda raises, k, paid, **more: {"raises": raises, "k": k, "came": k, "behind": 100.0, "moves": ["f", "c", "r300", "r10000"], "x": 3, "bot": {"seen": [9.0, 0.1]},
                                            "leads": [[[0, 0], [1.0, 0.1], [0.5, 0.1], [9.0, 0.1]]] * 5, "paid": [[0, 0], [paid, 0.01], [0.0, 0.01], [5.0, 0.01]], **more}
    rows = [row(1, 500, 1.0), row(0, 250, -0.4), row(1, 9, 1.0, leads=[None] * 5), {"done": True, "hands": 1000}]
    for t in B.TABLES:
        (tmp_path / f"before-{t}.jsonl").write_text("\n".join(json.dumps(r) for r in rows))
    B.main(str(tmp_path))
    said = capsys.readouterr().out
    assert "| all | 75.0 | +40.00" in said and "| raised | 50.0 | +50.00" in said and "| all less raised |  | -10.00" in said      # all-ins are never picked
    assert "| a raise | +50.00" in said and "| nothing | -10.00" in said and "raised GOES ON" in said
    B.main(str(tmp_path), True)
    said = capsys.readouterr().out
    assert "+" not in said and "GOES ON" not in said
