"""The data contract: types, JSON round trip, and the published JSON Schema."""
import json

import jsonschema
import pytest
from conftest import det, read, table_dets

from pokerscribe_vision import SCHEMA_PATH, SCHEMA_VERSION, BBox, Detection, ElementType, FrameResult, Status
from pokerscribe_vision.schema import ELEMENT_TYPES, STATUSES

SCHEMA = json.loads(SCHEMA_PATH.read_text())


def validate(d):
    jsonschema.Draft202012Validator(SCHEMA).validate(d)


def test_schema_is_a_valid_json_schema():
    jsonschema.Draft202012Validator.check_schema(SCHEMA)


def test_schema_lists_exactly_the_element_types_and_statuses_of_the_code():
    props = SCHEMA["$defs"]["detection"]["properties"]
    assert sorted(props["type"]["enum"]) == sorted(ELEMENT_TYPES)
    assert sorted(props["status"]["enum"]) == sorted(STATUSES)
    assert SCHEMA["properties"]["schema_version"]["const"] == SCHEMA_VERSION


def test_a_full_frame_validates_and_round_trips():
    frame = read(table_dets())
    d = frame.to_dict()
    validate(d)
    back = FrameResult.from_dict(json.loads(json.dumps(d)))
    assert back.to_dict() == d


def test_low_confidence_values_are_null_in_json():
    frame = read([det("stack", 120.0, conf=0.3, seat=0), det("seat", 0, seat=0)])
    d = frame.to_dict()
    validate(d)
    stack = next(x for x in d["detections"] if x["type"] == "stack")
    assert stack["value"] is None and stack["guess"] == 120.0 and stack["status"] == "low_confidence"


@pytest.mark.parametrize("t,value", [("hero_card", "1x"), ("stack", -5), ("seat_state", "asleep"),
                                     ("action_button", {"kind": "jump", "amount": None}), ("blinds", [1]),
                                     ("dealer_button", "two")])
def test_the_schema_rejects_values_of_the_wrong_shape(t, value):
    d = read([det(t, value, seat=0 if t in ("stack", "seat_state") else None)], ).to_dict()
    d["detections"][0]["value"] = value  # the engine may have flagged it; the schema must reject it anyway
    d["detections"][0]["status"] = "valid"
    with pytest.raises(jsonschema.ValidationError):
        validate(d)


def test_a_seat_element_without_a_seat_is_rejected():
    d = read([det("stack", 50.0)]).to_dict()
    with pytest.raises(jsonschema.ValidationError):
        validate(d)


def test_detection_checks_its_own_fields():
    with pytest.raises(ValueError):
        Detection(ElementType.POT, 1.0, confidence=1.5)
    with pytest.raises(ValueError):
        Detection("not_a_type")
    with pytest.raises(ValueError):
        BBox(0, 0, -1, 4)
    d = Detection("pot", 3.0, confidence=0.9, bbox=(1.4, 2.6, 10, 5))
    assert d.type is ElementType.POT and d.bbox.to_list() == [1, 3, 10, 5] and d.status is Status.VALID


def test_an_unknown_schema_version_is_refused():
    d = read([]).to_dict()
    d["schema_version"] = "pokerscribe.vision.frame/0"
    with pytest.raises(ValueError):
        FrameResult.from_dict(d)


def test_queries():
    frame = read(table_dets())
    assert frame.value("pot") == 30.0
    assert frame.values("board_card") == ["2c", "7d", "Js"]
    assert frame.value("stack", seat=1) == 180.0
    assert frame.seats == [0, 1]
    assert [d.type.value for d in frame.for_seat(1)] == ["seat", "player_name", "stack", "bet", "seat_state", "position"]
