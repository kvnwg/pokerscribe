"""Record camera frames of our own demo table, or of 247 Free Poker, for Stage 2's criterion 7
(docs/research/CAMERA.md). Run on Kevin's Mac, with a phone that presents as a camera
(Continuity Camera) or an HDMI/UVC capture device. Never point it at any other poker client.

    python tools/camera_record.py devices
    python tools/camera_record.py demo --device 1 --screen 2 --out ~/camera/demo-uvc [--hands 6]
    python tools/camera_record.py live --device 1 --screen 2 --out ~/camera/247-phone [--every 2 --count 150]

`demo` shows a full-screen window on `--screen` (the monitor the camera sees): first the
calibration chart (app/capture/normalize.calibration_chart), from which the screen's corners and
the tone table are learned, then the self-test's game (tools/selftest.py, our demo table, the
simulator's bots), one picture at a time. For each picture it waits for the screen to settle,
takes `--frames` frames from the camera and saves the raw frame, the flat table picture the
reader would get and the screen picture itself, with the truth. The game follows what
PokerScribe reads from the screen picture, as in the self-test.

`live` shows the chart for a moment, then hides and, every `--every` seconds, saves a camera
frame (raw and flat) and a screenshot of the same screen (mss): the same moment through both
paths. Labels are added by hand afterwards in `labels.json` (a template is written).

Each folder is laid out like "Save last reads" (`reads.jsonl` and the pictures; `image` is the
flat camera picture), so `tools/replay_reads.py` replays it unchanged, and
`python tools/camera_eval.py saved FOLDER` compares the two paths. Zip the folder to send it.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import pickle
import sys
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2  # noqa: E402
import numpy as np  # noqa: E402

from app.capture.camera import UvcBackend  # noqa: E402
from app.capture.normalize import Calibration, FrameNormalizer, calibration_chart  # noqa: E402


def _now() -> str:
    return datetime.now().isoformat(timespec="milliseconds")


def cmd_devices(args) -> None:
    found = 0
    for i in range(args.max):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            ok, img = cap.read()
            size = f"{img.shape[1]} x {img.shape[0]}" if ok and img is not None else "no picture yet"
            print(f"camera {i}: {size}")
            found += 1
        cap.release()
    if not found:
        print("No camera found. Connect the capture device or the phone; on macOS, allow Terminal to use the "
              "camera (System Settings, Privacy & Security, Camera).")


class Display:
    """A frameless full-screen window on one monitor, showing one picture at a time."""

    def __init__(self, screen: int):
        from PySide6.QtCore import Qt
        from PySide6.QtWidgets import QApplication, QLabel

        self.app = QApplication.instance() or QApplication([])
        screens = self.app.screens()
        if not 1 <= screen <= len(screens):
            raise SystemExit(f"No screen {screen}: there are {len(screens)}.")
        self.screen = screens[screen - 1]
        self.label = QLabel()
        self.label.setStyleSheet("background: black")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setWindowFlag(Qt.WindowType.FramelessWindowHint)
        self.label.setGeometry(self.screen.geometry())
        self.label.showFullScreen()
        self.wait(0.8)
        g = self.screen.geometry()
        r = self.screen.devicePixelRatio()
        self.size = (int(round(g.width() * r)), int(round(g.height() * r)))  # the desktop, in pixels
        self.ratio = r

    def wait(self, seconds: float) -> None:
        end = time.time() + seconds
        while time.time() < end:
            self.app.processEvents()
            time.sleep(0.01)

    def show(self, desk: np.ndarray) -> None:
        from PySide6.QtGui import QImage, QPixmap

        rgb = np.ascontiguousarray(cv2.cvtColor(desk, cv2.COLOR_BGR2RGB))
        h, w = rgb.shape[:2]
        qimg = QImage(rgb.data, w, h, 3 * w, QImage.Format.Format_RGB888).copy()
        pm = QPixmap.fromImage(qimg)
        pm.setDevicePixelRatio(self.ratio)
        self.label.setPixmap(pm)
        self.app.processEvents()

    def hide(self) -> None:
        self.label.hide()
        self.app.processEvents()

    def close(self) -> None:
        self.label.close()
        self.app.processEvents()


def _grab(cam: UvcBackend, flush: int = 3):
    for _ in range(flush):  # frames queued before the screen changed
        cam.read()
    return cam.read()


def calibrate(display: Display, cam: UvcBackend, out: str) -> Calibration:
    chart, _ = calibration_chart(display.size)
    display.show(chart)
    display.wait(1.5)
    frame = _grab(cam, 5).image
    cv2.imwrite(os.path.join(out, "chart_frame.jpg"), frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
    try:
        cal = Calibration.from_chart(frame, display.size)
    except ValueError:
        raise SystemExit("The chart wasn't found in the camera's frame (saved as chart_frame.jpg). Point the camera "
                         "at the whole screen, with a little room round it, and try again.")
    with open(os.path.join(out, "calibration.json"), "w") as fh:
        json.dump(cal.to_json(), fh)
    print(f"calibrated: screen {display.size[0]} x {display.size[1]} px, corner fit residual {cal.residual:.2f} px",
          flush=True)
    return cal


def _fit(img: np.ndarray, size):
    """The picture centred on the desktop at a whole-number scale (1 if it fits, 2 on a big
    Retina screen), so its pixels stay sharp: (desktop, table rect)."""
    W, H = size
    h, w = img.shape[:2]
    s = max(1, int(min(W / w, H / h)))
    if w * s > W or h * s > H:
        s = min(W / w, H / h)
    tw, th = int(round(w * s)), int(round(h * s))
    desk = np.zeros((H, W, 3), np.uint8)
    x, y = (W - tw) // 2, (H - th) // 2
    desk[y:y + th, x:x + tw] = cv2.resize(img, (tw, th), interpolation=cv2.INTER_NEAREST if s >= 1 else cv2.INTER_AREA)
    return desk, (x, y, tw, th)


def cmd_demo(args) -> None:
    from app.tests.demo_table import for_players, layouts, render
    from tools.selftest import Run, view_of

    out = os.path.expanduser(args.out)
    os.makedirs(os.path.join(out, "pictures"), exist_ok=True)
    cam = UvcBackend(args.device)
    display = Display(args.screen)
    cal = calibrate(display, cam, out)
    norm = FrameNormalizer(cal)
    log = open(os.path.join(out, "reads.jsonl"), "a")
    n = 0
    for name in args.layouts.split(","):
        lay = for_players(layouts()[name], 6)
        run = Run(lay, args.seed, None, 0.0)
        original = run.frame

        def frame(h, acting, phase="play", shown=False, must=False, _run=run, _lay=lay, _orig=original):
            nonlocal n
            view = view_of(h, acting, _run.table.hand_no, _lay, phase, shown)
            view.phase_play = phase == "play"
            img, meta = render(view, _lay)
            desk, rect = _fit(img, display.size)
            display.show(desk)
            display.wait(args.settle)
            for k in range(args.frames):
                raw = _grab(cam, 3 if k == 0 else 0)
                nf = norm.normalize(raw.image, raw.timestamp)
                x, y, w, hh = rect
                flat = cv2.resize(nf.image[y:y + hh, x:x + w], (img.shape[1], img.shape[0]), interpolation=cv2.INTER_AREA)
                base = f"{n:05d}"
                cv2.imwrite(os.path.join(out, "pictures", base + "_raw.jpg"), raw.image, [cv2.IMWRITE_JPEG_QUALITY, 95])
                cv2.imwrite(os.path.join(out, "pictures", base + "_camera.png"), flat)
                cv2.imwrite(os.path.join(out, "pictures", base + "_screen.png"), img)
                with open(os.path.join(out, "pictures", base + "_truth.pkl"), "wb") as fh:
                    pickle.dump({"h": copy.deepcopy(h), "view": view, "meta": meta, "hero_turn": acting == 0,
                                 "phase": phase, "unit": _lay.unit, "layout": _lay.name}, fh)
                log.write(json.dumps({"n": n, "time": _now(), "image": f"pictures/{base}_camera.png",
                                      "raw": f"pictures/{base}_raw.jpg", "screen": f"pictures/{base}_screen.png",
                                      "truth": f"pictures/{base}_truth.pkl", "layout": _lay.name, "hand": view.hand_no,
                                      "frame": k, "hero_turn": acting == 0, "quality": nf.quality.to_json(),
                                      "usable": nf.usable, "reasons": nf.reasons}) + "\n")
                log.flush()
                n += 1
            return _orig(h, acting, phase, shown, must)

        run.frame = frame
        run.go(args.hands)
        print(f"{name}: {n} frames so far", flush=True)
    display.close()
    cam.close()
    print(f"done: {n} frames in {out}")


def cmd_live(args) -> None:
    from app.capture import ScreenGrabber, list_screens

    out = os.path.expanduser(args.out)
    os.makedirs(os.path.join(out, "pictures"), exist_ok=True)
    cam = UvcBackend(args.device)
    display = Display(args.screen)
    cal = calibrate(display, cam, out)
    display.hide()
    norm = FrameNormalizer(cal)
    screens = [s for s in list_screens() if s.index == args.screen]
    if not screens:
        raise SystemExit(f"mss sees no screen {args.screen}.")
    grabber = ScreenGrabber()
    print(f"recording {args.count} frames every {args.every} s: play on screen {args.screen} now", flush=True)
    log = open(os.path.join(out, "reads.jsonl"), "a")
    labels = {}
    for n in range(args.count):
        t0 = time.time()
        raw = _grab(cam, 2)
        shot = grabber.grab_screen(screens[0])
        nf = norm.normalize(raw.image, raw.timestamp)
        base = f"{n:05d}"
        cv2.imwrite(os.path.join(out, "pictures", base + "_raw.jpg"), raw.image, [cv2.IMWRITE_JPEG_QUALITY, 95])
        cv2.imwrite(os.path.join(out, "pictures", base + "_camera.png"), nf.image)
        cv2.imwrite(os.path.join(out, "pictures", base + "_screen.png"), shot)
        log.write(json.dumps({"n": n, "time": _now(), "image": f"pictures/{base}_camera.png",
                              "raw": f"pictures/{base}_raw.jpg", "screen": f"pictures/{base}_screen.png",
                              "quality": nf.quality.to_json(), "usable": nf.usable, "reasons": nf.reasons}) + "\n")
        log.flush()
        labels[base] = {"hero_cards": [], "board": [], "pot": None, "to_call": None, "your_turn": None}
        time.sleep(max(0.0, args.every - (time.time() - t0)))
    with open(os.path.join(out, "labels.json"), "w") as fh:
        json.dump({"about": "Fill in by hand what the screen showed (cards like 'As', 'Td'; amounts as numbers; "
                            "your_turn true or false). Leave null what you can't tell.",
                   "table_box": None, "frames": labels}, fh, indent=1)
    display.close()
    cam.close()
    print(f"done: {args.count} frames in {out}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("devices")
    d.add_argument("--max", type=int, default=6)
    for name in ("demo", "live"):
        p = sub.add_parser(name)
        p.add_argument("--device", type=int, required=True)
        p.add_argument("--screen", type=int, required=True, help="the monitor the camera sees (1 = main)")
        p.add_argument("--out", required=True)
    demo = sub.choices["demo"]
    demo.add_argument("--layouts", default="wireframe,green,avatars")
    demo.add_argument("--hands", type=int, default=6)
    demo.add_argument("--seed", type=int, default=1308301)
    demo.add_argument("--frames", type=int, default=1, help="camera frames per picture")
    demo.add_argument("--settle", type=float, default=0.6, help="seconds to wait after each picture is shown")
    live = sub.choices["live"]
    live.add_argument("--every", type=float, default=2.0)
    live.add_argument("--count", type=int, default=150)
    args = ap.parse_args()
    {"devices": cmd_devices, "demo": cmd_demo, "live": cmd_live}[args.cmd](args)


if __name__ == "__main__":
    main()
