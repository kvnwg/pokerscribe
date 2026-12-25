"""The nine tables before any money (docs/research/runs/trainer_hands/full_size/longer/four_files.py), on a stand-in for the exam's program."""
import importlib.util
import json
import os
import sys

import pytest

from tools.exam import job as J
from tools.exam import read as R
from tools.exam.tests.test_job import FAKE

spec = importlib.util.spec_from_file_location("four_files", os.path.join(J.ROOT, "docs/research/runs/trainer_hands/full_size/longer/four_files.py"))
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)
AGENTS = {"files": [f"blueprint:/d/f{i}.bps?map=1" for i in (1, 2, 3, 4)], "strangers": {"small": "blueprint:/d/small.bps?map=1", "second": "blueprint:/d/second.bps?map=1", "bot": "plcp:/d/b.plcp"}}


@pytest.fixture
def exam(tmp_path):
    """How good each file is, as the stand-in reads it: over nothing, at every table and in the other seating."""
    def make(levels, **more):
        (tmp_path / "exam").write_text(f"#!{sys.executable}\n{open(FAKE).read()}")
        (tmp_path / "exam").chmod(0o755)
        (tmp_path / "fake.json").write_text(json.dumps({"agents": {f"f{i}": {"all": x, "turned": x} for i, x in enumerate(levels, 1)}, **more}))
        return str(tmp_path / "exam")
    return make


def test_the_commands_meet_the_same_cards_and_no_judging_seed(exam):
    cmds = F.commands("exam", AGENTS, 64)
    assert len(cmds) == 9 and len({c[c.index("--stream") + 1] for c in cmds.values()}) == 9
    assert {c[c.index("--arms") + 1] for c in cmds.values()} == {",".join(AGENTS["files"])}
    assert cmds["strong-bot"][cmds["strong-bot"].index("--table") + 1] == "strong:plcp:/d/b.plcp" and cmds["lone-small"][cmds["lone-small"].index("--table") + 1].startswith("lone:blueprint:")
    assert R.RANGES["tuning"][0] <= F.SEED <= R.RANGES["tuning"][1]
    with pytest.raises(SystemExit):
        F.commands("exam", {**AGENTS, "files": AGENTS["files"][:3]})


@pytest.mark.parametrize("levels, word", [((-0.4, 0, 0.1, 0.3), "BUY the four hours, with the bigger exam"), ((-0.4, 0, 0, 0), "DON'T BUY: no gain"), ((0, 0, 0.6, 0.3), "DON'T BUY: the last file is behind"),
                                          ((-0.4, 0, 0.05, 0.12), "DON'T BUY: no gain"), ((-0.4, 0, 0.05, 0.16), "CAN'T TELL")])
def test_a_whole_run_and_its_word(exam, tmp_path, levels, word):
    F.play(exam(levels), AGENTS, str(tmp_path / "out"))
    got = F.load(str(tmp_path / "out"))
    x = F.ahead([got], "last", "second")
    assert x.mean == pytest.approx(levels[3]) and x.se == pytest.approx(40 / (6 * 240000) ** 0.5, rel=0.01)
    assert F.ahead([got, got], "last", "second").se == pytest.approx(x.se / 2 ** 0.5)
    assert word in F.answer([got])


def test_the_weak_tables_can_say_buy_but_not_against_the_strangers():
    fig, none = R.Fig, R.Fig(0.0, 0.03)
    assert "weak tables" in F.word(none, none, fig(0.6, 0.1))
    assert F.word(fig(-0.1, 0.03), none, fig(0.6, 0.1)).startswith("DON'T") and F.word(none, none, fig(0.4, 0.1)).startswith("DON'T")


def test_a_failure_keeps_what_is_done(exam, tmp_path):
    out = str(tmp_path / "out")
    with pytest.raises(SystemExit, match="lone-bot"):
        F.play(exam((0, 0, 0, 0), fail=["lone:plcp"]), AGENTS, out)
    with pytest.raises(SystemExit, match="NOT FINISHED"):
        F.load(out)
    assert len(os.listdir(out)) == 8 and not os.path.exists(F.path(out, "lone-bot"))
    F.play(exam((0, 0, 0, 0)), AGENTS, out)
    assert len(F.load(out)) == 9 and len((tmp_path / "calls.log").read_text().splitlines()) == 9 + 1


def test_the_exam_sees_a_big_gain_and_not_a_small_one():
    """longer/chances.py: the page's advice rests on it."""
    s = importlib.util.spec_from_file_location("longer_chances", os.path.join(os.path.dirname(F.__file__), "chances.py"))
    C = importlib.util.module_from_spec(s)
    s.loader.exec_module(C)
    assert C.error() == pytest.approx(0.143, abs=0.001) and C.error(4) == pytest.approx(C.error() / 2)
    assert C.adopted(0.15, 0, 200) < 0.06 and C.adopted(0.8, 0, 200) > 0.9 and C.adopted(0.3, 0, 200, 4) > 0.75 and C.adopted(0, 1.0, 200) > 0.9
