"""The test window opens, reads a picture on its worker thread and fills every panel."""
import os
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6")

ROOT = Path(__file__).resolve().parents[2]
DEMO = ROOT / "app" / "assets" / "demo" / "demo_flop.png"


def test_viewer_reads_and_shows(tmp_path):
    from PySide6.QtWidgets import QApplication

    from pokerscribe_vision.viewer import Viewer

    app = QApplication.instance() or QApplication([])
    w = Viewer()
    w.open_path(str(DEMO))
    assert w.wait_for_read()
    assert w.frame is not None and w.frame.seats
    assert w.seats.rowCount() == len(w.frame.seats)
    assert w.globals.rowCount() > 0 and w.dets.rowCount() > 0
    assert "flop" in w.headline.text()
    assert '"schema"' in w.json_text.toPlainText() or "schema" in w.json_text.toPlainText()
    # clicking a row selects its box
    w.dets.selectRow(0)
    assert w.view.selected is not None
    w.close()
    assert app is not None


def test_viewer_scores_with_truth_and_video(tmp_path):
    import cv2
    from PySide6.QtWidgets import QApplication

    from pokerscribe_vision.viewer import Viewer

    app = QApplication.instance() or QApplication([])
    w = Viewer()
    w.open_path(str(DEMO))
    assert w.wait_for_read()
    w.close()
    img = cv2.imread(str(DEMO))
    vid = tmp_path / "t.avi"
    out = cv2.VideoWriter(str(vid), cv2.VideoWriter_fourcc(*"MJPG"), 5, (img.shape[1], img.shape[0]))
    for _ in range(3):
        out.write(img)
    out.release()
    w = Viewer()
    w.open_path(str(vid))
    assert w.strip.isVisibleTo(w) and w.slider.maximum() == 2
    w.read()
    assert w.wait_for_read()
    assert w.frame.seats
    w.close()
    assert app is not None
