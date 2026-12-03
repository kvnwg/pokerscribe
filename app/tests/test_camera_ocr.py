"""The live camera OCR diagnostic (tools/camera_ocr) without a camera: the frame slot, the scoring,
and the whole session on a simulated camera with the real text reader."""
import os
import random
import tempfile
import threading
import time

import cv2
import numpy as np
import pytest

from tools.camera_ocr.core import LatestFrame, Session, SimulatedCamera
from tools.camera_ocr.matcher import CORRECT, INCORRECT, MISSING, edits, score
from tools.camera_ocr.pattern import Pattern, Token, make_pattern, render


def test_slot_keeps_only_the_newest_frame_and_counts_skipped():
    slot = LatestFrame()
    for v in range(5):
        slot.put(np.full((2, 2, 3), v, np.uint8))
    fr = slot.take(0.1)
    assert fr.seq == 5 and int(fr.image[0, 0, 0]) == 4
    assert slot.skipped == 4
    assert slot.take(0.05) is None  # nothing new: no frame is read twice
    slot.clear()
    assert slot.peek() is None


def test_slot_wakes_a_waiting_reader():
    slot = LatestFrame()
    got = []
    t = threading.Thread(target=lambda: got.append(slot.take(2.0)))
    t.start()
    time.sleep(0.05)
    slot.put(np.zeros((2, 2, 3), np.uint8))
    t.join(3.0)
    assert got and got[0] is not None


def test_patterns_are_reproducible_and_fit():
    a = make_pattern(random.Random(3), 42, 10)
    b = make_pattern(random.Random(3), 42, 10)
    assert a == b and a.tokens[0].text == "#0042" and len(a.tokens) == 11
    assert len({t.text for t in a.tokens}) == 11
    img = render(a, 1280, 800)
    assert img.shape == (800, 1280, 3) and img.std() > 5
    with pytest.raises(ValueError):
        render(make_pattern(random.Random(1), 1, 60), 300, 200)


def test_scoring_correct_misread_missing_extra_and_unidentified():
    p = Pattern(7, [Token("#0007", "id", 56), Token("1,234", "number", 24), Token("abcDef", "text", 16),
                    Token("$950", "number", 36)])
    res = score([("#0007 1,234", 0.9), ("abcDel", 0.6), ("zzz", 0.5)], {7: p})
    by = {t.text: t for t in res.tokens}
    assert res.pid == 7
    assert by["1,234"].outcome == CORRECT and by["1,234"].confidence == 0.9
    assert by["abcDef"].outcome == INCORRECT and by["abcDef"].read == "abcDel"
    assert by["$950"].outcome == MISSING
    assert res.extra == ["zzz"]
    # without the ID the frame isn't scored against any pattern
    assert score([("1,234 abcDef", 0.9)], {7: p}).pid is None
    # an ID of a pattern that wasn't shown doesn't count
    assert score([("#0008", 0.9)], {7: p}).pid is None
    assert edits("kitten", "sitting") == 3


def test_live_session_on_a_simulated_camera_reads_and_releases():
    from app.vision.ocr import FallbackOcr

    ocr = FallbackOcr("auto")
    if ocr.name == "none":
        pytest.fail("no text reader installed (install what python.yml installs)")
    shown = {"img": None}
    # a camera-like view: slightly smaller and blurred, as a camera would see a screen
    view = lambda img: cv2.GaussianBlur(cv2.resize(img, None, fx=0.9, fy=0.9, interpolation=cv2.INTER_AREA),  # noqa: E731
                                        (3, 3), 0)
    cam = SimulatedCamera(lambda: shown["img"], view=view, fps=30)
    before = set(os.listdir(tempfile.gettempdir()))
    s = Session(cam, ocr)
    s.start()
    rng = random.Random(5)
    try:
        for k in range(3):
            p = make_pattern(rng, 100 + k, 6)
            shown["img"] = render(p, 1100, 700)
            s.mark_shown(p)
            deadline = time.time() + 30
            while time.time() < deadline and len(s.id_latency_ms) <= k:
                time.sleep(0.05)
    finally:
        s.stop()
    snap = s.snapshot()
    assert not cam.is_open and s.slot.peek() is None and snap["last"] is None  # released, frames dropped
    assert len(snap["id_latency_ms"]) == 3  # every change was picked up, live
    t = snap["totals"].all()
    assert t[CORRECT] / sum(t.values()) > 0.8  # x / X and the like are real misreads; this checks the pipeline
    assert snap["frames_read"] > len(snap["ocr_ms"])  # frames kept coming while the OCR worked
    assert "display change to its ID read: median" in s.summary()
    assert set(os.listdir(tempfile.gettempdir())) - before == set()  # no files made


def test_diagnostic_window_draws_picture_table_and_numbers():
    """The window's update ran into an error on PySide6's pixmap scaling and showed nothing (the
    first run on the Mac, 3 Dec 2026): draw it once with a frame and a scored result."""
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication

    from tools.camera_ocr.app import DiagWindow
    from tools.camera_ocr.core import Result
    from tools.camera_ocr.matcher import score

    app = QApplication.instance() or QApplication([])
    p = make_pattern(random.Random(2), 9, 4)
    img = render(p, 900, 600)
    cam = SimulatedCamera(lambda: img)
    s = Session(cam, ocr=None)
    s.description = "test"
    s.mark_shown(p)
    s.slot.put(img)
    fr = score([(t.text, 0.9) for t in p.tokens], {p.pid: p})
    s._record(Result(1, 0.0, 0.0, 0.01, [(t.text, 0.9) for t in p.tokens], fr))
    w = DiagWindow("test")
    w.update(s)
    app.processEvents()
    assert w.pic.pixmap() is not None and not w.pic.pixmap().isNull()
    assert w.table.rowCount() == len(p.tokens)
    assert "OCR time" in w.stats.text() and "camera" in w.stats.text()
    w.w.close()


def test_countdown_reads_and_counts_nothing_until_measuring_begins():
    """The countdown before a run (Kevin, 3 Dec 2026): the camera runs for aiming, but no frame is
    read or counted until it ends."""
    calls = []

    class Ocr:
        def read(self, img):
            calls.append(1)
            return []

    img = render(make_pattern(random.Random(3), 7, 4), 600, 400)
    s = Session(SimulatedCamera(lambda: img, fps=60), Ocr(), measure=False)
    s.start()
    try:
        time.sleep(0.5)
        assert s.slot.peek() is not None  # frames arrive (the preview)
        assert calls == [] and s.snapshot()["last"] is None and not s.measuring
        s.begin_measuring()
        assert s.frames_read <= 1  # counting starts from here
        deadline = time.time() + 5
        while time.time() < deadline and not calls:
            time.sleep(0.02)
    finally:
        s.stop()
    assert calls and s.measuring


def test_contrast_filter_feeds_the_reader_a_stretched_frame():
    """The contrast filter (Kevin, 3 Dec 2026): faint text on a washed-out filmed screen is
    stretched before reading; "off" passes the frame through; an unknown mode is refused at once."""
    from tools.camera_ocr.core import enhance

    p = make_pattern(random.Random(4), 11, 4)
    sharp = render(p, 600, 400)
    ink = cv2.cvtColor(sharp, cv2.COLOR_BGR2GRAY) < 128
    faint = (sharp.astype(np.float32) * 0.15 + 150).astype(np.uint8)  # grey text on grey

    def text_contrast(img):  # lightness gap between the text and the background
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
        return abs(float(g[ink].mean()) - float(g[~ink].mean()))

    out = enhance(faint, "clahe")
    assert out.shape == faint.shape and out.dtype == np.uint8
    assert text_contrast(out) > 1.2 * text_contrast(faint)
    assert enhance(faint, "off") is faint
    with pytest.raises(ValueError):
        Session(SimulatedCamera(lambda: faint), ocr=None, contrast="sharpen")

    seen = []

    class Ocr:
        def read(self, img):
            seen.append(text_contrast(img))
            return []

    s = Session(SimulatedCamera(lambda: faint, fps=60), Ocr())
    s.start()
    try:
        deadline = time.time() + 5
        while time.time() < deadline and not seen:
            time.sleep(0.02)
    finally:
        s.stop()
    assert seen and seen[0] > 1.2 * text_contrast(faint)  # the reader got the filtered frame
    assert "contrast filter: clahe" in s.summary()
