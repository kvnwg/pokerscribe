"""The "classic" backend: PokerScribe's current reader behind the vision API.

It runs app.recognition.recognizer.TableRecognizer (card templates, OCR, layout analysis,
exactly what the app runs) and turns its LayoutResult into Detections. The reader's own
result goes through untouched as FrameResult.native, so the app gets its GameState from the
same read.

This is the one module of the package that imports PokerScribe's app code (app.vision,
app.recognition, and app.state for the reader's data types). It imports nothing from the
strategy side (app.poker, app.solver, the Rust engine); vision/tests/test_independence.py checks
that. It is loaded only when the backend is asked for, so the rest of the package works
without the app. To extract the package, these readers move in behind this same adapter
(vision/README.md, "Extraction").
"""
from __future__ import annotations

import time
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from ..config import VisionConfig
from ..interfaces import BackendOutput
from ..schema import Detection, ElementType, Status

VERSION = "0.1.0"


def _box(b) -> Optional[Tuple[int, int, int, int]]:
    """TextBox or (x, y, w, h) to a tuple."""
    if b is None:
        return None
    if hasattr(b, "w"):
        return b.x, b.y, b.w, b.h
    return tuple(int(round(v)) for v in b)


def _union(*boxes) -> Optional[Tuple[int, int, int, int]]:
    bs = [_box(b) for b in boxes if b is not None]
    if not bs:
        return None
    x0 = min(b[0] for b in bs)
    y0 = min(b[1] for b in bs)
    x1 = max(b[0] + b[2] for b in bs)
    y1 = max(b[1] + b[3] for b in bs)
    return x0, y0, x1 - x0, y1 - y0


def _action(a) -> Optional[dict]:
    return None if a is None else {"kind": a.kind, "amount": a.amount}


class ClassicBackend:
    name = "classic"
    version = VERSION

    def __init__(self, recognizer: Any = None):
        """`recognizer`: a ready TableRecognizer (or anything with its recognize()). Without
        one, it is built from the config on the first call."""
        self._recognizer = recognizer
        self._built_for: Optional[tuple] = None

    def _get(self, config: VisionConfig):
        key = (config.ocr_engine, config.learned_cards_dir)
        if self._recognizer is not None and (self._built_for is None or self._built_for == key):
            return self._recognizer
        from app.recognition.recognizer import TableRecognizer
        from app.vision.card_recognizer import CardRecognizer
        from app.vision.ocr import FallbackOcr

        ocr = None if config.ocr_engine == "none" else FallbackOcr(config.ocr_engine)
        if ocr is not None and ocr.name == "none":
            ocr = None
        # The reader's own threshold only decides which cards it calls "sure"; the engine
        # applies min_confidence to every value afterwards.
        cards = CardRecognizer(config.learned_cards_dir, config.min_confidence)
        self._recognizer = TableRecognizer(cards, ocr, threshold=config.min_confidence)
        self._built_for = key
        return self._recognizer

    def detect(self, image: np.ndarray, config: VisionConfig) -> BackendOutput:
        rec = self._get(config)
        t = time.perf_counter()
        res = rec.recognize(image)
        total = time.perf_counter() - t
        out = BackendOutput(timings={k: float(v) for k, v in res.timings.items()}, warnings=list(res.warnings),
                            native=res)
        out.timings["backend"] = total
        out.detections = to_detections(res, include_text=config.include_text)
        if config.debug:
            out.debug = debug_info(res)
        return out


def _card(t: ElementType, r) -> Detection:
    value = r.code or r.guess
    return Detection(t, value=value, confidence=float(r.confidence), bbox=_box(r.box),
                     status=Status.VALID if value else Status.UNREADABLE, source="cards",
                     attributes={"rank_confidence": float(r.rank_confidence), "suit_confidence": float(r.suit_confidence),
                                 "color": r.color, "exact": bool(r.exact)})


def to_detections(res, include_text: bool = True) -> List[Detection]:
    """A RecognitionResult (app.recognition.recognizer) as Detections."""
    lay = res.layout
    out: List[Detection] = []
    for r in lay.hero_cards[:2]:
        out.append(_card(ElementType.HERO_CARD, r))
    for r in lay.board[:5]:
        out.append(_card(ElementType.BOARD_CARD, r))
    for r in lay.other_cards:
        out.append(_card(ElementType.SHOWN_CARD, r))

    for i, s in enumerate(lay.seats):
        seat_box = _union(s.label, s.stack_box)
        out.append(Detection(ElementType.SEAT, value=i, confidence=1.0 if s.stack is not None else 0.8,
                             bbox=seat_box, seat=i, source="layout", attributes={"is_hero": bool(s.is_hero)}))
        if s.name:
            out.append(Detection(ElementType.PLAYER_NAME, value=s.name, confidence=float(s.label.confidence),
                                 bbox=_box(s.label), seat=i, source="ocr"))
        if s.stack is not None:
            out.append(Detection(ElementType.STACK, value=float(s.stack.value), confidence=float(s.stack_conf),
                                 bbox=_box(s.stack_box), seat=i, source="ocr",
                                 attributes={"raw": s.stack.raw, "unit": s.stack.unit}))
        elif s.stack_box is not None and s.status != "all-in":
            out.append(Detection(ElementType.STACK, value=None, confidence=float(s.stack_conf),
                                 bbox=_box(s.stack_box), seat=i, source="ocr", status=Status.UNREADABLE,
                                 attributes={"raw": s.stack_box.text}))
        if s.bet is not None:
            out.append(Detection(ElementType.BET, value=float(s.bet.value), confidence=float(s.bet_conf),
                                 bbox=_box(s.bet_box), seat=i, source="ocr",
                                 attributes={"raw": s.bet.raw, "unit": s.bet.unit}))
        if s.action is not None:
            out.append(Detection(ElementType.LAST_ACTION, value=_action(s.action), confidence=float(s.action_conf),
                                 bbox=_box(s.label), seat=i, source="ocr"))
        state, conf = _seat_state(s, bool(lay.hero_cards))
        out.append(Detection(ElementType.SEAT_STATE, value=state, confidence=conf, bbox=seat_box, seat=i,
                             source="layout", status=Status.VALID if state else Status.UNREADABLE))

    if lay.pot is not None:
        out.append(Detection(ElementType.POT, value=float(lay.pot.value), confidence=float(lay.pot_conf),
                             bbox=_box(lay.pot_box), source="ocr",
                             attributes={"includes_bets": bool(lay.pot_is_total), "raw": lay.pot.raw}))
    if lay.blinds:
        out.append(Detection(ElementType.BLINDS, value=[float(lay.blinds[0]), float(lay.blinds[1])],
                             confidence=float(lay.blinds_conf), source="ocr"))
    if lay.button_seat is not None:
        out.append(Detection(ElementType.DEALER_BUTTON, value=int(lay.button_seat), confidence=float(lay.button_conf),
                             bbox=_box(lay.button_box), source="shapes"))
    if lay.acting_seat is not None:
        s = lay.seats[lay.acting_seat]
        out.append(Detection(ElementType.ACTING_SEAT, value=int(lay.acting_seat), confidence=float(lay.acting_conf),
                             bbox=_union(s.label, s.stack_box), source="shapes"))
    if lay.hero_to_act is not None:
        out.append(Detection(ElementType.HERO_TO_ACT, value=bool(lay.hero_to_act),
                             confidence=float(lay.hero_to_act_conf), source="layout"))
    elif lay.acting_seat is not None and not lay.seats[lay.acting_seat].is_hero:
        # the timer bar or ring is on another seat and none of your buttons show (the
        # recognizer reads it the same way: app/recognition/recognizer.py, _build_state)
        out.append(Detection(ElementType.HERO_TO_ACT, value=False, confidence=float(lay.acting_conf),
                             source="layout", attributes={"from": "acting_seat"}))
    if lay.hero_to_act:
        boxes = list(lay.action_boxes)
        for k, a in enumerate(lay.actions):
            b = boxes[k] if k < len(boxes) else None
            out.append(Detection(ElementType.ACTION_BUTTON, value=_action(a), confidence=float(lay.actions_conf),
                                 bbox=_box(b), source="ocr", attributes={"text": b.text if b is not None else ""}))
    if lay.hand_id:
        out.append(Detection(ElementType.HAND_ID, value=str(lay.hand_id), confidence=0.9, source="ocr"))
    for (x, y, r) in lay.pictures:
        out.append(Detection(ElementType.PLAYER_PICTURE, value=None, confidence=1.0,
                             bbox=(x - r, y - r, 2 * r, 2 * r), source="shapes", status=Status.VALID))
    if include_text:
        for b in res.text_boxes:
            out.append(Detection(ElementType.TEXT, value=b.text, confidence=float(max(0.0, min(1.0, b.confidence))),
                                 bbox=_box(b), source="ocr"))
    return out


def _seat_state(s, hero_has_cards: bool) -> Tuple[Optional[str], float]:
    if s.status in ("all-in", "all in"):
        return "all_in", 0.9
    if s.status in ("sitting out", "sitting_out"):
        return "sitting_out", 0.85
    if s.is_hero:
        return ("in_hand", 0.95) if hero_has_cards else (None, 0.0)
    if s.action is not None and s.action.kind == "fold":
        return "folded", max(0.75, float(s.action_conf))
    live = s.action is not None or getattr(s, "live_tag", None)  # (not chips out: a blind can fold)
    if s.has_cards is False and live:
        # no backs seen, but the seat called, raised, posted a blind or has chips out: it is in
        # the hand (tables that show no backs, or a tag hiding them). Its backs being missing is
        # weaker evidence than what it did, so in_hand, at the confidence of what was read.
        return "in_hand", max(0.75, float(s.action_conf or 0.0))
    if s.has_cards is not None:
        return ("in_hand" if s.has_cards else "folded"), float(s.cards_conf)
    if s.action is not None or getattr(s, "live_tag", None):
        return "in_hand", 0.75
    # chips in front alone are not enough: a blind who folds leaves them there until the street ends
    return None, 0.0


def debug_info(res) -> Dict[str, Any]:
    lay = res.layout
    return {
        "card_candidates": [{"bbox": list(_box(r.box)), "guess": r.guess, "code": r.code,
                             "confidence": float(r.confidence)} for r in res.readings],
        "ocr_boxes": [{"bbox": list(_box(b)), "text": b.text, "confidence": float(b.confidence)}
                      for b in res.text_boxes],
        "pictures": [[float(x), float(y), float(r)] for x, y, r in lay.pictures],
        "table_center": [float(lay.center[0]), float(lay.center[1])],
        "ocr_engine": res.ocr_engine,
        "layout_warnings": list(lay.warnings),
    }
