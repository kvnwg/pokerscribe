"""Capture channels for the benchmark tools: how a drawn demo-table picture reaches the reader.

A channel takes the picture as drawn (and where things were drawn, `meta`) and returns the picture
as some capture path saw it, `meta` in that picture's pixels, and a CaptureInfo (time taken, how
fresh). The reader and the scoring never know which channel was used, so a new capture path is a
new class here and nothing else changes.

    direct   the picture as drawn: the reader's own baseline, nothing captured
    screen   the picture shown in a window on this screen and grabbed back through a ScreenGrabber
             (app/capture: mss today; any backend with the same interface later)

Planned, not written yet: synthetic optical degradation (software transforms of the drawn picture)
and recorded video (frames of a recording of the simulator, matched to the truth by a frame code).

Freshness on the screen channel: a strip of black and white cells under the picture carries the
frame number. A grab whose strip doesn't show the number just drawn is stale and grabbed again; it
is never read. The strip is cut off before the reader sees the picture.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

CELL = 12  # side of one cell of the frame code, in picture pixels
BITS = 16  # the frame number, modulo 2**16


@dataclass
class CaptureInfo:
    channel: str
    seconds: float  # the whole acquisition, retries included
    latency: Optional[float] = None  # from the picture being handed to the screen to a fresh grab
    grabs: int = 1  # grabs made, the fresh one included
    stale: int = 0  # grabs that still showed an older picture (not read)
    fresh: bool = True  # False: no fresh grab within the time limit (the picture read is stale)
    scale: Tuple[float, float] = (1.0, 1.0)  # captured pixels per drawn pixel
    frame: Optional[int] = None
    grab_seconds: List[float] = field(default_factory=list)  # each grab call alone


def scale_meta(meta: Dict[str, Any], sx: float, sy: float) -> Dict[str, Any]:
    """`meta` (from app/tests/demo_table.render) in the pixels of a picture scaled by sx, sy."""
    if sx == 1.0 and sy == 1.0:
        return meta

    def box(b):
        x, y, w, h = b
        return (x * sx, y * sy, w * sx, h * sy)

    out = dict(meta)
    out["plates"] = [box(p) for p in meta.get("plates", [])]  # (cx, cy, w, h): scales the same way
    out["board_boxes"] = [box(b) for b in meta.get("board_boxes", [])]
    out["hero_boxes"] = [box(b) for b in meta.get("hero_boxes", [])]
    out["buttons"] = [(label, box(b)) for label, b in meta.get("buttons", [])]
    return out


# ----------------------------------------------------------------- frame code
def code_strip(width: int, frame: int) -> np.ndarray:
    """A BGR strip CELL pixels high: a white start cell, a black one, then BITS cells (white = 1)."""
    strip = np.full((CELL, width, 3), 128, np.uint8)
    cells = [1, 0] + [(frame >> (BITS - 1 - k)) & 1 for k in range(BITS)]
    if len(cells) * CELL > width:
        raise ValueError("picture too narrow for the frame code")
    for k, bit in enumerate(cells):
        strip[:, k * CELL:(k + 1) * CELL] = 255 if bit else 0
    return strip


def read_code(strip: np.ndarray, sx: float) -> Optional[int]:
    """The frame number in a captured strip (cells sx pixels per drawn pixel), or None."""
    if strip.size == 0:
        return None
    gray = strip.mean(axis=2) if strip.ndim == 3 else strip
    y = gray.shape[0] // 2
    vals = []
    for k in range(BITS + 2):
        x = int((k + 0.5) * CELL * sx)
        if x >= gray.shape[1]:
            return None
        vals.append(float(gray[y, x]))
    if not (vals[0] > 200 and vals[1] < 55):
        return None
    bits = [1 if v > 128 else 0 for v in vals[2:]]
    if any(55 <= v <= 200 for v in vals[2:]):
        return None  # a cell neither black nor white: the grab caught a change half way
    n = 0
    for b in bits:
        n = (n << 1) | b
    return n


# ------------------------------------------------------------------ channels
class Channel:
    name = "channel"

    def acquire(self, drawn: np.ndarray, meta: Dict[str, Any]):
        raise NotImplementedError

    def describe(self) -> str:
        return self.name

    def close(self) -> None:
        pass


class DirectChannel(Channel):
    """The picture as drawn. The reader's own baseline: nothing is captured."""

    name = "direct"

    def acquire(self, drawn, meta):
        t = time.perf_counter()
        img = drawn.copy()
        dt = time.perf_counter() - t
        return img, meta, CaptureInfo(self.name, dt, latency=0.0, grab_seconds=[dt])


class ScreenChannel(Channel):
    """Show the picture in a frameless window on this screen and grab it back with a ScreenGrabber.

    The picture is shown one drawn pixel to one screen pixel (on a Retina screen the window is half
    as many points), so a full-resolution grab gives the drawn size back. `grabber` is anything
    with `grab(Region) -> BGR array` (app/capture/grabber.py). Needs a display (Xvfb on Linux)."""

    name = "screen"

    def __init__(self, grabber=None, backend: str = "mss", origin: Tuple[int, int] = (40, 40),
                 timeout: float = 2.0, poll: float = 0.005):
        from PySide6.QtWidgets import QApplication

        from app.capture import ScreenGrabber

        self.app = QApplication.instance() or QApplication([])
        self.grabber = grabber or ScreenGrabber(full_resolution=True)
        self.backend = backend
        self.timeout = timeout
        self.poll = poll
        self.frame = 0
        self._window = _ShowWindow(origin)

    def describe(self) -> str:
        return f"screen ({self.backend}, device pixel ratio {self._window.ratio():g})"

    def acquire(self, drawn, meta):
        from app.capture import CaptureError, Region

        self.frame = (self.frame + 1) % (1 << BITS)
        h, w = drawn.shape[:2]
        shown = np.vstack([drawn, code_strip(w, self.frame)])
        t0 = time.perf_counter()
        self._window.show_picture(shown)
        info = CaptureInfo(self.name, 0.0, grabs=0, frame=self.frame)
        img = None
        while True:
            self.app.processEvents()
            x, y, pw, ph = self._window.region()
            g0 = time.perf_counter()
            try:
                grab = self.grabber.grab(Region(x, y, pw, ph))
            except CaptureError:
                grab = None
            info.grab_seconds.append(time.perf_counter() - g0)
            info.grabs += 1
            if grab is not None:
                sy = grab.shape[0] / float(shown.shape[0])
                sx = grab.shape[1] / float(shown.shape[1])
                cut = int(round(h * sy))
                got = read_code(grab[cut:], sx)
                img = grab[:cut]
                info.scale = (sx, sy)
                if got == self.frame:
                    info.latency = time.perf_counter() - t0
                    break
                info.stale += 1
            if time.perf_counter() - t0 > self.timeout:
                info.fresh = False
                break
            time.sleep(self.poll)
        info.seconds = time.perf_counter() - t0
        if img is None:
            raise RuntimeError("the screen channel got no picture at all (no display?)")
        sx, sy = info.scale
        return np.ascontiguousarray(img), scale_meta(meta, sx, sy), info

    def close(self) -> None:
        self._window.close()
        self.app.processEvents()


class _ShowWindow:
    """A frameless window that shows a BGR picture at one picture pixel per screen pixel."""

    def __init__(self, origin: Tuple[int, int]):
        from PySide6.QtCore import Qt
        from PySide6.QtWidgets import QWidget

        class View(QWidget):
            def __init__(self):
                super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
                self.image = None

            def paintEvent(self, _e):
                from PySide6.QtGui import QPainter

                if self.image is None:
                    return
                p = QPainter(self)
                p.drawImage(0, 0, self.image)
                p.end()

        self.view = View()
        self.view.move(*origin)
        self._keep = None

    def ratio(self) -> float:
        screen = self.view.screen()
        return float(screen.devicePixelRatio()) if screen is not None else 1.0

    def show_picture(self, bgr: np.ndarray) -> None:
        from PySide6.QtGui import QImage

        rgb = np.ascontiguousarray(bgr[:, :, ::-1])
        self._keep = rgb  # QImage doesn't own the memory
        h, w = rgb.shape[:2]
        img = QImage(rgb.data, w, h, 3 * w, QImage.Format.Format_RGB888)
        r = self.ratio()
        img.setDevicePixelRatio(r)
        self.view.image = img
        size = (int(np.ceil(w / r)), int(np.ceil(h / r)))
        if (self.view.width(), self.view.height()) != size:
            self.view.setFixedSize(*size)
        if not self.view.isVisible():
            self.view.show()
            self.view.raise_()
        self.view.repaint()

    def region(self) -> Tuple[int, int, int, int]:
        """The picture's place on the screen, in screen coordinates (points on macOS)."""
        g = self.view.mapToGlobal(self.view.rect().topLeft())
        return g.x(), g.y(), self.view.width(), self.view.height()

    def close(self) -> None:
        self.view.close()


def make_channel(name: str, **kw) -> Channel:
    if name == "direct":
        return DirectChannel()
    if name == "screen" or name.startswith("screen:"):
        backend = name.split(":", 1)[1] if ":" in name else "mss"
        if backend != "mss":
            raise ValueError(f"no screen capture backend called {backend!r} yet (only mss)")
        return ScreenChannel(backend=backend, **kw)
    raise ValueError(f"unknown capture channel {name!r} (direct, screen, screen:mss)")
