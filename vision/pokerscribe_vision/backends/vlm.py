"""The "vlm" backend: a vision-language model (Claude, through Anthropic's API) reads the table.

The rule-based classic backend reads the tables its rules were written for. This one sends the
picture to a model that reads a table the way a person does, so a layout it has never seen is
not a new problem. It costs money and time per picture (an API call, about 1 to 3 seconds), so
it is meant as a fallback or a cross-check, not the default (docs/research/VISION_ENGINE.md).

The model answers in a fixed JSON shape (structured outputs, ANSWER_SCHEMA below); this module
turns that answer into the engine's Detections. Where the model says it is unsure of a value,
the detection gets a confidence below the default threshold, so the engine keeps it only as a
guess. A card code that isn't a card becomes unreadable. Nothing is filled in.

The package's rules hold here too: this backend reads only the image it is handed. Where
pictures come from, and whether sending them to an API is allowed, is the caller's decision
(PokerScribe's rule 4; sending a client's footage to the API needs the client's consent, and
names on the screen go with it). The API key comes from the environment (ANTHROPIC_API_KEY or an
`ant auth login` profile), never from the code.

Usage and cost are counted on the backend object (`usage`, `cost_usd()`), for the benchmark.
"""
from __future__ import annotations

import base64
import json
import re
import time
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from ..config import VisionConfig
from ..interfaces import BackendOutput
from ..schema import ACTION_KINDS, Detection, ElementType, Status

VERSION = "0.1.0"
DEFAULT_MODEL = "claude-opus-5-5"
# dollars per million tokens: input, output, cache read (Anthropic's list prices, Nov 2026)
PRICES = {"claude-opus-5-5": (4.0, 20.0, 0.20), "claude-sonnet-5-5": (2.0, 10.0, 0.10),
          "claude-haiku-5-5": (0.10, 0.50, 0.01)}
SURE, UNSURE = 0.9, 0.4  # UNSURE is below the default threshold (0.70): kept as a guess only
CARD_RE = re.compile(r"^[2-9TJQKA][shdc]$")
MAX_SIDE = 1568  # longer pictures are scaled down before sending; boxes are scaled back

SEAT_FIELDS = ["name", "stack", "bet", "state"]
TOP_FIELDS = ["pot", "blinds", "dealer_seat", "acting_seat", "hero_to_act", "buttons", "hand_id"]


def _nullable(t: dict) -> dict:
    return {"anyOf": [t, {"type": "null"}]}


def _obj(props: dict) -> dict:
    return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}


_CARD = _obj({"card": {"type": "string", "description": "rank 23456789TJQKA (10 is T) and suit s h d c, e.g. Td"},
              "sure": {"type": "boolean"}})
ANSWER_SCHEMA = _obj({
    "seats": {"type": "array", "description": "every occupied seat: yours first, then clockwise", "items": _obj({
        "x": {"type": "number", "description": "centre of the seat's name plate, image pixels"},
        "y": {"type": "number"},
        "is_hero": {"type": "boolean"},
        "name": _nullable({"type": "string"}),
        "stack": _nullable({"type": "number"}),
        "bet": _nullable({"type": "number"}),
        "state": {"type": "string", "enum": ["in_hand", "folded", "all_in", "sitting_out", "unknown"]},
        "unsure": {"type": "array", "items": {"type": "string", "enum": SEAT_FIELDS}},
    })},
    "hero_cards": {"type": "array", "items": _CARD},
    "board": {"type": "array", "items": _CARD},
    "shown_cards": {"type": "array", "items": _CARD},
    "pot": _nullable(_obj({"amount": {"type": "number"}, "includes_bets": {"type": "boolean"}})),
    "blinds": _nullable(_obj({"small": {"type": "number"}, "big": {"type": "number"}})),
    "dealer_seat": _nullable({"type": "integer"}),
    "acting_seat": _nullable({"type": "integer"}),
    "hero_to_act": _nullable({"type": "boolean"}),
    "buttons": {"type": "array", "items": _obj({
        "text": {"type": "string"},
        "kind": {"type": "string", "enum": ACTION_KINDS + ["other"]},
        "amount": _nullable({"type": "number"}),
    })},
    "hand_id": _nullable({"type": "string"}),
    "unsure": {"type": "array", "items": {"type": "string", "enum": TOP_FIELDS}},
})

INSTRUCTIONS = """You read screenshots of online poker tables and report exactly what is drawn on them, as JSON.

Report only what you can see. Never infer a value that is not drawn: a face-down card is not a card, a missing amount is null. When you can see something but cannot read it with confidence, still give your best reading and list the field in "unsure" (per seat, or at the top level; for a card set "sure": false).

Seats
- One entry per occupied seat. Your seat (the player whose cards are face up at the bottom, or the seat the table is drawn around) first, then the others clockwise.
- x, y: the centre of the seat's name plate (or its name and stack), in pixels of this image (the size is given below).
- name: the player name as drawn. null when the plate shows an action word (Fold, Call, Raise, Check, Bet, All in) in place of the name.
- stack: chips behind the player, as drawn. null when not drawn (for example the plate says All in).
- bet: chips in front of the seat in this betting round, as drawn; 0 when there are none.
- state: in_hand (holding cards, face down or up), folded (no cards, or greyed out), all_in, sitting_out, unknown.

Amounts
- Numbers as drawn, without currency symbols or codes: "$1,250" is 1250, "C$7.31" is 7.31, "2.5K" is 2500, "1.2M" is 1200000. Do not convert to big blinds.

Cards
- hero_cards: your face-up cards. board: the community cards in the middle, left to right. shown_cards: other players' cards turned face up.
- Codes: rank 2 3 4 5 6 7 8 9 T J Q K A (10 is T), suit s (spades), h (hearts), d (diamonds), c (clubs). Look at the suit symbol, not only the colour: some decks use four colours.

Pot
- The pot amount drawn on the table. includes_bets: true when the figure counts the bets currently in front of the players (labels like "Total pot"), false when it is the pot from earlier rounds only. If both are drawn, report one and set includes_bets to match it. null when no pot is drawn.

Other
- dealer_seat: index (in your seats list) of the seat with the dealer button. acting_seat: index of the seat whose turn it is (timer bar, ring, countdown or highlight); null when no seat is acting.
- hero_to_act: true when your action buttons (Fold, Check, Call, Bet, Raise) are showing; false when they are not.
- buttons: your action buttons as drawn, with their kind and amount (null when none drawn).
- blinds: the stakes when written on the table (for example "$1/$2"), else null. hand_id: the hand number when written, digits only, else null."""


def _encode(image: np.ndarray) -> Tuple[str, float]:
    """PNG in base64, scaled down if the longer side exceeds MAX_SIDE; the scale used."""
    import cv2

    h, w = image.shape[:2]
    scale = min(1.0, MAX_SIDE / max(h, w))
    if scale < 1.0:
        image = cv2.resize(image, (round(w * scale), round(h * scale)), interpolation=cv2.INTER_AREA)
    ok, buf = cv2.imencode(".png", image)
    if not ok:
        raise ValueError("could not encode the picture")
    return base64.standard_b64encode(buf.tobytes()).decode("ascii"), scale


class VlmBackend:
    name = "vlm"
    version = VERSION

    def __init__(self, model: str = DEFAULT_MODEL, effort: str = "medium", client: Any = None,
                 fallbacks: bool = True, max_tokens: int = 16000):
        """`client`: an anthropic.Anthropic (or a stand-in with the same messages API); built
        from the environment on the first call when not given. `fallbacks`: let the API retry
        a declined request on another model (server-side fallback) instead of failing."""
        self.model = model
        self.effort = effort
        self.fallbacks = fallbacks
        self.max_tokens = max_tokens
        self._client = client
        self.usage: Dict[str, int] = {"calls": 0, "input_tokens": 0, "output_tokens": 0,
                                      "cache_read_input_tokens": 0, "cache_creation_input_tokens": 0}

    # ------------------------------------------------------------ the call
    def _get_client(self):
        if self._client is None:
            import anthropic

            self._client = anthropic.Anthropic()
        return self._client

    def request(self, image: np.ndarray) -> Tuple[dict, float]:
        """The request body for this picture, and the scale the picture was sent at."""
        data, scale = _encode(image)
        h, w = image.shape[:2]
        size = f"This image is {round(w * scale)} x {round(h * scale)} pixels. Read the table."
        body = dict(
            model=self.model, max_tokens=self.max_tokens,
            system=[{"type": "text", "text": INSTRUCTIONS, "cache_control": {"type": "ephemeral"}}],
            messages=[{"role": "user", "content": [
                {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": data}},
                {"type": "text", "text": size}]}],
            output_config={"effort": self.effort, "format": {"type": "json_schema", "schema": ANSWER_SCHEMA}},
        )
        if self.fallbacks and self.model in ("claude-opus-5-5", "claude-sonnet-5-5"):
            body.update(betas=["server-side-fallback-2026-07-01"], fallbacks="default")
        return body, scale

    def ask(self, image: np.ndarray) -> Tuple[dict, float, Any]:
        """The model's answer (parsed JSON), the scale, and the raw response."""
        body, scale = self.request(image)
        client = self._get_client()
        create = client.beta.messages.create if "betas" in body else client.messages.create
        resp = create(**body)
        self._count(resp)
        if getattr(resp, "stop_reason", None) == "refusal":
            raise RuntimeError(f"the model declined the picture: {getattr(resp, 'stop_details', None)}")
        if getattr(resp, "stop_reason", None) == "max_tokens":
            raise RuntimeError("the answer was cut off (max_tokens)")
        text = next((b.text for b in resp.content if getattr(b, "type", "") == "text"), None)
        if text is None:
            raise RuntimeError("no answer in the response")
        return json.loads(text), scale, resp

    def _count(self, resp) -> None:
        self.usage["calls"] += 1
        u = getattr(resp, "usage", None)
        for k in ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"):
            self.usage[k] += int(getattr(u, k, 0) or 0)

    def cost_usd(self) -> Optional[float]:
        p = PRICES.get(self.model)
        if p is None:
            return None
        u = self.usage
        return (u["input_tokens"] * p[0] + u["cache_creation_input_tokens"] * p[0] * 1.25
                + u["cache_read_input_tokens"] * p[2] + u["output_tokens"] * p[1]) / 1e6

    def detect(self, image: np.ndarray, config: VisionConfig) -> BackendOutput:
        t = time.perf_counter()
        answer, scale, resp = self.ask(image)
        out = BackendOutput(timings={"api": time.perf_counter() - t}, native=answer)
        out.detections, out.warnings = to_detections(answer, scale, image.shape[1], image.shape[0])
        if getattr(resp, "model", self.model) != self.model:
            out.warnings.append(f"answered by {resp.model} (fallback)")
        if config.debug:
            out.debug = {"answer": answer, "model": getattr(resp, "model", self.model), "scale": scale}
        return out


# ------------------------------------------------------------ answer -> detections
def _num(v) -> Optional[float]:
    return None if v is None or isinstance(v, bool) else float(v)


def to_detections(a: dict, scale: float = 1.0, width: int = 0, height: int = 0) -> Tuple[List[Detection], List[str]]:
    """The model's answer (ANSWER_SCHEMA) as Detections, in the input image's pixels."""
    out: List[Detection] = []
    warns: List[str] = []
    top_unsure = set(a.get("unsure") or [])

    def conf(unsure: bool) -> float:
        return UNSURE if unsure else SURE

    for key, t in (("hero_cards", ElementType.HERO_CARD), ("board", ElementType.BOARD_CARD),
                   ("shown_cards", ElementType.SHOWN_CARD)):
        for c in (a.get(key) or [])[: {"hero_cards": 2, "board": 5}.get(key, 18)]:
            code = str(c.get("card", "")).strip()
            code = code[:-1].upper().replace("10", "T") + code[-1:].lower() if code else code
            if CARD_RE.match(code):
                out.append(Detection(t, value=code, confidence=conf(not c.get("sure", True)), source="vlm"))
            else:
                out.append(Detection(t, value=None, status=Status.UNREADABLE, source="vlm",
                                     attributes={"raw": c.get("card")}))
                warns.append(f"{key}: {c.get('card')!r} is not a card")

    seats = a.get("seats") or []
    hw, hh = max(40, width // 20), max(20, height // 40)  # a box around the plate centre
    for i, s in enumerate(seats):
        cx, cy = float(s.get("x", 0)) / scale, float(s.get("y", 0)) / scale
        box = (max(0, cx - hw), max(0, cy - hh), 2 * hw, 2 * hh)
        unsure = set(s.get("unsure") or [])
        out.append(Detection(ElementType.SEAT, value=i, confidence=SURE, bbox=box, seat=i, source="vlm",
                             attributes={"is_hero": bool(s.get("is_hero"))}))
        if s.get("name"):
            out.append(Detection(ElementType.PLAYER_NAME, value=str(s["name"]), confidence=conf("name" in unsure),
                                 bbox=box, seat=i, source="vlm"))
        if _num(s.get("stack")) is not None:
            out.append(Detection(ElementType.STACK, value=_num(s["stack"]), confidence=conf("stack" in unsure),
                                 bbox=box, seat=i, source="vlm"))
        bet = _num(s.get("bet"))
        if bet:
            out.append(Detection(ElementType.BET, value=bet, confidence=conf("bet" in unsure), seat=i, source="vlm"))
        state = s.get("state")
        if state in ("in_hand", "folded", "all_in", "sitting_out"):
            out.append(Detection(ElementType.SEAT_STATE, value=state, confidence=conf("state" in unsure),
                                 bbox=box, seat=i, source="vlm"))

    def seat_index(key: str) -> Optional[int]:
        v = a.get(key)
        if v is None:
            return None
        if not (isinstance(v, int) and 0 <= v < len(seats)):
            warns.append(f"{key} {v!r} is not a seat")
            return None
        return v

    pot = a.get("pot")
    if pot and _num(pot.get("amount")) is not None:
        out.append(Detection(ElementType.POT, value=_num(pot["amount"]), confidence=conf("pot" in top_unsure),
                             source="vlm", attributes={"includes_bets": bool(pot.get("includes_bets"))}))
    bl = a.get("blinds")
    if bl and _num(bl.get("small")) is not None and _num(bl.get("big")) is not None:
        out.append(Detection(ElementType.BLINDS, value=[_num(bl["small"]), _num(bl["big"])],
                             confidence=conf("blinds" in top_unsure), source="vlm"))
    for key, t in (("dealer_seat", ElementType.DEALER_BUTTON), ("acting_seat", ElementType.ACTING_SEAT)):
        k = seat_index(key)
        if k is not None:
            out.append(Detection(t, value=k, confidence=conf(key in top_unsure), source="vlm"))
    if a.get("hero_to_act") is not None:
        out.append(Detection(ElementType.HERO_TO_ACT, value=bool(a["hero_to_act"]),
                             confidence=conf("hero_to_act" in top_unsure), source="vlm"))
    if a.get("hero_to_act"):
        for b in a.get("buttons") or []:
            kind = b.get("kind")
            if kind in ACTION_KINDS:
                out.append(Detection(ElementType.ACTION_BUTTON, value={"kind": kind, "amount": _num(b.get("amount"))},
                                     confidence=conf("buttons" in top_unsure), source="vlm",
                                     attributes={"text": b.get("text", "")}))
    hid = a.get("hand_id")
    if hid and re.fullmatch(r"\d+", str(hid)):
        out.append(Detection(ElementType.HAND_ID, value=str(hid), confidence=conf("hand_id" in top_unsure),
                             source="vlm"))
    return out, warns
