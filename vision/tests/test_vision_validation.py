"""Consistency checks: what fails, and that failing detections are marked, not dropped."""
from conftest import det, read, table_dets

from pokerscribe_vision import Status


def failed(frame):
    return sorted(c.name for c in frame.checks if not c.passed)


def test_a_consistent_table_passes_every_check():
    frame = read(table_dets())
    assert failed(frame) == [] and frame.valid


def test_a_card_read_twice_marks_both_invalid():
    frame = read([det("hero_card", "As"), det("board_card", "As"), det("board_card", "Kd")])
    assert failed(frame) == ["unique_cards"]
    bad = [d for d in frame.detections if d.status is Status.INVALID]
    assert [d.value for d in bad] == ["As", "As"] and "same card" in bad[0].errors[0]
    assert frame.values("board_card") == ["Kd"]


def test_card_counts_and_codes():
    assert failed(read([det("hero_card", c) for c in ("As", "Kd", "Qh")])) == ["hero_card_count"]
    assert failed(read([det("board_card", c) for c in ("2s", "3s", "4s", "5s", "6s", "7s")])) == ["board_count"]
    two = read([det("board_card", c) for c in ("2s", "3s")])
    assert failed(two) == [] and "mid-deal" in next(c for c in two.checks if c.name == "board_count").detail
    assert failed(read([det("board_card", "Xz")])) == ["card_codes"]


def test_amounts_must_be_numbers_not_below_zero():
    frame = read([det("seat", 0, seat=0), det("stack", -3.0, seat=0), det("bet", "ten", seat=0)])
    assert failed(frame) == ["amounts"]


def test_seat_references_and_one_value_per_seat():
    frame = read([det("seat", 0, seat=0), det("stack", 50.0, seat=3), det("dealer_button", 4)])
    assert failed(frame) == ["seat_refs"]
    frame = read([det("seat", 0, seat=0), det("stack", 50.0, seat=0), det("stack", 60.0, seat=0)])
    assert failed(frame) == ["one_per_seat"]


def test_single_table_elements():
    assert failed(read([det("pot", 3.0), det("pot", 4.0)])) == ["single_pot"]


def test_turn_and_buttons_agree():
    assert failed(read([det("hero_to_act", True)])) == ["turn_buttons"]
    assert failed(read([det("hero_to_act", False), det("action_button", {"kind": "fold", "amount": None})])) == [
        "turn_buttons"]


def test_a_total_pot_is_at_least_the_bets():
    dets = [det("seat", 0, seat=0), det("bet", 20.0, seat=0), det("pot", 10.0, includes_bets=True)]
    assert failed(read(dets)) == ["total_pot"]
    dets[-1] = det("pot", 10.0, includes_bets=False)  # earlier rounds only: can be smaller
    assert failed(read(dets)) == []


def test_unknown_values_are_not_checked():
    frame = read([det("hero_card", "As"), det("board_card", "As", conf=0.2)])
    assert failed(frame) == []


def test_checks_can_be_turned_off():
    from pokerscribe_vision import VisionConfig

    frame = read([det("pot", 3.0), det("pot", 4.0)], VisionConfig(validate=False))
    assert frame.checks == [] and frame.valid
