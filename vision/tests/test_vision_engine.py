"""The engine's policies, on mock backends: thresholds, errors, ids, timestamps, options."""
import numpy as np
import pytest
from conftest import det, read, table_dets

from pokerscribe_vision import Backend, BackendOutput, Status, VisionConfig, VisionEngine, create_engine
from pokerscribe_vision.backends import mock as mock_backends
from pokerscribe_vision.backends import names


def test_values_below_the_threshold_become_unknown_with_the_guess_kept():
    frame = read([det("pot", 40.0, conf=0.69), det("bet", 5.0, conf=0.70, seat=0), det("seat", 0, seat=0)])
    pot = frame.of_type("pot")[0]
    assert pot.value is None and pot.guess == 40.0 and pot.status is Status.LOW_CONFIDENCE
    assert frame.value("bet", seat=0) == 5.0


def test_per_type_thresholds():
    cfg = VisionConfig(min_confidence=0.9, type_thresholds={"pot": 0.5})
    frame = read([det("pot", 40.0, conf=0.6), det("hand_id", "123456", conf=0.8)], cfg)
    assert frame.value("pot") == 40.0
    assert frame.value("hand_id") is None
    # names and raw OCR lines by default
    frame = read([det("text", "Pot", conf=0.1), det("player_name", "Rhea", conf=0.55, seat=0), det("seat", 0, seat=0)])
    assert frame.value("text") == "Pot" and frame.value("player_name", seat=0) == "Rhea"


def test_nothing_read_is_unreadable_never_a_made_up_value():
    frame = read([det("stack", None, seat=0), det("seat", 0, seat=0)])
    s = frame.of_type("stack")[0]
    assert s.value is None and s.status is Status.UNREADABLE and s.guess is None


def test_ids_timestamps_and_frame_metadata():
    frame = read(table_dets(), clock=lambda: 1234.5)
    assert frame.timestamp == 1234.5 and all(d.timestamp == 1234.5 for d in frame.detections)
    ids = [d.id for d in frame.detections]
    assert len(set(ids)) == len(ids) and all(ids)
    assert frame.image_size == (160, 120) and frame.backend == "mock"
    assert frame.timings["total"] >= 0 and "validate" in frame.timings
    assert frame.valid


def test_a_failing_backend_gives_a_frame_with_an_error():
    eng = VisionEngine(mock_backends.FailingBackend(ValueError("no models")))
    frame = eng.recognize(np.zeros((50, 50, 3), np.uint8))
    assert frame.detections == [] and not frame.valid
    assert "no models" in frame.errors[0]


@pytest.mark.parametrize("bad", [None, "picture.png", np.zeros((50, 50), np.uint8), np.zeros((50, 50, 4), np.uint8),
                                 np.zeros((50, 50, 3), np.float32), np.zeros((5, 5, 3), np.uint8)])
def test_bad_images_are_reported_not_raised(bad):
    backend = mock_backends.MockBackend(table_dets())
    frame = VisionEngine(backend).recognize(bad)
    assert frame.errors and frame.errors[0].startswith("invalid image") and backend.calls == 0


def test_a_backend_returning_the_wrong_type_is_an_error():
    class Wrong:
        name, version = "wrong", "0"

        def detect(self, image, config):
            return [det("pot", 1.0)]

    frame = VisionEngine(Wrong()).recognize(np.zeros((50, 50, 3), np.uint8))
    assert "BackendOutput" in frame.errors[0]


def test_objects_that_are_not_backends_are_refused():
    with pytest.raises(TypeError):
        VisionEngine(object())


def test_any_object_with_the_right_shape_is_a_backend():
    class Mine:
        name, version = "mine", "9"

        def detect(self, image, config):
            return BackendOutput([det("hand_id", "42424242")], {"step": 0.001})

    assert isinstance(Mine(), Backend)
    frame = create_engine(Mine()).recognize(np.zeros((50, 50, 3), np.uint8))
    assert frame.value("hand_id") == "42424242" and frame.timings["step"] == 0.001 and frame.backend_version == "9"


def test_options_text_and_debug():
    class WithDebug(mock_backends.MockBackend):
        def detect(self, image, config):
            out = super().detect(image, config)
            out.debug = {"stage": [1, 2]}
            return out

    dets = [det("text", "hello"), det("pot", 3.0)]
    frame = VisionEngine(WithDebug(dets), VisionConfig(include_text=False)).recognize(np.zeros((50, 50, 3), np.uint8))
    assert [d.type.value for d in frame.detections] == ["pot"] and frame.debug == {}
    frame = VisionEngine(WithDebug(dets), VisionConfig(debug=True)).recognize(np.zeros((50, 50, 3), np.uint8))
    assert frame.debug == {"stage": [1, 2]} and "debug" in frame.to_dict()


def test_a_box_outside_the_picture_is_flagged():
    frame = read([det("pot", 3.0, bbox=(500, 500, 10, 10))])
    assert frame.of_type("pot")[0].errors == ["bbox outside the image"]


def test_backends_by_name():
    assert {"classic", "mock"} <= set(names())
    with pytest.raises(ValueError):
        create_engine("nonesuch")
    assert create_engine("mock").backend.name == "mock"


def test_an_exported_frame_replays_through_the_mock_backend():
    frame = read(table_dets() + [det("bet", 4.0, conf=0.3, seat=0)])
    again = VisionEngine(mock_backends.MockBackend.from_frame(frame.to_dict())).recognize(
        np.zeros((120, 160, 3), np.uint8))
    strip = lambda f: [(d.type, d.value, d.guess, d.status, d.seat, d.bbox) for d in f.detections]  # noqa: E731
    assert strip(again) == strip(frame)


def test_config_round_trip_and_checks(tmp_path):
    cfg = VisionConfig(min_confidence=0.8, ocr_engine="tesseract", backend_options={"x": 1})
    cfg.save(tmp_path / "c.json")
    assert VisionConfig.load(tmp_path / "c.json") == cfg
    with pytest.raises(ValueError):
        VisionConfig.from_dict({"min_confidence": 0.5, "colour": "red"})
    with pytest.raises(ValueError):
        VisionConfig(min_confidence=1.5)
    with pytest.raises(ValueError):
        VisionConfig(ocr_engine="magic")
    with pytest.raises(ValueError):
        VisionConfig(type_thresholds={"pot": 2})


# ---------------------------------------------------------------- derived elements
from pokerscribe_vision.derive import positions, round_of  # noqa: E402


@pytest.mark.parametrize("n,dealer,want", [
    (2, 0, {0: "BTN", 1: "BB"}),
    (3, 1, {1: "BTN", 2: "SB", 0: "BB"}),
    (6, 5, {5: "BTN", 0: "SB", 1: "BB", 2: "UTG", 3: "HJ", 4: "CO"}),
    (6, 2, {2: "BTN", 3: "SB", 4: "BB", 5: "UTG", 0: "HJ", 1: "CO"}),
    (9, 0, {0: "BTN", 1: "SB", 2: "BB", 3: "UTG", 4: "UTG+1", 5: "MP", 6: "LJ", 7: "HJ", 8: "CO"}),
])
def test_positions_run_clockwise_from_the_button(n, dealer, want):
    assert positions(list(range(n)), dealer) == want


def test_positions_skip_empty_seats_and_need_the_button_on_a_seat():
    assert positions([0, 2, 5], 2) == {2: "BTN", 5: "SB", 0: "BB"}
    assert positions([0, 2, 5], 3) == {}


@pytest.mark.parametrize("cards,want", [(0, "preflop"), (3, "flop"), (4, "turn"), (5, "river"), (1, None), (2, None)])
def test_round_from_board_size(cards, want):
    assert round_of(cards) == want


def test_derived_round_and_positions_in_a_read():
    frame = read(table_dets())
    assert frame.value("betting_round") == "flop"
    assert frame.value("dealer_button") is not None
    pos = {d.seat: d.value for d in frame.of_type("position")}
    assert set(pos) == {0, 1} and set(pos.values()) == {"BTN", "BB"}
    s = frame.summary()
    assert s["betting_round"] == "flop" and s["board"] == ["2c", "7d", "Js"]
    assert {x["seat"]: x["position"] for x in s["seats"]} == pos
    assert all(d.source == "derived" for d in frame.of_type("betting_round"))


def test_an_unreadable_board_card_makes_the_round_unknown():
    dets = table_dets()
    dets[next(i for i, d in enumerate(dets) if d.type.value == "board_card")].confidence = 0.2
    frame = read(dets)
    assert frame.value("betting_round") is None
    assert frame.of_type("betting_round")[0].errors


def test_derived_values_can_be_switched_off_and_a_bad_value_cannot_break_the_read():
    assert read(table_dets(), VisionConfig(derive=False)).of_type("betting_round") == []
    bad = table_dets() + [det("dealer_button", "two", seat=None)]
    frame = read(bad)
    assert frame.value("betting_round") == "flop" and not frame.errors
