"""Scoring a FrameResult against the truth, category by category.

Every truth element and every detection lands in exactly one of four outcomes:

  correct         read, and the value is right
  incorrect       read, and the value is wrong (or it belongs to another seat)
  missed          on the picture, but no trusted value read (unknown, low confidence, not found)
  false_positive  a value read where the picture has none

Unknown is never counted as wrong: it is a miss. A wrong value is worse than a miss
downstream, which is why the two are kept apart. Metrics per category:

  precision = correct / (correct + incorrect + false_positive)   how often a value read is right
  recall    = correct / (correct + incorrect + missed)           how much of the truth is read right

The truth is a plain dict (one per image); the synthetic corpus writes it (vision/bench/corpus.py).

  {
    "seats": [{"index": 0, "is_hero": true, "plate": [cx, cy, w, h],   # plate: centre and size
               "name": "You" | null,          # as drawn; null when not drawn (a tag in its place)
               "stack": 200.0 | null,         # as drawn; null when not drawn (all in)
               "bet": 6.0 | 0 | null,         # as drawn; 0 when none; null when bets are never drawn
               "state": "in_hand" | "folded" | "all_in"}],
    "hero_cards": ["As", "Kh"], "board": ["2c", "7d", "Js"], "shown_cards": [],
    "pot": {"collected": 10.0, "total": 16.0, "mode": "total" | "pot" | "all"},
    "dealer_seat": 2, "acting_seat": 3 | null, "hero_to_act": false,
    "buttons": ["Fold", "Call $4", "Raise"], "hand_id": "357618007" | null,
    "blinds": [1.0, 2.0] | null
  }
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .derive import positions, round_of
from .schema import Detection, ElementType, FrameResult

OUTCOMES = ("correct", "incorrect", "missed", "false_positive")
CATEGORIES = ("seat", "player_name", "stack", "bet", "seat_state", "hero_card", "board_card", "shown_card",
              "pot", "blinds", "dealer_button", "acting_seat", "hero_to_act", "action_button", "hand_id",
              "betting_round", "position")


@dataclass
class CategoryScore:
    correct: int = 0
    incorrect: int = 0
    missed: int = 0
    false_positive: int = 0

    def add(self, other: "CategoryScore") -> None:
        for k in OUTCOMES:
            setattr(self, k, getattr(self, k) + getattr(other, k))

    @property
    def precision(self) -> Optional[float]:
        n = self.correct + self.incorrect + self.false_positive
        return self.correct / n if n else None

    @property
    def recall(self) -> Optional[float]:
        n = self.correct + self.incorrect + self.missed
        return self.correct / n if n else None

    @property
    def total(self) -> int:
        return self.correct + self.incorrect + self.missed + self.false_positive

    def to_dict(self) -> dict:
        d = {k: getattr(self, k) for k in OUTCOMES}
        d["precision"] = None if self.precision is None else round(self.precision, 4)
        d["recall"] = None if self.recall is None else round(self.recall, 4)
        return d


@dataclass
class Mistake:
    category: str
    outcome: str  # incorrect, missed, false_positive
    detail: str
    seat: Optional[int] = None  # truth seat index, when there is one
    detection: Optional[str] = None  # detection id

    def to_dict(self) -> dict:
        return {"category": self.category, "outcome": self.outcome, "detail": self.detail, "seat": self.seat,
                "detection": self.detection}


@dataclass
class Score:
    categories: Dict[str, CategoryScore] = field(default_factory=lambda: {c: CategoryScore() for c in CATEGORIES})
    mistakes: List[Mistake] = field(default_factory=list)
    frames: int = 0

    def add(self, other: "Score", keep_mistakes: int = 1000) -> None:
        self.frames += other.frames
        for c, s in other.categories.items():
            self.categories.setdefault(c, CategoryScore()).add(s)
        room = max(0, keep_mistakes - len(self.mistakes))
        self.mistakes.extend(other.mistakes[:room])

    def _bump(self, cat: str, outcome: str, detail: str = "", seat=None, det: Optional[Detection] = None):
        s = self.categories.setdefault(cat, CategoryScore())
        setattr(s, outcome, getattr(s, outcome) + 1)
        if outcome != "correct":
            self.mistakes.append(Mistake(cat, outcome, detail, seat, det.id if det is not None else None))

    def overall(self) -> CategoryScore:
        out = CategoryScore()
        for s in self.categories.values():
            out.add(s)
        return out

    def to_dict(self, mistakes: int = 50) -> dict:
        return {"frames": self.frames, "categories": {c: s.to_dict() for c, s in self.categories.items()},
                "overall": self.overall().to_dict(), "mistakes": [m.to_dict() for m in self.mistakes[:mistakes]]}


# ------------------------------------------------------------------ helpers
def amount_equal(a: float, b: float) -> bool:
    return abs(float(a) - float(b)) <= max(0.011, 0.005 * abs(float(b)))


def _norm_name(s: str) -> str:
    """Names compare without case and without spaces: OCR often drops the space between two
    words ("SamuelVousden"), and the app tells players apart the same way
    (app/poker/profiles.py, _name_key). Every other letter must match."""
    s = re.sub(r"(\.\.\.|…|\.\.)$", "", s.strip())
    return re.sub(r"\s+", "", s).casefold()


_KIND_RE = re.compile(r"^\s*(fold|check|call|bet|raise(?:\s*to)?|all[\s-]?in)\b", re.I)
_NUM_RE = re.compile(r"\d[\d,]*(?:\.\d+)?")


def parse_button(label: str) -> Optional[Tuple[str, Optional[float]]]:
    """'Call $92' -> ('call', 92.0); 'Raise to 240' -> ('raise', 240.0); 'Fold' -> ('fold', None)."""
    m = _KIND_RE.match(label)
    if not m:
        return None
    word = m.group(1).lower()
    kind = "all-in" if word.startswith("all") else ("raise" if word.startswith("raise") else word)
    n = _NUM_RE.search(label[m.end():])
    return kind, (float(n.group(0).replace(",", "")) if n else None)


def match_seats(frame: FrameResult, truth_seats: Sequence[dict]) -> Dict[int, int]:
    """Detected seat index -> truth seat index, by where the seat was read. One to one,
    nearest first; a detection is matched only within a plate's width and 1.5 heights."""
    pairs = []
    for d in frame.of_type(ElementType.SEAT):
        if d.value is None or d.bbox is None:
            continue
        cx, cy = d.bbox.center
        for t in truth_seats:
            px, py, w, h = t["plate"]
            dx, dy = abs(px - cx), abs(py - cy)
            if dx < w and dy < 1.5 * h:
                pairs.append((math.hypot(dx, dy), int(d.value), int(t["index"])))
            elif d.attributes.get("is_hero") and t.get("is_hero"):
                pairs.append((1e6 + math.hypot(dx, dy), int(d.value), int(t["index"])))  # hero: by role
    out: Dict[int, int] = {}
    used = set()
    for _, det, tru in sorted(pairs):
        if det not in out and tru not in used:
            out[det] = tru
            used.add(tru)
    return out


def _score_multiset(score: Score, cat: str, detected: List[Detection], truth: List[Any], eq=lambda a, b: a == b):
    """Unordered values: each truth value is matched by at most one detection."""
    known = [d for d in detected if d.known]
    left = list(truth)
    rest: List[Detection] = []
    for d in known:
        k = next((i for i, t in enumerate(left) if eq(d.value, t)), None)
        if k is None:
            rest.append(d)
        else:
            left.pop(k)
            score._bump(cat, "correct", det=d)
    for d in rest:
        if left:
            t = left.pop(0)
            score._bump(cat, "incorrect", f"read {d.value!r}, true {t!r}", det=d)
        else:
            score._bump(cat, "false_positive", f"read {d.value!r}, nothing there", det=d)
    guesses = [d.guess for d in detected if not d.known and d.guess is not None]
    for t in left:
        why = "low confidence" if t in guesses else ("unreadable" if any(not d.known for d in detected) else "not found")
        score._bump(cat, "missed", f"{t!r} not read ({why})")


def _score_single(score: Score, cat: str, det: Optional[Detection], truth: Any, eq=lambda a, b: a == b,
                  seat: Optional[int] = None):
    have = det is not None and det.known
    if truth is None:
        if have:
            score._bump(cat, "false_positive", f"read {det.value!r}, nothing there", seat, det)
        return
    if not have:
        why = "not found" if det is None else f"{det.status.value}" + (f" (guess {det.guess!r})" if det.guess is not None else "")
        score._bump(cat, "missed", f"true {truth!r}: {why}", seat, det)
    elif eq(det.value, truth):
        score._bump(cat, "correct", seat=seat, det=det)
    else:
        score._bump(cat, "incorrect", f"read {det.value!r}, true {truth!r}", seat, det)


def _one(frame: FrameResult, t: ElementType, seat: Optional[int] = None) -> Optional[Detection]:
    ds = [d for d in frame.of_type(t) if seat is None or d.seat == seat]
    known = [d for d in ds if d.known]
    return (known or ds or [None])[0]


# ------------------------------------------------------------------ scoring
def score_frame(frame: FrameResult, truth: dict) -> Score:
    score = Score(frames=1)
    tseats = truth.get("seats", [])
    seat_map = match_seats(frame, tseats)  # detected -> truth
    by_truth = {v: k for k, v in seat_map.items()}

    # seats found
    for d in frame.of_type(ElementType.SEAT):
        if d.value is None:
            continue
        if int(d.value) in seat_map:
            score._bump("seat", "correct", seat=seat_map[int(d.value)], det=d)
        else:
            score._bump("seat", "false_positive", f"seat read at {d.bbox.to_list() if d.bbox else None}, none there", det=d)
    for t in tseats:
        if t["index"] not in by_truth:
            score._bump("seat", "missed", f"seat {t['index']} ({t.get('name')}) not found", t["index"])

    # what belongs to each seat (only for seats found: a lost seat is counted once, above)
    for t in tseats:
        det_seat = by_truth.get(t["index"])
        if det_seat is None:
            continue
        i = t["index"]
        name = _one(frame, ElementType.PLAYER_NAME, det_seat)
        _score_single(score, "player_name", name, t.get("name"),
                      eq=lambda a, b: _norm_name(a) == _norm_name(b), seat=i)
        if t.get("stack") is not None or t.get("state") != "all_in":
            _score_single(score, "stack", _one(frame, ElementType.STACK, det_seat), t.get("stack"), amount_equal, i)
        if t.get("bet") is not None:
            bet = _one(frame, ElementType.BET, det_seat)
            if t["bet"] == 0:
                if bet is not None and bet.known and bet.value > 0:
                    score._bump("bet", "false_positive", f"read {bet.value!r}, no bet", i, bet)
            else:
                _score_single(score, "bet", bet, t["bet"], amount_equal, i)
        if not t.get("is_hero"):
            _score_single(score, "seat_state", _one(frame, ElementType.SEAT_STATE, det_seat), t.get("state"), seat=i)

    # cards
    _score_multiset(score, "hero_card", frame.of_type(ElementType.HERO_CARD), list(truth.get("hero_cards", [])))
    _score_multiset(score, "board_card", frame.of_type(ElementType.BOARD_CARD), list(truth.get("board", [])))
    _score_multiset(score, "shown_card", frame.of_type(ElementType.SHOWN_CARD), list(truth.get("shown_cards", [])))

    # the pot: the value must be the amount drawn that means what the detection says it means
    pot_t = truth.get("pot") or {}
    pot = _one(frame, ElementType.POT)
    mode = pot_t.get("mode", "pot")
    collected, total = float(pot_t.get("collected", 0.0)), float(pot_t.get("total", 0.0))
    if mode == "total":  # "Total pot" (with the bets) and the pile from earlier rounds, both drawn
        drawn = {True: total if total > 0 else None, False: collected if collected > 0 else None}
        if pot is not None and pot.known:
            want = drawn[bool(pot.attributes.get("includes_bets"))]
            if want is None and drawn[not pot.attributes.get("includes_bets")] is not None:
                score._bump("pot", "incorrect", f"read {pot.value!r} with includes_bets="
                            f"{bool(pot.attributes.get('includes_bets'))}, no such amount drawn", det=pot)
            else:
                _score_single(score, "pot", pot, want, amount_equal)
        else:
            _score_single(score, "pot", pot, drawn[True] if drawn[True] is not None else drawn[False], amount_equal)
    elif mode == "all":
        _score_single(score, "pot", pot, total if total > 0 else None, amount_equal)
    else:
        if pot is not None and pot.known and pot.attributes.get("includes_bets") and total != collected:
            score._bump("pot", "incorrect", f"read {pot.value!r} as a total, the pot drawn ({collected:g}) "
                        "is earlier rounds only", det=pot)
        else:
            _score_single(score, "pot", pot, collected if collected > 0 else None, amount_equal)

    blinds = _one(frame, ElementType.BLINDS)
    _score_single(score, "blinds", blinds, truth.get("blinds"),
                  eq=lambda a, b: amount_equal(a[0], b[0]) and amount_equal(a[1], b[1]))

    # seat-valued elements: compare in truth seat numbers
    for cat, t, key in (("dealer_button", ElementType.DEALER_BUTTON, "dealer_seat"),
                        ("acting_seat", ElementType.ACTING_SEAT, "acting_seat")):
        d = _one(frame, t)
        mapped = None
        if d is not None and d.known:
            mapped = seat_map.get(int(d.value), -1)
        tv = truth.get(key)
        if d is not None and d.known:
            if tv is None:
                score._bump(cat, "false_positive", f"read seat {mapped}, none", det=d)
            elif mapped == tv:
                score._bump(cat, "correct", det=d)
            else:
                score._bump(cat, "incorrect", f"read seat {mapped}, true {tv}", det=d)
        elif tv is not None:
            score._bump(cat, "missed", f"true seat {tv}: not read", det=d)

    _score_single(score, "hero_to_act", _one(frame, ElementType.HERO_TO_ACT), truth.get("hero_to_act"))

    truth_buttons = [b for b in (parse_button(x) for x in truth.get("buttons", [])) if b is not None]

    def button_eq(v, t):
        if not isinstance(v, dict) or v.get("kind") != t[0]:
            return False
        return t[1] is None or (v.get("amount") is not None and amount_equal(v["amount"], t[1]))

    _score_multiset(score, "action_button", frame.of_type(ElementType.ACTION_BUTTON), truth_buttons, button_eq)
    _score_single(score, "hand_id", _one(frame, ElementType.HAND_ID), truth.get("hand_id"),
                  eq=lambda a, b: re.sub(r"\D", "", str(a)) == re.sub(r"\D", "", str(b)))

    # derived elements, against what the truth's board and button give (derive.py)
    rnd = round_of(len(truth.get("board", [])))
    if rnd is not None:
        _score_single(score, "betting_round", _one(frame, ElementType.BETTING_ROUND), rnd)
    if truth.get("dealer_seat") is not None:
        tpos = positions([t["index"] for t in tseats if t.get("state") != "sitting_out"], int(truth["dealer_seat"]))
        for t in tseats:
            if t["index"] in tpos and by_truth.get(t["index"]) is not None:
                _score_single(score, "position", _one(frame, ElementType.POSITION, by_truth[t["index"]]),
                              tpos[t["index"]], seat=t["index"])
    return score


def score_frames(pairs: Sequence[Tuple[FrameResult, dict]]) -> Score:
    total = Score(frames=0)
    for frame, truth in pairs:
        total.add(score_frame(frame, truth))
    return total


def outcome_table(score: Score) -> str:
    """Markdown table of one Score."""
    rows = ["| Category | Correct | Incorrect | Missed | False positive | Precision | Recall |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]

    def pct(v):
        return "n/a" if v is None else f"{100 * v:.1f}%"

    for c in list(CATEGORIES) + [c for c in score.categories if c not in CATEGORIES]:
        s = score.categories.get(c)
        if s is None or s.total == 0:
            continue
        rows.append(f"| {c} | {s.correct} | {s.incorrect} | {s.missed} | {s.false_positive} | {pct(s.precision)} | "
                    f"{pct(s.recall)} |")
    o = score.overall()
    rows.append(f"| **all** | {o.correct} | {o.incorrect} | {o.missed} | {o.false_positive} | {pct(o.precision)} | "
                f"{pct(o.recall)} |")
    return "\n".join(rows)



def truth_from_frame(frame: FrameResult) -> dict:
    """A truth dict (the format above) drafted from a read, for a person to correct and save as a
    test fixture. Unknown values are left null: the person fills them in. Each seat's plate is
    the box the reader found for it."""
    def val(t, seat=None):
        ds = [d for d in frame.of_type(t) if seat is None or d.seat == seat]
        if not ds:
            return None
        d = ds[0]
        return d.value if d.value is not None else None

    seats = []
    for s in frame.seats:
        sd = next((d for d in frame.of_type(ElementType.SEAT) if d.value == s), None)
        b = sd.bbox if sd is not None else None
        plate = [b.x + b.w / 2, b.y + b.h / 2, b.w, b.h] if b is not None else None
        state = val(ElementType.SEAT_STATE, s)
        is_hero = bool(sd.attributes.get("is_hero")) if sd is not None else False
        bet = val(ElementType.BET, s)
        seats.append({"index": int(s), "is_hero": is_hero, "plate": plate, "name": val(ElementType.PLAYER_NAME, s),
                      "stack": val(ElementType.STACK, s), "bet": bet if bet is not None else 0.0,
                      "state": "in_hand" if is_hero else state})
    pot = next(iter(frame.of_type(ElementType.POT)), None)
    pot_v = pot.value if pot is not None else None
    includes = bool(pot.attributes.get("includes_bets")) if pot is not None else False
    bets = sum(float(s["bet"] or 0) for s in seats)
    pot_t = None
    if pot_v is not None:
        pot_t = ({"collected": max(0.0, float(pot_v) - bets), "total": float(pot_v), "mode": "all"} if includes
                 else {"collected": float(pot_v), "total": float(pot_v) + bets, "mode": "pot"})

    def cards(t):
        return [d.value for d in frame.of_type(t) if d.value is not None]

    buttons = []
    for d in frame.of_type(ElementType.ACTION_BUTTON):
        v = d.value
        if isinstance(v, dict):
            a = v.get("amount")
            buttons.append(f"{v.get('kind', '').capitalize()}" + (f" {a:g}" if isinstance(a, (int, float)) else ""))
    return {
        "seats": seats, "hero_cards": cards(ElementType.HERO_CARD), "board": cards(ElementType.BOARD_CARD),
        "shown_cards": cards(ElementType.SHOWN_CARD), "pot": pot_t,
        "dealer_seat": val(ElementType.DEALER_BUTTON), "acting_seat": val(ElementType.ACTING_SEAT),
        "hero_to_act": bool(val(ElementType.HERO_TO_ACT)), "buttons": buttons,
        "hand_id": val(ElementType.HAND_ID), "blinds": val(ElementType.BLINDS),
        "drafted_from": {"backend": frame.backend, "version": frame.backend_version},
        "checked_by_person": False,
    }
