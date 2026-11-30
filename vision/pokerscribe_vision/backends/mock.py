"""Stand-in backends for tests of anything that consumes the vision engine.

MockBackend returns detections it was given (or loaded from an exported frame), whatever the
image. FailingBackend always raises. Neither needs OpenCV, OCR or the app.
"""
from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Iterable, List, Optional, Union

import numpy as np

from ..config import VisionConfig
from ..interfaces import BackendOutput
from ..schema import Detection, FrameResult, Status


class MockBackend:
    name = "mock"
    version = "0.1.0"

    def __init__(self, detections: Optional[Iterable[Detection]] = None, timings: Optional[dict] = None):
        self._detections: List[Detection] = list(detections or [])
        self._timings = dict(timings or {})
        self.calls = 0

    @staticmethod
    def from_frame(frame: Union[FrameResult, dict, str, Path]) -> "MockBackend":
        """Replays an exported frame (FrameResult, its dict, or a JSON file of it)."""
        if isinstance(frame, (str, Path)):
            frame = json.loads(Path(frame).read_text())
        if isinstance(frame, dict):
            frame = FrameResult.from_dict(frame)
        dets = []
        for d in frame.detections:
            if d.source == "derived":  # the engine derives these again from what is replayed
                continue
            d = copy.deepcopy(d)
            if d.value is None and d.guess is not None:  # undo the engine's threshold
                d.value, d.guess = d.guess, None
            d.status = Status.VALID  # the engine sets it again (threshold, checks)
            d.errors = []
            dets.append(d)
        return MockBackend(dets)

    def detect(self, image: np.ndarray, config: VisionConfig) -> BackendOutput:
        self.calls += 1
        return BackendOutput(detections=copy.deepcopy(self._detections), timings=dict(self._timings))


class FailingBackend:
    name = "failing"
    version = "0.1.0"

    def __init__(self, error: Exception = RuntimeError("backend broke")):
        self.error = error

    def detect(self, image: np.ndarray, config: VisionConfig) -> BackendOutput:
        raise self.error
