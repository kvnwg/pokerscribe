"""Capture channels for the benchmark tools: how a drawn demo-table picture reaches the reader.

A channel takes the picture as drawn (and where things were drawn, `meta`) and returns the picture
as some capture path saw it, `meta` in that picture's pixels, and a CaptureInfo (time taken, how
fresh). The reader and the scoring never know which channel was used, so a new capture path is a
new class here and nothing else changes.

    direct   the picture as drawn: the reader's own baseline, nothing captured
    screen   the picture shown in a window on this screen and grabbed back through a ScreenGrabber
             (app/capture: mss today; any backend with the same interface later)
    camera:PROFILE
             a simulated camera (app/tests/camera_sim.py, profiles in
             app/tests/data/camera_profiles.json) through the app's whole camera path:
             CameraSource, FrameNormalizer (the screen's corners from the calibration chart, the
             warp, the tone table) and the quality gate. Configuration B, normalized. A frame the
             gate refuses comes back as None with the reasons in CaptureInfo.refused: the reader
             never sees it, and the benchmark scores it as an empty read (tools/fieldscore.py
             unread_frame), so accuracy stays over every picture submitted.
    camera:PROFILE:raw
             the same simulated camera frame, unmodified, cut to the table's bounding box (what a
             camera pointed at the table gives with only a region chosen): configuration A. No
             straightening, no tone table, no gate.
    camera:PROFILE:geom, camera:PROFILE:tone
             configuration B's steps one at a time, for Stage S3 (CAPTURE_REQUIREMENTS.md): the
             geometry alone (the warp, no tone table), then the geometry and the tone table; the
             gate is open in both (it measures the frame and refuses nothing). With the full
             configuration B and :raw, four arms that see the very same camera frames.

Planned, not written yet: recorded video (frames of a recording of the simulator, matched to the
truth by a frame code).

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
    # camera channels: the gate's reasons for refusing the frame (empty: the frame was read), the
    # frame's quality (app/capture/normalize.FrameQuality as a dict), the camera path's own steps
    # in seconds (capture, warp, tone, quality) and what the simulated camera drew for this frame
    refused: List[str] = field(default_factory=list)
    quality: Optional[Dict[str, float]] = None
    steps: Dict[str, float] = field(default_factory=dict)
    params: Optional[Dict[str, Any]] = None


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


class CameraChannel(Channel):
    """A simulated camera (app/tests/camera_sim.py) in front of the drawn picture.

    raw=False: the app's camera path (CameraSource, FrameNormalizer, the quality gate), the table
    box cut from the flat frame; the picture has the drawn picture's size, so `meta` is unchanged.
    raw=True: the camera's frame as it is, cut to the table's bounding box; `meta` is mapped into
    that cut-out. The rig (pose, optics, lamp) is fixed by `seed`; noise, jitter and motion change
    per picture. A new rig is set up whenever the drawn picture's size changes (a new layout)."""

    STEPS = ("raw", "geom", "tone", "full")
    WHAT = {"raw": "unmodified frame cut to the table (configuration A)",
            "geom": "geometry only: chart corners and warp; no tone table, the gate open (S3)",
            "tone": "geometry and the tone table; the gate open (S3)",
            "full": "normalized: chart corners, warp, tone table, quality gate (configuration B)"}

    def __init__(self, profile: str, seed: int = 1, raw: bool = False, gate=None, steps: Optional[str] = None):
        from app.tests.camera_sim import load_profiles

        profs = load_profiles()
        if profile not in profs:
            raise ValueError(f"no camera profile {profile!r}: {', '.join(profs)}")
        steps = steps or ("raw" if raw else "full")
        if steps not in self.STEPS:
            raise ValueError(f"camera steps {steps!r}: one of {', '.join(self.STEPS)}")
        self.prof = profs[profile]
        self.seed = int(seed)
        self.steps = steps
        self.raw = steps == "raw"
        self.gate = gate
        self.name = f"camera:{profile}" + ("" if steps == "full" else f":{steps}")
        self.path = None
        self.size = None

    def describe(self) -> str:
        return f"{self.name} (camera_sim profile {self.prof.name}, rig seed {self.seed}; {self.WHAT[self.steps]})"

    def _path(self, size):
        from app.capture.normalize import OPEN_GATE
        from app.tests.camera_sim import CameraPath

        if self.path is None or self.size != size:
            gate = OPEN_GATE if self.steps in ("geom", "tone") else self.gate
            self.path = CameraPath(self.prof, self.seed, size, gate=gate, normalize_exposure=self.steps != "geom")
            self.size = size
        return self.path

    def acquire(self, drawn, meta):
        t = time.perf_counter()
        h, w = drawn.shape[:2]
        path = self._path((w, h))
        info = CaptureInfo(self.name, 0.0, latency=None)
        if self.raw:
            shot = path.rig.shoot(drawn, path.frames)
            path.frames += 1
            (x0, y0, x1, y1), plates = path.rig.table_box_in_frame(shot, meta.get("plates", []))
            img = np.ascontiguousarray(shot.frame[y0:y1, x0:x1])
            out = dict(meta)
            out["plates"] = plates
            info.params = dict(shot.params)
            info.scale = (img.shape[1] / float(w), img.shape[0] / float(h))
        else:
            got, nf, shot = path.read(drawn)
            info.params = dict(shot.params)
            info.quality = nf.quality.to_json()
            info.steps = dict(nf.timings)
            if got is None:
                info.refused = list(nf.reasons) or ["refused"]
                img = None
            else:
                img = got
            out = meta  # CameraPath.read cuts the table box from the flat frame: the drawn size
        info.seconds = time.perf_counter() - t
        info.grab_seconds = [info.seconds]
        info.latency = info.seconds
        return img, out, info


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


def make_channel(name: str, seed: int = 1, **kw) -> Channel:
    """`seed` sets a camera channel's rig (pose, optics, lamp); other channels ignore it."""
    if name == "direct":
        return DirectChannel()
    if name.startswith("camera:"):
        parts = name.split(":")
        if len(parts) not in (2, 3) or (len(parts) == 3 and parts[2] not in ("raw", "geom", "tone")):
            raise ValueError(f"camera channel {name!r}: camera:PROFILE or camera:PROFILE:raw, :geom or :tone")
        return CameraChannel(parts[1], seed=seed, steps=parts[2] if len(parts) == 3 else "full", **kw)
    if name == "screen" or name.startswith("screen:"):
        backend = name.split(":", 1)[1] if ":" in name else "mss"
        if backend != "mss":
            raise ValueError(f"no screen capture backend called {backend!r} yet (only mss)")
        return ScreenChannel(backend=backend, **kw)
    raise ValueError(f"unknown capture channel {name!r} (direct, screen, screen:mss, camera:PROFILE, "
                     f"camera:PROFILE:raw, :geom, :tone)")
