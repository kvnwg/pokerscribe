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
