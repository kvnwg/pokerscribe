"""The diagnostic's engine, without any window: camera frames in, OCR results and statistics out.

    camera thread  reads frames continuously into a one-frame slot (a newer frame replaces an
                   unread one: the OCR always gets the latest picture, never a backlog)
    OCR thread     takes the latest unread frame, reads it, scores it against the test display
    Session        ties them together and keeps the numbers

Everything stays in memory: frames are numpy arrays, nothing is written to disk or sent anywhere.
`stop()` releases the camera and drops every frame held.
"""
from __future__ import annotations

import statistics
import sys
import threading
import time
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Tuple

import cv2
import numpy as np

from .matcher import CORRECT, FrameResult, Totals, score
from .pattern import Pattern


# --------------------------------------------------------------- frame slot
@dataclass
class Frame:
    seq: int
    image: np.ndarray  # BGR
    at: float  # time.perf_counter() when the frame arrived


class LatestFrame:
    """One frame: the newest. Frames overwritten before anyone took them are counted as skipped."""

    def __init__(self) -> None:
        self._cond = threading.Condition()
        self._frame: Optional[Frame] = None
        self._taken = 0
        self.seq = 0
        self.skipped = 0

    def put(self, image: np.ndarray) -> None:
        with self._cond:
            if self._frame is not None and self._frame.seq > self._taken:
                self.skipped += 1
            self.seq += 1
            self._frame = Frame(self.seq, image, time.perf_counter())
            self._cond.notify_all()

    def take(self, timeout: float = 0.5) -> Optional[Frame]:
        """The newest frame not taken yet, waiting up to `timeout`; None if none came."""
        with self._cond:
            if not self._cond.wait_for(lambda: self._frame is not None and self._frame.seq > self._taken, timeout):
                return None
            self._taken = self._frame.seq
            return self._frame

    def peek(self) -> Optional[Frame]:
        with self._cond:
            return self._frame

    def clear(self) -> None:
        with self._cond:
            self._frame = None


# ------------------------------------------------------------------ cameras
def camera_names() -> List[str]:
    """Video device names from AVFoundation, in the order macOS lists them (PyObjC, if installed).
    OpenCV's AVFoundation backend opens devices by index in this order; check with the preview."""
    if sys.platform != "darwin":
        return []
    try:
        import AVFoundation  # type: ignore
    except Exception:
        return []
    try:
        devs = AVFoundation.AVCaptureDevice.devicesWithMediaType_(AVFoundation.AVMediaTypeVideo)
        return [str(d.localizedName()) for d in devs]
    except Exception:
        return []


CAMERA_HELP = ("macOS hasn't allowed camera access for the app this runs in. Open System Settings, Privacy & "
               "Security, Camera, turn on Terminal (or the app you started this from), quit it and open it again.")


def camera_access(wait: float = 120.0) -> Optional[bool]:
    """macOS: True if the app this runs in may use the camera. If it has never been asked, ask now
    (macOS shows its prompt) and wait for the answer. False if refused; None off macOS or without
    PyObjC's AVFoundation (then OpenCV asks, without waiting)."""
    if sys.platform != "darwin":
        return None
    try:
        import AVFoundation  # type: ignore
    except Exception:
        return None
    media = AVFoundation.AVMediaTypeVideo
    status = AVFoundation.AVCaptureDevice.authorizationStatusForMediaType_(media)
    if status == 3:  # authorized
        return True
    if status in (1, 2):  # restricted, denied
        return False
    done = threading.Event()
    answer = {"ok": False}

    def handler(granted):
        answer["ok"] = bool(granted)
        done.set()

    print("Asking macOS for camera access: answer its prompt (Allow).", file=sys.stderr)
    AVFoundation.AVCaptureDevice.requestAccessForMediaType_completionHandler_(media, handler)
    done.wait(wait)
    return answer["ok"]


def probe_cameras(max_index: int = 6) -> List[Tuple[int, str]]:
    """(index, description) for each camera OpenCV can open. Opening a camera asks for the Camera
    permission the first time (macOS: Privacy & Security, Camera, for the app you launch from)."""
    import cv2

    names = camera_names()
    out = []
    backend = cv2.CAP_AVFOUNDATION if sys.platform == "darwin" else cv2.CAP_ANY
    try:  # OpenCV logs every index it can't open; the list says what was found
        cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_SILENT)
    except Exception:
        pass
    for i in range(len(names) if names else max_index):  # macOS's list: only the cameras that exist
        cap = cv2.VideoCapture(i, backend)
        try:
            if not cap.isOpened():
                continue
            w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            name = names[i] if i < len(names) else "camera"
            out.append((i, f"{i}: {name} ({w}x{h}, {fps:.0f} fps reported)"))
        finally:
            cap.release()
    return out


class CameraSource:
    """A live camera through OpenCV (AVFoundation on macOS). Frames go to a LatestFrame slot."""

    def __init__(self, index: int, width: int = 1920, height: int = 1080, fps: float = 30.0):
        self.index, self.width, self.height, self.fps = index, width, height, fps
        self.cap = None
        self.failures = 0  # reads that returned no frame

    def open(self) -> str:
        import cv2

        if camera_access() is False:
            raise RuntimeError(CAMERA_HELP)
        backend = cv2.CAP_AVFOUNDATION if sys.platform == "darwin" else cv2.CAP_ANY
        self.cap = cv2.VideoCapture(self.index, backend)
        if not self.cap.isOpened():
            self.cap = None
            raise RuntimeError(f"camera {self.index} didn't open. On macOS check System Settings, Privacy & "
                               "Security, Camera, for the app you started this from (Terminal, say).")
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        self.cap.set(cv2.CAP_PROP_FPS, self.fps)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # not every backend honours it; the slot drains anyway
        w, h = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        return f"camera {self.index}: {w}x{h} at {self.cap.get(cv2.CAP_PROP_FPS):.0f} fps (reported)"

    def read(self) -> Optional[np.ndarray]:
        ok, img = self.cap.read() if self.cap is not None else (False, None)
        if not ok or img is None:
            self.failures += 1
            return None
        return img

    def release(self) -> None:
        if self.cap is not None:
            self.cap.release()
            self.cap = None

    @property
    def is_open(self) -> bool:
        return self.cap is not None


class SimulatedCamera:
    """For tests without a camera: returns what the test display shows, through `view` (a function
    from the displayed picture to a camera-like picture). Not a substitute for the live camera."""

    def __init__(self, shown: Callable[[], Optional[np.ndarray]], view=None, fps: float = 30.0):
        self.shown, self.view, self.period = shown, view, 1.0 / fps
        self._open = False
        self.failures = 0
        self._next = 0.0

    def open(self) -> str:
        self._open = True
        return "simulated camera (tests only)"

    def read(self) -> Optional[np.ndarray]:
        now = time.perf_counter()
        if now < self._next:
            time.sleep(self._next - now)
        self._next = time.perf_counter() + self.period
        img = self.shown()
        if img is None:
            self.failures += 1
            return None
        return self.view(img) if self.view else img.copy()

    def release(self) -> None:
        self._open = False

    @property
    def is_open(self) -> bool:
        return self._open


# --------------------------------------------------------------- the session
@dataclass
class Result:
    seq: int
    captured: float
    started: float
    finished: float
    boxes: List[Tuple[str, float]]
    frame: FrameResult
    blank: bool = False

    @property
    def ocr_ms(self) -> float:
        return 1000 * (self.finished - self.started)

    @property
    def capture_to_result_ms(self) -> float:
        return 1000 * (self.finished - self.captured)


@dataclass
class Shown:
    pattern: Pattern
    at: float  # when the display had drawn it
    first_id: Optional[float] = None  # first result naming its ID, from a frame captured after `at`
    first_full: Optional[float] = None  # first result with every token right


CONTRAST_MODES = ("clahe", "off")


def enhance(img: np.ndarray, mode: str = "clahe") -> np.ndarray:
    """The picture the reader gets. "clahe": local contrast stretch on the lightness only (CLAHE),
    so faint or washed-out text on a filmed screen stands out; colours keep their hue. It can't undo
    a camera that is out of focus. "off": the frame as the camera sent it."""
    if mode == "off":
        return img
    if mode != "clahe":
        raise ValueError(f"unknown contrast mode {mode!r} (one of {', '.join(CONTRAST_MODES)})")
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    lab[:, :, 0] = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(lab[:, :, 0])
    return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)


def pct(values: List[float], q: float) -> float:
    if not values:
        return float("nan")
    return float(np.percentile(np.asarray(values), q))


class Session:
    def __init__(self, camera, ocr, keep_patterns: int = 3, measure: bool = True, contrast: str = "clahe"):
        enhance(np.zeros((8, 8, 3), np.uint8), contrast)  # an unknown mode fails here, not in the thread
        self.contrast = contrast
        self.camera = camera
        self.ocr = ocr  # anything with .read(BGR) -> boxes with .text and .confidence
        self.slot = LatestFrame()
        self.totals = Totals()
        self.shown: Dict[int, Shown] = {}
        self.order: List[int] = []
        self.keep = keep_patterns
        self.last: Optional[Result] = None
        self.ocr_ms: List[float] = []
        self.capture_ms: List[float] = []
        self.id_latency_ms: List[float] = []
        self.full_latency_ms: List[float] = []
        self.blank = 0
        self.frames_read = 0
        self._lock = threading.Lock()
        self._stop = threading.Event()
        # off during a countdown: the camera runs (the preview, for aiming) but nothing is read or counted
        self._measuring = threading.Event()
        if measure:
            self._measuring.set()
        self._threads: List[threading.Thread] = []
        self.error: Optional[str] = None
        self.started_at = 0.0
        self.description = ""

    # the test display tells the session what it shows, once it is drawn
    def mark_shown(self, p: Pattern) -> None:
        with self._lock:
            self.shown[p.pid] = Shown(p, time.perf_counter())
            self.order.append(p.pid)
            while len(self.order) > self.keep:
                old = self.order.pop(0)
                self.shown.pop(old, None)

    def begin_measuring(self) -> None:
        """End the countdown: reading and counting start now; frames seen before are not counted."""
        with self._lock:
            self.frames_read = 0
            self.slot.skipped = 0
            self.started_at = time.perf_counter()
        self._measuring.set()

    @property
    def measuring(self) -> bool:
        return self._measuring.is_set()

    def start(self) -> None:
        self.description = self.camera.open()
        self.started_at = time.perf_counter()
        self._threads = [threading.Thread(target=self._camera_loop, name="camera", daemon=True),
                         threading.Thread(target=self._ocr_loop, name="ocr", daemon=True)]
        for t in self._threads:
            t.start()

    def _camera_loop(self) -> None:
        misses = 0
        while not self._stop.is_set():
            img = self.camera.read()
            if img is None:
                misses += 1
                if misses >= 60:
                    self.error = "the camera stopped sending frames (disconnected or in use elsewhere?)"
                    return
                time.sleep(0.01)
                continue
            misses = 0
            self.frames_read += 1
            self.slot.put(img)

    def _ocr_loop(self) -> None:
        while not self._stop.is_set():
            fr = self.slot.take(0.2)
            if fr is None or not self._measuring.is_set():
                continue
            started = time.perf_counter()
            blank = float(fr.image.std()) < 3.0  # a uniform frame: covered lens, black or white screen
            img = None if blank else enhance(fr.image, self.contrast)  # counted in the OCR time
            boxes = [] if blank else [(b.text, float(b.confidence)) for b in self.ocr.read(img)]
            finished = time.perf_counter()
            with self._lock:
                patterns = {pid: s.pattern for pid, s in self.shown.items()}
            result = score(boxes, patterns) if patterns else FrameResult(None)
            res = Result(fr.seq, fr.at, started, finished, boxes, result, blank)
            self._record(res)
            del img, fr  # nothing keeps the frame but the slot

    def _record(self, r: Result) -> None:
        with self._lock:
            self.last = r
            if r.blank:
                self.blank += 1
                return
            self.ocr_ms.append(r.ocr_ms)
            self.capture_ms.append(r.capture_to_result_ms)
            self.totals.add(r.frame)
            if r.frame.identified:
                s = self.shown.get(r.frame.pid)
                if s is not None and r.captured >= s.at:
                    if s.first_id is None:
                        s.first_id = r.finished
                        self.id_latency_ms.append(1000 * (r.finished - s.at))
                    if s.first_full is None and all(t.outcome == CORRECT for t in r.frame.tokens):
                        s.first_full = r.finished
                        self.full_latency_ms.append(1000 * (r.finished - s.at))

    def stop(self) -> None:
        """Stop both threads, release the camera, drop every frame held."""
        self._stop.set()
        for t in self._threads:
            t.join(timeout=5.0)
        self.camera.release()
        self.slot.clear()
        with self._lock:
            self.last = None

    # numbers for the window and the summary
    def snapshot(self) -> dict:
        with self._lock:
            el = max(1e-9, time.perf_counter() - self.started_at)
            return {
                "last": self.last,
                "camera_fps": self.frames_read / el,
                "ocr_fps": len(self.ocr_ms) / el,
                "frames_read": self.frames_read,
                "frames_skipped": self.slot.skipped,
                "camera_failures": self.camera.failures,
                "blank": self.blank,
                "ocr_ms": list(self.ocr_ms),
                "capture_ms": list(self.capture_ms),
                "id_latency_ms": list(self.id_latency_ms),
                "full_latency_ms": list(self.full_latency_ms),
                "totals": self.totals,
                "error": self.error,
            }

    def summary(self) -> str:
        s = self.snapshot()

        def ms(v):
            if not v:
                return "no data"
            return (f"median {statistics.median(v):.0f}, p95 {pct(v, 95):.0f}, p99 {pct(v, 99):.0f} ms "
                    f"(n {len(v)})")

        lines = [f"{self.description}; contrast filter: {self.contrast}",
                 f"camera {s['camera_fps']:.1f} fps, OCR {s['ocr_fps']:.1f} results/s; frames read "
                 f"{s['frames_read']}, skipped as stale {s['frames_skipped']}, camera read failures "
                 f"{s['camera_failures']}, blank frames {s['blank']}",
                 f"OCR time: {ms(s['ocr_ms'])}",
                 f"frame arrival to result: {ms(s['capture_ms'])}",
                 f"display change to its ID read: {ms(s['id_latency_ms'])}",
                 f"display change to every token right: {ms(s['full_latency_ms'])}"]
        lines += s["totals"].lines()
        if s["error"]:
            lines.append(f"error: {s['error']}")
        return "\n".join(lines)
