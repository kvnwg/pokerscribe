"""The arithmetic of docs/research/runs/council/reading: bits.py (how well a player is foretold) and chips.py (what it wins)."""

import csv
import importlib.util
import json
import math
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[3] / "docs" / "research" / "runs" / "council" / "reading"


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


bits, chips = load("bits"), load("chips")


@pytest.fixture
def session(tmp_path):
    """Two decisions of player 0, one model a kind. Each model says a chance for the move, by all hands and by the hand held."""
    about = {"maker": "G", "at": [0, 30], "kinds": [1, 1, 1, 1], "crowd": 0, "order": [[0], [0], [0], [0]]}
    (tmp_path / "G.json").write_text(json.dumps(about))
    (tmp_path / "G-0.csv").write_text("who,hand,turn,street,free,did,pot,owed,live,we,shown,place\n0,0,0,0,0,2,150,100,5,1,0,0.5\n0,0,1,1,1,1,300,0,2,1,0,0.5\n")
    # By model (G, T, D, R, our file, the truth): what it says of the first move and of the second.
    says = {"G": (0.8, 0.5), "T": (0.4, 0.5), "D": (0.4, 0.5), "R": (0.0001, 0.5), "file": (0.5, 0.5), "truth": (0.8, 0.5)}
    told = np.zeros((2, 6, 4), dtype="<f4")
    for i, (one, two) in enumerate(says.values()):
        told[0, i] = np.log([1, one, 1, one])
        told[1, i] = np.log([one, one * two, one, one * two])
    told.tofile(tmp_path / "G-0.told")
    notes = np.zeros((2, 5, 5), dtype="<f4")
    notes[1, 0] = np.log([0.5, 0.25, 0.125, 0.125, 1.0])
    notes.tofile(tmp_path / "G-0.notes")
    return bits.load(tmp_path, "G")


def test_the_average_gives_every_kind_the_same_say(session):
    about, (s,) = session
    said = bits.says(s, about, list("GTD"), 1)
    assert np.exp(said["move"]) == pytest.approx([(0.8 + 0.4 + 0.4) / 3, 0.5])


def test_the_pot_counts_the_notes_and_the_hand_so_far(session):
    about, (s,) = session
    first = np.exp(bits.says(s, about, list("GTD"), 1, between=1.0)["move"])[0]
    assert first == pytest.approx((0.5 * 0.8 + 0.25 * 0.4 + 0.125 * 0.4) / 0.875)
    # Before anything was seen it is the average.
    assert np.exp(bits.says(s, about, list("GTD"), 0, between=1.0)["move"])[0] == pytest.approx(1.6 / 3)
    # Half the power: the square root of every kind's notes.
    w = np.sqrt([0.5, 0.25, 0.125])
    assert np.exp(bits.says(s, about, list("GTD"), 1, between=0.5)["move"])[0] == pytest.approx((w * [0.8, 0.4, 0.4]).sum() / w.sum())


def test_a_number_of_hands_is_a_power_that_falls(session):
    about, (s,) = session
    assert bits.power_after(0.3, 100) == 0.3 and bits.power_after(15, 0) == 1 and bits.power_after(15, 30) == pytest.approx(1 / 3)
    one, two = (bits.says(s, about, list("GTD"), 1, between=b)["move"] for b in (30, 0.5))
    assert one == pytest.approx(two)


def test_bits_are_lost_against_the_truth_and_no_move_counts_for_too_much(session):
    about, (s,) = session
    alone = bits.lost(s, bits.says(s, about, ["G"], 1), "A move")
    assert alone == pytest.approx(0.0, abs=1e-6)
    assert bits.lost(s, bits.says(s, about, ["T"], 1), "A move") == pytest.approx(0.5)
    # With the cards known: the floor of 0.02, in one of two decisions; and only that one is against a bet.
    floor = math.log2(0.8 / 0.02)
    assert bits.lost(s, bits.says(s, about, ["R"], 1), "B with cards") == pytest.approx(floor / 2, rel=1e-5)
    assert bits.lost(s, bits.says(s, about, ["R"], 1), "D against a bet") == pytest.approx(floor, rel=1e-5)


def test_who_called_the_hand_impossible_has_no_say_in_the_rest_of_it(session):
    about, (s,) = session
    never = np.log(1e-30)
    r = s.groups["R"]
    # R says that the first move can't happen: then both its numbers are the smallest there is, and their ratio must not count as a chance of 1.
    s.told[0, r] = [0, never, 0, never]
    s.told[1, r] = never
    both = bits.says(s, about, ["G", "R"], 1)
    assert np.exp(both["move"]) == pytest.approx([0.4, 0.5]) and np.exp(both["with"]) == pytest.approx([0.4, 0.5])
    # Alone it pays for that move, and the next one counts for nothing: what the truth says, 0.5.
    alone = bits.says(s, about, ["R"], 1)
    assert np.exp(alone["with"]) == pytest.approx([0.02, 0.5]) and np.exp(alone["move"]) == pytest.approx([0.02, 0.5])
    # Only the hand it really held was impossible: with the cards known R is out, by what everybody saw it isn't.
    s.told[0, r] = np.log([1, 0.6, 1, 1e-30])
    s.told[1, r] = [np.log(0.6), np.log(0.3), never, never]
    both = bits.says(s, about, ["G", "R"], 1)
    assert np.exp(both["move"]) == pytest.approx([0.7, 0.5]) and np.exp(both["with"]) == pytest.approx([0.4, 0.5])


def test_a_councils_words_are_a_mixture():
    about = {"fits": [[1, 1, 0.1], [1, 1, 0.03]]}
    free = "agree=off&away&gate=off&hedge=0&margin=0"
    assert bits.arm_of(free, about) == (-1, 1.0, 0.0)
    assert bits.arm_of(free + "&between=5&pull=1:1:0.03&within=15", about) == (1, 15.0, 5.0)
    # Another pull than these sessions have, some caution, all four kinds: not to be compared.
    assert bits.arm_of(free + "&pull=2:2:0.1", about) is None and bits.arm_of("agree=off&away", about) is None
    assert bits.arm_of("agree=off&gate=off&hedge=0&margin=0", about) is None


def test_the_second_measure_only_counts_while_we_are_in_the_hand(session):
    about, (s,) = session
    s.rows["we"][0] = 0
    assert bits.lost(s, bits.says(s, about, ["R"], 1), "P in the hand") == pytest.approx(0.0, abs=1e-6)
    s.rows["we"][:] = 1
    # Two decisions, in pots of 150 and 300.
    assert bits.lost(s, bits.says(s, about, ["R"], 1), "P in the hand") == pytest.approx(math.log2(0.8 / 0.02) * 150 / 450, rel=1e-5)


def test_chips_are_paired_by_session(tmp_path):
    columns = ["table", "tables", "seed", "session", "hands", "arm", "played", "priced", "illegal", "played_3", "priced_3"]
    rows = []
    for kind, letters in (("formula", "TDR"), ("learned", "GR")):
        for session, (plain, one, two) in enumerate([(10, 3, 6), (-20, 5, 9)]):
            for arm, played, priced in (("plain", plain, 0), ("salt=1&home=seat&agree=off", plain + one, one), (f"salt=1&home=seat&agree=off&kinds={letters}", plain + two, two)):
                rows.append([kind, 1, 2, session, 100, arm, played, priced, 0, played / 2, priced / 2])
    path = tmp_path / "rows.csv"
    with open(path, "w", newline="") as f:
        csv.writer(f).writerows([columns] + rows)
    kinds = chips.read([path])
    over = dict(chips.compare(kinds))
    assert set(over) == {"agree=off", "agree=off&away"}
    (cells, together), (_, in_chips) = over["agree=off"]
    assert cells["formula"] == pytest.approx((4, 1)) and together == pytest.approx((4, 2 ** 0.5 / 2)) and in_chips == pytest.approx(together)
    ((arm, ((_, more), _)),) = chips.compare(kinds, "agree=off")
    assert arm == "agree=off&away" and more == pytest.approx((3.5, 0.5 / 2 ** 0.5))
    # The last 200 hands of a session, by themselves.
    assert dict(chips.compare(kinds, part="3"))["agree=off"][0][0]["formula"] == pytest.approx((1, 0.25))
