"""Interface profiles: what is different about one poker client's tables, as data, so a new
client is supported by writing (or calibrating) a profile, not by changing the reader.

A profile wraps any backend. Before the backend reads, it crops the picture to the table and
resizes it so text is the size the reader works best at; after, it maps every box back to the
original picture's pixels, drops what lies in the profile's ignore regions (a chat box, a
rewards bar), keeps at most `max_seats` seats, and applies the profile's confidence thresholds.
The core reader is the same for every client.

    profile = InterfaceProfile.load("vision/profiles/demo-avatars.json")
    engine = create_engine("classic", profile=profile)
    frame = engine.recognize(image)

    python -m pokerscribe_vision calibrate DIR --name my-client [--out vision/profiles/my-client.json]

`calibrate` (calibrate() below) chooses the scale and the thresholds on a folder of pictures
with truth files (pictures of that client the player may use, rule 4a), so that no value shown
is wrong on them and as much as possible is read, and records how it scored. A profile that was
never calibrated on real pictures says so (`verified` is empty): no client is claimed as
supported without a measured score.

All coordinates in a profile are fractions of the picture (0..1), so one profile serves every
window size and display scale of that client.
"""
from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple, Union

import numpy as np

from .config import VisionConfig
from .interfaces import Backend, BackendOutput
from .schema import BBox, Detection, ElementType

PROFILE_DIR = Path(__file__).resolve().parents[1] / "profiles"
# The reader was developed on tables whose text is about this tall (pixels, OCR box height); far
# smaller or larger text reads worse. "auto" scale resizes toward it.
TARGET_TEXT_PX = 24.0
SEAT_TYPES = {ElementType.SEAT, ElementType.PLAYER_NAME, ElementType.STACK, ElementType.BET,
              ElementType.SEAT_STATE, ElementType.LAST_ACTION, ElementType.POSITION}

Box = Tuple[float, float, float, float]  # x0, y0, x1, y1 as fractions


@dataclass
class InterfaceProfile:
    name: str
    platform: str = ""  # "GGPoker"; "" for our drawn tables
    family: str = ""  # software family (docs/research/PLATFORMS.md)
    description: str = ""
    crop: Optional[Box] = None  # the table inside a bigger screenshot or recording frame
    scale: Union[float, str, None] = None  # resize before reading: a factor, "auto", or None (as is)
    ignore: List[Box] = field(default_factory=list)  # regions whose detections are dropped
    max_seats: Optional[int] = None
    min_confidence: Optional[float] = None
    type_thresholds: Dict[str, float] = field(default_factory=dict)
    # set by calibrate() only: pictures, date, precision, recall, wrong values, report path
    verified: Dict[str, Any] = field(default_factory=dict)
    notes: str = ""

    def __post_init__(self):
        for b in ([self.crop] if self.crop else []) + list(self.ignore):
            if len(b) != 4 or not (0 <= b[0] < b[2] <= 1 and 0 <= b[1] < b[3] <= 1):
                raise ValueError(f"profile {self.name}: a region must be [x0, y0, x1, y1] fractions, got {b}")
        if isinstance(self.scale, str) and self.scale != "auto":
            raise ValueError(f"profile {self.name}: scale is a number, 'auto' or null, got {self.scale!r}")
        if isinstance(self.scale, (int, float)) and not 0.2 <= float(self.scale) <= 5:
            raise ValueError(f"profile {self.name}: scale {self.scale} out of 0.2..5")

    # ---- files
    def to_dict(self) -> dict:
        return asdict(self)

    @staticmethod
    def from_dict(d: dict) -> "InterfaceProfile":
        known = {f.name for f in fields(InterfaceProfile)}
        unknown = set(d) - known
        if unknown:
            raise ValueError(f"unknown profile keys: {sorted(unknown)}")
        d = dict(d)
        if d.get("crop") is not None:
            d["crop"] = tuple(d["crop"])
        d["ignore"] = [tuple(b) for b in d.get("ignore", [])]
        return InterfaceProfile(**d)

    @staticmethod
    def load(path: Union[str, Path]) -> "InterfaceProfile":
        p = Path(path)
        if not p.exists() and not p.suffix:
            p = PROFILE_DIR / f"{path}.json"
        return InterfaceProfile.from_dict(json.loads(p.read_text()))

    def save(self, path: Union[str, Path]) -> Path:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(self.to_dict(), indent=2) + "\n")
        return p

    def config(self, base: Optional[VisionConfig] = None) -> VisionConfig:
        """`base` with this profile's thresholds."""
        cfg = VisionConfig.from_dict(json.loads(json.dumps((base or VisionConfig()).to_dict())))
        if self.min_confidence is not None:
            cfg.min_confidence = float(self.min_confidence)
        cfg.type_thresholds.update({k: float(v) for k, v in self.type_thresholds.items()})
        return cfg


def list_profiles(folder: Union[str, Path] = PROFILE_DIR) -> List[InterfaceProfile]:
    return [InterfaceProfile.load(p) for p in sorted(Path(folder).glob("*.json"))]


# ---------------------------------------------------------------------------- the wrapper
def text_height(detections: Iterable[Detection]) -> Optional[float]:
    """Median height of the OCR lines, in pixels: how big the client draws its text."""
    hs = sorted(d.bbox.h for d in detections if d.type == ElementType.TEXT and d.bbox is not None and d.bbox.h > 2)
    return float(hs[len(hs) // 2]) if len(hs) >= 3 else None


class ProfiledBackend:
    """Any backend, with an interface profile applied around it."""

    def __init__(self, inner: Backend, profile: InterfaceProfile):
        self.inner = inner
        self.profile = profile
        self.name = inner.name
        self.version = f"{inner.version}+{profile.name}"

    def detect(self, image: np.ndarray, config: VisionConfig) -> BackendOutput:
        import cv2

        p = self.profile
        H, W = image.shape[:2]
        ox = oy = 0
        if p.crop:
            x0, y0, x1, y1 = p.crop
            ox, oy = int(round(x0 * W)), int(round(y0 * H))
            image = image[oy:int(round(y1 * H)), ox:int(round(x1 * W))]
        t0 = time.perf_counter()
        warnings: List[str] = []
        f = float(p.scale) if isinstance(p.scale, (int, float)) else 1.0
        need_text = config.include_text
        if p.scale == "auto":
            config.include_text = True
        out = self.inner.detect(_resize(image, f) if f != 1.0 else image, config)
        if p.scale == "auto":
            th = text_height(out.detections)
            if th is not None and not 0.75 * TARGET_TEXT_PX <= th <= 1.35 * TARGET_TEXT_PX:
                f = max(0.4, min(3.0, TARGET_TEXT_PX / th))
                out2 = self.inner.detect(_resize(image, f), config)
                warnings.append(f"text {th:.0f} px high: read again at {f:.2f}x")
                out2.timings["first_pass"] = sum(v for k, v in out.timings.items() if k != "total")
                out = out2
        config.include_text = need_text
        dets: List[Detection] = []
        for d in out.detections:
            if d.bbox is not None:
                b = d.bbox
                d.bbox = BBox(b.x / f + ox, b.y / f + oy, b.w / f, b.h / f)
            if not need_text and d.type == ElementType.TEXT:
                continue
            if d.bbox is not None and _inside_any(d.bbox, p.ignore, W, H):
                continue
            dets.append(d)
        if p.max_seats is not None:
            seats = sorted({d.seat for d in dets if d.seat is not None})
            if len(seats) > p.max_seats:
                warnings.append(f"{len(seats)} seats read, the profile allows {p.max_seats}: extra seats dropped")
                keep = set(seats[: p.max_seats])
                dets = [d for d in dets if d.seat is None or d.seat in keep]
        out.detections = dets
        out.warnings = list(out.warnings) + warnings
        out.timings["profile"] = time.perf_counter() - t0 - sum(v for k, v in out.timings.items()
                                                                 if k not in ("total", "profile"))
        out.timings["profile"] = max(0.0, out.timings["profile"])
        out.debug = dict(out.debug or {}, profile=p.name, profile_scale=f)
        return out


def _resize(image: np.ndarray, f: float) -> np.ndarray:
    import cv2

    h, w = image.shape[:2]
    interp = cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC
    return cv2.resize(image, (max(16, int(round(w * f))), max(16, int(round(h * f)))), interpolation=interp)


def _inside_any(b: BBox, regions: Sequence[Box], W: int, H: int) -> bool:
    cx, cy = (b.x + b.w / 2) / W, (b.y + b.h / 2) / H
    return any(x0 <= cx <= x1 and y0 <= cy <= y1 for x0, y0, x1, y1 in regions)


# ---------------------------------------------------------------------------- calibration
SCALES = (None, "auto", 0.75, 1.25, 1.5, 2.0)
THRESHOLDS = (0.5, 0.6, 0.7, 0.8, 0.9)


def load_folder(folder: Union[str, Path]) -> List[Tuple[str, np.ndarray, dict]]:
    """Pictures with a truth file beside them: x.png and x.truth.json (or x.json)."""
    import cv2

    items = []
    for p in sorted(Path(folder).iterdir()):
        if p.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp", ".bmp"):
            continue
        for t in (p.with_suffix(".truth.json"), p.with_suffix(".json")):
            if t.exists():
                img = cv2.imread(str(p), cv2.IMREAD_COLOR)
                if img is not None:
                    items.append((p.name, img, json.loads(t.read_text())))
                break
    return items


def calibrate(items: Sequence[Tuple[str, np.ndarray, dict]], name: str, backend: str = "classic",
              base: Optional[InterfaceProfile] = None, scales: Sequence = SCALES,
              thresholds: Sequence[float] = THRESHOLDS, log=print) -> Tuple[InterfaceProfile, dict]:
    """Pick the profile's scale, then per-category thresholds, on pictures with truth.

    Rule: fewest wrong values first (incorrect + false positives), then the most read right. A
    threshold is raised for a category only when that removes wrong values on these pictures.
    Returns the profile (with `verified` filled in) and the scores of every candidate tried.
    """
    from . import create_engine
    from .evaluation import Score, score_frame

    if not items:
        raise ValueError("calibrate needs at least one picture with a truth file")
    base = base or InterfaceProfile(name=name)
    tried: Dict[str, dict] = {}
    best = None
    frames_by_scale = {}
    for sc in scales:
        prof = InterfaceProfile.from_dict(dict(base.to_dict(), name=name, scale=sc, verified={}))
        cfg = prof.config(VisionConfig(min_confidence=0.0, type_thresholds={"text": 0.0}, include_text=True))
        eng = create_engine(backend, cfg, profile=prof)
        frames = [(eng.recognize(img, frame_id=n), truth) for n, img, truth in items]
        frames_by_scale[str(sc)] = frames
        total = Score(frames=0)
        for fr, tr in frames:
            total.add(score_frame(fr, tr))
        o = total.overall()
        key = (o.incorrect + o.false_positive, -o.correct)
        tried[f"scale={sc}"] = {"correct": o.correct, "wrong": o.incorrect + o.false_positive, "missed": o.missed}
        log(f"  scale {sc}: correct {o.correct}, wrong {o.incorrect + o.false_positive}, missed {o.missed}")
        if best is None or key < best[0]:
            best = (key, sc)
    scale = best[1]
    frames = frames_by_scale[str(scale)]
    # thresholds: per category, the lowest that leaves no wrong value (or the fewest)
    type_thr: Dict[str, float] = {}
    cat_type = {"seat": "seat", "player_name": "player_name", "stack": "stack", "bet": "bet",
                "seat_state": "seat_state", "hero_card": "hero_card", "board_card": "board_card",
                "shown_card": "shown_card", "pot": "pot", "blinds": "blinds", "dealer_button": "dealer_button",
                "acting_seat": "acting_seat", "hero_to_act": "hero_to_act", "action_button": "action_button",
                "hand_id": "hand_id", "position": "position", "betting_round": "betting_round"}
    for cat, etype in cat_type.items():
        choice = None
        for thr in thresholds:
            sc_ = _rescore(frames, {etype: thr})
            c = sc_.categories.get(cat)
            if c is None or c.total == 0:
                break
            key = (c.incorrect + c.false_positive, -c.correct)
            if choice is None or key < choice[0]:
                choice = (key, thr)
        if choice is not None:
            type_thr[etype] = choice[1]
    final = _rescore(frames, type_thr)
    o = final.overall()
    prof = InterfaceProfile.from_dict(dict(base.to_dict(), name=name, scale=scale,
                                           type_thresholds={**base.type_thresholds, **type_thr}))
    prof.verified = {"pictures": len(items), "date": time.strftime("%Y-%m-%d"), "backend": backend,
                     "correct": o.correct, "incorrect": o.incorrect, "missed": o.missed,
                     "false_positive": o.false_positive,
                     "precision": None if o.precision is None else round(o.precision, 4),
                     "recall": None if o.recall is None else round(o.recall, 4),
                     "note": "measured on the calibration pictures themselves: judge on other pictures"}
    return prof, {"tried": tried, "score": final}


def _rescore(frames, type_thr: Dict[str, float]):
    """Score frames read with no threshold as if these thresholds had applied."""
    from .evaluation import Score, score_frame

    total = Score(frames=0)
    for fr, tr in frames:
        total.add(score_frame(apply_thresholds(fr, type_thr), tr))
    return total


def apply_thresholds(frame, type_thr: Dict[str, float], default: float = 0.0):
    """A copy of the frame with values under the thresholds made unknown (as the engine does)."""
    import copy

    from .schema import Status

    f = copy.deepcopy(frame)
    for d in f.detections:
        thr = type_thr.get(d.type.value, default)
        if d.value is not None and d.status.value == "valid" and d.confidence < thr:
            d.guess, d.value, d.status = d.value, None, Status.LOW_CONFIDENCE
    return f
