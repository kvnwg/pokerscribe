"""The vlm backend (pokerscribe_vision/backends/vlm.py) without the network: a stand-in client
returns a prepared answer, and the tests check the request it was sent and the detections the
answer becomes. No API key, no cost."""
import json
from types import SimpleNamespace

import numpy as np
import pytest

from pokerscribe_vision import VisionConfig, create_engine, score_frame
from pokerscribe_vision.backends.vlm import ANSWER_SCHEMA, MAX_SIDE, VlmBackend, to_detections
from pokerscribe_vision.evaluation import parse_button

cv2 = pytest.importorskip("cv2")


class FakeClient:
    """Records each request; answers with `answer` (a dict) or a prepared response."""

    def __init__(self, answer=None, stop_reason="end_turn", model="claude-opus-5-5"):
        self.answer, self.stop_reason, self.model = answer, stop_reason, model
        self.requests = []
        self.messages = SimpleNamespace(create=self._create)
        self.beta = SimpleNamespace(messages=SimpleNamespace(create=self._create))

    def _create(self, **body):
        self.requests.append(body)
        text = json.dumps(self.answer or {})
        return SimpleNamespace(content=[SimpleNamespace(type="text", text=text)], stop_reason=self.stop_reason,
                               stop_details=None, model=self.model,
                               usage=SimpleNamespace(input_tokens=2000, output_tokens=500,
                                                     cache_read_input_tokens=0, cache_creation_input_tokens=0))


def empty_answer(**kw):
    a = {"seats": [], "hero_cards": [], "board": [], "shown_cards": [], "pot": None, "blinds": None,
         "dealer_seat": None, "acting_seat": None, "hero_to_act": None, "buttons": [], "hand_id": None, "unsure": []}
    a.update(kw)
    return a


def answer_from_truth(truth):
    """What a perfect reader would answer for this picture."""
    seats = []
    for s in truth["seats"]:
        cx, cy = s["plate"][:2]
        seats.append({"x": cx, "y": cy, "is_hero": s["is_hero"], "name": s["name"], "stack": s["stack"],
                      "bet": s["bet"] or 0, "state": s["state"], "unsure": []})
    pot = truth["pot"]
    if pot["mode"] == "pot":
        p = {"amount": pot["collected"], "includes_bets": False} if pot["collected"] else None
    else:
        p = {"amount": pot["total"], "includes_bets": True} if pot["total"] else None
    buttons = []
    for b in truth["buttons"]:
        kb = parse_button(b)
        if kb:
            buttons.append({"text": b, "kind": kb[0], "amount": kb[1]})
    card = lambda c: {"card": c, "sure": True}  # noqa: E731
    return empty_answer(seats=seats, hero_cards=[card(c) for c in truth["hero_cards"]],
                        board=[card(c) for c in truth["board"]], shown_cards=[card(c) for c in truth["shown_cards"]],
                        pot=p, blinds={"small": truth["blinds"][0], "big": truth["blinds"][1]} if truth["blinds"] else None,
                        dealer_seat=truth["dealer_seat"], acting_seat=truth["acting_seat"],
                        hero_to_act=truth["hero_to_act"], buttons=buttons, hand_id=truth["hand_id"])


def demo_tables(n=6):
    from vision.bench.corpus import suite

    return list(suite("base", 1, 5, ["wireframe", "avatars", "portrait", "levels", "green", "wide"]))[:n]


def test_schema_is_strict():
    """Structured outputs need every object closed and every property required."""
    def walk(node):
        if isinstance(node, dict):
            if node.get("type") == "object":
                assert node["additionalProperties"] is False
                assert set(node["required"]) == set(node["properties"])
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)
    walk(ANSWER_SCHEMA)


def test_request_carries_picture_schema_and_no_secrets():
    client = FakeClient(empty_answer())
    backend = VlmBackend(client=client)
    create_engine(backend).recognize(np.full((300, 400, 3), 90, np.uint8))
    body = client.requests[0]
    assert body["model"] == "claude-opus-5-5"
    assert body["output_config"]["format"]["schema"] is ANSWER_SCHEMA
    assert body["output_config"]["effort"] == "medium"
    content = body["messages"][0]["content"]
    assert content[0]["type"] == "image" and content[0]["source"]["media_type"] == "image/png"
    assert "400 x 300" in content[1]["text"]
    assert body["fallbacks"] == "default"
    assert "api_key" not in json.dumps({k: v for k, v in body.items() if k != "messages"})


def test_perfect_answer_scores_perfect_on_demo_tables():
    """The mapping from the model's answer to detections loses nothing: an answer equal to the
    truth scores no mistake on our demo tables."""
    for name, img, truth in demo_tables():
        engine = create_engine(VlmBackend(client=FakeClient(answer_from_truth(truth))))
        frame = engine.recognize(img, frame_id=name)
        assert not frame.errors
        s = score_frame(frame, truth)
        assert [m.to_dict() for m in s.mistakes] == [], name


def test_big_pictures_are_scaled_and_boxes_scaled_back():
    img = np.full((1000, 2 * MAX_SIDE, 3), 60, np.uint8)  # sent at half size
    a = empty_answer(seats=[{"x": 500, "y": 400, "is_hero": True, "name": "You", "stack": 100, "bet": 0,
                             "state": "in_hand", "unsure": []}])
    client = FakeClient(a)
    frame = create_engine(VlmBackend(client=client)).recognize(img)
    assert f"{MAX_SIDE} x 500" in client.requests[0]["messages"][0]["content"][1]["text"]
    seat = frame.of_type("seat")[0]
    assert seat.bbox.center == pytest.approx((1000, 800), abs=1)


def test_unsure_values_are_guesses_and_bad_cards_unreadable():
    a = empty_answer(hero_cards=[{"card": "Ah", "sure": False}, {"card": "1x", "sure": True}],
                     board=[{"card": "10d", "sure": True}],
                     seats=[{"x": 50, "y": 50, "is_hero": True, "name": "You", "stack": 120, "bet": 4,
                             "state": "in_hand", "unsure": ["stack"]}],
                     pot={"amount": 30, "includes_bets": False}, unsure=["pot"], dealer_seat=7)
    frame = create_engine(VlmBackend(client=FakeClient(a))).recognize(np.zeros((200, 200, 3), np.uint8))
    hero = frame.of_type("hero_card")
    assert hero[0].value is None and hero[0].guess == "Ah"
    assert hero[1].value is None and hero[1].status.value == "unreadable"
    assert frame.values("board_card") == ["Td"]
    assert frame.value("stack", seat=0) is None and frame.value("bet", seat=0) == 4
    assert frame.value("pot") is None
    assert frame.of_type("dealer_button") == []
    assert any("dealer_seat" in w for w in frame.warnings)


def test_refusal_and_cut_off_answers_are_frame_errors():
    for reason in ("refusal", "max_tokens"):
        frame = create_engine(VlmBackend(client=FakeClient(empty_answer(), stop_reason=reason))).recognize(
            np.zeros((100, 100, 3), np.uint8))
        assert frame.errors and frame.detections == []


def test_usage_and_cost_are_counted():
    backend = VlmBackend(model="claude-haiku-5-5", client=FakeClient(empty_answer()))
    eng = create_engine(backend)
    for _ in range(3):
        eng.recognize(np.zeros((100, 100, 3), np.uint8))
    assert backend.usage["calls"] == 3 and backend.usage["input_tokens"] == 6000
    assert backend.cost_usd() == pytest.approx((6000 * 0.10 + 1500 * 0.50) / 1e6)
    assert "fallbacks" not in backend._client.requests[0]  # no server-side fallback on Haiku


def test_fallback_answer_is_flagged():
    frame = create_engine(VlmBackend(client=FakeClient(empty_answer(), model="claude-opus-5"))).recognize(
        np.zeros((100, 100, 3), np.uint8))
    assert any("fallback" in w for w in frame.warnings)


def test_to_detections_needs_no_client():
    dets, warns = to_detections(empty_answer(hero_to_act=False))
    assert [d.type.value for d in dets] == ["hero_to_act"] and warns == []
