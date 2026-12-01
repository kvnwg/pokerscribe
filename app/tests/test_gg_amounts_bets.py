"""Reads from a GGPoker broadcast (GGMillion$ final table, 1 Dec 2026).

1. Stacks whose thousands comma the OCR dropped or turned into a point were read a thousand
   times too small: "4247,719" as 4,247.72, "2,952166" as 2.95, "1.937947" as 1.94.
2. A bet right in front of one player, on a wide six-max table, went to the next seat: both
   seats' lines to the middle passed about as close to it.
"""
from app.recognition.amounts import parse_amount
from app.recognition.layout import LayoutResult, Seat, _assign_bets
from app.vision.ocr import TextBox


def test_a_dropped_thousands_comma_is_still_thousands():
    for text, value in (("4247,719", 4247719), ("2,952166", 2952166), ("1.937947", 1937947),
                        ("1,930.447", 1930447)):
        a = parse_amount(text)
        assert a is not None and a.value == value, text
        assert a.corrected, text  # marked as repaired, so its confidence is lower


def test_well_formed_amounts_are_unchanged():
    for text, value in (("1,930,447", 1930447), ("2,035", 2035), ("2.035", 2035), ("12,50", 12.5),
                        ("1,5", 1.5), ("$1,234.56", 1234.56), ("1.234,56", 1234.56), ("0.25", 0.25), ("0.035", 0.035),
                        ("12.50", 12.5)):
        a = parse_amount(text)
        assert a is not None and a.value == value and not a.corrected, text


def _seat(name, x, y):
    lab = TextBox(name, 0.85, x - 90, y - 45, 180, 40)
    stack = TextBox("1,000,000", 0.9, x - 90, y + 5, 180, 44)
    return Seat(label=lab, stack_box=stack, stack=parse_amount("1,000,000"), stack_conf=0.9, name=name)


def test_a_bet_goes_to_the_seat_it_lies_in_front_of():
    # the seats and the bet as read on the frame (crop 2307 x 1683)
    res = LayoutResult()
    res.center = (1175.5, 813.4)
    res.seats = [_seat("Samuel", 1176, 1515), _seat("P Aerts", 182, 872), _seat("Alex", 449, 491),
                 _seat("Danielle", 943, 387), _seat("Lasouskii", 1410, 389), _seat("Santiago", 1905, 492)]
    bet = TextBox("144,000", 0.9, 841, 554, 140, 48)
    _assign_bets(res, [bet], set(), 2307, 1683)
    owner = [s.name for s in res.seats if s.bet is not None]
    assert owner == ["Danielle"]
