"""Cards the reader must never make up, on every one of our demo layouts: a face-down card is
never given a rank or suit (not even as a guess), and after you fold with your cards gone it
reads no cards for you. Found holding in tools/reader_bench.py (known layouts and holecards)."""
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


def six(name):
    return for_players(LAY[name], 6) or LAY[name]


@needs_ocr
@pytest.mark.parametrize("name", sorted(LAY))
def test_face_down_cards_are_never_read_as_cards(rec, name):
    seats = [SeatView(n, 150.0 + 10 * i, 4.0 if i in (2, 4) else 0.0) for i, n in enumerate(NAMES)]
    view = TableView(seats, ["Qh", "7c"], ["Ks", "8d", "2c"], 24.0, 1, 3, hand_no=9)
    img, _ = render(view, six(name))
    res = rec.recognize(img)
    made_up = [(r.code, r.guess, r.box) for r in res.layout.other_cards if r.code or r.guess]
    assert not made_up, made_up
    assert [r.code for r in res.hero_readings] == ["Qh", "7c"]


@needs_ocr
@pytest.mark.parametrize("name", sorted(LAY))
def test_no_hole_cards_are_read_after_you_fold(rec, name):
    seats = [SeatView(n, 150.0, has_cards=i != 0) for i, n in enumerate(NAMES)]
    view = TableView(seats, [], ["Ks", "8d", "2c", "Jh"], 30.0, 2, 4, hand_no=9)
    img, _ = render(view, six(name))
    res = rec.recognize(img)
    assert res.hero_readings == [None, None]
    assert not [r for r in res.layout.other_cards if r.code or r.guess]
