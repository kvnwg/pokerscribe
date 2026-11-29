"""The reader benchmark (tools/reader_bench.py): reading only, its tables are the same for a seed,
its card fonts are ones the templates were never built from, and its scoring counts what it says."""
import os
import subprocess
import sys
import random
from types import SimpleNamespace

import numpy as np
import pytest

from app.recognition.recognizer import TableRecognizer
from app.state.model import Field, GameState, Player
from app.tests.demo_table import layouts, render
from app.vision.card_recognizer import CardReading, CardRecognizer
from app.vision.ocr import RapidOcrEngine
from tools import build_templates, reader_bench as rb

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
needs_ocr = pytest.mark.skipif(not RapidOcrEngine.available(), reason="RapidOCR not installed")


def test_the_benchmark_never_loads_the_strategy_engine():
    code = ("import sys; sys.path.insert(0, 'tools'); import reader_bench; "
            "bad = [m for m in sys.modules if m.startswith(('app.poker', 'app.solver', 'pokerscribe_engine'))]; "
            "print(bad); sys.exit(1 if bad else 0)")
    out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True)
    assert out.returncode == 0, out.stdout + out.stderr


def test_card_fonts_are_not_the_templates_fonts():
    assert not set(rb.RANK_POOL) & set(build_templates.RANK_FONTS)
    assert not set(rb.SUIT_POOL) & set(build_templates.SUIT_FONTS)
    assert rb._fonts(rb.RANK_POOL), "no unseen card font installed"


def _table(seed: int, k: int):
    rng = random.Random(seed * 1_000_003 + k)
    n = rng.choice([2, 3, 4, 5, 6, 6, 6, 6, 7, 8, 9])
    lay, chosen = rb.random_layout(rng, f"unseen-{seed}-{k}", n)
    view = rb.random_view(rng, n, lay, k + 1)
    fx = rb.random_effects(rng)
    img, meta = render(view, lay)
    return rb.apply_effects(img, meta, lay, fx, rng), view, chosen


def test_the_same_seed_draws_the_same_tables():
    for k in range(3):
        a, va, ca = _table(77, k)
        b, vb, cb = _table(77, k)
        assert np.array_equal(a, b) and va == vb and ca == cb
    c, _, _ = _table(78, 0)
    assert c.shape != a.shape or not np.array_equal(c, a)


def test_random_hands_hold_together():
    """Each moment is a possible one: the board fits the street, stacks aren't negative, the
    buttons show only on your turn, nobody who folded shows cards."""
    rng = random.Random(3)
    lay = layouts()["wireframe"]
    for k in range(200):
        n = rng.choice([2, 4, 6, 9])
        v = rb.random_view(rng, n, lay, k)
        assert len(v.board) in (0, 3, 4, 5) and len(v.seats) == n
        assert all(s.stack >= 0 and s.bet >= 0 for s in v.seats)
        assert bool(v.buttons) == (v.acting == 0)
        assert all(s.has_cards for s in v.seats if s.shown)
        cards = list(v.hero_cards) + list(v.board) + [c for s in v.seats if s.shown for c in s.shown]
        assert len(cards) == len(set(cards))


def _reading(code, guess, box):
    return CardReading(code=code, guess=guess, confidence=0.9 if code else 0.4, rank_confidence=0.9,
                       suit_confidence=0.9, box=box)


def test_a_back_read_as_a_card_is_counted_as_made_up():
    lay = layouts()["wireframe"]
    view = rb.TableView([rb.SeatView("You", 100.0), rb.SeatView("Other", 100.0)], ["As", "Kd"], [], 0.0, 0, 1)
    img, meta = render(view, lay)
    plate = meta["plates"][1]
    st = GameState(players=[Player(seat=0, is_hero=True), Player(seat=1, anchor=(plate[0], plate[1]))])
    st.hero_cards = [Field("As", 0.9, "auto"), Field("Kd", 0.9, "auto")]
    seats = [SimpleNamespace(center=(p[0], p[1]), has_cards=True) for p in meta["plates"]]
    res = SimpleNamespace(state=st, hero_readings=[None, None], board_readings=[],
                          layout=SimpleNamespace(seats=seats, other_cards=[
                              _reading(None, "7c", (int(plate[0]) - 20, int(plate[1]) - 80, 30, 42))]))
    sc = rb.score(res, view, lay, meta)
    assert sc.tallies["face-down card"].made_up == 1 and sc.tallies["face-down card"].wrong == 1
    assert any("face-down" in d for _, d in sc.failures)


def test_a_board_card_read_outside_the_board_is_not_a_face_down_card():
    """A board card the reader didn't group with the board lands among "other" cards; it is
    a board card missed, never a back read as a card at the nearest seat."""
    lay = layouts()["wireframe"]
    view = rb.TableView([rb.SeatView("You", 100.0), rb.SeatView("Other", 100.0)], ["As", "Kd"], ["8c", "2h", "7c"],
                        10.0, 0, 1)
    img, meta = render(view, lay)
    st = GameState(players=[Player(seat=0, is_hero=True)])
    seats = [SimpleNamespace(center=(p[0], p[1]), has_cards=True) for p in meta["plates"]]
    x, y, w, h = meta["board_boxes"][0]
    res = SimpleNamespace(state=st, hero_readings=[None, None], board_readings=[],
                          layout=SimpleNamespace(seats=seats, other_cards=[_reading("8c", "8c", (x, y, w, h))]))
    sc = rb.score(res, view, lay, meta)
    assert sc.tallies["face-down card"].made_up == 0 and sc.tallies["face-down card"].right == 1
    assert sc.tallies["board cards"].missed == 3
    assert any("not taken as a board card" in d for _, d in sc.failures)


@needs_ocr
def test_a_known_table_scores_right():
    rec = TableRecognizer(CardRecognizer(), RapidOcrEngine(), threshold=0.70)
    lay = layouts()["wireframe"]
    seats = [rb.SeatView(n, 200.0 - b, b, has_cards=h) for n, b, h in
             (("You", 2.0, True), ("Marlow", 0.0, False), ("Quinn", 6.0, True), ("Jasper", 0.0, True),
              ("Rhea", 0.0, False), ("Toby", 1.0, True))]
    view = rb.TableView(seats, ["As", "Kh"], ["7d", "2c", "Js"], 10.0, 4, 0, ["Fold", "Call $4", "Raise"], hand_no=3)
    img, meta = render(view, lay)
    sc = rb.score(rec.recognize(img), view, lay, meta)
    for cat in ("your cards", "board cards", "stack", "position", "pot", "your turn", "seat found", "cards held"):
        t = sc.tallies[cat]
        assert t.total and t.right == t.total, (cat, sc.failures)
    assert sc.tallies["face-down card"].made_up == 0
