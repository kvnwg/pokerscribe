"""Shared helpers for the vision package's tests. These tests need numpy (and jsonschema for
the schema tests); only test_vision_classic.py needs the app, OpenCV and an OCR engine."""
import os
import sys

import numpy as np
import pytest

VISION = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(VISION)
for p in (VISION, ROOT):
    if p not in sys.path:
        sys.path.insert(0, p)

from pokerscribe_vision import Detection, ElementType, VisionConfig, VisionEngine  # noqa: E402
from pokerscribe_vision.backends.mock import MockBackend  # noqa: E402


@pytest.fixture
def image():
    return np.zeros((120, 160, 3), dtype=np.uint8)


def det(t, value=None, conf=0.95, bbox=None, seat=None, **attrs):
    return Detection(ElementType(t), value=value, confidence=conf, bbox=bbox, seat=seat, attributes=attrs)


def read(dets, config=None, clock=lambda: 1000.0, img=None):
    """Run the engine on a mock backend that returns these detections."""
    eng = VisionEngine(MockBackend(dets), config or VisionConfig(), clock=clock)
    return eng.recognize(img if img is not None else np.zeros((120, 160, 3), dtype=np.uint8))


def table_dets():
    """A plausible flop: two seats, cards, a pot, the button, your turn."""
    return [
        det("seat", 0, bbox=(60, 90, 40, 20), seat=0, is_hero=True),
        det("seat", 1, bbox=(60, 5, 40, 20), seat=1, is_hero=False),
        det("player_name", "You", bbox=(60, 90, 40, 10), seat=0),
        det("player_name", "Marlow", bbox=(60, 5, 40, 10), seat=1),
        det("stack", 190.0, bbox=(60, 100, 40, 10), seat=0),
        det("stack", 180.0, bbox=(60, 15, 40, 10), seat=1),
        det("bet", 10.0, bbox=(70, 30, 20, 8), seat=1),
        det("seat_state", "in_hand", seat=1),
        det("hero_card", "As", bbox=(60, 70, 10, 14)),
        det("hero_card", "Kh", bbox=(72, 70, 10, 14)),
        det("board_card", "2c", bbox=(50, 50, 10, 14)),
        det("board_card", "7d", bbox=(62, 50, 10, 14)),
        det("board_card", "Js", bbox=(74, 50, 10, 14)),
        det("pot", 30.0, bbox=(70, 40, 20, 8), includes_bets=False),
        det("dealer_button", 1, bbox=(105, 10, 8, 8)),
        det("acting_seat", 0),
        det("hero_to_act", True),
        det("action_button", {"kind": "fold", "amount": None}, bbox=(100, 110, 20, 8)),
        det("action_button", {"kind": "call", "amount": 10.0}, bbox=(122, 110, 20, 8)),
        det("text", "Pot: 30", conf=0.4, bbox=(70, 40, 20, 8)),
    ]


def table_truth():
    return {
        "seats": [
            {"index": 0, "is_hero": True, "plate": [80, 100, 40, 20], "name": "You", "stack": 190.0, "bet": 0.0,
             "state": "in_hand"},
            {"index": 1, "is_hero": False, "plate": [80, 15, 40, 20], "name": "Marlow", "stack": 180.0, "bet": 10.0,
             "state": "in_hand"},
        ],
        "hero_cards": ["As", "Kh"], "board": ["2c", "7d", "Js"], "shown_cards": [],
        "pot": {"collected": 30.0, "total": 40.0, "mode": "pot"},
        "dealer_seat": 1, "acting_seat": 0, "hero_to_act": True, "buttons": ["Fold", "Call 10"],
        "hand_id": None, "blinds": None,
    }
