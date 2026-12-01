"""Scoring against the truth: each outcome counted where it belongs."""
import copy

from conftest import det, read, table_dets, table_truth

from pokerscribe_vision import score_frame, score_frames
from pokerscribe_vision.evaluation import CATEGORIES, outcome_table, parse_button


def cat(score, name):
    c = score.categories[name]
    return c.correct, c.incorrect, c.missed, c.false_positive


def replace(dets, t, seat=None, **kw):
    out = []
    for d in dets:
        if d.type.value == t and (seat is None or d.seat == seat):
            if kw.get("drop"):
                continue
            d = copy.deepcopy(d)
            for k, v in kw.items():
                setattr(d, k, v)
        out.append(d)
    return out


def test_a_perfect_read_is_all_correct():
    s = score_frame(read(table_dets()), table_truth())
    o = s.overall()
    assert (o.incorrect, o.missed, o.false_positive) == (0, 0, 0) and o.correct > 15
    assert s.mistakes == [] and o.precision == 1.0 and o.recall == 1.0


def test_wrong_unknown_and_extra_values_are_told_apart():
    dets = replace(table_dets(), "stack", seat=1, value=181.0)  # wrong
    dets = replace(dets, "stack", seat=0, confidence=0.2)  # unknown
    dets.append(det("bet", 5.0, seat=0))  # a bet where there is none
    s = score_frame(read(dets), table_truth())
    assert cat(s, "stack") == (0, 1, 1, 0)
    assert cat(s, "bet") == (1, 0, 0, 1)
    assert {m.outcome for m in s.mistakes} == {"incorrect", "missed", "false_positive"}


def test_cards_are_matched_as_a_set():
    dets = replace(table_dets(), "board_card", value="Qs")  # all three read as Qs: one wrong per card
    s = score_frame(read(dets, ), table_truth())
    # the engine marks the three Qs invalid (same card three times): they count as missed
    assert cat(s, "board_card") == (0, 0, 3, 0)
    dets = [d for d in table_dets() if not (d.type.value == "board_card" and d.value == "Js")]
    dets.append(det("board_card", "Jc"))
    s = score_frame(read(dets), table_truth())
    assert cat(s, "board_card") == (2, 1, 0, 0)


def test_a_seat_not_found_is_counted_once():
    dets = [d for d in table_dets() if d.seat != 1 and d.type.value not in ("dealer_button",)]
    s = score_frame(read(dets), table_truth())
    assert cat(s, "seat") == (1, 0, 1, 0)
    assert cat(s, "stack") == (1, 0, 0, 0)  # the lost seat's stack is not counted again
    assert cat(s, "dealer_button") == (0, 0, 1, 0)


def test_a_seat_read_somewhere_else_is_a_false_positive():
    dets = table_dets() + [det("seat", 2, bbox=(0, 50, 20, 10), seat=2)]
    assert cat(score_frame(read(dets), table_truth()), "seat") == (2, 0, 0, 1)


def test_seat_elements_are_compared_in_truth_seat_numbers():
    # the reader numbers the seats the other way round: still correct
    dets = []
    for d in table_dets():
        d = copy.deepcopy(d)
        if d.seat is not None:
            d.seat = 1 - d.seat
            if d.type.value == "seat":
                d.value = 1 - d.value
        if d.type.value in ("dealer_button", "acting_seat"):
            d.value = 1 - d.value
        dets.append(d)
    s = score_frame(read(dets), table_truth())
    assert s.overall().incorrect == 0 and s.overall().missed == 0


def test_the_pot_must_mean_what_it_says():
    truth = table_truth()
    # "pot" layouts draw earlier rounds only: a "total" there is wrong even with the right number
    s = score_frame(read(replace(table_dets(), "pot", attributes={"includes_bets": True})), truth)
    assert cat(s, "pot") == (0, 1, 0, 0)
    truth["pot"]["mode"] = "total"  # both drawn: either reading is right if the flag matches
    for value, flag, want in ((40.0, True, (1, 0, 0, 0)), (30.0, False, (1, 0, 0, 0)), (40.0, False, (0, 1, 0, 0))):
        s = score_frame(read(replace(table_dets(), "pot", value=value, attributes={"includes_bets": flag})), truth)
        assert cat(s, "pot") == want, (value, flag)
    truth["pot"]["mode"] = "all"  # bets already in the pot: the flag can't be seen
    s = score_frame(read(replace(table_dets(), "pot", value=40.0)), truth)
    assert cat(s, "pot") == (1, 0, 0, 0)


def test_no_pot_drawn():
    truth = table_truth()
    truth["pot"] = {"collected": 0.0, "total": 10.0, "mode": "pot"}
    s = score_frame(read(table_dets()), truth)
    assert cat(s, "pot") == (0, 0, 0, 1)


def test_buttons():
    assert parse_button("Call $92") == ("call", 92.0)
    assert parse_button("RAISE TO 1,240") == ("raise", 1240.0)
    assert parse_button("All in 50$") == ("all-in", 50.0)
    assert parse_button("Fold") == ("fold", None)
    assert parse_button("Bonus +100%") is None
    truth = table_truth()
    truth["buttons"] = ["Fold", "Call 10", "Raise"]
    s = score_frame(read(table_dets()), truth)
    assert cat(s, "action_button") == (2, 0, 1, 0)


def test_names_ignore_case_spacing_and_a_cut_short_end():
    truth = table_truth()
    truth["seats"][1]["name"] = "Marlow.."
    dets = replace(table_dets(), "player_name", seat=1, value="marlow")
    assert cat(score_frame(read(dets), truth), "player_name") == (2, 0, 0, 0)


def test_aggregation_and_table():
    s = score_frames([(read(table_dets()), table_truth())] * 3)
    assert s.frames == 3 and s.categories["hero_card"].correct == 6
    text = outcome_table(s)
    assert "| hero_card | 6 | 0 | 0 | 0 | 100.0% | 100.0% |" in text and "**all**" in text
    assert set(s.to_dict()["categories"]) >= set(CATEGORIES)


def test_a_dropped_space_in_a_name_is_not_a_wrong_name():
    """OCR often drops the space in "Samuel Vousden" (GGPoker broadcast, 1 Dec 2026); any other
    letter wrong is still a wrong name."""
    from pokerscribe_vision.evaluation import _norm_name

    assert _norm_name("SamuelVousden") == _norm_name("Samuel Vousden")
    assert _norm_name("Bernardo So..") == _norm_name("Bernardo So")
    assert _norm_name("Fishishsi") != _norm_name("Fishi shsi x")
    assert _norm_name("Samue1Vousden") != _norm_name("Samuel Vousden")
