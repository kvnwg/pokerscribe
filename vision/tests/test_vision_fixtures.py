"""OCR regression on static fixtures (vision/tests/fixtures, made by vision/bench/make_fixtures.py).

Vision only: cards, and the numbers on the table, against the annotated truth. No strategy
engine, no poker client, no screen capture. The floors are what the reader does on 29 Nov 2026
(docs/research/runs/vision/fixtures.md): no wrong value at all, every amount read, and card
recall not below the baseline. A change that reads more cards should raise the floor.
"""
import json
from pathlib import Path

import cv2
import pytest

from app.vision.ocr import RapidOcrEngine
from pokerscribe_vision import VisionConfig, create_engine, score_frame

FIXTURES = Path(__file__).parent / "fixtures"
CARDS = ("hero_card", "board_card", "shown_card")
NUMBERS = ("stack", "bet", "pot")
# cards read right of those on the table (cold: no learned deck). The flop's two jacks in a
# serif font were unknown until the rank fonts were widened (docs/research/VISION_TRAINING.md, log)
CARD_FLOOR = {"cad_decimal_flop": 3, "cad_decimal_preflop": 2}

needs_ocr = pytest.mark.skipif(not RapidOcrEngine.available(), reason="RapidOCR not installed")


@pytest.fixture(scope="module")
def engine():
    return create_engine("classic", VisionConfig(ocr_engine="rapidocr"))


def load(name):
    img = cv2.imread(str(FIXTURES / name / "table.png"), cv2.IMREAD_COLOR)
    assert img is not None
    return img, json.loads((FIXTURES / name / "truth.json").read_text())


@needs_ocr
@pytest.mark.parametrize("name", sorted(CARD_FLOOR))
def test_cards_and_numbers_against_the_truth(engine, name):
    img, truth = load(name)
    frame = engine.recognize(img, frame_id=name, source=truth["source"])
    assert not frame.errors
    score = score_frame(frame, truth)
    wrong = [m.to_dict() for m in score.mistakes
             if m.category in CARDS + NUMBERS and m.outcome in ("incorrect", "false_positive")]
    assert wrong == []
    for cat in NUMBERS:
        c = score.categories[cat]
        assert c.missed == 0, (cat, [m.detail for m in score.mistakes if m.category == cat])
    assert sum(score.categories[c].correct for c in CARDS) >= CARD_FLOOR[name]


@needs_ocr
def test_cents_are_kept(engine):
    """C$7.31 is 7.31, not 731 or 7: the decimal point survives OCR and parsing."""
    img, truth = load("cad_decimal_flop")
    frame = engine.recognize(img)
    by_seat = {d.seat: d.value for d in frame.of_type("stack") if d.known}
    want = {s["index"]: s["stack"] for s in truth["seats"]}
    assert sorted(by_seat.values()) == sorted(want.values())
    assert frame.value("pot") == pytest.approx(0.81)


def test_fixtures_are_synthetic_and_consistent():
    for d in FIXTURES.iterdir():
        truth = json.loads((d / "truth.json").read_text())
        assert truth["source"]["kind"] == "synthetic"
        cards = truth["hero_cards"] + truth["board"]
        assert len(set(cards)) == len(cards)
        assert (d / "table.png").stat().st_size > 10_000
