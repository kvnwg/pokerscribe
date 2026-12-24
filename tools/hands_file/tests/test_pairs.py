"""The reader of the bigger tree's six pairs (docs/research/runs/trainer_hands/pairs/pairs.py) on made-up figures: each rule can fail by itself."""
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("pairs", ROOT / "docs/research/runs/trainer_hands/pairs/pairs.py")
pairs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pairs)


def pair(m, gaps=None, strong=0.0, attacker=0.0, off=0.01):
    """One machine's figures: the bigger tree 3 ahead everywhere unless ``gaps`` says otherwise, a little luck that sums to 0 over six machines."""
    luck = (m - 3.5) / 10
    s, order = 1317461 + 20 * (m - 1), pairs.TEN[:7] + pairs.OFF
    seeds = {**dict.fromkeys(pairs.WEAK, 1316685 + m), **dict(zip(order, [*range(s + 5, s + 12), *range(s + 12, s + 15)]))}
    free = {t: {"gap": [(gaps or {}).get(t, 3.0) + luck, 0.5], "seed": seeds[t], "sessions": 1500 if t in ("minraise", "raise") else 4000, "seconds": 1,
                **{x: {"bb_per_100": [10, 1], "off_tree_share": off if x == "mwi" else 0.0, "illegal_at_the_table": 0,
                       "first_in_fold_limp_raise": [[0.8, 0.1, 0.1]] * 6} for x in ("lean", "mwi")}} for t in pairs.TEN + pairs.OFF}
    pots = {p: {"mwi": [30 + attacker, 1.0], "lean": [30, 1.0], "gap": [attacker + luck, 1.0]} for p in pairs.POTS}
    files = [{"seconds": x, "rounds": 3e7, "visited": 1e8, "highest": 0.02, "at_floor": 0.01} for x in (1200, 2401)]
    train = {"stranger": {"gb": 2.0, "files": [{**files[0], "seconds": 900}]}, **{x: {"gb": 9.0, "files": files} for x in ("mwi", "lean")}}
    return {"machine": m, "missing": [], "tables": {"k60": "a", "k60s": "b"}, "train": train, "free": free, "fcpa6": pots,
            "among": {"mwi-1": [7.0, 0.1], "lean-1": [8.0, 0.1], "mwi-2": [9.0 + strong + luck, 0.1], "lean-2": [9.0, 0.1]}}


def answer(tmp_path, capsys, made):
    for p in made:
        (tmp_path / f"pair-{p['machine']}.json").write_text(json.dumps(p))
    code = pairs.read(str(tmp_path))
    text = capsys.readouterr().out
    return code, text, [line for line in text.splitlines() if line.startswith("ANSWER")][0]


def six(**k):
    return [pair(m, **k) for m in range(1, 7)]


def test_all_rules_hold(tmp_path, capsys):
    code, text, said = answer(tmp_path, capsys, six())
    assert code == 0 and "PART B HOLDS. Part A" in said and "NO" not in text.split("The rules")[1]
    assert "| Ten weaker tables |" in text and "**+3.00 ± 0.08**" in text      # the pairs lie 0.19 apart, their cards alone say less


@pytest.mark.parametrize("change, rule", [
    ({"gaps": {t: 0.1 for t in pairs.TEN}}, "1."),
    ({"gaps": {t: -0.5 for t in pairs.WEAK}}, "1."),
    ({"strong": -0.7}, "2."),
    ({"attacker": 1.0}, "3."),
    ({"gaps": {"nits": -1.0}}, "4."),
])
def test_each_rule_can_fail_alone(tmp_path, capsys, change, rule):
    _, text, said = answer(tmp_path, capsys, six(**change))
    failed = [line.strip()[:2] for line in text.split("The rules")[1].splitlines() if line.endswith("NO")]
    assert failed == [rule] and "PART B FAILS" in said


def test_what_the_owner_sees_first(tmp_path, capsys):
    _, _, said = answer(tmp_path, capsys, six(gaps={"raise": -20.0}))
    assert "PART B HOLDS, and the owner sees these figures first: behind at raise, -20.00" in said
    _, _, said = answer(tmp_path, capsys, six(off=0.06))
    assert "off its tree at formula, 6.0%" in said


def test_too_few_whole_pairs_say_nothing(tmp_path, capsys):
    made = six()
    made[0]["missing"], made[1]["missing"] = ["free-raise.json"], ["fcpa6-mwi.csv"]
    code, text, said = answer(tmp_path, capsys, made)
    assert code == 1 and "NOT COMPLETE. 4 whole pairs" in said and "Ten weaker tables" not in text


def test_five_pairs_are_enough_and_the_sixth_isnt_looked_at(tmp_path, capsys):
    made = six()
    made[5]["missing"] = ["among-mwi-1-0.json"]
    code, text, _ = answer(tmp_path, capsys, made)
    assert code == 0 and text.startswith("machine 6 isn't complete") and "5 pairs, each" in text


def test_other_card_tables_are_refused(tmp_path, capsys):
    made = six()
    made[2]["tables"]["k60"] = "c"
    with pytest.raises(AssertionError, match="card tables"):
        answer(tmp_path, capsys, made)


def test_the_error_is_the_larger_of_the_two():
    assert pairs.over([[1.0, 0.1], [3.0, 0.1]]) == [2.0, 1.0]                              # far apart
    assert pairs.over([[2.0, 3.0], [2.0, 4.0]]) == [2.0, 2.5]                              # the cards alone


@pytest.mark.parametrize("change", [
    lambda p: p["free"]["formula"].update(seed=1316685),
    lambda p: p["free"]["nits"].update(sessions=40),
    lambda p: p["train"]["mwi"]["files"].pop(),
    lambda p: p["train"]["lean"]["files"][1].update(seconds=1800),
    lambda p: p["among"].update({"mwi-2": [9.0, 0.142]}),
])
def test_a_machine_that_played_something_else_is_refused(tmp_path, capsys, change):
    made = six()
    change(made[3])
    with pytest.raises(AssertionError, match="machine 4: |not the same number of deals"):
        answer(tmp_path, capsys, made)
