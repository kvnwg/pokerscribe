"""The reader of the lab test for even finer card groups (docs/research/runs/shared_tree/finer_still/): the figures from made-up rows, the rule, and what the machine may say."""
import importlib.util
import json
import os
import random
import subprocess
import sys

import pytest

from tools.exam import job as J

HERE = os.path.join(J.ROOT, "docs", "research", "runs", "shared_tree", "finer_still")
_spec = importlib.util.spec_from_file_location("finer_still", os.path.join(HERE, "finer_still.py"))
F = importlib.util.module_from_spec(_spec)
_path, _read = list(sys.path), sys.modules.pop("read", None)        # it takes its own folder's read.py; when the whole suite runs, another folder's may be loaded already
_spec.loader.exec_module(F)
sys.path[:] = _path
sys.modules.pop("read")
if _read is not None:
    sys.modules["read"] = _read
ARMS = [f"{a}-{w}" for w in F.WHEN for a in (F.BASE, *F.CANDIDATES)]


def played(at, sets, gains, fcpa6=0.0, tables=(*F.BOTH, "folk", *F.PEOPLE)):
    """Made-up rows: every arm plays the same cards, and `gains` is what an arm truly wins more, everywhere or at a table (arm, table)."""
    for n in sets:
        rng = random.Random(n)
        for t in tables:
            cards = [rng.gauss(0, 20) for _ in range(400)]
            with open(at / f"{t}-{n}.jsonl", "w") as f:
                for arm in ARMS:
                    g = gains.get((arm, t), gains.get(arm, 0.0))
                    f.write(json.dumps({"at": t, "arm": arm, "seed": n, "illegal": 0, "seconds": 60, "rows": [c + g + rng.gauss(0, 1) for c in cards]}) + "\n")
        for arm in (F.BASE, *F.CANDIDATES):
            with open(at / f"fcpa6-{arm}-100-{n}.csv", "w") as f:
                f.write("deal,a6\n" + "".join(f"{d},{6 * (100 + (fcpa6 if arm != F.BASE else 0)) + d % 7}\n" for d in range(50)))
        (at / f"whole-{n}.txt").write_text("strangers: third lean\n")


def test_the_known_gains_come_back_and_the_rule_reads_them(tmp_path, capsys):
    played(tmp_path, (1, 2, 3, 4, 5, 6), {"turn15-100": 0.1, "all15-100": 1.0, "all15-50": 0.5})
    F.read(str(tmp_path))
    said = capsys.readouterr().out
    assert "6 whole sets: 1, 2, 3, 4, 5, 6" in said and "**turn15: NO**" in said and "**all15: YES** (all conditions hold)" in said and "**ANSWER: all15**\n" in said and "PROVISIONAL" not in said
    f = F.figures(str(tmp_path), [1, 2, 3, 4, 5, 6], "all15-100", "flopturn-100")
    assert all(abs(x[0] - 1.0) < 0.1 for x in f.values()) and f[F.STRANGERS][1] == pytest.approx(0.2 / 6 ** 0.5, abs=0.01)     # the luck of the trainings is most of it


def test_a_set_alone_is_read_without_the_outside_bot_and_the_word_is_provisional(tmp_path, capsys):
    played(tmp_path, (3,), {"turn15-100": 1.0, "all15-100": 1.0}, tables=[t for t in (*F.BOTH, "folk", *F.PEOPLE) if not t.endswith("-b")])
    F.read(str(tmp_path))
    said = capsys.readouterr().out
    assert "With the outside bot: none" in said and "PROVISIONAL, only 1 of at least 4 sets" in said and "**ANSWER: turn15**" in said       # alike, so the smaller one
    assert "not played" in said


def test_each_condition_stops_a_candidate(tmp_path):
    good = {F.STRANGERS: [0.6, 0.1], F.KINDS: [0.0, 0.1], "folk": [0.0, 0.2]}
    assert F.verdict(good, 0.5, [5.0, 1.0])[0]
    assert F.verdict(good, 0.49, [0.0, 1.0]) == (False, "the exam's chance is 0.49, 0.50 is asked for")
    assert not F.verdict({**good, "folk": [-0.41, 0.2]}, 0.9, [0.0, 1.0])[0] and F.verdict({**good, "folk": [-0.39, 0.2]}, 0.9, [0.0, 1.0])[0]
    assert not F.verdict({**good, F.KINDS: [-0.21, 0.1]}, 0.9, [0.0, 1.0])[0]
    assert not F.verdict(good, 0.9, [5.1, 1.0])[0] and not F.verdict(good, 0.9, None)[0]
    played(tmp_path, (1, 2), {}, fcpa6=6.0)
    assert F.attacked(str(tmp_path), [1, 2], "all15-100", "flopturn-100")[0] == pytest.approx(6.0)


@pytest.mark.parametrize("turn, whole, best", [((True, 0.60), (True, 0.65), "all15"), ((True, 0.60), (True, 0.64), "turn15"), ((True, 0.50), (False, 0.9), "turn15"), ((False, 0.4), (True, 0.5), "all15"), ((False, 0.4), (False, 0.4), None)])
def test_the_larger_file_has_to_be_better_by_five_hundredths(turn, whole, best):
    assert F.choice({"turn15": turn, "all15": whole}) == best


def test_twice_the_hands_make_a_yes_likelier_and_the_page_has_the_lead():
    figs = {"strangers": (0.5, 0.1), **{k: (0.0, 0.13) for k in F.PEOPLE}}
    one, two = (F.chances(figs, t, 1500) for t in (1, 2))
    assert 0.27 < one < 0.39 and 0.49 < two < 0.61
    assert "about **+0.46** is needed" in open(os.path.join(HERE, "README.md"), encoding="utf-8").read()


def test_an_illegal_move_or_other_cards_are_never_read(tmp_path):
    played(tmp_path, (1,), {})
    path = tmp_path / "folk-1.jsonl"
    lines = [json.loads(x) for x in path.read_text().splitlines()]
    for wrong in ({"illegal": 1}, {"seed": 2}):
        path.write_text("".join(json.dumps({**x, **(wrong if x["arm"] == "all15-100" else {})}) + "\n" for x in lines))
        with pytest.raises(AssertionError):
            F.gap(str(tmp_path), 1, ["folk"], "all15-100", "flopturn-100")


def test_the_machines_own_page_shows_no_figure(tmp_path, capsys):
    played(tmp_path, (1, 2), {"all15-100": 1.0})
    (tmp_path / "train-all15-1.jsonl").write_text(json.dumps({"file": "all15-1-new", "rounds": 100000000, "seconds": 1500, "gb": 5.5}) + "\n")
    F.count(str(tmp_path))
    said = capsys.readouterr().out
    assert "whole sets: 1, 2" in said and "100 million rounds in 25.0 minutes, 66,667 a second, 5.5 GB" in said and "0 illegal moves" in said and "±" not in said


def test_the_script_refuses_a_set_that_nobody_planned(tmp_path):
    script = os.path.join(HERE, "finer_still.sh")
    for n, env in (("0", {}), ("9", {}), ("9", {"PRACTICE": "1"})):
        got = subprocess.run(["bash", script, "set", n], env={**os.environ, "OUT": str(tmp_path), "BIN": "/nowhere", **env}, capture_output=True, text=True)
        assert got.returncode == 1 and "a set is 1 to 8" in got.stderr
