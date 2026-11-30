"""Configuration of the engine and its backends. Plain data, loadable from JSON."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path
from typing import Any, Dict, Optional, Union


@dataclass
class VisionConfig:
    # A value read with less confidence than this is not trusted: it becomes unknown (value
    # None, status low_confidence) and is kept only as `guess`. 0.70 is the app's default
    # (app/config/settings.py, confidence_threshold).
    min_confidence: float = 0.70
    # Per element type thresholds that replace min_confidence. Raw OCR lines are kept as read
    # (0.0). Names: the app never holds a name back for confidence, and the OCR's own score on
    # short words is low even when right, so 0.5.
    type_thresholds: Dict[str, float] = field(default_factory=lambda: {"text": 0.0, "player_name": 0.5})
    # Keep every OCR line as a TEXT detection (for diagnostics and text accuracy).
    include_text: bool = True
    # Keep intermediate results in FrameResult.debug (card candidates, OCR boxes, circles).
    debug: bool = False
    # Add the derived elements (betting round from the board, positions from the dealer button
    # and the seats): derive.py. They are computed from what was read, never read from the picture.
    derive: bool = True
    # Run the consistency checks (validation.py) and mark failing detections invalid.
    validate: bool = True
    # "auto", "rapidocr", "apple_vision", "tesseract", or "none" (cards and shapes only).
    ocr_engine: str = "auto"
    # Folder of card shapes a person confirmed (the app's learned_templates); None: built-in only.
    learned_cards_dir: Optional[str] = None
    # Backend-specific options, passed through untouched.
    backend_options: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if not 0.0 <= float(self.min_confidence) <= 1.0:
            raise ValueError(f"min_confidence must be within 0..1, got {self.min_confidence}")
        for k, v in self.type_thresholds.items():
            if not 0.0 <= float(v) <= 1.0:
                raise ValueError(f"threshold for {k} must be within 0..1, got {v}")
        if self.ocr_engine not in ("auto", "rapidocr", "apple_vision", "tesseract", "none"):
            raise ValueError(f"unknown ocr_engine {self.ocr_engine!r}")

    def threshold(self, element_type: str) -> float:
        return float(self.type_thresholds.get(element_type, self.min_confidence))

    def to_dict(self) -> dict:
        return asdict(self)

    @staticmethod
    def from_dict(d: dict) -> "VisionConfig":
        known = {f.name for f in fields(VisionConfig)}
        unknown = set(d) - known
        if unknown:
            raise ValueError(f"unknown config keys: {sorted(unknown)}")
        return VisionConfig(**d)

    @staticmethod
    def load(path: Union[str, Path]) -> "VisionConfig":
        return VisionConfig.from_dict(json.loads(Path(path).read_text()))

    def save(self, path: Union[str, Path]) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=2) + "\n")
