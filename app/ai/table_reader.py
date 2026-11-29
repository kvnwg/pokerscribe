"""Optional: Claude reads the whole table, into numbers and names only.

Off until "Claude reads the table" is on in Settings. Then the picture of the table box (the
whole box: names, amounts, cards, buttons) is sent to Claude, which sends back only the key
details as data, in a fixed form (structured outputs, SCHEMA below): only what playing the
hand needs. The blinds, the pot, the cards in the middle and yours, each seat's name, stack,
bet and status, the dealer button, whose turn it is, the buttons you can press and their
amounts, the hand number, and where each nameplate is (to tell the players apart from one read
to the next). Nothing else: no advice, no description, no reasoning. Where the other things
are (the chips, the cards, the dealer button) comes from the local read. The app's own checks
(app/recognition/relations.py) decide how much of it to believe, and the decision is still
the app's own.

Made to be quick: the instructions and the form are the same on every request (the form is
compiled once and cached by the API), Claude is asked for as little thinking as it allows, the
answer is short, and the picture is made no bigger than Claude can use.
"""
from __future__ import annotations

import base64
import json
import time
from dataclasses import dataclass
from typing import Any, Dict, Optional, Tuple

import cv2
import numpy as np

from app.recognition.table_model import BUTTONS, STATUSES, ButtonRead, SeatRead, TableRead, Val

from .base import AIError
from .claude import API_URL, API_VERSION
from .http import post_json

TABLE_MODELS = ["claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"]
DEFAULT_MODEL = "claude-opus-5-5"
CONF = 0.9  # how sure a value Claude read is, before the checks
MAX_SIDE = 2576  # px: the most Claude reads at full detail on the long side
MAX_AREA = 3_600_000  # px: about the most it reads at full detail in all
FALLBACK_BETA = "server-side-fallback-2026-07-01"

CARDS = [r + s for r in "23456789TJQKA" for s in "shdc"]
_NULL = {"type": "null"}


def _maybe(schema: dict) -> dict:
    return {"anyOf": [schema, _NULL]}


_NUM = _maybe({"type": "number"})
_POINT = _maybe({"type": "array", "items": {"type": "integer"}})
_CARD = _maybe({"type": "string", "enum": CARDS})


def _obj(props: Dict[str, dict]) -> dict:
    return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}


SCHEMA = _obj({
    "money": {"type": "string", "enum": ["play", "real", "unclear"]},
    "sb": _NUM, "bb": _NUM,
    "pot": _NUM, "pot_total": {"type": "boolean"},
    "board": {"type": "array", "items": _CARD},
    "mine": {"type": "array", "items": _CARD},
    "seats": {"type": "array", "items": _obj({
        "name": _maybe({"type": "string"}), "stack": _NUM, "bet": _NUM,
        "status": {"type": "string", "enum": list(STATUSES)},
        "dealer": {"type": "boolean"}, "you": {"type": "boolean"}, "turn": {"type": "boolean"},
        "at": _POINT,
    })},
    "buttons": {"type": "array", "items": _obj({"do": {"type": "string", "enum": list(BUTTONS)}, "amount": _NUM})},
    "your_turn": {"type": "boolean"},
    "hand": _maybe({"type": "string"}),
})

SYSTEM = """You turn a picture of an online poker table into data: only the numbers and names \
needed to play the hand. Write down only what the picture shows. Never give advice, comments \
or reasoning. Use null for anything you can't read for sure: never guess, and never work a \
number out from other numbers.

Numbers: as printed, as plain numbers in the table's own units, without currency signs or \
"BB": "1,250" is 1250, "1.2K" is 1200, "2.5M" is 2500000, "$0.50" is 0.5.
Cards: rank 2-9, T, J, Q, K or A, then suit s, h, d or c: "Td" is the ten of diamonds.

money: "play" if the table plays for play chips (a free or play-money site or table, even if \
the amounts show a "$"); "real" only on a clear sign of real money (a real-money site, a cashier \
or deposit button, a buy-in, prize or stakes in a currency code such as USD, EUR or C$); \
"unclear" otherwise.
sb, bb: the small and big blind, from the stakes shown; null if not shown.
pot: the pot printed in the middle of the table. pot_total: true only if its label says it \
is the total (holding the chips in front of the players too).
board: the face-up cards in the middle, left to right.
mine: your own two cards, face up at your seat, left to right ([] if you have none).
seats: every seat, empty ones too:
- name: the player's name exactly as written (null if the plate shows a move instead);
- stack: the chips on the nameplate (0 when all in);
- bet: the number on the chips in front of the seat in this betting round, 0 if there are none;
- status: "in" (in the hand), "folded", "allin", "out" (sitting out or away) or "empty";
- dealer: the dealer button is at this seat; you: this is your seat; turn: it is this seat's \
turn now (a timer or highlight on it);
- at: [x, y], the pixel in the middle of the nameplate, counted from the picture's top left.
buttons: the buttons for your move now, left to right: do is the move, amount the number on \
it ("Call 40" is call 40, "Raise to 120" is raise 120, "All in 950" is all-in 950). Never the \
boxes to tick for a later turn ("Check/Fold", "Call any"), sizing presets ("1/2 pot", "Max") \
or anything else. [] if none.
your_turn: it is your move now.
hand: the hand number shown, digits only; null if none."""

ASK = "Read this table."


@dataclass
class ClaudeRead:
    read: TableRead
    model: str
    seconds: float
    input_tokens: Optional[int] = None
    output_tokens: Optional[int] = None


def prepare(img: np.ndarray, max_side: int = MAX_SIDE) -> Tuple[np.ndarray, float]:
    """The picture at the size Claude reads at full detail, and the scale used."""
    h, w = img.shape[:2]
    scale = min(1.0, max_side / float(max(h, w)), (MAX_AREA / float(h * w)) ** 0.5)
    if scale < 1.0:
        img = cv2.resize(img, (max(1, int(w * scale)), max(1, int(h * scale))), interpolation=cv2.INTER_AREA)
    return img, scale


def _encode(img: np.ndarray) -> Tuple[str, str]:
    """PNG keeps small numbers sharp; a big picture goes as a fine JPEG, quicker to send."""
    ok, png = cv2.imencode(".png", img)
    if ok and len(png) <= 1_500_000:
        return "image/png", base64.b64encode(png.tobytes()).decode("ascii")
    ok, jpg = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 93])
    if not ok:
        raise AIError("Couldn't prepare the table picture.")
    return "image/jpeg", base64.b64encode(jpg.tobytes()).decode("ascii")


def _point(p: Any, scale: float) -> Optional[Tuple[float, float]]:
    if not isinstance(p, (list, tuple)) or len(p) != 2:
        return None
    try:
        return float(p[0]) / scale, float(p[1]) / scale
    except (TypeError, ValueError):
        return None


def _num(x: Any) -> Val:
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        return Val()
    return Val(float(x), CONF)


def _card(x: Any) -> Val:
    return Val(x, CONF) if x in CARDS else Val()


def _flag(x: Any) -> Val:
    return Val(bool(x), CONF) if isinstance(x, bool) else Val()


def to_read(data: dict, size: Tuple[int, int], scale: float = 1.0) -> TableRead:
    """Claude's answer as a TableRead in the original picture's pixels. Anything not in the
    form (a wrong type, an unknown word) is left unread."""
    if not isinstance(data, dict):
        raise AIError("Claude's reading of the table wasn't in the expected form.")
    r = TableRead("claude", size)
    r.money = Val(data.get("money"), CONF) if data.get("money") in ("play", "real", "unclear") else Val()
    r.sb, r.bb, r.pot = (_num(data.get(k)) for k in ("sb", "bb", "pot"))
    r.pot_total = bool(data.get("pot_total")) if isinstance(data.get("pot_total"), bool) else None
    r.board = [_card(c) for c in (data.get("board") or [])][:5]
    r.mine = [_card(c) for c in (data.get("mine") or [])][:2]
    for s in data.get("seats") or []:
        if not isinstance(s, dict):
            continue
        name = s.get("name")
        status = s.get("status") if s.get("status") in STATUSES else None
        seat = SeatRead(
            name=Val(name.strip(), CONF) if isinstance(name, str) and name.strip() else Val(),
            stack=_num(s.get("stack")), bet=_num(s.get("bet")),
            status=Val(status, CONF) if status else Val(),
            dealer=_flag(s.get("dealer")), you=_flag(s.get("you")), turn=_flag(s.get("turn")),
            at=_point(s.get("at"), scale))
        r.seats.append(seat)
    for b in data.get("buttons") or []:
        if isinstance(b, dict) and b.get("do") in BUTTONS:
            r.buttons.append(ButtonRead(b["do"], _num(b.get("amount")).value))
    r.buttons_conf = CONF
    r.your_turn = _flag(data.get("your_turn"))
    hand = data.get("hand")
    r.hand = ("".join(ch for ch in hand if ch.isdigit()) or None) if isinstance(hand, str) else None
    return r


class ClaudeTableReader:
    """One request per picture: the picture in, the table's details out."""

    def __init__(self, api_key: str, model: str = DEFAULT_MODEL, effort: str = "low", fast: bool = False,
                 api_url: str = API_URL, timeout: float = 30.0, max_side: int = MAX_SIDE):
        if not api_key:
            raise AIError("Claude reading the table needs a Claude API key. Add one in Settings.")
        self._key = api_key
        self.model = model
        self.effort = effort
        self.fast = fast
        self.api_url = api_url
        self.timeout = timeout
        self.max_side = max_side

    def payload(self, img: np.ndarray) -> Tuple[dict, Dict[str, str], float]:
        small, scale = prepare(img, self.max_side)
        media, data = _encode(small)
        body: Dict[str, Any] = {
            "model": self.model,
            "max_tokens": 6000,
            # the same on every request, so it can be cached
            "system": [{"type": "text", "text": SYSTEM, "cache_control": {"type": "ephemeral"}}],
            "output_config": {"effort": self.effort, "format": {"type": "json_schema", "schema": SCHEMA}},
            "messages": [{"role": "user", "content": [
                {"type": "image", "source": {"type": "base64", "media_type": media, "data": data}},
                {"type": "text", "text": ASK}]}],
        }
        headers = {"x-api-key": self._key, "anthropic-version": API_VERSION}
        if self.model.startswith(("claude-opus-5", "claude-sonnet-5-5", "claude-fable-5")):
            # if this model declines a picture, the API passes it to another model at once
            headers["anthropic-beta"] = FALLBACK_BETA
            body["fallbacks"] = "default"
        if self.fast and self.model == "claude-opus-5-5":
            body["speed"] = "fast"
        return body, headers, scale

    def read(self, img: np.ndarray) -> ClaudeRead:
        body, headers, scale = self.payload(img)
        t0 = time.perf_counter()
        data = post_json(self.api_url, body, headers, self.timeout)
        seconds = time.perf_counter() - t0
        stop = data.get("stop_reason")
        if stop == "refusal":
            raise AIError("Claude declined to read this picture.")
        if stop == "max_tokens":
            raise AIError("Claude's reading of the table was cut off.")
        text = "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")
        try:
            parsed = json.loads(text)
        except ValueError:
            raise AIError("Claude's reading of the table wasn't in the expected form.") from None
        h, w = img.shape[:2]
        usage = data.get("usage") or {}
        return ClaudeRead(to_read(parsed, (w, h), scale), data.get("model", self.model), seconds,
                          usage.get("input_tokens"), usage.get("output_tokens"))
