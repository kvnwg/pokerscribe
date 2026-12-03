"""The camera path (docs/research/CAPTURE_REQUIREMENTS.md): CameraSource and its backends, the
FrameNormalizer (corners, warp, tone table), the quality metrics and gate, the synthetic camera
fixtures (app/tests/camera_sim.py), the benchmark's camera channels, the setting and the source
picker's Camera entry, and the direction of imports between capture, recognition and strategy."""
from __future__ import annotations

import ast
import json
import os
import random
import time
from pathlib import Path

import cv2
import numpy as np
import pytest

from app.capture.camera import (ArrayBackend, CameraFrameUnusable, CameraSource, CameraUnavailable, FileBackend,
                                UvcBackend, open_camera_source)
from app.capture.grabber import CaptureError
from app.capture.normalize import (Calibration, FrameNormalizer, QualityGate, blur_of, calibration_chart,
                                   find_screen_quad, glare_of, order_corners, outer_corners, warp_to_screen)
from app.tests import camera_sim
from app.tests.camera_sim import CameraPath, CameraProfile, CameraRig, crop, load_profiles
from app.tests.demo_table import SeatView, TableView, layouts, render

ROOT = Path(__file__).resolve().parents[2]


def _table(layout: str = "wireframe"):
    seats = [SeatView(n, 200.0, 2.0 if i == 2 else 0.0) for i, n in
             enumerate(["You", "Marlow", "Quinn", "Jasper", "Rhea", "Toby"])]
    view = TableView(seats, ["As", "Kd"], ["2c", "7h", "Ts"], 30.0, 1, 3, [], 12)
    return render(view, layouts()[layout])[0]


def _clean_profile(**over) -> CameraProfile:
    """A phone with every nuisance off: only the geometry is left."""
    base = load_profiles()["phone-nominal"]
    params = dict(base.params)
    params.update(dict(fill=0.7, yaw_deg=[15.0, 15.0], pitch_deg=[10.0, 10.0], roll_deg=[2.0, 2.0], offset=[0.0, 0.0],
                       jitter_px=0.0, k1=0.0, defocus=[0.0, 0.0], exposure=[1.0, 1.0], exposure_jitter=0.0,
                       cast=0.0, black_level=[0.0, 0.0], vignette=0.0, cam_gamma=2.2, read_noise=0.0,
                       shot_noise=0.0, moire=0.0, jpeg_quality=None, glare_prob=0.0, mix=[]))
    params.update(over)
    return CameraProfile("clean-test", "phone", params)


# ----------------------------------------------------------------- import directions
def _imports(path: Path, package: str):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                yield a.name
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                parts = package.split(".")
                base = ".".join(parts[:len(parts) - node.level + 1])
                mod = f"{base}.{node.module}" if node.module else base
            else:
                mod = node.module or ""
            yield mod
            for a in node.names:
                yield f"{mod}.{a.name}"


def _modules(*dirs):
    for d in dirs:
        for p in sorted((ROOT / d).rglob("*.py")):
            rel = p.relative_to(ROOT).with_suffix("")
            package = ".".join(rel.parts[:-1]) if p.name != "__init__.py" else ".".join(rel.parts[:-1])
            yield p, package


def test_recognition_and_strategy_never_import_the_camera():
    """Recognition gets pictures, never cameras; strategy gets a GameState (CAPTURE_REQUIREMENTS.md, section 3; R8)."""
    bad = []
    for path, package in _modules("app/recognition", "app/vision", "app/poker", "app/state", "app/solver"):
        for mod in _imports(path, package):
            if mod == "app.capture.camera" or mod.startswith("app.capture.camera.") \
                    or mod == "app.capture.normalize" or mod.startswith("app.capture.normalize."):
                bad.append(f"{path.relative_to(ROOT)} imports {mod}")
    assert not bad, bad


def test_capture_never_imports_recognition_or_strategy():
    """Capture knows cameras and pictures, nothing about poker."""
    bad = []
    banned = ("app.recognition", "app.vision", "app.poker", "app.state", "app.solver", "app.ui", "app.interact")
    for path, package in _modules("app/capture"):
        for mod in _imports(path, package):
            if any(mod == b or mod.startswith(b + ".") for b in banned):
                bad.append(f"{path.relative_to(ROOT)} imports {mod}")
    assert not bad, bad


def test_the_import_check_sees_relative_and_late_imports(tmp_path):
    p = tmp_path / "m.py"
    p.write_text("from .camera import CameraSource\n\ndef f():\n    from app.poker import advice\n")
    mods = set(_imports(p, "app.capture"))
    assert "app.capture.camera" in mods and "app.poker" in mods


# ----------------------------------------------------------------- corners and warp
def _drawn_quad(corners: np.ndarray, size=(1600, 900), inside=225, outside=18, ss=8, noise=0.0, seed=0):
    """A bright quad on a dark frame, drawn 8 times finer and shrunk: edges to a fraction of a pixel."""
    w, h = size
    big = np.full((h * ss, w * ss), outside, np.uint8)
    pts = np.round((corners + 0.5) * ss - 0.5).astype(np.int32)
    cv2.fillPoly(big, [pts.reshape(-1, 1, 2)], inside)
    img = cv2.resize(big, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)
    if noise:
        img += np.random.default_rng(seed).normal(0, noise, img.shape).astype(np.float32)
    img = np.clip(img, 0, 255).astype(np.uint8)
    return cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)


def test_corners_found_on_drawn_quads():
    rng = random.Random(4)
    worst = 0.0
    for k in range(8):
        cx, cy = 800 + rng.uniform(-80, 80), 450 + rng.uniform(-50, 50)
        hw, hh = rng.uniform(450, 650), rng.uniform(250, 360)
        quad = np.array([[cx - hw + rng.uniform(-60, 60), cy - hh + rng.uniform(-40, 40)],
                         [cx + hw + rng.uniform(-60, 60), cy - hh + rng.uniform(-40, 40)],
                         [cx + hw + rng.uniform(-60, 60), cy + hh + rng.uniform(-40, 40)],
                         [cx - hw + rng.uniform(-60, 60), cy + hh + rng.uniform(-40, 40)]])
        frame = _drawn_quad(quad, noise=3.0 if k % 2 else 0.0, seed=k)
        fit = find_screen_quad(frame)
        assert fit is not None
        err = float(np.abs(fit.corners - quad).max())
        worst = max(worst, err)
        assert fit.residual < 0.5
    assert worst < 0.5, worst


def test_no_screen_in_a_frame_without_one():
    noise = np.random.default_rng(1).integers(0, 40, (720, 1280, 3), dtype=np.uint8)
    assert find_screen_quad(noise) is None


def test_corner_order():
    pts = np.array([[10, 300], [400, 290], [12, 5], [390, 8]], float)
    assert order_corners(pts).tolist() == [[12, 5], [390, 8], [400, 290], [10, 300]]


def test_warp_round_trip_on_a_checkerboard_under_a_pixel():
    """The chart found by the corner finder, then a checkerboard shown on the same screen and
    flattened back: every inner corner within 1 px of where the screen drew it."""
    size, sq = (1280, 720), 40
    yy, xx = np.mgrid[0:size[1], 0:size[0]]
    board = (((xx // sq) + (yy // sq)) % 2 * 255).astype(np.uint8)
    board = cv2.cvtColor(board, cv2.COLOR_GRAY2BGR)
    rig = CameraRig(_clean_profile(), seed=1, table_size=size)
    rig.desktop_size, rig.table_rect = size, (0, 0) + size  # the board is the whole desktop
    rig._setup_phone()
    cal = rig.calibrate()
    assert np.abs(cal.corners - rig.desktop_corners()).max() < 0.5
    shot = rig.shoot_desktop(board, frame=0)
    flat = FrameNormalizer(cal).normalize(shot.frame).image
    pattern = (size[0] // sq - 1, size[1] // sq - 1)
    ok, found = cv2.findChessboardCornersSB(cv2.cvtColor(flat, cv2.COLOR_BGR2GRAY), pattern)
    assert ok
    found = found.reshape(-1, 2)
    truth = np.array([[(i + 1) * sq - 0.5, (j + 1) * sq - 0.5] for j in range(pattern[1]) for i in range(pattern[0])])
    # findChessboardCornersSB may list the corners from either end
    err = min(np.abs(found - truth).max(), np.abs(found[::-1] - truth).max())
    assert err < 1.0, err


def test_full_frame_is_a_plain_resize():
    img = _table()
    h, w = img.shape[:2]
    assert np.array_equal(warp_to_screen(img, outer_corners((w, h)), (w, h)), img)
    small = cv2.resize(img, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    assert warp_to_screen(small, outer_corners((w // 2, h // 2)), (w, h)).shape == img.shape


def test_calibration_saves_and_loads():
    rig = CameraRig(load_profiles()["phone-nominal"], seed=2, table_size=(1280, 900))
    cal = rig.calibrate()
    assert cal.tone is not None and cal.tone.shape == (3, 256)
    back = Calibration.from_json(json.loads(json.dumps(cal.to_json())))
    assert np.allclose(back.corners, cal.corners, atol=1e-3) and back.size == cal.size
    assert np.array_equal(back.tone, cal.tone)


def test_tone_table_undoes_the_cameras_curve():
    """The chart's grey patches come back to the greys the screen showed, within a few levels."""
    rig = CameraRig(load_profiles()["phone-nominal"], seed=3, table_size=(1280, 900))
    cal = rig.calibrate()
    chart, patches = calibration_chart(rig.desktop_size)
    shot = rig.shoot_desktop(chart, frame=5)
    flat = FrameNormalizer(cal).normalize(shot.frame).image
    for level, (x, y, w, h) in patches[1:-1]:
        got = np.median(flat[y + h // 4:y + 3 * h // 4, x + w // 4:x + 3 * w // 4])
        assert abs(got - level) <= 8, (level, got)


# ----------------------------------------------------------------- quality
def test_blur_estimate_follows_the_blur_whatever_is_on_the_table():
    img = cv2.cvtColor(_table(), cv2.COLOR_BGR2GRAY)
    empty = cv2.cvtColor(render(TableView([SeatView("You", 200.0)], [], [], 0.0, 0, None), layouts()["green"])[0],
                         cv2.COLOR_BGR2GRAY)
    assert blur_of(img) < 1.0 and blur_of(empty) < 1.0
    for sigma in (2.0, 4.0):
        assert abs(blur_of(cv2.GaussianBlur(img, (0, 0), sigma)) - sigma) < 0.6
    smear = cv2.filter2D(img, -1, camera_sim._motion_kernel(24, 0.4))
    assert blur_of(smear) > 4.0


def test_glare_share():
    img = _table()
    assert glare_of(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)) == 0.0
    h, w = img.shape[:2]
    ys, xs = np.ogrid[0:h, 0:w]
    blob = np.exp(-((xs - w / 2) ** 2 + (ys - h / 2) ** 2) / (2 * (0.25 * h) ** 2))
    lit = np.clip(img.astype(np.float32) + 400 * blob[:, :, None], 0, 255).astype(np.uint8)
    assert glare_of(cv2.cvtColor(lit, cv2.COLOR_BGR2GRAY)) > 0.05


def test_gate_passes_good_frames_and_names_each_fault():
    img = _table()
    norm = FrameNormalizer()
    good = norm.normalize(img, time.monotonic())
    assert good.usable, good.reasons
    assert norm.normalize(cv2.GaussianBlur(img, (0, 0), 5.0)).reasons == ["blurred"]
    assert "too dark" in norm.normalize((img * 0.05).astype(np.uint8)).reasons
    assert "too bright" in norm.normalize(np.full_like(img, 250)).reasons
    assert norm.normalize(img, time.monotonic() - 5.0).reasons == ["frame too old"]
    loose = FrameNormalizer(Calibration(corners=outer_corners((img.shape[1], img.shape[0])),
                                        size=(img.shape[1], img.shape[0]), residual=4.0))
    assert loose.normalize(img).reasons == ["screen corners don't fit"]
    assert QualityGate(max_blur=10.0).check(norm.normalize(cv2.GaussianBlur(img, (0, 0), 5.0)).quality) == []


# ----------------------------------------------------------------- backends and the source
def test_file_backend_reads_a_folder_in_name_order(tmp_path):
    for n in (10, 2, 1):
        img = np.full((40, 60, 3), n * 10, np.uint8)
        cv2.imwrite(str(tmp_path / f"frame{n}.png"), img)
    (tmp_path / "notes.txt").write_text("not a picture")
    fb = FileBackend(tmp_path)
    assert [fb.read().image[0, 0, 0] for _ in range(3)] == [10, 20, 100]
    with pytest.raises(CaptureError):
        fb.read()
    loop = FileBackend(tmp_path, loop=True)
    assert [loop.read().name for _ in range(4)] == ["frame1.png", "frame2.png", "frame10.png", "frame1.png"]


def test_file_backend_reads_a_video_in_order(tmp_path):
    path = tmp_path / "clip.avi"
    vw = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 10, (64, 48))
    assert vw.isOpened()
    for v in (30, 120, 220):
        vw.write(np.full((48, 64, 3), v, np.uint8))
    vw.release()
    fb = FileBackend(path)
    got = [int(fb.read().image.mean()) for _ in range(3)]
    assert all(abs(g - v) <= 4 for g, v in zip(got, (30, 120, 220))), got
    with pytest.raises(CaptureError):
        fb.read()
    fb.close()


def test_file_backend_fails_cleanly(tmp_path):
    with pytest.raises(CameraUnavailable):
        FileBackend(tmp_path / "missing")
    with pytest.raises(CameraUnavailable):
        FileBackend(tmp_path)  # empty folder
    bad = tmp_path / "broken.mp4"
    bad.write_bytes(b"not a video")
    with pytest.raises(CameraUnavailable):
        FileBackend(bad)


def test_uvc_backend_fails_cleanly_with_no_device():
    """No camera on the test machine (or none at this index): a clear CaptureError, no crash."""
    backend = UvcBackend(device=57)
    with pytest.raises(CameraUnavailable, match="No camera found at index 57"):
        backend.read()
    source = CameraSource(UvcBackend(device=57))
    with pytest.raises(CaptureError):
        source.full_image()
    source.close()


class _FakeCapture:
    def __init__(self, opened=True, frames=()):
        self.opened, self.frames, self.released, self.props = opened, list(frames), False, {}

    def isOpened(self):
        return self.opened

    def set(self, prop, value):
        self.props[prop] = value
        return True

    def read(self):
        if not self.frames:
            return False, None
        return True, self.frames.pop(0)

    def release(self):
        self.released = True


def test_uvc_backend_with_a_device():
    cap = _FakeCapture(frames=[np.full((10, 20, 3), 7, np.uint8)])
    backend = UvcBackend(device=1, width=1920, height=1080, fourcc="MJPG", opener=lambda i: cap)
    frame = backend.read()
    assert frame.image.shape == (10, 20, 3) and frame.index == 0
    assert cap.props[cv2.CAP_PROP_FRAME_WIDTH] == 1920 and cap.props[cv2.CAP_PROP_BUFFERSIZE] == 1
    with pytest.raises(CaptureError, match="gave no picture"):
        backend.read()
    backend.close()
    assert cap.released
    closed = _FakeCapture(opened=False)
    with pytest.raises(CameraUnavailable):
        UvcBackend(opener=lambda i: closed).read()
    assert closed.released


def test_camera_source_hands_over_the_flat_picture_or_refuses():
    img = _table()
    backend = ArrayBackend()
    src = CameraSource(backend)
    backend.push(img)
    assert np.array_equal(src.full_image(), img)
    assert src.size == (img.shape[1], img.shape[0])
    backend.push(img)
    assert np.array_equal(src.region_image((100, 50, 300, 200)), img[50:250, 100:400])
    backend.push(cv2.GaussianBlur(img, (0, 0), 6.0))
    with pytest.raises(CameraFrameUnusable) as info:
        src.full_image()
    assert info.value.reasons == ["blurred"] and isinstance(info.value, CaptureError)
    assert src.last is not None and not src.last.usable
    with pytest.raises(CaptureError):
        src.full_image()  # nothing waiting


def test_open_camera_source(tmp_path):
    cv2.imwrite(str(tmp_path / "a.png"), _table())
    src = open_camera_source("file", path=str(tmp_path))
    assert src.full_image().shape == (900, 1280, 3)
    with pytest.raises(CameraUnavailable):
        open_camera_source("file", path="")
    with pytest.raises(ValueError):
        open_camera_source("screen")


# ----------------------------------------------------------------- the synthetic camera
def test_profiles_are_committed_and_complete():
    profs = load_profiles()
    assert set(camera_sim.NAMES) == set(profs)
    assert {p.kind for p in profs.values()} == {"uvc", "phone"}
    assert profs["bad"].params["mix"]
    assert len(camera_sim.profiles_sha256()) == 64


@pytest.mark.parametrize("name", camera_sim.NAMES)
def test_fixtures_are_seeded_and_paired(name):
    img = _table()
    h, w = img.shape[:2]
    a = CameraPath(load_profiles()[name], 5, (w, h))
    b = CameraPath(load_profiles()[name], 5, (w, h))
    fa, na, sa = a.read(img)
    fb, nb, sb = b.read(img)
    assert np.array_equal(sa.frame, sb.frame)  # same profile, seed and frame: the same picture
    assert na.quality.blur == nb.quality.blur
    other = CameraPath(load_profiles()[name], 6, (w, h)).read(img)[2].frame
    if name.startswith("phone") or name == "bad":
        assert not np.array_equal(other, sa.frame)
    # the calibration finds the screen where the rig put it
    assert np.abs(a.calibration.corners - a.rig.desktop_corners()).max() < (1.0 if name != "phone-hard" else 2.0)
    if name != "bad":
        assert fa is not None and fa.shape == img.shape  # what the reader gets: the table's own pixels


def test_uvc_clean_is_nearly_the_screen():
    img = _table()
    got, nf, _ = CameraPath(load_profiles()["uvc-clean"], 1, (img.shape[1], img.shape[0])).read(img)
    assert nf.usable and np.abs(got.astype(int) - img.astype(int)).mean() < 1.0


def test_bad_frames_are_refused():
    img = _table()
    path = CameraPath(load_profiles()["bad"], 1, (img.shape[1], img.shape[0]))
    rejected = sum(path.read(img)[0] is None for _ in range(9))
    assert rejected == 9


def test_selftest_runs_through_the_camera():
    """tools/selftest.py --camera: one hand on the HDMI/UVC profile, every picture through the
    camera channel (tools/capture_channels.py), nothing refused, every field scored."""
    from tools.capture_channels import make_channel
    from tools.selftest import Run

    rep = Run(layouts()["wireframe"], seed=3, out=None, drop=0.0, channel=make_channel("camera:uvc-clean", seed=3)).go(1)
    assert rep.c["frames"] > 5 and len(rep.quality) == rep.c["frames"]
    assert rep.c["pictures refused by the capture"] == 0
    assert rep.tally.frames == rep.c["frames"]


def test_selftest_scores_refused_pictures_as_empty_reads():
    """A capture that refuses pictures can't look better for it: each refused picture stays in the
    field counts as an empty read (missing, never correct where the table shows something), and a
    refused hero turn is its own mistake."""
    from tools.capture_channels import make_channel
    from tools.fieldscore import CORRECT, INCORRECT, MISSING
    from tools.selftest import Run

    rep = Run(layouts()["wireframe"], seed=3, out=None, drop=0.0, channel=make_channel("camera:bad", seed=3)).go(1)
    n = rep.c["frames"]
    assert n > 5 and rep.c["pictures refused by the capture"] == n  # every bad frame refused
    assert rep.tally.frames == n and rep.tally.complete == 0
    t = rep.tally.total()
    assert t[INCORRECT] == 0 and t[MISSING] > t[CORRECT] > 0
    assert sum(rep.c[k] for k in rep.c if k.startswith("refused: ")) >= n
    assert rep.c["your turns"] >= 1 and rep.c["decisions"] == 0
    assert rep.c["picture refused on your turn"] == rep.c["your turns"]


# ----------------------------------------------------------------- the setting and the picker
def test_capture_backend_setting(tmp_home):
    from app.config import Settings

    assert Settings().capture_backend == "screen"
    Settings.default_path().write_text(json.dumps({"capture_backend": "camera", "camera_device": 2}))
    s = Settings.load()
    assert s.capture_backend == "camera" and s.camera_device == 2
    Settings.default_path().write_text(json.dumps({"capture_backend": "webcam-hack", "camera_device": -4}))
    s = Settings.load()
    assert s.capture_backend == "screen" and s.camera_device == 0


def test_source_picker_camera_entry(qapp, tmp_home, tmp_path):
    from PySide6.QtWidgets import QApplication

    from app.config import Settings
    from app.ui.main_window import CAMERA_ITEM, MainWindow
    from app.ui.workers import wait_for_all

    plain = MainWindow(Settings())
    assert plain.screen_combo.findText(CAMERA_ITEM) < 0  # screen (mss) by default: no camera entry
    plain.close()

    rec = tmp_path / "recording"
    rec.mkdir()
    img = _table()
    path = CameraPath(load_profiles()["uvc-clean"], 1, (img.shape[1], img.shape[0]))
    cv2.imwrite(str(rec / "frame0.png"), path.rig.shoot(img, 0).frame)
    settings = Settings()
    settings.capture_backend, settings.camera_file = "file", str(rec)
    w = MainWindow(settings)
    assert w.screen_combo.currentText() == CAMERA_ITEM
    w.capture_screen()
    deadline = time.time() + 30
    while time.time() < deadline and not isinstance(w.source, CameraSource):
        QApplication.processEvents()
        wait_for_all(20)
    assert isinstance(w.source, CameraSource)
    assert w.region_selector.image_size() == path.rig.desktop_size
    w.close()


# ----------------------------------------------------------------- the capture benchmark's camera channels
def test_camera_channel_normalized_and_raw():
    """tools/capture_channels.py: camera:PROFILE hands the reader the flat picture at the drawn
    size (meta unchanged) with its quality and step times; camera:PROFILE:raw hands it the
    camera's own pixels cut to the table, the seat plates mapped into them."""
    from app.tests.demo_table import SeatView, TableView
    from tools.capture_channels import CameraChannel, make_channel

    seats = [SeatView(n, 200.0, 0.0) for n in ["You", "Marlow", "Quinn", "Jasper", "Rhea", "Toby"]]
    view = TableView(seats, ["As", "Kd"], ["2c", "7h", "Ts"], 30.0, 1, 3, [], 12)
    drawn, meta = render(view, layouts()["wireframe"])
    ch = make_channel("camera:phone-nominal", seed=5)
    assert isinstance(ch, CameraChannel) and not ch.raw and "configuration B" in ch.describe()
    img, m, info = ch.acquire(drawn, meta)
    assert img.shape == drawn.shape and m is meta and not info.refused
    assert {"blur", "glare", "exposure", "residual"} <= set(info.quality) and {"warp", "tone"} <= set(info.steps)
    assert float(np.abs(img.astype(np.float32) - drawn.astype(np.float32)).mean()) < 25
    raw = make_channel("camera:phone-nominal:raw", seed=5)
    img2, m2, info2 = raw.acquire(drawn, meta)
    assert info2.quality is None and not info2.refused and m2 is not meta
    assert len(m2["plates"]) == len(meta["plates"]) and img2.shape != drawn.shape  # the camera's own pixels
    s = img2.shape[1] / drawn.shape[1]
    assert 0.7 < s < 1.4 and 0.7 < img2.shape[0] / drawn.shape[0] < 1.4
    for (cx, cy, w, h), (rx, ry, rw, rh) in zip(meta["plates"], m2["plates"]):
        assert abs(rx - cx * s) < 0.08 * img2.shape[1] and abs(ry - cy * s) < 0.08 * img2.shape[0]
        assert 0.6 < rw / (w * s) < 1.6
    # the plates land on the plates: the picture under the first mapped plate matches the drawn one
    x, y, w, h = meta["plates"][0]
    a = cv2.resize(drawn[int(y - h / 2):int(y + h / 2), int(x - w / 2):int(x + w / 2)], (40, 16))
    rx, ry, rw, rh = m2["plates"][0]
    b = cv2.resize(img2[int(ry - rh / 2):int(ry + rh / 2), int(rx - rw / 2):int(rx + rw / 2)], (40, 16))
    assert np.corrcoef(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).ravel(),
                       cv2.cvtColor(b, cv2.COLOR_BGR2GRAY).ravel())[0, 1] > 0.6
    bad = make_channel("camera:bad", seed=5)
    img3, _m3, info3 = bad.acquire(drawn, meta)
    assert img3 is None and info3.refused and set(info3.refused) <= {"blurred", "glare", "too dark", "too bright",
                                                                      "screen corners don't fit", "frame too old"}
    for wrong in ("camera:nope", "camera:uvc-clean:flat", "camera:"):
        with pytest.raises(ValueError):
            make_channel(wrong)


def test_capture_diag_counts_refused_pictures(tmp_path):
    """tools/capture_diag.py on a camera channel whose every frame the gate refuses: each picture
    is an empty read in the channel's figures, the refusals are reported by reason, and the read
    as drawn is unaffected."""
    import subprocess
    import sys

    out = subprocess.run([sys.executable, "tools/capture_diag.py", "--channels", "camera:bad", "--layouts",
                          "wireframe", "--hands", "1", "--seed", "2", "--out", str(tmp_path)], cwd=ROOT,
                         capture_output=True, text=True, timeout=900)
    assert out.returncode == 0, out.stderr[-2000:]
    text = (tmp_path / "report.md").read_text()
    assert "## Channel: camera:bad" in text and "Pictures refused by the channel:" in text
    n = int(text.split("Pictures refused by the channel: ")[1].split("/")[0])
    assert n > 5 and f"{n}/{n}" in text
    assert "Camera frame quality" in text and "| camera path: warp |" in text
    through = text.split("Field (through the channel)")[1].split("**all fields**")[1].splitlines()[0]
    assert "| 0 (0.00%) |" in through  # nothing incorrect: nothing was read
    lines = [json.loads(x) for x in (tmp_path / "frames_camera_bad.jsonl").read_text().splitlines()]
    assert len(lines) == n and all(x["refused"] for x in lines)


def test_s3_arms_see_the_same_frames_and_differ_only_by_their_step():
    """camera:PROFILE:raw, :geom, :tone and the full path shoot the very same frames (the same rig,
    seed and frame numbers); :tone is :geom with the tone table applied, and the full path is
    :tone with the gate shut on the frames it refuses (CAPTURE_REQUIREMENTS.md, Stage S3)."""
    from app.capture.normalize import OPEN_GATE, apply_tone_table
    from tools.capture_channels import make_channel

    img = _table()
    meta = {"plates": [(100.0, 100.0, 80.0, 30.0)]}
    arms = {k: make_channel(f"camera:phone-nominal{'' if k == 'full' else ':' + k}", seed=3)
            for k in ("raw", "geom", "tone", "full")}
    assert arms["geom"].name == "camera:phone-nominal:geom" and arms["full"].name == "camera:phone-nominal"
    for _ in range(3):
        got = {k: ch.acquire(img, meta) for k, ch in arms.items()}
        params = [got[k][2].params for k in arms]
        assert all(p == params[0] for p in params[1:])  # the same shot: jitter, motion, flicker, blur
        g, t, f = got["geom"][0], got["tone"][0], got["full"][0]
        assert np.array_equal(t, apply_tone_table(g, arms["tone"].path.calibration.tone))
        assert f is not None and np.array_equal(f, t)
        assert got["geom"][2].refused == [] and got["tone"][2].refused == []
    assert arms["geom"].path.source.normalizer.gate is OPEN_GATE
    bad = {k: make_channel(f"camera:bad{'' if k == 'full' else ':' + k}", seed=3) for k in ("tone", "full")}
    for _ in range(3):
        t_img, _m, t_cap = bad["tone"].acquire(img, meta)
        f_img, _m, f_cap = bad["full"].acquire(img, meta)
        assert t_img is not None and t_cap.refused == []  # the open gate reads even a spoilt frame
        same = {k: v for k, v in f_cap.quality.items() if k != "age"}  # age: a time, not the frame
        assert f_img is None and f_cap.refused and same == {k: v for k, v in t_cap.quality.items() if k != "age"}


def test_capture_diag_shares_the_read_as_drawn_and_pairs_with_capture_stats(tmp_path):
    """Two channels in one run: the second takes every read as drawn from the first (the same
    pictures), the per-picture records carry the fields and the picture number, and
    tools/capture_stats.py pairs the two channels on them."""
    import subprocess
    import sys

    out = subprocess.run([sys.executable, "tools/capture_diag.py", "--channels", "camera:bad,camera:bad:tone",
                          "--layouts", "wireframe", "--hands", "1", "--seed", "2", "--out", str(tmp_path)], cwd=ROOT,
                         capture_output=True, text=True, timeout=1200)
    assert out.returncode == 0, out.stderr[-2000:]
    text = (tmp_path / "report.md").read_text()
    first, second = text.split("## Channel: camera:bad:tone")
    n = int(second.split("Reads as drawn shared with an earlier channel: ")[1].split(";")[0])
    assert n > 5 and "read again: 0." in second
    drawn = [part.split("Field (as drawn)")[1].split("Paired, field by field")[0] for part in (first, second)]
    assert drawn[0] == drawn[1]
    rows = [json.loads(x) for x in (tmp_path / "frames_camera_bad_tone.jsonl").read_text().splitlines()]
    assert len(rows) == n and [r["picture"] for r in rows] == list(range(n)) and all(r["fields"] > 0 for r in rows)
    gated = [json.loads(x) for x in (tmp_path / "frames_camera_bad.jsonl").read_text().splitlines()]
    assert [r["base"] for r in rows] == [r["base"] for r in gated]  # the truth fields: the same on every channel
    for r in rows + gated:
        on_base = sum(1 for p in r["problems"] if p["outcome"] == "missing")
        assert r["correct_base"] + on_base <= r["base"]
    stats = subprocess.run([sys.executable, "tools/capture_stats.py", "--runs", str(tmp_path), "--pair",
                            "camera:bad,camera:bad:tone", "--gate", "camera:bad,camera:bad:tone", "--resamples", "200"],
                           cwd=ROOT, capture_output=True, text=True, timeout=300)
    assert stats.returncode == 0, stats.stderr[-2000:]
    assert f"| refused | {n} |" in stats.stdout and "fewer than 10 sessions" in stats.stdout
    inc = [line for line in stats.stdout.splitlines() if line.startswith("| incorrect |")][0]
    assert inc.split("|")[2].strip() == "0.000"  # the gated channel read nothing, so nothing incorrect
