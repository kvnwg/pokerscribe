"""The data contract: what the vision engine returns for one image.

A FrameResult holds a list of Detections. Each Detection is one thing read from the picture:
its type, its value, where it is, how sure the reader is, and whether it passed the checks.
Everything here is plain data with explicit types, serialised to JSON by to_dict() and read
back by from_dict(). The JSON shape is pinned by schemas/frame.schema.json.

Unreadable means unknown: a Detection whose value could not be read has value None and status
UNREADABLE or LOW_CONFIDENCE. A low-confidence best guess may be kept in `guess` for a person
to look at, but it is never the value. Hidden cards are never inferred.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple

from .version import SCHEMA_VERSION, __version__

CARD_RANKS = "23456789TJQKA"
CARD_SUITS = "shdc"


class ElementType(str, Enum):
    """What a detection is. Values are the strings used in JSON."""

    TEXT = "text"  # a line of text as the OCR read it (value: str)
    HERO_CARD = "hero_card"  # one of your face-up cards (value: "As")
    BOARD_CARD = "board_card"  # a community card (value: "Td")
    SHOWN_CARD = "shown_card"  # another player's card turned face up (value: "9h")
    SEAT = "seat"  # an occupied seat (value: seat index; attributes.is_hero)
    PLAYER_NAME = "player_name"  # value: str
    STACK = "stack"  # chips behind (value: float)
    BET = "bet"  # chips in front of a seat this round (value: float)
    SEAT_STATE = "seat_state"  # value: one of SEAT_STATES
    LAST_ACTION = "last_action"  # tag on a plate (value: {"kind": str, "amount": float|None})
    POT = "pot"  # value: float; attributes.includes_bets: bool
    BLINDS = "blinds"  # value: [small, big]
    DEALER_BUTTON = "dealer_button"  # value: seat index the disc belongs to
    ACTING_SEAT = "acting_seat"  # value: seat index with the timer bar or ring
    HERO_TO_ACT = "hero_to_act"  # value: bool (your buttons are showing, or not)
    ACTION_BUTTON = "action_button"  # value: {"kind": str, "amount": float|None}
    HAND_ID = "hand_id"  # value: digits as str
    PLAYER_PICTURE = "player_picture"  # value: None; a round avatar, bbox only
    BETTING_ROUND = "betting_round"  # value: "preflop", "flop", "turn" or "river" (derived from the board)
    POSITION = "position"  # value: "BTN", "SB", "BB", "UTG", ... (derived from the dealer button and the seats)


ELEMENT_TYPES = [t.value for t in ElementType]
SEAT_STATES = ["in_hand", "folded", "all_in", "sitting_out"]
ACTION_KINDS = ["fold", "check", "call", "bet", "raise", "all-in"]
# element types that belong to one seat: their detection carries `seat`
SEAT_ELEMENTS = {ElementType.SEAT, ElementType.PLAYER_NAME, ElementType.STACK, ElementType.BET,
                 ElementType.SEAT_STATE, ElementType.LAST_ACTION, ElementType.POSITION}
BETTING_ROUNDS = ["preflop", "flop", "turn", "river"]


class Status(str, Enum):
    VALID = "valid"  # read with enough confidence and passed every check
    LOW_CONFIDENCE = "low_confidence"  # read, but below the threshold: value None, guess kept
    UNREADABLE = "unreadable"  # something is there but nothing could be read
    INVALID = "invalid"  # read, but a consistency check failed (see errors)


STATUSES = [s.value for s in Status]


@dataclass
class BBox:
    """Axis-aligned box in the input image's pixels: left, top, width, height."""

    x: int
    y: int
    w: int
    h: int

    def __post_init__(self):
        self.x, self.y, self.w, self.h = int(round(self.x)), int(round(self.y)), int(round(self.w)), int(round(self.h))
        if self.w < 0 or self.h < 0:
            raise ValueError(f"negative box size: {self.w}x{self.h}")

    @property
    def center(self) -> Tuple[float, float]:
        return self.x + self.w / 2.0, self.y + self.h / 2.0

    def to_list(self) -> List[int]:
        return [self.x, self.y, self.w, self.h]

    @staticmethod
    def from_any(b: Any) -> Optional["BBox"]:
        if b is None:
            return None
        if isinstance(b, BBox):
            return b
        x, y, w, h = b
        return BBox(x, y, w, h)


@dataclass
class Detection:
    type: ElementType
    value: Any = None
    confidence: float = 0.0
    bbox: Optional[BBox] = None
    status: Status = Status.VALID
    seat: Optional[int] = None  # the seat this belongs to (seat elements only)
    guess: Any = None  # best guess when the value is not trusted; never treated as the value
    errors: List[str] = field(default_factory=list)
    attributes: Dict[str, Any] = field(default_factory=dict)
    source: str = ""  # the stage that produced it ("ocr", "cards", "layout", ...)
    timestamp: Optional[float] = None  # seconds since the epoch, set by the engine
    id: str = ""  # unique within the frame, set by the engine

    def __post_init__(self):
        self.type = ElementType(self.type)
        self.status = Status(self.status)
        self.bbox = BBox.from_any(self.bbox)
        c = float(self.confidence)
        if not (0.0 <= c <= 1.0) or math.isnan(c):
            raise ValueError(f"confidence out of range: {c}")
        self.confidence = round(c, 4)

    @property
    def known(self) -> bool:
        return self.value is not None and self.status == Status.VALID

    def to_dict(self) -> dict:
        d = {
            "id": self.id,
            "type": self.type.value,
            "value": _plain(self.value),
            "confidence": self.confidence,
            "bbox": self.bbox.to_list() if self.bbox else None,
            "status": self.status.value,
            "seat": self.seat,
            "errors": list(self.errors),
            "attributes": _plain(self.attributes),
            "source": self.source,
            "timestamp": self.timestamp,
        }
        if self.guess is not None:
            d["guess"] = _plain(self.guess)
        return d

    @staticmethod
    def from_dict(d: dict) -> "Detection":
        return Detection(type=d["type"], value=d.get("value"), confidence=d.get("confidence", 0.0),
                         bbox=d.get("bbox"), status=d.get("status", "valid"), seat=d.get("seat"),
                         guess=d.get("guess"), errors=list(d.get("errors") or []),
                         attributes=dict(d.get("attributes") or {}), source=d.get("source", ""),
                         timestamp=d.get("timestamp"), id=d.get("id", ""))


@dataclass
class Check:
    """One consistency check over the frame (validation.py)."""

    name: str
    passed: bool
    detail: str = ""
    detections: List[str] = field(default_factory=list)  # ids of the detections it concerns

    def to_dict(self) -> dict:
        return {"name": self.name, "passed": self.passed, "detail": self.detail, "detections": list(self.detections)}

    @staticmethod
    def from_dict(d: dict) -> "Check":
        return Check(d["name"], bool(d["passed"]), d.get("detail", ""), list(d.get("detections") or []))


@dataclass
class FrameResult:
    detections: List[Detection] = field(default_factory=list)
    image_size: Tuple[int, int] = (0, 0)  # width, height
    frame_id: str = ""
    timestamp: float = 0.0
    backend: str = ""
    backend_version: str = ""
    engine_version: str = __version__
    schema_version: str = SCHEMA_VERSION
    timings: Dict[str, float] = field(default_factory=dict)  # stage -> seconds, "total" included
    checks: List[Check] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)  # the frame could not be read at all, or partly
    source: Dict[str, Any] = field(default_factory=dict)  # where the image came from (caller's label)
    debug: Dict[str, Any] = field(default_factory=dict)  # intermediate results, when asked for
    native: Any = field(default=None, repr=False, compare=False)  # the backend's own result, not serialised

    # ------------------------------------------------------------ queries
    def of_type(self, t: "ElementType | str") -> List[Detection]:
        t = ElementType(t)
        return [d for d in self.detections if d.type == t]

    def for_seat(self, seat: int, t: "ElementType | str | None" = None) -> List[Detection]:
        out = [d for d in self.detections if d.seat == seat]
        return [d for d in out if d.type == ElementType(t)] if t is not None else out

    def value(self, t: "ElementType | str", seat: Optional[int] = None) -> Any:
        """The value of the one known detection of this type (and seat), or None."""
        ds = [d for d in self.of_type(t) if d.known and (seat is None or d.seat == seat)]
        return ds[0].value if len(ds) == 1 else None

    def values(self, t: "ElementType | str") -> List[Any]:
        return [d.value for d in self.of_type(t) if d.known]

    @property
    def valid(self) -> bool:
        return not self.errors and all(c.passed for c in self.checks)

    @property
    def seats(self) -> List[int]:
        return sorted({d.value for d in self.of_type(ElementType.SEAT) if d.value is not None})

    def summary(self) -> dict:
        """The table as plain data: what was read, with None for anything unknown. This is the
        documented hand-over for code that consumes a read (vision/README.md, "Data interface");
        the full per-detection JSON (`to_dict`) stays the place for confidences and errors."""
        known = lambda t: [d.value for d in self.of_type(t) if d.known]  # noqa: E731
        pot = next((d for d in self.of_type(ElementType.POT) if d.known), None)
        seats = []
        for i in self.seats:
            def one(t, i=i):
                ds = [d for d in self.for_seat(i, t) if d.known]
                return ds[0].value if len(ds) == 1 else None
            seat_d = next((d for d in self.of_type(ElementType.SEAT) if d.value == i), None)
            seats.append({"seat": i, "is_hero": bool(seat_d and seat_d.attributes.get("is_hero")),
                          "name": one(ElementType.PLAYER_NAME), "position": one(ElementType.POSITION),
                          "stack": one(ElementType.STACK), "bet": one(ElementType.BET),
                          "state": one(ElementType.SEAT_STATE), "last_action": one(ElementType.LAST_ACTION)})
        return {
            "betting_round": self.value(ElementType.BETTING_ROUND),
            "hero_cards": known(ElementType.HERO_CARD),
            "board": known(ElementType.BOARD_CARD),
            "shown_cards": known(ElementType.SHOWN_CARD),
            "pot": None if pot is None else {"amount": pot.value, "includes_bets": pot.attributes.get("includes_bets")},
            "blinds": self.value(ElementType.BLINDS),
            "dealer_seat": self.value(ElementType.DEALER_BUTTON),
            "acting_seat": self.value(ElementType.ACTING_SEAT),
            "hero_to_act": self.value(ElementType.HERO_TO_ACT),
            "buttons": known(ElementType.ACTION_BUTTON),
            "hand_id": self.value(ElementType.HAND_ID),
            "seats": seats,
            "unknown": [{"type": d.type.value, "seat": d.seat, "guess": d.guess, "status": d.status.value}
                        for d in self.detections if d.value is None and d.type not in (
                            ElementType.TEXT, ElementType.PLAYER_PICTURE)],
            "valid": self.valid,
            "errors": list(self.errors),
        }

    # ------------------------------------------------------------ JSON
    def to_dict(self, include_debug: bool = True) -> dict:
        d = {
            "schema_version": self.schema_version,
            "engine_version": self.engine_version,
            "backend": self.backend,
            "backend_version": self.backend_version,
            "frame_id": self.frame_id,
            "timestamp": self.timestamp,
            "image": {"width": int(self.image_size[0]), "height": int(self.image_size[1])},
            "detections": [x.to_dict() for x in self.detections],
            "checks": [c.to_dict() for c in self.checks],
            "valid": self.valid,
            "timings": {k: round(float(v), 6) for k, v in self.timings.items()},
            "warnings": list(self.warnings),
            "errors": list(self.errors),
            "source": _plain(self.source),
        }
        if include_debug and self.debug:
            d["debug"] = _plain(self.debug)
        return d

    @staticmethod
    def from_dict(d: dict) -> "FrameResult":
        if d.get("schema_version") != SCHEMA_VERSION:
            raise ValueError(f"unsupported schema version {d.get('schema_version')!r}, expected {SCHEMA_VERSION!r}")
        img = d.get("image") or {}
        return FrameResult(
            detections=[Detection.from_dict(x) for x in d.get("detections", [])],
            image_size=(int(img.get("width", 0)), int(img.get("height", 0))),
            frame_id=d.get("frame_id", ""), timestamp=float(d.get("timestamp", 0.0)),
            backend=d.get("backend", ""), backend_version=d.get("backend_version", ""),
            engine_version=d.get("engine_version", ""), schema_version=d["schema_version"],
            timings=dict(d.get("timings") or {}), checks=[Check.from_dict(c) for c in d.get("checks", [])],
            warnings=list(d.get("warnings") or []), errors=list(d.get("errors") or []),
            source=dict(d.get("source") or {}), debug=dict(d.get("debug") or {}),
        )


def is_card_code(v: Any) -> bool:
    return isinstance(v, str) and len(v) == 2 and v[0] in CARD_RANKS and v[1] in CARD_SUITS


def _plain(v: Any) -> Any:
    """JSON-ready copy: tuples to lists, enums to values, numpy scalars to Python numbers."""
    if isinstance(v, Enum):
        return v.value
    if isinstance(v, dict):
        return {str(k): _plain(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_plain(x) for x in v]
    if isinstance(v, BBox):
        return v.to_list()
    if hasattr(v, "item") and callable(v.item):  # numpy scalar
        return v.item()
    if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
        return None
    return v
