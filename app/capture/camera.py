"""Camera capture: a phone or an HDMI/UVC capture device as a third `CaptureSource`
(docs/research/CAPTURE_REQUIREMENTS.md).

    CameraSource(UvcBackend(0), FrameNormalizer(calibration))      # a live device
    CameraSource(FileBackend("recording/"), FrameNormalizer(...))   # saved camera images
    CameraSource(FileBackend("clip.mp4"), ...)                      # a video file

`full_image()` and `region_image(rect)` take the newest frame, flatten it to the screen's
pixels (`app/capture/normalize.py`) and hand back a BGR picture, exactly what `ScreenSource`
hands the reader. A frame the quality gate rejects raises `CameraFrameUnusable` (a
`CaptureError`), so the app shows "camera frame unusable" and keeps the last good state.

Capture only: nothing here reads cards or text, and nothing here knows about poker. The screen
path (`ScreenSource`, mss) is unchanged and stays the default (`Settings.capture_backend`).
"""
from __future__ import annotations

import os
import re
import threading
import time
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Deque, List, Optional, Tuple

import numpy as np

from .grabber import CaptureError
from .normalize import FrameNormalizer, NormalizedFrame
from .sources import CaptureSource, Rect, clamp_rect, load_image_file

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".webp", ".tif", ".tiff"}
VIDEO_EXTS = {".mp4", ".mov", ".m4v", ".avi", ".mkv", ".mjpeg", ".mjpg"}


class CameraUnavailable(CaptureError):
    """No device, or a recording that can't be opened."""


class CameraFrameUnusable(CaptureError):
    """The frame was captured but the quality gate rejected it (blur, glare, exposure...)."""

    def __init__(self, reasons: List[str]):
        self.reasons = list(reasons)
        super().__init__("Camera frame unusable: " + ", ".join(self.reasons))


@dataclass
class RawFrame:
    image: np.ndarray  # BGR uint8, as the device or file gave it
    timestamp: float  # time.monotonic() when it was captured
    index: int  # frames read from this backend so far, from 0
    name: str = ""  # file name, for saved images


class FrameBackend:
    """Where frames come from. `read()` returns the newest frame or raises CaptureError."""

    description = "camera"

    def read(self) -> RawFrame:
        raise NotImplementedError

    def close(self) -> None:
        pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def _natural_key(name: str):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", name)]


class UvcBackend(FrameBackend):
    """A camera the system sees as a webcam, through OpenCV: an HDMI/UVC capture device, or a
    phone that presents as a camera (AVFoundation on macOS). Opened on first read."""

    def __init__(self, device: int = 0, width: Optional[int] = None, height: Optional[int] = None,
                 fourcc: Optional[str] = None, api: Optional[int] = None, opener=None):
        self.device = int(device)
        self.width, self.height, self.fourcc = width, height, fourcc
        self.api = api
        self._opener = opener  # for tests: a callable returning a cv2.VideoCapture-like object
        self._cap = None
        self._count = 0
        self.description = f"Camera {self.device}"

    def _open(self):
        import cv2

        try:
            if self._opener is not None:
                cap = self._opener(self.device)
            elif self.api is not None:
                cap = cv2.VideoCapture(self.device, self.api)
            else:
                cap = cv2.VideoCapture(self.device)
        except Exception as exc:  # backend-specific errors
            raise CameraUnavailable(f"Camera {self.device} could not be opened: {exc}") from exc
        if cap is None or not cap.isOpened():
            if cap is not None:
                cap.release()
            raise CameraUnavailable(f"No camera found at index {self.device}. Connect the capture device or "
                                    "phone, or choose another camera in Settings.")
        if self.fourcc:
            cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*self.fourcc[:4]))
        if self.width:
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, int(self.width))
        if self.height:
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, int(self.height))
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # the newest frame, not one queued earlier
        return cap

    def read(self) -> RawFrame:
        if self._cap is None:
            self._cap = self._open()
        ok, img = self._cap.read()
        if not ok or img is None or img.ndim != 3:
            raise CaptureError(f"Camera {self.device} gave no picture.")
        frame = RawFrame(np.ascontiguousarray(img[:, :, :3]), time.monotonic(), self._count)
        self._count += 1
        return frame

    def close(self) -> None:
        if self._cap is not None:
            self._cap.release()
            self._cap = None


class FileBackend(FrameBackend):
    """Saved camera images (a folder, read in name order) or a video file, one frame per read.
    At the end: CaptureError, or back to the start with `loop`."""

    def __init__(self, path: str | os.PathLike, loop: bool = False):
        self.path = Path(os.path.expanduser(str(path)))
        self.loop = loop
        self._files: Optional[List[Path]] = None
        self._video = None
        self._pos = 0
        self._count = 0
        if self.path.is_dir():
            self._files = sorted((p for p in self.path.iterdir() if p.suffix.lower() in IMAGE_EXTS),
                                 key=lambda p: _natural_key(p.name))
            if not self._files:
                raise CameraUnavailable(f"No pictures in {self.path.name}.")
        elif self.path.is_file() and self.path.suffix.lower() in IMAGE_EXTS:
            self._files = [self.path]
        elif self.path.is_file():
            self._video = self._open_video()
        else:
            raise CameraUnavailable(f"Not found: {self.path}")
        self.description = f"Recording {self.path.name}"

    def _open_video(self):
        import cv2

        cap = cv2.VideoCapture(str(self.path))
        if not cap.isOpened():
            cap.release()
            raise CameraUnavailable(f"Could not open the video {self.path.name}.")
        return cap

    @property
    def files(self) -> List[Path]:
        return list(self._files or [])

    def read(self) -> RawFrame:
        if self._files is not None:
            if self._pos >= len(self._files):
                if not self.loop:
                    raise CaptureError("End of the recording.")
                self._pos = 0
            p = self._files[self._pos]
            self._pos += 1
            img = load_image_file(p)
            name = p.name
        else:
            ok, img = self._video.read()
            if not ok and self.loop:
                self._video.release()
                self._video = self._open_video()
                ok, img = self._video.read()
            if not ok or img is None:
                raise CaptureError("End of the recording.")
            name = f"{self.path.name}#{self._count}"
        frame = RawFrame(np.ascontiguousarray(img[:, :, :3]), time.monotonic(), self._count, name)
        self._count += 1
        return frame

    def close(self) -> None:
        if self._video is not None:
            self._video.release()
            self._video = None


class ArrayBackend(FrameBackend):
    """Frames handed over in memory (the self-test and the measurement harness): `push(img)`,
    then the next read returns it."""

    description = "frames in memory"

    def __init__(self):
        self._queue: Deque[Tuple[np.ndarray, float]] = deque()
        self._count = 0

    def push(self, img: np.ndarray, timestamp: Optional[float] = None) -> None:
        self._queue.append((img, time.monotonic() if timestamp is None else timestamp))

    def read(self) -> RawFrame:
        if not self._queue:
            raise CaptureError("No frame waiting.")
        img, ts = self._queue.popleft()
        frame = RawFrame(img, ts, self._count)
        self._count += 1
        return frame


class CameraSource(CaptureSource):
    """A `CaptureSource` over a camera backend and a `FrameNormalizer`. Every call takes a fresh
    frame, as `ScreenSource` grabs fresh pixels."""

    def __init__(self, backend: FrameBackend, normalizer: Optional[FrameNormalizer] = None,
                 description: Optional[str] = None):
        self.backend = backend
        self.normalizer = normalizer or FrameNormalizer()
        self.description = description or backend.description
        self.last: Optional[NormalizedFrame] = None
        self.last_raw: Optional[RawFrame] = None
        self._size: Tuple[int, int] = tuple(self.normalizer.size) if self.normalizer.size else (0, 0)
        self._lock = threading.Lock()

    def grab(self) -> NormalizedFrame:
        """The newest frame, flattened, with its quality and the gate's verdict (never raises
        for a bad frame: see `.usable`)."""
        with self._lock:
            t0 = time.perf_counter()
            raw = self.backend.read()
            t1 = time.perf_counter()
            out = self.normalizer.normalize(raw.image, raw.timestamp)
            out.timings["capture"] = t1 - t0
            self.last_raw, self.last = raw, out
            h, w = out.image.shape[:2]
            self._size = (w, h)
            return out

    def _usable(self) -> np.ndarray:
        fr = self.grab()
        if not fr.usable:
            raise CameraFrameUnusable(fr.reasons)
        return fr.image

    def full_image(self) -> np.ndarray:
        return self._usable()

    @property
    def size(self) -> Tuple[int, int]:
        return self._size

    def region_image(self, rect: Rect) -> np.ndarray:
        img = self._usable()
        h, w = img.shape[:2]
        clamped = clamp_rect(rect, w, h)
        if clamped is None:
            raise CaptureError("The selected region is too small.")
        x, y, cw, ch = clamped
        return np.ascontiguousarray(img[y:y + ch, x:x + cw])

    def close(self) -> None:
        self.backend.close()


def open_camera_source(backend: str, device: int = 0, path: str = "", calibration: Optional[dict] = None,
                       normalize_exposure: bool = True) -> CameraSource:
    """The source `Settings.capture_backend` asks for: "camera" (a UVC device) or "file" (saved
    camera images or a video). `calibration` is `Calibration.to_json()`, if one was saved."""
    from .normalize import Calibration

    cal = Calibration.from_json(calibration) if calibration else None
    norm = FrameNormalizer(cal, normalize_exposure=normalize_exposure)
    if backend == "camera":
        return CameraSource(UvcBackend(device), norm)
    if backend == "file":
        if not path:
            raise CameraUnavailable("No recording chosen: set the camera recording in Settings.")
        return CameraSource(FileBackend(path, loop=True), norm)
    raise ValueError(f"Not a camera backend: {backend}")
