"""The diagnostic report, the command line and the benchmark timer."""
import json
import os
import subprocess
import sys

import cv2
import numpy as np
from conftest import VISION, det, read, table_dets, table_truth

from pokerscribe_vision import VisionEngine
from pokerscribe_vision.backends.mock import FailingBackend, MockBackend
from pokerscribe_vision.benchmark import percentile, run
from pokerscribe_vision.diagnostics import annotate, write_report


def test_report_has_every_part(tmp_path):
    img = np.full((120, 160, 3), 60, np.uint8)
    dets = table_dets() + [det("stack", 77.0, conf=0.2, seat=1, bbox=(60, 15, 40, 10))]
    frame = read(dets, img=img)
    frame.debug = {"card_candidates": [{"bbox": [60, 70, 10, 14], "guess": "As", "confidence": 0.9}],
                   "ocr_boxes": [{"bbox": [70, 40, 20, 8], "text": "Pot: 30", "confidence": 0.4}],
                   "pictures": [[30.0, 30.0, 10.0]], "table_center": [80.0, 60.0]}
    truth = table_truth()
    truth["seats"].append({"index": 2, "is_hero": False, "plate": [20, 60, 30, 16], "name": "Quinn", "stack": 50.0,
                           "bet": 0.0, "state": "folded"})
    page = write_report(tmp_path / "r", img, frame, truth)
    html = page.read_text()
    for part in ("Detections", "Against the truth", "Missed, incorrect and false positives", "Checks", "Values",
                 "Latency", "Intermediate results", "OCR lines", "missed", "low_confidence"):
        assert part in html, part
    for f in ("original.png", "annotated.png", "stages.png", "frame.json", "truth.json", "score.json"):
        assert (tmp_path / "r" / f).exists(), f
    score = json.loads((tmp_path / "r" / "score.json").read_text())
    assert score["categories"]["seat"]["missed"] == 1
    # the exported frame replays (regression tests from a report)
    again = VisionEngine(MockBackend.from_frame(tmp_path / "r" / "frame.json")).recognize(img)
    assert again.value("pot") == 30.0 and again.of_type("stack")[-1].guess == 77.0


def test_annotate_keeps_the_picture_and_draws_on_a_copy():
    img = np.zeros((120, 160, 3), np.uint8)
    out = annotate(img, read(table_dets(), img=img))
    assert out.shape == img.shape and out.any() and not img.any()


def test_report_for_a_frame_that_failed(tmp_path):
    img = np.zeros((60, 60, 3), np.uint8)
    frame = VisionEngine(FailingBackend()).recognize(img)
    assert "backend broke" in write_report(tmp_path, img, frame).read_text()


def cli(*args, cwd):
    env = dict(os.environ, PYTHONPATH=VISION)
    return subprocess.run([sys.executable, "-m", "pokerscribe_vision", *args], capture_output=True, text=True,
                          env=env, cwd=cwd, timeout=120)


def test_command_line(tmp_path):
    out = cli("version", cwd=tmp_path)
    assert out.returncode == 0 and "pokerscribe.vision.frame/1" in out.stdout
    assert json.loads(cli("schema", cwd=tmp_path).stdout)["title"] == "PokerScribe vision frame"
    cv2.imwrite(str(tmp_path / "t.png"), np.zeros((50, 50, 3), np.uint8))
    out = cli("read", str(tmp_path / "t.png"), "--backend", "mock", cwd=tmp_path)
    assert out.returncode == 0, out.stderr
    assert json.loads(out.stdout)["backend"] == "mock"
    out = cli("diagnose", str(tmp_path / "t.png"), "--backend", "mock", "--out", str(tmp_path / "d"), cwd=tmp_path)
    assert out.returncode == 0 and (tmp_path / "d" / "report.html").exists()


def test_benchmark_timer():
    assert percentile([1, 2, 3, 4], 0.5) == 2.5 and percentile([], 0.9) == 0.0
    assert percentile(list(range(101)), 0.95) == 95
    imgs = [np.zeros((40, 40, 3), np.uint8)] * 5
    t = run(VisionEngine(MockBackend(table_dets())), imgs)
    s = t.summary()
    assert s["frames"] == 5 and s["failure_rate"] == 0 and s["latency_p95_s"] >= s["latency_p50_s"] >= 0
    assert s["first_frame_s"] is not None and "total" in s["stages_mean_s"]
    s = run(VisionEngine(FailingBackend()), imgs, warmup=False).summary()
    assert s["frames"] == 5 and s["failure_rate"] == 1.0
    bad = [det("pot", 1.0), det("pot", 2.0)]
    assert run(VisionEngine(MockBackend(bad)), imgs).summary()["invalid_rate"] == 1.0
