"""The reader of the cheat's step (docs/research/runs/council/draws/cheat_read.py): whole blocks only, differences on the same deals, and the rule for the told form."""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[3] / "docs/research/runs/council/draws"
spec = importlib.util.spec_from_file_location("false_draws_cheat", HERE / "cheat_read.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)


def block(folder, table, first, trim, word, plain=1.0, done=True, sessions=4):
    """`trim` and `word`: blinds a hand that the cheat wins more than from our file. The programs write six hands a deal."""
    for cheat in "pwcln":
        for way, gain in (("trim", trim), ("word", word)):
            rows = [f"trap-all,{s},{10 if cheat in 'pcw' else 60},{6 * (plain + gain + 0.02 * (s % 2) - 0.01)},{6 * plain}" for s in range(first, first + sessions)]
            (folder / f"x-{table}-{first:04d}-{cheat}-{way}.csv").write_text("\n".join(["attacker,session,hands,with_council,with_file", *rows]) + "\n")
    if done:
        (folder / f"x-{table}-{first:04d}.done").write_text("now\n")


def test_the_rule_for_the_told_form(tmp_path, capsys):
    for table, first in (("small", 0), ("second", 1000), ("formula", 150000)):
        block(tmp_path, table, first, 0.02, 0.04)
    block(tmp_path, "small", 10, 9.0, 9.0, done=False)
    R.main([str(tmp_path)])
    said = capsys.readouterr().out
    assert "sessions: small 4, second 4, formula 4" in said
    assert "from B +0.020 ± 0.004, with the word +0.040 ± 0.004, more with it +0.020 ± 0.000 blinds a hand" in said
    # 0.04 a hand in 97 of 100 hands, less 0.02 in 10.5 of 100
    assert "RULE: the told form with the word less B untold: +3.7 by the middle" in said and "HOLDS against all three" in said


@pytest.mark.parametrize("word, verdict", [(0.08, "FAILS"), (0.05, "THE ROWS CAN'T TELL")])
def test_it_can_fail_and_it_can_leave_it_open(tmp_path, capsys, word, verdict):
    block(tmp_path, "small", 0, 0.0, word)
    block(tmp_path, "second", 1000, 0.0, word)
    R.main([str(tmp_path)])
    said = capsys.readouterr().out
    assert f"the perfect one: {verdict}" in said and f"the clever one with a file of his own: {verdict}" in said
