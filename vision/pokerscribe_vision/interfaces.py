"""The interface a recognition backend implements.

The engine (engine.py) owns everything common: input checks, the confidence policy,
validation, timestamps, ids, timing and error capture. A backend only turns an image into raw
detections. Any object with these attributes works (structural typing); nothing needs to
inherit from Backend.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Protocol, runtime_checkable

import numpy as np

from .config import VisionConfig
from .schema import Detection


@dataclass
class BackendOutput:
    detections: List[Detection] = field(default_factory=list)
    timings: Dict[str, float] = field(default_factory=dict)  # stage -> seconds
    warnings: List[str] = field(default_factory=list)
    debug: Dict[str, Any] = field(default_factory=dict)
    native: Any = None  # the backend's own result object, handed through untouched


@runtime_checkable
class Backend(Protocol):
    name: str
    version: str

    def detect(self, image: np.ndarray, config: VisionConfig) -> BackendOutput:
        """Raw detections for a BGR uint8 image of shape (H, W, 3). Values carry the backend's
        own confidence; the engine applies the threshold. May raise: the engine records the
        error and returns a frame without detections."""
        ...
