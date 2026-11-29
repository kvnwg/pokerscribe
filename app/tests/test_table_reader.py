"""Claude reading the table: the request (the picture, the fixed instructions and form, nothing
else), the answer turned into a TableRead in the picture's own pixels, and the failures."""
import json

import numpy as np
import pytest

from app.ai.base import AIError
from app.ai.table_reader import (CARDS, MAX_AREA, MAX_SIDE, SCHEMA, SYSTEM, ClaudeTableReader, prepare,
                                 to_read)
from app.tests.test_ai_providers import ALLOWED_HEADERS, _Server

ANSWER = {
    "money": "play", "sb": 1, "bb": 2, "pot": 12, "pot_total": False,
    "board": ["Ah", "8d", None], "mine": ["As", "Kh"],
    "seats": [
        {"name": "Kevin", "stack": 198, "bet": 2, "status": "in", "dealer": False, "you": True, "turn": True,
         "at": [400, 560]},
        {"name": "Quinn", "stack": "lots", "bet": 0, "status": "dancing", "dealer": True, "you": False,
         "turn": False, "at": [100, 300, 7]},
    ],
    "buttons": [{"do": "fold", "amount": None}, {"do": "call", "amount": 4}, {"do": "shove", "amount": 9}],
    "your_turn": True, "hand": "#3,571",
}


class _TableServer(_Server):
    def __init__(self):
        super().__init__()
        self.answer = json.dumps(ANSWER)
        self.stop = "end_turn"
        outer = self
        handler = self.httpd.RequestHandlerClass

        def do_POST(h):
            body = h.rfile.read(int(h.headers.get("Content-Length", 0)))
            outer.requests.append({"headers": {k.lower(): v for k, v in h.headers.items()}, "body": json.loads(body)})
            h._send(200, {"model": "claude-opus-5-5", "stop_reason": outer.stop,
                          "content": [{"type": "thinking", "thinking": ""}, {"type": "text", "text": outer.answer}],
                          "usage": {"input_tokens": 2100, "output_tokens": 380}})

        handler.do_POST = do_POST


@pytest.fixture()
def server():
    s = _TableServer()
    yield s
    s.close()


def _walk(schema):
    yield schema
    for v in schema.values():
        if isinstance(v, dict):
            yield from _walk(v)
        elif isinstance(v, list):
            for x in v:
                if isinstance(x, dict):
                    yield from _walk(x)


def test_the_form_is_one_structured_outputs_takes():
    """Every object lists all its fields as required and allows nothing else, and no limit the
    API doesn't take (minimum, maxLength, minItems ...) is used."""
    for node in _walk(SCHEMA):
        if node.get("type") == "object":
            assert node["additionalProperties"] is False
            assert set(node["required"]) == set(node["properties"])
        for bad in ("minimum", "maximum", "minLength", "maxLength", "minItems", "maxItems", "pattern"):
            assert bad not in node
    assert len(CARDS) == 52 and len(set(CARDS)) == 52
    # numbers and names only, what playing the hand needs: nothing for advice or a description
    assert set(SCHEMA["properties"]) == {"money", "sb", "bb", "pot", "pot_total", "board", "mine", "seats",
                                         "buttons", "your_turn", "hand"}
    assert set(SCHEMA["properties"]["seats"]["items"]["properties"]) == {
        "name", "stack", "bet", "status", "dealer", "you", "turn", "at"}
    words = json.dumps(SCHEMA).lower()
    for asked in ("advice", "reason", "comment", "description", "recommend"):
        assert asked not in words
    assert "never give advice" in SYSTEM.lower()


def test_the_picture_is_no_bigger_than_claude_reads():
    big = np.zeros((2160, 3840, 3), np.uint8)
    small, scale = prepare(big)
    h, w = small.shape[:2]
    assert max(h, w) <= MAX_SIDE and h * w <= MAX_AREA * 1.01 and abs(w / h - 3840 / 2160) < 0.01
    same, one = prepare(np.zeros((600, 800, 3), np.uint8))
    assert one == 1.0 and same.shape == (600, 800, 3)


def test_the_request_holds_the_picture_and_fixed_words_only(server):
    reader = ClaudeTableReader("test-key", api_url=f"http://127.0.0.1:{server.port}/v1/messages")
    got = reader.read(np.full((600, 800, 3), 40, np.uint8))
    req = server.requests[-1]
    assert set(req["headers"]) <= ALLOWED_HEADERS | {"anthropic-beta"}
    assert req["headers"]["x-api-key"] == "test-key" and req["headers"]["user-agent"] == "text-client/1.0"
    body = req["body"]
    assert set(body) == {"model", "max_tokens", "system", "output_config", "messages", "fallbacks"}
    assert body["model"] == "claude-opus-5-5" and body["output_config"]["effort"] == "low"
    assert body["output_config"]["format"] == {"type": "json_schema", "schema": SCHEMA}
    assert body["system"][0]["text"] == SYSTEM
    content = body["messages"][0]["content"]
    assert [c["type"] for c in content] == ["image", "text"] and content[1]["text"] == "Read this table."
    for leak in ("darwin", "macos", "python", "kevin", "@", "http"):
        assert leak not in (json.dumps(body["system"]) + content[1]["text"]).lower(), leak
    assert got.input_tokens == 2100 and got.output_tokens == 380 and got.model == "claude-opus-5-5"


def test_fast_mode_and_fallbacks_go_only_where_they_exist(server):
    url = f"http://127.0.0.1:{server.port}/v1/messages"
    img = np.zeros((300, 400, 3), np.uint8)
    body, headers, _ = ClaudeTableReader("k", fast=True, api_url=url).payload(img)
    assert body["speed"] == "fast" and body["fallbacks"] == "default" and "anthropic-beta" in headers
    body, headers, _ = ClaudeTableReader("k", "claude-haiku-5-5", fast=True, api_url=url).payload(img)
    assert "speed" not in body and "fallbacks" not in body and "anthropic-beta" not in headers


def test_the_answer_in_the_pictures_own_pixels(server):
    """A 3840 px wide picture is sent at 2576 px or less: Claude's points come back scaled up."""
    reader = ClaudeTableReader("k", api_url=f"http://127.0.0.1:{server.port}/v1/messages")
    big = np.zeros((2160, 3840, 3), np.uint8)
    _, scale = prepare(big)
    r = reader.read(big).read
    assert r.size == (3840, 2160)
    assert r.seats[0].at == pytest.approx((400 / scale, 560 / scale))


def test_what_isnt_in_the_form_is_left_unread():
    r = to_read(ANSWER, (800, 800))
    assert r.money.value == "play" and r.sb.value == 1.0 and r.bb.value == 2.0 and r.pot.value == 12.0
    assert [c.value for c in r.board] == ["Ah", "8d", None] and [c.value for c in r.mine] == ["As", "Kh"]
    me, q = r.seats
    assert me.name.value == "Kevin" and me.stack.value == 198 and me.you.value and me.turn.value
    assert me.at == (400.0, 560.0) and q.at is None  # a point has two numbers
    assert not q.stack.known and not q.status.known  # "lots", "dancing": not in the form
    assert [(b.kind, b.amount) for b in r.buttons] == [("fold", None), ("call", 4.0)]  # "shove" isn't a move
    assert r.your_turn.value is True and r.hand == "3571"
    with pytest.raises(AIError):
        to_read(["not", "a", "table"], (1, 1))


def test_refusals_cut_off_answers_and_other_text_fail_plainly(server):
    reader = ClaudeTableReader("k", api_url=f"http://127.0.0.1:{server.port}/v1/messages")
    img = np.zeros((100, 100, 3), np.uint8)
    for stop, answer, says in (("refusal", "", "declined"), ("max_tokens", '{"money": "pl', "cut off"),
                               ("end_turn", "Here is the table:", "expected form")):
        server.stop, server.answer = stop, answer
        with pytest.raises(AIError, match=says):
            reader.read(img)
    with pytest.raises(AIError):
        ClaudeTableReader("")
