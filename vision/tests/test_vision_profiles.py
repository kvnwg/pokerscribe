"""Interface profiles: crop, resize and map back, ignore regions, seat limit, thresholds,
files, auto scale, and calibration, on mock backends (no OCR needed)."""
import json

import numpy as np
import pytest
from conftest import det

from pokerscribe_vision import BackendOutput, VisionConfig, create_engine
from pokerscribe_vision.backends.mock import MockBackend
from pokerscribe_vision.profiles import InterfaceProfile, ProfiledBackend, calibrate


class SizeBackend:
    """Reports one pot at a fixed place of whatever picture it gets, and the size it got."""
    name, version = "size", "1"

    def __init__(self, text_h=None):
        self.seen = []
        self.text_h = text_h

    def detect(self, image, config):
        h, w = image.shape[:2]
        self.seen.append((w, h))
        dets = [det("pot", 10.0, bbox=(w // 2, h // 2, 20, 10)),
                det("seat", 0, bbox=(10, 10, 20, 10), seat=0), det("seat", 1, bbox=(40, 10, 20, 10), seat=1),
                det("seat", 2, bbox=(70, 10, 20, 10), seat=2)]
        if self.text_h is not None:
            th = self.text_h(w)
            dets += [det("text", "x", bbox=(0, 0, 10, th)) for _ in range(3)]
        return BackendOutput(detections=dets)


def img(w=400, h=300):
    return np.zeros((h, w, 3), np.uint8)


def test_crop_and_scale_map_boxes_back_to_the_original_picture():
    b = SizeBackend()
    prof = InterfaceProfile("t", crop=(0.25, 0.0, 0.75, 1.0), scale=2.0)
    f = create_engine(b, profile=prof).recognize(img())
    assert b.seen == [(400, 600)]  # 200 wide after the crop, then twice
    pot = f.of_type("pot")[0].bbox
    # the backend put it at (200, 300) of the 400x600 picture: (100, 150) of the crop, x + 100
    assert (pot.x, pot.y, pot.w, pot.h) == (200, 150, 10, 5)
    assert "+t" in f.backend_version


def test_ignore_regions_and_seat_limit():
    prof = InterfaceProfile("t", ignore=[(0.4, 0.4, 0.6, 0.6)], max_seats=2)
    f = create_engine(SizeBackend(), profile=prof).recognize(img())
    assert not f.of_type("pot")  # its middle is in the ignored region
    assert sorted(d.value for d in f.of_type("seat")) == [0, 1]
    assert any("profile allows 2" in w for w in f.warnings)


def test_profile_thresholds_apply():
    prof = InterfaceProfile("t", type_thresholds={"pot": 0.99})
    f = create_engine(MockBackend([det("pot", 5.0, conf=0.95)]), profile=prof).recognize(img())
    assert f.value("pot") is None and f.of_type("pot")[0].guess == 5.0


def test_auto_scale_reads_again_when_text_is_far_from_the_reader_size():
    small = SizeBackend(text_h=lambda w: 8 * w / 400)  # 8 px text at the picture's own size
    f = create_engine(small, profile=InterfaceProfile("t", scale="auto")).recognize(img())
    assert len(small.seen) == 2 and small.seen[1][0] == 1200  # read again at 3x (24 / 8)
    right = SizeBackend(text_h=lambda w: 24)
    create_engine(right, profile=InterfaceProfile("t", scale="auto")).recognize(img())
    assert len(right.seen) == 1


def test_files_round_trip_and_bad_profiles(tmp_path):
    p = InterfaceProfile("x", platform="Demo", crop=(0.1, 0.1, 0.9, 0.9), ignore=[(0, 0, 0.2, 0.1)], scale="auto")
    path = p.save(tmp_path / "x.json")
    q = InterfaceProfile.load(path)
    assert q == p
    with pytest.raises(ValueError):
        InterfaceProfile("bad", crop=(0.5, 0.5, 0.4, 0.9))
    with pytest.raises(ValueError):
        InterfaceProfile("bad", scale="big")
    with pytest.raises(ValueError):
        InterfaceProfile.from_dict({"name": "x", "colour": 1})


def test_shipped_profiles_load():
    from pokerscribe_vision.profiles import list_profiles

    names = [p.name for p in list_profiles()]
    assert "demo-tables" in names
    for p in list_profiles():
        assert not p.platform or p.verified, f"{p.name} names a platform without a measured score"


def test_calibrate_picks_thresholds_that_remove_wrong_values():
    # the backend reads the pot right at 0.9 and a wrong board card at 0.6: the threshold for
    # board cards must rise above 0.6, the pot's must stay low
    class B:
        name, version = "b", "1"

        def detect(self, image, config):
            return BackendOutput(detections=[det("pot", 10.0, conf=0.9), det("board_card", "Ah", conf=0.6),
                                             det("board_card", "Kd", conf=0.95)])

    truth = {"seats": [], "board": ["Kd", "2c", "3s"], "hero_cards": [], "pot": {"collected": 10, "total": 10, "mode": "pot"}}
    prof, info = calibrate([("a", img(), truth)], "calib", backend=B(), scales=(None,))
    assert prof.type_thresholds["board_card"] > 0.6
    assert prof.type_thresholds["pot"] <= 0.9
    assert prof.verified["pictures"] == 1 and prof.verified["incorrect"] == 0


def test_save_fixture_never_overwrites_and_the_report_scores_each_interface(tmp_path):
    from pokerscribe_vision.fixtures import accuracy_report, interfaces, save_fixture

    truth = {"seats": [], "board": [], "hero_cards": [], "pot": {"collected": 10.0, "total": 10.0, "mode": "pot"}}
    a = save_fixture(img(), truth, "My Client", "pic", tmp_path)
    b = save_fixture(img(), truth, "My Client", "pic", tmp_path)
    assert a != b and a.exists() and b.exists() and a.parent.name == "My-Client"
    assert json.loads(a.read_text())["checked_by_person"] is True
    assert [p.name for p in interfaces(tmp_path)] == ["My-Client"]
    out = accuracy_report(tmp_path, backend="mock", log=lambda m: None)
    text = out.read_text()
    assert "| My-Client | 2 |" in text
    accuracy_report(tmp_path, backend="mock", log=lambda m: None)
    hist = (tmp_path / "accuracy_history.jsonl").read_text().splitlines()
    assert len(hist) == 2  # one line per run per interface, kept
    assert "History" in out.read_text()


def test_truth_drafted_from_a_read_scores_the_read_as_right():
    from pokerscribe_vision.evaluation import score_frame, truth_from_frame
    from conftest import read, table_dets

    f = read(table_dets())
    t = truth_from_frame(f)
    assert t["checked_by_person"] is False and t["board"] == ["2c", "7d", "Js"]
    o = score_frame(f, t).overall()
    assert o.incorrect == 0 and o.false_positive == 0 and o.correct > 10
