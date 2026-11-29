"""PENDING: these fail on purpose on the code as it is (29 Nov 2026). They reproduce the four
hole-card causes in docs/research/runs/reader_bench.md and move into app/tests together with
the fixes (CI never collects this folder: pytest.ini, testpaths). Run them by hand:

    python -m pytest docs/research/runs/reader_bench/pending_hole_card_tests.py

Hole cards and shown cards the reader lost or misread (tools/reader_bench.py holecards).
Each test draws the moment on our own demo table (app/tests/demo_table.py)."""
from dataclasses import replace

import pytest

from app.recognition.recognizer import TableRecognizer
from app.tests.demo_table import SeatView, TableView, for_players, layouts, render
from app.vision.card_recognizer import CardRecognizer
from app.vision.ocr import RapidOcrEngine

needs_ocr = pytest.mark.skipif(not RapidOcrEngine.available(), reason="RapidOCR not installed")
LAY = layouts()
NAMES = ["You", "Abel", "Bram", "Cora", "Dex", "Esme"]


@pytest.fixture(scope="module")
def rec():
    return TableRecognizer(CardRecognizer(), RapidOcrEngine(), threshold=0.70)


def view(hero=("Kc", "3s"), board=("5h", "9s", "Qd"), button=2, acting=3, shown=None, folded=()):
    seats = [SeatView(n, 200.0, has_cards=i not in folded or bool(shown and i in shown),
                      shown=(shown or {}).get(i)) for i, n in enumerate(NAMES)]
    return TableView(seats, list(hero), list(board), 10.0, button, acting, hand_no=4)


def best(r):
    return None if r is None else (r.code or r.guess)


@needs_ocr
@pytest.mark.parametrize("tilt", [8.0, 10.0, 15.0])
def test_fanned_hole_cards_under_a_stakes_header(rec, tilt):
    """Fanned cards are read again straightened; the straightened read kept its corner index
    in the turned patch's own pixels, which landed in the header ("$1/$2") at the top left,
    and the card was dropped as money text: no hole cards at all."""
    img, _ = render(view(), replace(LAY["wireframe"], hero_card_tilt=tilt))
    res = rec.recognize(img)
    assert [best(r) for r in res.hero_readings] == ["Kc", "3s"]


def test_straightened_cards_keep_their_glyphs_in_picture_pixels():
    img, _ = render(view(), replace(LAY["wireframe"], hero_card_tilt=10.0))
    for r in CardRecognizer().read(img):
        if r.glyphs is not None and r.glyphs.rank is not None:
            gx, gy, gw, gh = r.glyphs.rank.box
            x, y, w, h = r.box
            assert x - w <= gx + gw / 2 <= x + 2 * w and y - h <= gy + gh / 2 <= y + 2 * h, (r.guess, r.box, r.glyphs.rank.box)


@needs_ocr
def test_the_dealer_button_over_a_shown_card_never_changes_its_suit(rec):
    """At a showdown the button disc lay over the big centre spade of the top player's 8s:
    the bitten centre symbol outvoted the clear corner spade, read as 8c and sure."""
    lay = for_players(LAY["avatars"], 6) or LAY["avatars"]
    v = view(hero=("4h", "3h"), board=("Kc", "Td", "8d", "2s", "7d"), button=4, acting=None,
             shown={4: ("8s", "Js")})
    img, meta = render(v, lay)
    res = rec.recognize(img)
    sure = [r.code for r in res.layout.other_cards if r.code]
    assert all(c in ("8s", "Js") for c in sure), sure


@needs_ocr
def test_small_clubs_and_spades_are_not_sure_when_they_look_alike(rec):
    """On the phone table's small cards a club and a spade match the templates equally; the
    spade-or-club shape nudge alone made the gap, and a tie came out sure (Qc read Qs)."""
    lay = LAY["portrait"]
    v = view(hero=("4h", "3h"), board=("Kd", "Td", "8d", "2h", "7d"), button=0, acting=None,
             shown={1: ("Qc", "Ac"), 3: ("Tc", "Jc"), 5: ("9c", "6c")})
    img, _ = render(v, for_players(lay, 6) or lay)
    res = rec.recognize(img)
    wrong = [r.code for r in res.layout.other_cards if r.code and r.code[1] != "c"]
    assert not wrong, wrong


@needs_ocr
@pytest.mark.parametrize("dim", [0.35, 0.6])
def test_hole_cards_dimmed_after_a_fold_are_still_cards(rec, dim):
    """Clients grey your cards out after you fold. The card finder only takes faces with a
    brightness of at least 175 (of 255): a face dimmed 35% (about 160) was no card at all."""
    v = view(folded=(0,), acting=3)
    img, _ = render(v, replace(LAY["wireframe"], folded_card_dim=dim))
    res = rec.recognize(img)
    assert [best(r) for r in res.hero_readings] == ["Kc", "3s"]
