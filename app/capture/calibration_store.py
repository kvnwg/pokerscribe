"""Per-table (per-screen) calibrations, keyed by id (docs/research/CAPTURE_REQUIREMENTS.md, Stage C).

One capture rig may face several tables or screens: several simulated tables, or windows on one
monitor, each at its own place in the camera's frame and so with its own geometry. The store keeps
a `Calibration` per id, validates a frame against the right one, and persists them together.

It is backward compatible with the single-calibration file the app writes today
(`camera_calibration_path()`): a lone `Calibration.to_json()` dict loads as one entry, under its
own `table_id` or "default".

Capture only: like the rest of app/capture, nothing here imports recognition, strategy or the UI
(app/tests/test_camera.py checks the directions)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional

from .normalize import Calibration, MoveCheck, check_camera_moved

STORE_SCHEMA = "pokerscribe-calibration-store/1"
DEFAULT_ID = "default"


class CalibrationStore:
    """A map of table/screen id -> Calibration."""

    def __init__(self, calibrations: Optional[Dict[str, Calibration]] = None):
        self._by_id: Dict[str, Calibration] = dict(calibrations or {})

    def ids(self) -> List[str]:
        return list(self._by_id)

    def __len__(self) -> int:
        return len(self._by_id)

    def __contains__(self, table_id: str) -> bool:
        return table_id in self._by_id

    def get(self, table_id: str) -> Optional[Calibration]:
        return self._by_id.get(table_id)

    def add(self, cal: Calibration, table_id: Optional[str] = None) -> str:
        """Store `cal` under `table_id` (or the calibration's own `table_id`, or "default"),
        stamping that id onto it. Returns the id used."""
        tid = table_id or cal.table_id or DEFAULT_ID
        cal.table_id = tid
        self._by_id[tid] = cal
        return tid

    def remove(self, table_id: str) -> None:
        self._by_id.pop(table_id, None)

    def validate(self, table_id: str, frame=None, **kw) -> List[str]:
        """Why the calibration for `table_id` can't be trusted for `frame` (empty: it may be
        used). A missing id is itself a reason."""
        cal = self._by_id.get(table_id)
        if cal is None:
            return [f"no calibration stored for table {table_id!r}"]
        return cal.validate(frame, **kw)

    def check_moved(self, table_id: str, frame, **kw) -> MoveCheck:
        """Has the camera moved relative to the calibration stored for `table_id`?"""
        cal = self._by_id.get(table_id)
        if cal is None:
            raise KeyError(f"no calibration stored for table {table_id!r}")
        return check_camera_moved(frame, cal, **kw)

    def to_json(self) -> dict:
        return {"schema": STORE_SCHEMA,
                "calibrations": {tid: c.to_json() for tid, c in self._by_id.items()}}

    @classmethod
    def from_json(cls, data: dict) -> "CalibrationStore":
        if isinstance(data, dict) and "calibrations" in data:
            cals = {tid: Calibration.from_json(c) for tid, c in data["calibrations"].items()}
        elif isinstance(data, dict) and "corners" in data:  # a lone single-calibration file
            c = Calibration.from_json(data)
            cals = {c.table_id or DEFAULT_ID: c}
        else:
            cals = {}
        return cls(cals)

    def save(self, path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_json()), encoding="utf-8")
        return path

    @classmethod
    def load(cls, path) -> "CalibrationStore":
        """Read a store (or a lone single calibration) from `path`; an empty store if it is
        missing or unreadable."""
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return cls()
        return cls.from_json(data) if isinstance(data, dict) else cls()
