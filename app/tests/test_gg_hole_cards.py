"""Hole cards with things stuck to them, as GGPoker draws them (seen 30 Nov 2026 on a GGPoker
broadcast frame): a thin crown or sparkles over the top, the level badge over the bottom-left
corner and the country flag against the bottom-right. Together with the cards they made one
light shape whose outline ran over dark felt, so both cards were missed."""
from PIL import Image, ImageDraw
import numpy as np

import app.vision.cards as cards_mod
from app.recognition.layout import _logo_text
from app.tests.synthetic import Theme, draw_card
from app.vision.card_recognizer import CardRecognizer
from app.vision.ocr import TextBox


def _hole_cards(spikes=True, badge=True, flag=True):
    th = Theme(card_w=70, card_h=100)
    img = Image.new("RGB", (260, 200), (20, 18, 16))
    draw_card(img, "Ad", 70, 60, th)
    draw_card(img, "Jd", 118, 60, th)
    d = ImageDraw.Draw(img)
    if spikes:  # thin light lines rising from the top edge
        for x in (110, 128, 146):
            d.line([(x, 60), (x + (x - 128) // 3, 34)], fill=(245, 245, 240), width=3)
    if badge:  # a dark badge with a light rim over the bottom-left corner
        d.rounded_rectangle([58, 138, 96, 166], radius=5, fill=(40, 20, 20), outline=(240, 240, 235), width=3)
    if flag:  # white, then red, against the bottom-right
        d.rectangle([176, 132, 200, 148], fill=(245, 245, 245))
        d.rectangle([176, 148, 200, 160], fill=(200, 30, 40))
    return np.array(img)[:, :, ::-1].copy()


def test_hole_cards_with_a_crown_badge_and_flag_are_read():
    rec = CardRecognizer()
    for kw in ({}, {"spikes": False}, {"badge": False, "flag": False}):
        codes = [r.code for r in rec.read(_hole_cards(**kw)) if r.code]
        assert set(codes) <= {"Ad", "Jd"}, (kw, codes)  # never a wrong card
        assert "Jd" in codes, (kw, codes)


def test_only_a_solid_shape_skips_the_outline_check(monkeypatch):
    monkeypatch.setattr(cards_mod, "SOLID_FACE", 1.01)  # nothing counts as solid
    codes = [r.code for r in CardRecognizer().read(_hole_cards()) if r.code]
    assert "Jd" not in codes  # the case the solid-shape rule is for


def test_the_site_logo_is_not_a_name():
    assert _logo_text(TextBox("CGPOKER", 0.8, 522, 408, 214, 50), 25.0)
    assert _logo_text(TextBox("GG POKER", 0.8, 0, 0, 100, 20), 25.0)  # by its word, at any size
    assert not _logo_text(TextBox("baldowl05", 0.8, 578, 139, 95, 24), 25.0)
    assert not _logo_text(TextBox("1,250,000", 0.8, 0, 0, 200, 50), 25.0)  # a big number is no logo


def _seat_with(stripe: bool, backs: bool):
    """One GGPoker-style seat: level badge "21" left of the picture, a flag stripe right of it,
    the name and stack under it; optionally two red card backs above the name."""
    import cv2
    from app.recognition.layout import LayoutResult, Seat, _find_card_backs

    img = np.full((300, 400, 3), (22, 20, 18), np.uint8)
    if stripe:
        cv2.rectangle(img, (240, 110), (250, 133), (40, 40, 200), -1)  # red stripe, text height
    if backs:
        for x in (160, 205):
            cv2.rectangle(img, (x, 40), (x + 40, 105), (50, 50, 150), -1)
    boxes = [TextBox("21", 0.8, 150, 108, 30, 26), TextBox("Vladimir Mi.", 0.8, 160, 140, 110, 24),
             TextBox("3,652,602", 0.9, 158, 170, 120, 26)]
    res = LayoutResult()
    res.center = (200.0, 400.0)
    res.seats = [Seat(label=boxes[1], stack_box=boxes[2], stack=None, stack_conf=0.9, name="Vladimir Mi.")]
    _find_card_backs(res, img, boxes)
    return res.seats[0].has_cards


def test_a_flag_on_the_badge_line_is_not_card_backs():
    assert _seat_with(stripe=True, backs=False) is not True
    assert _seat_with(stripe=True, backs=True) is True  # real backs still count


def _framed(back: bool):
    """Two cards over a dark felt with a white border: red backs with a gold pattern, or faces."""
    import cv2

    img = np.full((220, 300, 3), (20, 18, 24), np.uint8)
    for x in (80, 150):
        cv2.rectangle(img, (x, 40), (x + 64, 130), (245, 245, 245), -1)
        if back:
            cv2.rectangle(img, (x + 5, 45), (x + 59, 130), (48, 50, 104), -1)  # dark red (BGR)
            for yy in range(55, 125, 18):  # the gold "G" pattern
                cv2.circle(img, (x + 32, yy), 5, (60, 160, 200), 2)
        else:
            cv2.putText(img, "K", (x + 6, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (30, 30, 30), 2)
    cv2.rectangle(img, (70, 110), (105, 135), (30, 60, 200), -1)  # a level badge over a corner
    return img


def test_framed_patterned_backs_are_found_and_faces_are_not():
    import cv2
    from app.recognition.layout import _framed_backs

    back = _framed(True)
    assert _framed_backs(back, cv2.cvtColor(back, cv2.COLOR_BGR2HSV), 24.0)
    face = _framed(False)
    assert not _framed_backs(face, cv2.cvtColor(face, cv2.COLOR_BGR2HSV), 24.0)


def test_a_one_and_a_zero_side_by_side_is_a_ten():
    """GGPoker's narrow "10" index matched no rank template well (best: 9, at 0.43)."""
    import cv2
    from app.vision.card_recognizer import looks_like_ten

    m = np.zeros((62, 49), np.uint8)
    cv2.rectangle(m, (2, 2), (11, 59), 1, -1)  # the 1
    cv2.ellipse(m, (33, 31), (13, 29), 0, 0, 360, 1, 7)  # the 0, with its hole
    assert looks_like_ten(m.astype(bool))
    eight = np.zeros((62, 30), np.uint8)
    cv2.ellipse(eight, (15, 16), (12, 14), 0, 0, 360, 1, 5)
    cv2.ellipse(eight, (15, 45), (13, 15), 0, 0, 360, 1, 5)
    assert not looks_like_ten(eight.astype(bool))
    k = np.zeros((62, 49), np.uint8)  # a K broken in two: bar and arms, no hole
    cv2.rectangle(k, (2, 2), (11, 59), 1, -1)
    cv2.line(k, (20, 31), (45, 2), 1, 7)
    cv2.line(k, (20, 31), (45, 59), 1, 7)
    assert not looks_like_ten(k.astype(bool))


def test_a_picture_in_a_light_ring_is_not_framed_backs():
    """A drawn avatar table: a round icon and a player's picture in a white ring, coloured
    inside, were taken for framed backs and turned two players to folded."""
    import cv2
    from app.recognition.layout import _framed_backs

    img = np.full((200, 300, 3), (90, 40, 20), np.uint8)
    cv2.circle(img, (80, 100), 40, (245, 245, 245), -1)
    cv2.circle(img, (80, 100), 34, (40, 40, 200), -1)
    cv2.circle(img, (200, 100), 36, (245, 245, 245), 4)
    cv2.circle(img, (200, 100), 32, (60, 150, 230), -1)
    assert not _framed_backs(img, cv2.cvtColor(img, cv2.COLOR_BGR2HSV), 24.0)


def test_a_sliver_beside_the_rank_is_not_its_suit():
    """GGPoker clip 1, frame 0: under the A of A-J, the shaded left edge of the card (2 px wide,
    26 tall, starting just above the rank's bottom) was nearer than the diamond and was taken
    for the suit; the suit scored about zero and the ace was unknown. Boxes as read there."""
    from app.vision.cards import _Comp, _suit_below

    rank = _Comp(13, 9, 20, 36, 300, [1])  # the A
    sliver = _Comp(2, 39, 2, 26, 40, [2])  # the card's shaded edge
    diamond = _Comp(14, 49, 16, 19, 180, [3])  # the suit
    assert _suit_below(rank, [rank, sliver, diamond], set()) is diamond
    assert _suit_below(rank, [rank, sliver], set()) is None


def test_a_card_edge_beside_a_five_does_not_make_a_fifteen():
    """8d 5s with the 5 turned 6 degrees: the slanted edge of the card under it ran 1 px from
    the 5, the "1" + "0" rule joined the two into a "15" and the card was guessed 3s."""
    from app.tests.synthetic import render_fanned

    codes = [r.code for r in CardRecognizer().read(render_fanned(["8d", "5s"], [0, 6], h=110)) if r.code]
    assert sorted(codes) == ["5s", "8d"], codes
