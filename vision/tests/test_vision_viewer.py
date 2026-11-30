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


def test_import_folder_correct_a_value_and_save_a_fixture(tmp_path):
    import json
    import shutil

    from PySide6.QtWidgets import QApplication, QInputDialog, QTableWidgetItem

    from pokerscribe_vision.viewer import Viewer

    app = QApplication.instance() or QApplication([])
    pics = tmp_path / "pics"
    pics.mkdir()
    shutil.copy(DEMO, pics / "a.png")
    w = Viewer(fixture_root=str(tmp_path / "fixtures"))
    w.open_folder(str(pics))
    assert w.files.count() == 1 and w.wait_for_read()
    # the Correct tab is drafted from the read; change the pot and save
    rows = {k: i for i, (k, _) in enumerate(w.FIELDS)}
    assert w.fix_fields.item(rows["board"], 1).text() == "Ah 8d 5c"
    w.fix_fields.setItem(rows["pot"], 1, QTableWidgetItem("130"))
    t = w.edited_truth()
    assert t["pot"]["collected"] == 130.0 and t["board"] == ["Ah", "8d", "5c"] and len(t["seats"]) == 6
    w.fix_fields.setItem(rows["board"], 1, QTableWidgetItem("Ah 8d Zz"))
    with pytest.raises(ValueError):
        w.edited_truth()
    w.fix_fields.setItem(rows["board"], 1, QTableWidgetItem("Ah 8d 5c"))
    orig = QInputDialog.getText
    QInputDialog.getText = staticmethod(lambda *a, **k: ("Demo client", True))
    try:
        w.save_fixture_dialog()
    finally:
        QInputDialog.getText = orig
    saved = list((tmp_path / "fixtures" / "Demo-client").glob("*.truth.json"))
    assert len(saved) == 1 and (saved[0].parent / "a.png").exists()
    truth = json.loads(saved[0].read_text())
    assert truth["checked_by_person"] and truth["pot"]["collected"] == 130.0
    # the saved truth now scores the read: the pot is the one mistake
    assert "MISTAKE pot" in " ".join(w.problems.item(r, 0).text() for r in range(w.problems.rowCount()))
    w.close()
