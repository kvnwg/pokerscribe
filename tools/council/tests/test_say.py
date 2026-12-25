"""The arithmetic of docs/research/runs/council/say/say.py: should a kind of model have the more say the better it foretold this player?"""

import csv
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[3] / "docs" / "research" / "runs" / "council" / "say"
spec = importlib.util.spec_from_file_location("council_say", HERE / "say.py")
say = importlib.util.module_from_spec(spec)
spec.loader.exec_module(say)
MAKERS = say.PICKED_AT


def sessions(best, other, spread=0.002):
    """{maker: [session, form]}: bits less than the average's. `best` maps a form to its exact mean, all others get `other`."""
    luck = np.random.default_rng(1).normal(0, spread, (len(MAKERS), 40, len(say.FORMS)))
    luck -= luck.mean(axis=1, keepdims=True)
    return {m: luck[i] + [best.get(form, other) for form in say.FORMS] for i, m in enumerate(MAKERS)}


def test_the_mildest_form_within_one_error_of_the_best_is_picked():
    # The best has no floor. A milder one is as good as it, a still milder one clearly isn't.
    data = sessions({(1.0, 0.0): -0.0500, (0.3, 0.25): -0.04999, (0.03, 0.5): -0.03}, 0.0)
    best, near, picked, plays = say.chosen(data)
    assert best == (1.0, 0.0) and set(near) == {(1.0, 0.0), (0.3, 0.25)}
    assert picked == (0.3, 0.25) and plays


def test_a_form_that_harms_one_maker_does_not_play_for_chips():
    data = sessions({(0.1, 0.5): -0.05}, 0.01)
    assert say.chosen(data)[2:] == ((0.1, 0.5), True)
    data["folk"] = data["folk"] + 0.06
    assert say.chosen(data)[2:] == ((0.1, 0.5), False), "still ahead together, but behind at the folk"
    assert not say.chosen(sessions({(0.1, 0.5): -0.0001}, 0.01))[3], "ahead by less than 2.5 errors"


def test_mild_is_a_high_floor_first_and_then_a_small_power():
    assert sorted(say.FORMS, key=say.mildness)[:5] == [(0.03, 0.5), (0.1, 0.5), (15.0, 0.5), (0.3, 0.5), (1.0, 0.5)]
    assert max(say.FORMS, key=say.mildness) == (1.0, 0.0) and len(say.FORMS) == 15


def test_a_session_is_its_three_parts():
    at = [0, 15, 60, 200]
    assert sum(say.PARTS.values()) == pytest.approx(1)
    assert say.in_a_session(at, np.array([[99.0, 1.0, 2.0, 3.0]])) == pytest.approx([(30 * 1 + 70 * 2 + 200 * 3) / 300])


def test_every_kind_keeps_its_part_of_an_equal_say(tmp_path):
    """The same arithmetic as in the council: share = keep / kinds + (1 - keep) * share by the likelihood."""
    about = {"maker": "x", "at": [30], "kinds": [1, 1, 1, 1], "crowd": 0, "order": [[0], [0], [0], [0]]}
    (tmp_path / "x.json").write_text(json.dumps(about))
    (tmp_path / "x-0.csv").write_text("who,hand,turn,street,free,did,pot,owed,live,we,shown,place\n0,0,0,0,0,2,150,100,5,1,0,0.5\n")
    chances = np.array([0.8, 0.4, 0.2, 0.1])
    told = np.zeros((1, 6, 4), dtype="<f4")
    told[0, :, 1] = told[0, :, 3] = np.log([*chances, 0.5, 0.8])
    told.tofile(tmp_path / "x-0.told")
    likely = np.array([0.5, 0.25, 0.125, 0.125])
    notes = np.zeros((1, 5, 5), dtype="<f4")
    notes[0, 0] = np.log([*likely, 1.0])
    notes.tofile(tmp_path / "x-0.notes")
    about, (s,) = say.bits.load(tmp_path, "x")
    for keep in (0.0, 0.25, 1.0):
        for power in (0.1, 1.0):
            share = likely**power / (likely**power).sum()
            share = keep / 4 + (1 - keep) * share
            got = np.exp(say.bits.says(s, about, list("GTDR"), 0, between=power, keep=keep)["with"])[0]
            assert got == pytest.approx((share * chances).sum(), rel=1e-6)


def test_the_chips_are_paired_by_session(tmp_path, capsys):
    base, columns = "salt=1&home=seat&agree=off&bluffs=agree&pays=0.15&credit=7.5", ["table", "tables", "seed", "session", "hands", "arm", "played", "priced", "illegal"]
    rows = []
    for m, maker in enumerate(["formula", "amateur", "learned", "folk", "gut"]):
        for session, luck in enumerate((-20, 0, 20)):
            wins = {"plain": 0, f"{base}&kinds=GTDRPW&wrong=here": 10 + luck, f"{base}&kinds=GTDRPW&wrong=here&between=0.1&keep=0.5": 14 + luck + m + (session - 1),
                    f"{base}&kinds=GTDR&deals=1.5": 7 + luck}
            rows += [[maker, 1, 2, session, 300, arm, 0, 3 * win, 0] for arm, win in wins.items()]
    path = tmp_path / "rows.csv"
    with open(path, "w", newline="") as f:
        csv.writer(f).writerows([columns] + rows)
    say.read_chips([path])
    lines = {line.split(" | ")[0].strip(): line for line in capsys.readouterr().out.splitlines()}
    # 4, 5, 6, 7 and 8 more, each with an error of 1 / sqrt(3), however much luck a session has.
    assert lines["THE SAY LESS THE AVERAGE"].endswith("+6.0 ± 0.3, +23.2 errors")
    assert "+3.0 ±    0.0" in lines["the average less that of the old kinds"]
