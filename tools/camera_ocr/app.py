"""Live camera OCR diagnostic: a camera (an iPhone through Continuity Camera, or any other) watches a
test display of randomized text and numbers that this program draws, and every frame is read and
scored against the known values as it arrives.

    python -m tools.camera_ocr.app --list
    python -m tools.camera_ocr.app --camera 1 [--display-screen 1] [--fullscreen] [--interval 3]
                                   [--tokens 10] [--seed 1] [--ocr auto] [--duration 0] [--countdown 10]

Two windows: the test display (put it on the monitor the camera faces) and the diagnostic window
(the camera picture, what was read with its confidence, each token right / misread / missing, the
times, and the totals so far). Closing either window, or Ctrl+C, stops: the camera is released, the
frames are dropped and the totals are printed.

Frames stay in memory. Nothing is recorded, saved or sent anywhere. Not connected to PokerScribe's
table reader or any poker program; only the generic text reader (app/vision/ocr.py) is used.
"""
from __future__ import annotations

import argparse
import os
import random
import signal
import sys
from typing import Optional

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import numpy as np  # noqa: E402

from tools.camera_ocr.core import (CAMERA_HELP, CONTRAST_MODES, CameraSource, Session, SimulatedCamera,  # noqa: E402
                                   camera_access, camera_names, enhance, pct, probe_cameras)
from tools.camera_ocr.matcher import CORRECT, MISSING  # noqa: E402
from tools.camera_ocr.pattern import font, make_pattern, render  # noqa: E402


def to_qimage(bgr: np.ndarray):
    from PySide6.QtGui import QImage

    rgb = np.ascontiguousarray(bgr[:, :, ::-1])
    q = QImage(rgb.data, rgb.shape[1], rgb.shape[0], 3 * rgb.shape[1], QImage.Format.Format_RGB888)
    return q.copy()  # owns its pixels; the array can go


class TestDisplay:
    """The window the camera watches: one randomized pattern at a time."""

    def __init__(self, screen_index: int, fullscreen: bool, size=(1280, 800)):
        from PySide6.QtCore import Qt
        from PySide6.QtGui import QGuiApplication
        from PySide6.QtWidgets import QLabel

        self.label = QLabel()
        self.label.setWindowTitle("Camera OCR test display")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setStyleSheet("background: white")
        screens = QGuiApplication.screens()
        screen = screens[screen_index] if 0 <= screen_index < len(screens) else QGuiApplication.primaryScreen()
        geo = screen.availableGeometry()
        self.label.move(geo.x() + 20, geo.y() + 20)
        self.label.resize(*size)
        self.label.show()
        if fullscreen:
            self.label.setScreen(screen)
            self.label.showFullScreen()
        self.image: Optional[np.ndarray] = None

    def pixel_size(self):
        r = self.label.devicePixelRatioF()
        return int(self.label.width() * r), int(self.label.height() * r)

    def show_text(self, text: str) -> None:
        """Plain text on the test display (the countdown): no pattern ID, so never scored."""
        from PIL import Image, ImageDraw

        w, h = self.pixel_size()
        img = Image.new("RGB", (w, h), (255, 255, 255))
        d = ImageDraw.Draw(img)
        f = font(max(24, min(w, h) // 12))
        d.multiline_text((w // 2, h // 2), text, font=f, fill=(15, 15, 15), anchor="mm", align="center")
        self.show(np.ascontiguousarray(np.asarray(img)[:, :, ::-1]))

    def show(self, img: np.ndarray) -> None:
        from PySide6.QtGui import QPixmap

        self.image = img
        pm = QPixmap.fromImage(to_qimage(img))
        pm.setDevicePixelRatio(self.label.devicePixelRatioF())
        self.label.setPixmap(pm)
        self.label.repaint()


class DiagWindow:
    def __init__(self, title: str):
        from PySide6.QtWidgets import QHBoxLayout, QLabel, QTableWidget, QVBoxLayout, QWidget

        self.w = QWidget()
        self.w.setWindowTitle("Camera OCR diagnostics")
        lay = QVBoxLayout(self.w)
        self.head = QLabel(title)
        self.head.setWordWrap(True)
        lay.addWidget(self.head)
        row = QHBoxLayout()
        self.pic = QLabel()
        self.pic.setMinimumSize(560, 320)
        row.addWidget(self.pic, 3)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["expected", "kind / size", "read", "confidence", "outcome"])
        row.addWidget(self.table, 2)
        lay.addLayout(row)
        self.extra = QLabel()
        self.extra.setWordWrap(True)
        lay.addWidget(self.extra)
        self.stats = QLabel()
        self.stats.setWordWrap(True)
        self.stats.setStyleSheet("font-family: Menlo, monospace")
        lay.addWidget(self.stats)
        self.w.resize(1250, 760)
        self.w.show()

    def update(self, session: Session) -> None:
        from PySide6.QtCore import Qt
        from PySide6.QtGui import QColor, QPixmap
        from PySide6.QtWidgets import QTableWidgetItem

        fr = session.slot.peek()
        if fr is not None:
            small = fr.image[::2, ::2] if fr.image.shape[1] > 1400 else fr.image
            small = enhance(small, session.contrast)  # the picture as the reader gets it
            self.pic.setPixmap(QPixmap.fromImage(to_qimage(small)).scaled(self.pic.width(), self.pic.height(),
                                                                          aspectMode=Qt.AspectRatioMode.KeepAspectRatio,
                                                                          mode=Qt.TransformationMode.SmoothTransformation))
        s = session.snapshot()
        last = s["last"]
        if last is not None:
            res = last.frame
            toks = res.tokens if res.identified else []
            self.table.setRowCount(len(toks))
            colour = {CORRECT: QColor(215, 245, 215), MISSING: QColor(255, 240, 200)}
            for i, t in enumerate(toks):
                vals = [t.text, f"{t.kind} / {t.size}px", t.read or "", "" if t.confidence is None
                        else f"{t.confidence:.2f}", t.outcome]
                for j, v in enumerate(vals):
                    it = QTableWidgetItem(v)
                    it.setBackground(colour.get(t.outcome, QColor(255, 205, 205)))
                    self.table.setItem(i, j, it)
            state = (f"pattern #{res.pid:04d}" if res.identified else
                     "blank frame (not scored)" if last.blank else "pattern ID not read: frame not scored")
            read = ", ".join(f"{t} ({c:.2f})" for t, c in last.boxes[:40])
            self.extra.setText(f"Last frame: {state}. OCR {last.ocr_ms:.0f} ms, frame arrival to result "
                               f"{last.capture_to_result_ms:.0f} ms.\nRead: {read}\nExtra readings: "
                               f"{', '.join(res.extra[:20]) or 'none'}")

        def ms(v):
            return f"{np.median(v):6.0f} / {pct(v, 95):6.0f} / {pct(v, 99):6.0f} ms" if v else "      no data"

        t = s["totals"]
        lines = [f"camera {s['camera_fps']:5.1f} fps   OCR {s['ocr_fps']:4.1f}/s   frames {s['frames_read']}   "
                 f"skipped (stale) {s['frames_skipped']}   read failures {s['camera_failures']}   blank {s['blank']}",
                 f"OCR time                  median / p95 / p99 {ms(s['ocr_ms'])}",
                 f"frame arrival to result                      {ms(s['capture_ms'])}",
                 f"display change to ID read                    {ms(s['id_latency_ms'])}",
                 f"display change to all right                  {ms(s['full_latency_ms'])}"]
        lines += t.lines()
        if s["error"]:
            lines.append(f"ERROR: {s['error']}")
        self.stats.setText("\n".join(lines))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--list", action="store_true", help="list the cameras and stop")
    ap.add_argument("--camera", type=int, default=0, help="camera index (see --list)")
    ap.add_argument("--simulate", action="store_true",
                    help="no camera: read the test display's own picture (to check the program, not optics)")
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--display-screen", type=int, default=0, help="screen for the test display")
    ap.add_argument("--fullscreen", action="store_true")
    ap.add_argument("--interval", type=float, default=3.0, help="seconds each pattern stays up")
    ap.add_argument("--tokens", type=int, default=10)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--ocr", default="auto", help="auto, apple_vision (macOS), rapidocr, tesseract")
    ap.add_argument("--duration", type=float, default=0.0,
                    help="stop after this many seconds of measuring (0: run until closed)")
    ap.add_argument("--countdown", type=int, default=10,
                    help="seconds before measuring starts, to aim the camera (0: start at once)")
    ap.add_argument("--contrast", choices=CONTRAST_MODES, default="clahe",
                    help="filter on each frame before reading: clahe (local contrast, default) or off "
                         "(as the camera sends it; the runs before 3 Dec 2026's windowed run)")
    args = ap.parse_args(argv)

    if args.list:
        names = camera_names()
        if names:
            print("Cameras macOS lists (index order is usually OpenCV's):")
            print("\n".join(f"  {i}: {n}" for i, n in enumerate(names)))
        access = camera_access()
        if access is False:
            print(CAMERA_HELP)
            return 2
        cams = probe_cameras()
        print("Cameras that open:" if cams else "no camera could be opened")
        print("\n".join(f"  {d}" for _i, d in cams))
        return 0

    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QApplication

    from app.vision.ocr import FallbackOcr

    app = QApplication.instance() or QApplication(sys.argv[:1])
    display = TestDisplay(args.display_screen, args.fullscreen)
    camera = (SimulatedCamera(lambda: display.image) if args.simulate
              else CameraSource(args.camera, args.width, args.height))
    ocr = FallbackOcr(args.ocr)
    session = Session(camera, ocr, measure=args.countdown <= 0, contrast=args.contrast)
    try:
        session.start()
    except RuntimeError as exc:
        print(exc, file=sys.stderr)
        return 2
    diag = DiagWindow(f"{session.description}. Text reader: {ocr.name}. Contrast filter: {args.contrast}. Frames stay in memory; nothing is "
                      f"saved or sent.")
    rng = random.Random(args.seed)
    counter = {"n": 0}

    def next_pattern():
        counter["n"] += 1
        size = display.pixel_size()
        p = make_pattern(rng, rng.randrange(10000), args.tokens)
        try:
            img = render(p, *size)
        except ValueError:
            p = make_pattern(rng, rng.randrange(10000), max(3, args.tokens // 2))
            img = render(p, *size)
        display.show(img)
        app.processEvents()
        session.mark_shown(p)

    stopped = {"done": False}

    def stop():
        if stopped["done"]:
            return
        stopped["done"] = True
        session.stop()
        print(session.summary())
        app.quit()

    app.aboutToQuit.connect(stop)
    signal.signal(signal.SIGINT, lambda *_: stop())
    change = QTimer()
    change.timeout.connect(next_pattern)

    def begin():
        session.begin_measuring()
        diag.head.setText(head)
        next_pattern()
        change.start(int(args.interval * 1000))
        if args.duration > 0:
            QTimer.singleShot(int(args.duration * 1000), stop)

    remaining = {"s": max(0, args.countdown)}
    countdown = QTimer()

    def count():
        if stopped["done"]:
            return
        if remaining["s"] <= 0:
            countdown.stop()
            begin()
            return
        msg = f"Starting in {remaining['s']}"
        display.show_text(f"{msg}\nAim the camera at this window")
        diag.head.setText(f"{msg} s: aim the camera at the test display. Nothing is measured yet. {head}")
        remaining["s"] -= 1

    head = diag.head.text()
    if remaining["s"] > 0:
        count()
        countdown.timeout.connect(count)
        countdown.start(1000)
    else:
        QTimer.singleShot(300, begin)
    tick = QTimer()
    tick.timeout.connect(lambda: diag.update(session))
    tick.start(100)
    app.setQuitOnLastWindowClosed(True)
    app.exec()
    stop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
