"""The engine: one call per image, a FrameResult back. Backends are injected."""
from __future__ import annotations

import itertools
import time
from typing import Any, Callable, Dict, Optional

import numpy as np

from .config import VisionConfig
from .interfaces import Backend, BackendOutput
from .schema import Detection, ElementType, FrameResult, Status
from .derive import derive
from .validation import validate


class VisionEngine:
    """Reads one image at a time.

        engine = VisionEngine(backend, VisionConfig(min_confidence=0.7))
        frame = engine.recognize(image, source={"kind": "fixture", "name": "demo_flop.png"})

    The engine never raises for a bad picture or a failing backend: the frame comes back with
    `errors` set and no detections, so a caller can always log it.
    """

    def __init__(self, backend: Backend, config: Optional[VisionConfig] = None,
                 clock: Callable[[], float] = time.time):
        if not isinstance(backend, Backend):
            raise TypeError(f"{backend!r} does not implement pokerscribe_vision.Backend (name, version, detect)")
        self.backend = backend
        self.config = config or VisionConfig()
        self.clock = clock
        self._ids = itertools.count(1)

    def recognize(self, image: Any, frame_id: Optional[str] = None,
                  source: Optional[Dict[str, Any]] = None) -> FrameResult:
        start = time.perf_counter()
        now = self.clock()
        frame = FrameResult(frame_id=frame_id or f"frame-{next(self._ids)}", timestamp=now,
                            backend=self.backend.name, backend_version=self.backend.version,
                            source=dict(source or {}))
        problem = check_image(image)
        if problem:
            frame.errors.append(problem)
            frame.timings["total"] = time.perf_counter() - start
            return frame
        frame.image_size = (int(image.shape[1]), int(image.shape[0]))
        try:
            out = self.backend.detect(image, self.config)
            if not isinstance(out, BackendOutput):
                raise TypeError(f"backend returned {type(out).__name__}, not BackendOutput")
        except Exception as exc:  # a backend failure is a result, not a crash
            frame.errors.append(f"backend {self.backend.name} failed: {type(exc).__name__}: {exc}")
            frame.timings["total"] = time.perf_counter() - start
            return frame
        frame.timings.update(out.timings)
        frame.warnings.extend(out.warnings)
        frame.native = out.native
        if self.config.debug:
            frame.debug = dict(out.debug)
        W, H = frame.image_size
        for k, d in enumerate(out.detections):
            if d.type == ElementType.TEXT and not self.config.include_text:
                continue
            d.id = d.id or f"{d.type.value}-{k}"
            d.timestamp = now
            self._apply_threshold(d)
            if d.bbox is not None:
                b = d.bbox
                if b.x + b.w <= 0 or b.y + b.h <= 0 or b.x >= W or b.y >= H:
                    d.errors.append("bbox outside the image")
            frame.detections.append(d)
        if self.config.derive:
            try:
                for k, d in enumerate(derive(frame)):
                    d.id = f"{d.type.value}-d{k}"
                    d.timestamp = now
                    self._apply_threshold(d)
                    frame.detections.append(d)
            except Exception as exc:  # derived values are a convenience: never lose the read for them
                frame.warnings.append(f"derived elements skipped: {type(exc).__name__}: {exc}")
        if self.config.validate:
            t = time.perf_counter()
            frame.checks = validate(frame)
            frame.timings["validate"] = time.perf_counter() - t
        frame.timings["total"] = time.perf_counter() - start
        return frame

    def _apply_threshold(self, d: Detection) -> None:
        if d.value is None:
            if d.status == Status.VALID:
                d.status = Status.UNREADABLE
            return
        if d.status == Status.VALID and d.confidence < self.config.threshold(d.type.value):
            d.guess = d.value
            d.value = None
            d.status = Status.LOW_CONFIDENCE


def check_image(image: Any) -> Optional[str]:
    """None when the image is something the engine reads: a BGR uint8 array (H, W, 3)."""
    if not isinstance(image, np.ndarray):
        return f"invalid image: expected a numpy array, got {type(image).__name__}"
    if image.ndim != 3 or image.shape[2] != 3:
        return f"invalid image: expected shape (H, W, 3), got {image.shape}"
    if image.dtype != np.uint8:
        return f"invalid image: expected uint8, got {image.dtype}"
    if image.shape[0] < 16 or image.shape[1] < 16:
        return f"invalid image: too small ({image.shape[1]}x{image.shape[0]})"
    return None
