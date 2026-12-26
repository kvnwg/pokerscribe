"""The arithmetic of docs/research/runs/council/say/say.py: should a kind of model have the more say the better it foretold this player?"""

import csv
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

FOLDER = Path(__file__).resolve().parents[3] / "docs" / "research" / "runs" / "council" / "say"


def load(name):
    """The program, and nothing left behind: other folders have readers of the same names as those it imports."""
    path, before = list(sys.path), {other: sys.modules.pop(other, None) for other in ("bits", "pays", "read")}
    spec = importlib.util.spec_from_file_location(f"council_{name}", FOLDER / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path[:] = path
        for other, old in before.items():
            sys.modules.pop(other, None)
            if old is not None:
                sys.modules[other] = old
    return module


say, safe, why = load("say"), load("safe"), load("why")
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


def test_the_guard_stops_at_one_maker_where_the_say_is_behind(tmp_path, capsys):
    base = "salt=1&home=seat&agree=off&bluffs=agree&pays=0.15&credit=7.5&kinds=GRW&wrong=here"

    def rows(name, less):
        path = tmp_path / name
        with open(path, "w", newline="") as f:
            out = csv.writer(f)
            out.writerow(["table", "tables", "seed", "session", "hands", "arm", "played", "priced", "illegal"])
            for maker in "GTDR":
                for session in range(40):
                    luck = 30 if session % 2 else -30
                    for arm, win in (("plain", 0), (base, luck), (f"{base}&between=0.1&keep=0.25", luck * 1.1 + (less if maker == "D" else 1))):
                        out.writerow([maker, 1, 2, session, 300, arm, 0, 3 * win, 0])
        return [path]

    assert say.guard(rows("fine.csv", -1)) and "GO ON" in capsys.readouterr().out, "two errors behind isn't enough"
    assert not say.guard(rows("behind.csv", -2)) and "STOP: behind by 2.5 errors at D" in capsys.readouterr().out


def test_what_the_say_loses_to_an_attacker_is_read_slot_by_slot(tmp_path):
    """Both attackers win the same from plain files. From five open councils the plain average loses 0.4 a hand to trap6, the say 0.6."""
    (tmp_path / "strikes").mkdir()

    def strikes(name, deals, more):
        with open(tmp_path / "strikes" / f"{name}.csv", "w", newline="") as f:
            csv.writer(f).writerows([["deal", "hands", "all_in_equity"], *([d, 6, (d % 7 - 3 + more) * 600] for d in deals)])

    for attacker, loss in (("fcpa6", {"average": 0.1, "say": 0.1}), ("trap6", {"average": 0.4, "say": 0.6})):
        strikes(f"plain_{attacker}_0", range(80), 0)
        for who, more in loss.items():
            for slot in range(8):
                strikes(f"{who}_{attacker}_{slot}_{slot}_5", range(slot * 10, slot * 10 + 10), more + (slot % 2 - 0.5) / 10)
    (tmp_path / "odds_small1.txt").write_text("".join(f"{s} 5 {me} {about} {9.0 if about == 0 else -1.0} 9.0\n" for s in range(8) for me in range(1, 6) for about in range(6) if about != me))
    out = safe.read(tmp_path)
    assert out["average", "trap6"][0] == pytest.approx(0.4) and out["say", "trap6"][0] == pytest.approx(0.6)
    assert out["average", "trap6"][1] > 0.01, "the sessions differ"
    assert out["more", "trap6"] == pytest.approx((0.2, 0), abs=1e-9), "but both councils had the same notes and deals"


def test_why_sorts_the_moves_and_pairs_them_by_session(tmp_path):
    """The average bets five pots with a good hand where the file checks, in every session. The say does it in every second one."""
    head = "arm,session,hand,street,live,pot,bet,ours_in,home,move,beats,file_chance,file_most,bb"
    rows = [f"1,{s},7,1,1,100,0,0,X,R500,0.9,0,300,6" for s in range(40)] + [f"2,{s},7,1,1,100,0,0,X,R500,0.9,0,300,6" for s in range(0, 40, 2)] + ["2,1,9,0,1,150,100,0,F,C,0.5,0.1,300,3"]
    path = tmp_path / "x.moves.csv"
    path.write_text("\n".join(["# 1 average", "# 2 say", head, *rows]) + "\n")
    won, count = why.moves(path)
    big = ("both", "bets a good hand where the file checks, over 3 pots")
    assert count[big, "1"] == 40 and count[big, "2"] == 20
    # 6 big blinds in 300 hands are 2 bb/100.
    assert won[big]["1"] == [2.0] * 40 and won[big]["2"] == [2.0, 0.0] * 20
    assert won["size", "all else"]["2"][1] == 1.0 and won["move", "calls where the file folds"]["1"] == [0.0] * 40


def test_who_expects_a_huge_bet_to_be_called(tmp_path):
    """Two players face five pots: one folds, one calls. A third faces half a pot and doesn't count."""
    for number in (0, 1):
        about = {"maker": "folk", "at": [200], "kinds": [1, 1], "crowd": 0, "order": [[0], [0]], "letters": "GT"}
        (tmp_path / "folk.json").write_text(json.dumps(about))
        (tmp_path / f"folk-{number}.csv").write_text("who,hand,turn,street,free,did,pot,owed,live,we,shown,place\n0,0,0,1,0,0,600,500,1,1,0,0.5\n1,1,0,1,0,2,600,500,1,1,0,0.5\n2,2,0,1,0,2,150,50,1,1,0,0.5\n")
        # Who stays in with which chance: G 0.4, T 0.2, our file 0.5, the truth 0.3.
        told = np.zeros((3, 4, 4), dtype="<f4")
        for i, stays in enumerate((0.4, 0.2, 0.5, 0.3)):
            for decision, chance in enumerate((1 - stays, stays, stays)):
                told[decision, i, 1] = told[decision, i, 3] = np.log(chance)
        told.tofile(tmp_path / f"folk-{number}.told")
        np.zeros((1, 5, 3), dtype="<f4").tofile(tmp_path / f"folk-{number}.notes")
    stayed, chance, less, _ = why.huge(tmp_path, "folk")
    assert stayed.tolist() == [False, True] * 2
    assert {k: round(float(x), 4) for k, x in chance.items()} == {"the truth": 0.3, "the average": 0.3, "the say": 0.3, "G": 0.4, "T": 0.2}
    assert less == pytest.approx(0), "equal notes and an equal say"
