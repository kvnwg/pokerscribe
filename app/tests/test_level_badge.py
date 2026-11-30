"""A level badge at a nameplate's top corner is not a bet (GGPoker-style tables).

Seen on real screenshots (30 Nov 2026): the numbers 31, 41 and 20 on the avatar's rim, just
above-left of the name, were read as bets. Coordinates below are the OCR boxes of those reads.
"""
from app.recognition.layout import Seat, _beside_seat_text
from app.vision.ocr import TextBox


def _seat(name, x, y, w, h, stack_y):
    return Seat(label=TextBox(name, 0.85, x, y, w, h), stack_box=TextBox("$17,000", 0.9, x - 8, stack_y, w, h),
                stack=None, stack_conf=0.9)


def test_badges_at_the_name_corner_are_not_bets():
    seats = [_seat("3060ti", 1164, 301, 80, 28, 335), _seat("rappdo11", 1200, 705, 98, 30, 737),
             _seat("bb02o", 606, 352, 41, 15, 368)]
    for b in (TextBox("31", 0.81, 1119, 273, 36, 24), TextBox("41", 0.82, 1172, 680, 16, 14),
              TextBox("20", 0.81, 584, 337, 19, 13)):
        assert _beside_seat_text(b, seats), b.text


def test_bets_away_from_the_nameplate_still_count():
    seats = [_seat("3060ti", 1164, 301, 80, 28, 335)]
    # toward the middle of the table, below-left of the plate
    assert not _beside_seat_text(TextBox("40", 0.9, 1000, 420, 30, 24), seats)
    # with a currency sign, even at the corner
    assert not _beside_seat_text(TextBox("$31", 0.9, 1119, 273, 40, 24), seats)
    # a long number (a stack-sized bet) is no level
    assert not _beside_seat_text(TextBox("1500", 0.9, 1110, 273, 50, 24), seats)
