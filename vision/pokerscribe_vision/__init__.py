"""pokerscribe_vision: reads a poker table picture into typed, located, scored detections.

    from pokerscribe_vision import create_engine
    engine = create_engine("classic")               # or create_engine(backend=my_backend)
    frame = engine.recognize(bgr_image)             # never raises for a bad image
    frame.value("pot"), frame.values("board_card"), frame.to_dict()

Public API (stable within a major version): VisionEngine, create_engine, VisionConfig,
Backend, BackendOutput, FrameResult, Detection, BBox, Check, ElementType, Status,
score_frame, score_frames, __version__, SCHEMA_VERSION, SCHEMA_PATH. Everything else is
internal. The package reads only the images it is handed: it captures no screen and sends
no input anywhere.
"""
from __future__ import annotations

from pathlib import Path
from typing import Optional, Union

from .config import VisionConfig
from .engine import VisionEngine
from .evaluation import Score, score_frame, score_frames
from .interfaces import Backend, BackendOutput
from .schema import BBox, Check, Detection, ElementType, FrameResult, Status
from .version import SCHEMA_VERSION, __version__

SCHEMA_PATH = Path(__file__).parent / "schemas" / "frame.schema.json"


def create_engine(backend: Union[str, Backend] = "classic", config: Optional[VisionConfig] = None,
                  profile=None, **backend_kwargs) -> VisionEngine:
    """An engine on a backend given by name ("classic", "mock", or one registered with
    pokerscribe_vision.backends.register) or as an object. `profile`: an InterfaceProfile, or
    the name or path of one (profiles.py), applied around the backend."""
    if isinstance(backend, str):
        from . import backends

        backend = backends.create(backend, **backend_kwargs)
    if profile is not None:
        from .profiles import InterfaceProfile, ProfiledBackend

        if not isinstance(profile, InterfaceProfile):
            profile = InterfaceProfile.load(profile)
        backend = ProfiledBackend(backend, profile)
        config = profile.config(config)
    return VisionEngine(backend, config)


__all__ = ["VisionEngine", "create_engine", "VisionConfig", "Backend", "BackendOutput", "FrameResult", "Detection",
           "BBox", "Check", "ElementType", "Status", "Score", "score_frame", "score_frames", "__version__",
           "SCHEMA_VERSION", "SCHEMA_PATH"]
