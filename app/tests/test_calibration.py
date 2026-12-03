"""Camera calibration: persistence with metadata, validation, the camera-moved check, and the
per-table calibration store (docs/research/CAPTURE_REQUIREMENTS.md, Stages A to C).

Capture-side only: nothing here reads cards or decides anything (the recognition acceptance check
is Stage D, tools/calibration_bench.py, tested in test_calibration_bench.py)."""
from __future__ import annotations

import json
import time

import numpy as np
import pytest

from app.capture.calibration_store import DEFAULT_ID, CalibrationStore
from app.capture.normalize import (CALIBRATION_MAX_AGE_DAYS, CAMERA_MOVED_TOLERANCE, CALIBRATION_SCHEMA,
                                    Calibration, check_camera_moved, outer_corners)
from app.tests.camera_sim import calibrate_tables, calibration_chart, load_profiles, CameraRig


# ----------------------------------------------------------------- Stage A: persistence
def test_calibration_metadata_round_trips():
    rig = CameraRig(load_profiles()["phone-nominal"], seed=2, table_size=(1280, 900), table_id="demo")
    cal = rig.calibrate()
    assert cal.schema_version == CALIBRATION_SCHEMA and cal.created_at is not None
    assert cal.table_id == "demo" and cal.rig_id == "phone-nominal/2"
    assert cal.frame_size is not None and cal.desktop_size == rig.desktop_size
    back = Calibration.from_json(json.loads(json.dumps(cal.to_json())))
    assert back.schema_version == cal.schema_version and back.table_id == "demo"
    assert back.rig_id == cal.rig_id and back.desktop_size == cal.desktop_size
    assert abs(back.created_at - cal.created_at) < 1e-3
    assert np.allclose(back.corners, cal.corners, atol=1e-3) and np.array_equal(back.tone, cal.tone)


def test_old_calibration_file_loads_as_schema_1_and_is_flagged_stale():
    """A file written before the metadata existed (no schema_version) still loads; validate then
    asks for a recalibration rather than trusting it silently."""
    old = {"corners": outer_corners((1280, 720)).tolist(), "size": [1280, 720],
           "tone": None, "residual": 0.1, "frame_size": [1280, 720]}
    cal = Calibration.from_json(old)
    assert cal.schema_version == 1 and cal.created_at is None and cal.table_id is None
    reasons = cal.validate()
    assert any("schema" in r for r in reasons)


def test_save_writes_the_calibration_path(tmp_home):
    from app.config.settings import camera_calibration_path

    rig = CameraRig(load_profiles()["phone-nominal"], seed=5, table_size=(1280, 900))
    cal = rig.calibrate()
    path = cal.save()  # default: camera_calibration_path()
    assert path == camera_calibration_path() and path.exists()
    back = Calibration.load()
    assert back is not None and np.allclose(back.corners, cal.corners, atol=1e-3)
    assert Calibration.load(tmp_home / "nope.json") is None


# ----------------------------------------------------------------- Stage A: validate
def test_validate_names_each_reason():
    cal = Calibration.from_corners(outer_corners((1280, 720)), (1280, 720))
    cal.frame_size = (1280, 720)
    cal.created_at = time.time()
    assert cal.validate(np.zeros((720, 1280, 3), np.uint8)) == []  # right size, fresh, good fit
    # frame-size mismatch
    r = cal.validate(np.zeros((1080, 1920, 3), np.uint8))
    assert len(r) == 1 and "1920x1080" in r[0]
    # residual over tolerance
    cal.residual = 9.0
    assert any("residual" in x for x in cal.validate())
    cal.residual = 0.1
    # staleness by age
    cal.created_at = time.time() - (CALIBRATION_MAX_AGE_DAYS + 5) * 86400
    assert any("old" in x for x in cal.validate())


# ----------------------------------------------------------------- Stage B: camera moved
def _chart_shot(rig: CameraRig):
    chart, _ = calibration_chart(rig.desktop_size)
    return rig.shoot_desktop(chart, frame=-1, base_only=True).frame


def test_camera_moved_detects_a_nudge_but_not_a_steady_rig():
    rig = CameraRig(load_profiles()["phone-nominal"], seed=7, table_size=(1280, 900))
    cal = rig.calibrate()
    steady = check_camera_moved(_chart_shot(rig), cal)
    assert not steady.moved and steady.displacement is not None and steady.displacement < 2.0

    moved_rig = CameraRig(load_profiles()["phone-nominal"], seed=99, table_size=(1280, 900))
    check = check_camera_moved(_chart_shot(moved_rig), cal)
    assert check.moved and check.reason and "recalibrate" in check.reason
    assert check.displacement > CAMERA_MOVED_TOLERANCE  # over the tolerance


def test_camera_moved_says_so_when_the_screen_is_not_found():
    rig = CameraRig(load_profiles()["phone-nominal"], seed=7, table_size=(1280, 900))
    cal = rig.calibrate()
    noise = np.random.default_rng(1).integers(0, 40, (720, 1280, 3), dtype=np.uint8)
    check = check_camera_moved(noise, cal)
    assert not check.moved and check.displacement is None and "wasn't found" in check.reason


# ----------------------------------------------------------------- Stage C: the store
def test_store_round_trips_and_keeps_old_single_file(tmp_path):
    store, _ = calibrate_tables([("A", 11, (1280, 900)), ("B", 22, (1280, 900))])
    assert sorted(store.ids()) == ["A", "B"] and len(store) == 2
    p = store.save(tmp_path / "store.json")
    back = CalibrationStore.load(p)
    assert sorted(back.ids()) == ["A", "B"]
    assert np.allclose(back.get("A").corners, store.get("A").corners, atol=1e-3)
    # a lone single-calibration file loads as one entry (backward compatible)
    lone = store.get("A")
    lone.table_id = None
    (tmp_path / "lone.json").write_text(json.dumps(lone.to_json()))
    one = CalibrationStore.load(tmp_path / "lone.json")
    assert one.ids() == [DEFAULT_ID]


def test_each_table_is_calibrated_independently():
    """A calibration for table A does not fit table B: the camera sees each table's screen at its
    own pose, so B's frame is 'camera moved' against A's calibration, and A's is steady against
    its own."""
    store, rigs = calibrate_tables([("A", 11, (1280, 900)), ("B", 22, (1280, 900))])
    frame_b = _chart_shot(rigs["B"])
    cross = store.check_moved("A", frame_b)   # A's calibration judged against B's screen
    own = store.check_moved("B", frame_b)     # B's own calibration
    assert cross.moved and not own.moved
    assert cross.displacement > own.displacement + 5.0


def test_a_calibration_for_a_differently_sized_table_is_invalid():
    # UVC: the whole screen is the frame, so a different screen size is a different frame size,
    # which validate() catches directly. (For a phone the sensor frame size is fixed, so there
    # the independence is geometric: test_each_table_is_calibrated_independently.)
    store, rigs = calibrate_tables([("small", 11, (1024, 720)), ("big", 22, (1600, 1000))],
                                   profile_name="uvc-clean")
    big_frame = _chart_shot(rigs["big"])
    assert any("measured on" in r for r in store.validate("small", big_frame))
    assert store.validate("big", big_frame) == []
    assert store.validate("missing", big_frame) == ["no calibration stored for table 'missing'"]
