"""The reader of docs/research/runs/adapting (somebody who learns while playing against our bot)."""
import importlib.util
import json
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[3] / "docs/research/runs/adapting"
spec = importlib.util.spec_from_file_location("adapting_read", HERE / "read.py")
read = importlib.util.module_from_spec(spec)
spec.loader.exec_module(read)

HEAD = "session,who,bot,hands,bot_won,five_won,illegal,on,rises,calls,bets\n"


def evaluation(folder, name, won, error):
    (folder / "evals").mkdir(exist_ok=True)
    (folder / "evals" / f"{name}.json").write_text(json.dumps({"bb_per_100": won, "error": error}))


def test_a_points_error_is_the_larger_of_trainings_and_deals(tmp_path):
    for seed, won in ((1, 10.0), (2, 14.0)):  # trainings: 12 ± 2
        evaluation(tmp_path, f"big-menu-1000-{seed}@1000-sample", won, 0.5)
        evaluation(tmp_path, f"big-wide-1000-{seed}@1000-sample", won, 3.0)
    got = read.curve(tmp_path)
    assert got["big", "menu", 1000, 1000, "sample"] == pytest.approx((12.0, 2.0, 2))
    assert got["big", "wide", 1000, 1000, "sample"] == pytest.approx((12.0, 3.0, 2))


def test_what_learning_cost_is_every_hand_up_to_there(tmp_path, capsys):
    evaluation(tmp_path, "big-menu-1000-1@1000-sample", 5.0, 1.0)
    run = tmp_path / "runs" / "big-menu-1000-1"
    run.mkdir(parents=True)
    (run / "purse.jsonl").write_text(json.dumps({"point": 0, "hands": 0, "bb": 0.0}) + "\n" + json.dumps({"point": 1000, "hands": 1024, "bb": -512.0}) + "\n")
    read.curve(tmp_path)
    assert "while learning   -50.0" in capsys.readouterr().out


def test_people_are_compared_on_the_same_cards(tmp_path, capsys):
    rows = [(0, "still", 30.0), (1, "still", 60.0), (2, "still", 900.0), (0, "learn", 27.0), (1, "learn", 51.0)]  # session 2 has no learners: it counts in no difference
    path = tmp_path / "a.csv"
    path.write_text(HEAD + "".join(f"{s},{who},file,300,{won},0,0,0,0,0,0\n" for s, who, won in rows))
    read.people([path])
    assert "file     learn            | 300:    -2.0 ±  1.0" in capsys.readouterr().out


def test_a_session_read_twice_is_refused(tmp_path):
    path = tmp_path / "a.csv"
    path.write_text(HEAD + "0,still,file,300,1,0,0,0,0,0,0\n")
    with pytest.raises(AssertionError, match="twice"):
        read.people([path, path])


def test_the_whole_bot_and_the_file_are_compared_by_session(tmp_path):
    (tmp_path / "whole").mkdir()
    for name, won in (("best-1000", (100, 220)), ("file-1000", (130, 230))):
        (tmp_path / "whole" / f"{name}.csv").write_text("session,learner,illegal\n" + "".join(f"{s},{w},0\n" for s, w in enumerate(won)))
    assert read.whole(tmp_path) == {1000: [-30.0, -10.0]}


def test_weak_tables_are_compared_on_the_same_cards(tmp_path, capsys):
    rows = {"a": ([1, 2, 3, 4], [2, 3, 4, 5]), "b": ([5, 5, 5, 9], [3, 5, 1, 7])}
    for kind, (plain, mended) in rows.items():
        lines = [json.dumps({"arm": n, "illegal": 0, "rows": x}) for n, x in (("plain", plain), ("mended", mended))]
        (tmp_path / f"{kind}.jsonl").write_text("\n".join(lines) + "\n")
    more = read.weak(tmp_path)["mended"]
    assert more["a"] == (1, 0) and more["b"][0] == -2
    out = capsys.readouterr().out
    assert "mean over a, b -0.50" in out and "behind by 2 errors at: b" in out
