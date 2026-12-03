"""Camera frames to flat screen pictures: geometry and photometry only (docs/research/CAPTURE_REQUIREMENTS.md).

A phone or an HDMI/UVC capture device sees the screen, not the table: the frame has the screen
somewhere in it, maybe tilted, maybe darker or bluer than the screen really is. The
`FrameNormalizer` turns each frame back into a flat picture of the screen at the screen's own
pixel size, which is what the reader gets from a screenshot:

- the screen's four corners, found in the frame (`find_screen_quad`) or saved once
  (`Calibration`);
- a homography warp of that quad to the screen's size;
- optionally, the camera's tone curve undone by a per-channel table measured on the calibration
  chart (`calibration_chart`), shown full screen once.

With every frame goes a `FrameQuality` (sharpness, glare share, exposure, the corner fit's
residual, the frame's age), and the `QualityGate` decides whether the frame is good enough to be
read at all. A frame it rejects never reaches the reader: "the picture was bad" stays apart from
"the reader was wrong".

Nothing here reads text or cards, and nothing here knows about poker: that is
`app/recognition` and `app/vision`, which never import this module (a test checks the
directions, app/tests/test_camera.py).

Coordinates: OpenCV's, pixel centres at whole numbers. A picture W pixels wide spans -0.5 to
W - 0.5, so its outer corners are (-0.5, -0.5), (W - 0.5, -0.5), (W - 0.5, H - 0.5) and
(-0.5, H - 0.5). Corners are always in that order: top left, top right, bottom right, bottom
left (as the screen shows them).
"""
from __future__ import annotations

import time
from dataclasses import asdict, dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

import cv2
import numpy as np

Size = Tuple[int, int]  # width, height

# The calibration chart's grey levels (screen values), measured to build the tone table.
CHART_LEVELS: Tuple[int, ...] = (0, 16, 32, 48, 64, 96, 128, 160, 192, 224, 255)
CHART_BORDER = 0.08  # the white band round the chart, as a share of its smaller side


# ------------------------------------------------------------------ geometry
def outer_corners(size: Size) -> np.ndarray:
    """A picture's own outer corners, in the corner order."""
    w, h = size
    return np.array([[-0.5, -0.5], [w - 0.5, -0.5], [w - 0.5, h - 0.5], [-0.5, h - 0.5]], dtype=np.float64)


def order_corners(pts: np.ndarray) -> np.ndarray:
    """Four points in the corner order (top left, top right, bottom right, bottom left)."""
    pts = np.asarray(pts, dtype=np.float64).reshape(4, 2)
    c = pts.mean(axis=0)
    ang = np.arctan2(pts[:, 1] - c[1], pts[:, 0] - c[0])
    pts = pts[np.argsort(ang)]  # clockwise on screen (y down), starting near the left
    start = int(np.argmin(pts[:, 0] + pts[:, 1]))  # top left: smallest x + y
    return np.roll(pts, -start, axis=0)


def homography_to_frame(corners: np.ndarray, size: Size) -> np.ndarray:
    """The 3x3 matrix taking a point of the flat picture (`size`) to the frame."""
    return cv2.getPerspectiveTransform(outer_corners(size).astype(np.float32),
                                       np.asarray(corners, dtype=np.float32).reshape(4, 2))


def is_full_frame(corners: np.ndarray, frame_size: Size, tol: float = 1e-3) -> bool:
    return bool(np.all(np.abs(np.asarray(corners) - outer_corners(frame_size)) < tol))


def warp_to_screen(frame: np.ndarray, corners: np.ndarray, size: Size) -> np.ndarray:
    """The quad `corners` of `frame` as a flat picture of `size`. A quad that is the whole frame
    is a plain resize; a tilted one a homography warp. Shrinking is smoothed first, as a sensor
    integrates over its pixels, so fine text doesn't alias."""
    w, h = size
    fh, fw = frame.shape[:2]
    if is_full_frame(corners, (fw, fh)):
        if (fw, fh) == (w, h):
            return frame.copy()
        shrink = w < fw or h < fh
        return cv2.resize(frame, (w, h), interpolation=cv2.INTER_AREA if shrink else cv2.INTER_LINEAR)
    m = homography_to_frame(corners, size)
    src = frame
    # how many frame pixels per output pixel, along the quad's sides
    c = np.asarray(corners, dtype=np.float64)
    sx = (np.linalg.norm(c[1] - c[0]) + np.linalg.norm(c[2] - c[3])) / (2.0 * w)
    sy = (np.linalg.norm(c[3] - c[0]) + np.linalg.norm(c[2] - c[1])) / (2.0 * h)
    s = max(sx, sy)
    if s > 1.3:
        sigma = 0.45 * s
        src = cv2.GaussianBlur(frame, (0, 0), sigmaX=sigma, sigmaY=sigma)
    return cv2.warpPerspective(src, m, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                               borderMode=cv2.BORDER_REPLICATE)


# ------------------------------------------------------------------ finding the screen
@dataclass
class QuadFit:
    corners: np.ndarray  # 4 x 2, corner order
    residual: float  # RMS distance (px) of the edge points from the four fitted lines
    contrast: float  # median step across the edges, in grey levels
    points: int  # edge points used


def _luma(img: np.ndarray) -> np.ndarray:
    if img.ndim == 2:
        return img.astype(np.float32)
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)


def _to_light(gray: np.ndarray, gamma: float = 2.2) -> np.ndarray:
    """Grey levels back to light (0 to 255), assuming the usual gamma: a blurred edge is
    symmetric in light, not in gamma-encoded levels, so its halfway point is found there."""
    return (255.0 * (np.clip(gray, 0, 255) / 255.0) ** gamma).astype(np.float32)


def _rough_quad(gray: np.ndarray, min_area: float) -> Optional[np.ndarray]:
    """The largest bright four-sided shape that doesn't run off the frame, over a few brightness
    thresholds (Otsu's, and fractions of the brightest level): a grey wall behind the monitor
    can pass one threshold, the lit screen passes the higher ones."""
    g = cv2.GaussianBlur(gray, (0, 0), 2.0).astype(np.uint8)
    h, w = g.shape
    area_min = min_area * h * w
    top = float(np.percentile(g, 99.5))
    otsu, _ = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    best, best_area = None, 0.0
    for level in sorted({float(otsu), 0.5 * top, 0.65 * top, 0.8 * top}):
        bw = (g > level).astype(np.uint8) * 255
        bw = cv2.morphologyEx(bw, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        contours, _ = cv2.findContours(bw, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for cnt in sorted(contours, key=cv2.contourArea, reverse=True)[:5]:
            area = cv2.contourArea(cnt)
            if area < max(area_min, best_area):
                break
            x, y, cw, ch = cv2.boundingRect(cnt)
            if x <= 1 or y <= 1 or x + cw >= w - 1 or y + ch >= h - 1:
                continue  # runs off the frame: not the whole screen
            hull = cv2.convexHull(cnt)
            peri = cv2.arcLength(hull, True)
            for eps in (0.01, 0.02, 0.03, 0.05, 0.08):
                approx = cv2.approxPolyDP(hull, eps * peri, True)
                if len(approx) == 4 and cv2.isContourConvex(approx):
                    best, best_area = order_corners(approx.reshape(4, 2).astype(np.float64)), area
                    break
            if best is not None and best_area == area:
                break
    return best


def _bilinear(gray: np.ndarray, xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
    return cv2.remap(gray, xs.astype(np.float32), ys.astype(np.float32), cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_REPLICATE)


def _fit_line(pts: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Total least squares: a point on the line, its unit direction, distances of `pts`."""
    c = pts.mean(axis=0)
    _, _, vt = np.linalg.svd(pts - c)
    d = vt[0]
    n = np.array([-d[1], d[0]])
    return c, d, (pts - c) @ n


def _intersect(c1, d1, c2, d2) -> np.ndarray:
    a = np.array([d1, -d2]).T
    t = np.linalg.solve(a, c2 - c1)
    return c1 + t[0] * d1


def refine_quad(gray: np.ndarray, corners: np.ndarray, search: float = 8.0, samples: int = 48,
                min_contrast: float = 12.0) -> Optional[QuadFit]:
    """Sub-pixel corners: along each side, the edge is where the brightness across it crosses
    halfway between the screen inside and the bezel outside; a line is fitted to those points
    (one round of outlier rejection) and the corners are where the lines meet."""
    corners = np.asarray(corners, dtype=np.float64)
    centre = corners.mean(axis=0)
    lines = []
    resid: List[float] = []
    steps: List[float] = []
    offs = np.linspace(-search, search, int(4 * search) + 1)
    for k in range(4):
        p0, p1 = corners[k], corners[(k + 1) % 4]
        d = p1 - p0
        length = float(np.linalg.norm(d))
        if length < 8:
            return None
        d /= length
        n = np.array([-d[1], d[0]])
        if np.dot(centre - (p0 + p1) / 2, n) < 0:
            n = -n  # n points inside the screen
        ts = np.linspace(0.08, 0.92, samples)
        base = p0[None, :] + (ts * length)[:, None] * d[None, :]
        xs = base[:, 0:1] + offs[None, :] * n[0]
        ys = base[:, 1:2] + offs[None, :] * n[1]
        prof = _bilinear(gray, xs, ys)  # samples x offsets, outside to inside
        prof = cv2.GaussianBlur(prof, (1, 5), 0) if prof.shape[1] >= 5 else prof
        q = max(2, len(offs) // 5)
        lo = np.median(prof[:, :q], axis=1)
        hi = np.median(prof[:, -q:], axis=1)
        step = hi - lo
        pts = []
        for i in range(samples):
            if abs(step[i]) < min_contrast:
                continue
            half = (lo[i] + hi[i]) / 2.0
            row = prof[i] - half
            sgn = np.sign(row) * np.sign(step[i])
            # the crossing nearest the middle of the search band
            cross = np.where((sgn[:-1] < 0) & (sgn[1:] >= 0))[0]
            if len(cross) == 0:
                continue
            j = cross[np.argmin(np.abs(cross - len(offs) // 2))]
            a, b = row[j], row[j + 1]
            frac = a / (a - b) if a != b else 0.5
            o = offs[j] + frac * (offs[j + 1] - offs[j])
            pts.append(base[i] + o * n)
            steps.append(float(abs(step[i])))
        if len(pts) < max(6, samples // 4):
            return None
        pts = np.array(pts)
        c, dd, dist = _fit_line(pts)
        mad = np.median(np.abs(dist - np.median(dist))) + 1e-6
        keep = np.abs(dist) <= max(1.0, 3.5 * 1.4826 * mad)
        if keep.sum() >= 6:
            pts = pts[keep]
            c, dd, dist = _fit_line(pts)
        lines.append((c, dd))
        resid.extend(dist.tolist())
    out = np.array([_intersect(*lines[(k + 3) % 4], *lines[k]) for k in range(4)])
    # the line for side k runs from corner k to k + 1, so corner k is where sides k - 1 and k meet
    if not np.all(np.isfinite(out)):
        return None
    r = np.asarray(resid)
    return QuadFit(corners=out, residual=float(np.sqrt(np.mean(r ** 2))) if len(r) else 0.0,
                   contrast=float(np.median(steps)) if steps else 0.0, points=len(r))


def find_screen_quad(frame: np.ndarray, min_area: float = 0.05, search: float = 8.0) -> Optional[QuadFit]:
    """The screen in a camera frame: the largest bright four-sided shape (the lit screen against
    its darker bezel), then its corners to a fraction of a pixel. None if nothing fits.

    Meant for a frame of the calibration chart (white edges), or any frame whose screen is
    clearly brighter than its surroundings at the edges. A table with a dark background at the
    screen's edge is not: those frames use the corners saved from the chart."""
    gray = _luma(frame)
    rough = _rough_quad(gray, min_area)
    if rough is None:
        return None
    gray = _to_light(gray)
    fit = refine_quad(gray, rough, search=search, min_contrast=6.0)
    if fit is None:
        return None
    # a second pass from the refined corners, with a narrower band
    fit2 = refine_quad(gray, fit.corners, search=max(3.0, search / 2), min_contrast=6.0)
    return fit2 or fit


# ------------------------------------------------------------------ the calibration chart
def calibration_chart(size: Size) -> Tuple[np.ndarray, List[Tuple[int, Tuple[int, int, int, int]]]]:
    """The picture shown full screen once, to calibrate: a white band round the edge (for the
    corners) and a row of grey patches (for the tone table) on black. Returns the BGR picture
    and each patch as (level, (x, y, w, h)) in its pixels."""
    w, h = size
    img = np.zeros((h, w, 3), np.uint8)
    b = max(4, int(round(CHART_BORDER * min(w, h))))
    img[:, :] = 255
    img[b:h - b, b:w - b] = 0
    n = len(CHART_LEVELS)
    inner_w = w - 2 * b
    gap = max(2, inner_w // (6 * n))
    pw = (inner_w - (n + 1) * gap) // n
    ph = max(8, min(pw, (h - 2 * b) // 3))
    y = (h - ph) // 2
    patches = []
    for k, lv in enumerate(CHART_LEVELS):
        x = b + gap + k * (pw + gap)
        img[y:y + ph, x:x + pw] = lv
        patches.append((lv, (x, y, pw, ph)))
    return img, patches


def tone_table(flat_chart: np.ndarray, patches: Sequence[Tuple[int, Tuple[int, int, int, int]]]) -> np.ndarray:
    """Per channel, the table (3 x 256) taking what the camera gave for each grey patch back to
    the grey the screen showed. Monotone, flat beyond the measured ends."""
    lut = np.zeros((3, 256), np.uint8)
    levels = np.array([lv for lv, _ in patches], dtype=np.float64)
    for ch in range(3):
        meas = []
        for _, (x, y, pw, ph) in patches:
            core = flat_chart[y + ph // 4:y + ph - ph // 4, x + pw // 4:x + pw - pw // 4, ch]
            meas.append(float(np.median(core)))
        m = np.maximum.accumulate(np.array(meas))
        # equal measurements (a crushed dark end, a clipped bright end) keep their middle level
        xs, ys = [], []
        for v in np.unique(m):
            xs.append(v)
            ys.append(levels[m == v].mean())
        lut[ch] = np.clip(np.round(np.interp(np.arange(256), xs, ys)), 0, 255).astype(np.uint8)
    return lut


def apply_tone_table(img: np.ndarray, lut: np.ndarray) -> np.ndarray:
    out = np.empty_like(img)
    for ch in range(3):
        out[:, :, ch] = cv2.LUT(img[:, :, ch], lut[ch])
    return out


# The calibration file's schema. Bumped when a saved calibration can no longer be trusted by
# older or newer code (a field changes meaning, the corner convention moves). `validate` treats a
# different version as a reason to recalibrate, so a stale file is never read silently.
CALIBRATION_SCHEMA = 2
# How old a saved calibration may be before `validate` calls it stale, in days. A rig on a stand
# drifts (the mount settles, the room's light changes); past this it is re-measured. Chosen as a
# plain default on the camera_sim development seeds, where a rig is fixed for a run and age never
# matters; it is documented and frozen in the Stage E pre-registration
# (docs/research/runs/capture_bench/2026-12-03_calibration/README.md).
CALIBRATION_MAX_AGE_DAYS = 30.0
CALIBRATION_MAX_RESIDUAL = 2.0  # px; a saved fit worse than this is not trusted (criterion: QualityGate.max_residual + margin)


@dataclass
class Calibration:
    """What is learned once per rig: where the screen is in the frame, its size in pixels, and
    the camera's tone table. Saved in Settings as `to_json()`.

    Besides the geometry and tone table, a saved calibration carries metadata so a later frame can
    be checked against it (`validate`): the schema version, when it was measured (wall-clock
    seconds), the desktop/screen resolution it was measured against, and an optional rig and table
    id (the calibration store, app/capture/calibration_store.py, keys by these). None of the
    metadata changes the warp; it only decides whether the calibration still applies."""
    corners: np.ndarray  # 4 x 2 in frame pixels, corner order
    size: Size  # the screen's own size in pixels: the flat picture's size
    tone: Optional[np.ndarray] = None  # 3 x 256, or None: no exposure normalisation
    residual: float = 0.0  # the corner fit's residual when it was found (px)
    frame_size: Optional[Size] = None  # the frame it was found in
    # metadata (none of it affects the warp; it is for validate() and the store)
    schema_version: int = CALIBRATION_SCHEMA
    created_at: Optional[float] = None  # time.time() (wall clock, epoch seconds) when saved
    desktop_size: Optional[Size] = None  # the whole desktop/screen resolution it was measured against
    rig_id: Optional[str] = None  # the capture rig (camera and mount)
    table_id: Optional[str] = None  # the table/screen this calibration is for (the store's key)

    @classmethod
    def from_chart(cls, frame: np.ndarray, size: Size, tone: bool = True, rig_id: Optional[str] = None,
                   table_id: Optional[str] = None, created_at: Optional[float] = None) -> "Calibration":
        """Calibrate from a frame of `calibration_chart(size)` shown full screen."""
        fit = find_screen_quad(frame)
        if fit is None:
            raise ValueError("The calibration chart wasn't found in the frame.")
        cal = cls(corners=fit.corners, size=tuple(size), residual=fit.residual,
                  frame_size=(frame.shape[1], frame.shape[0]), desktop_size=tuple(size),
                  rig_id=rig_id, table_id=table_id,
                  created_at=time.time() if created_at is None else float(created_at))
        if tone:
            flat = warp_to_screen(frame, fit.corners, size)
            _, patches = calibration_chart(size)
            cal.tone = tone_table(flat, patches)
        return cal

    @classmethod
    def from_corners(cls, corners: Sequence[Sequence[float]], size: Size, **meta) -> "Calibration":
        return cls(corners=order_corners(np.asarray(corners, dtype=np.float64)), size=tuple(size), **meta)

    def to_json(self) -> dict:
        return {"corners": np.round(self.corners, 3).tolist(), "size": list(self.size),
                "tone": None if self.tone is None else self.tone.tolist(), "residual": round(self.residual, 4),
                "frame_size": None if self.frame_size is None else list(self.frame_size),
                "schema_version": int(self.schema_version),
                "created_at": None if self.created_at is None else float(self.created_at),
                "desktop_size": None if self.desktop_size is None else list(self.desktop_size),
                "rig_id": self.rig_id, "table_id": self.table_id}

    @classmethod
    def from_json(cls, data: dict) -> "Calibration":
        tone = data.get("tone")
        fs = data.get("frame_size")
        ds = data.get("desktop_size")
        # backward compatible: a file written before the metadata was added (no schema_version key)
        # is read as schema 1, so validate() flags it stale and asks for a recalibration.
        return cls(corners=np.asarray(data["corners"], dtype=np.float64).reshape(4, 2),
                   size=(int(data["size"][0]), int(data["size"][1])),
                   tone=None if tone is None else np.asarray(tone, dtype=np.uint8).reshape(3, 256),
                   residual=float(data.get("residual", 0.0)),
                   frame_size=None if fs is None else (int(fs[0]), int(fs[1])),
                   schema_version=int(data.get("schema_version", 1)),
                   created_at=None if data.get("created_at") is None else float(data["created_at"]),
                   desktop_size=None if ds is None else (int(ds[0]), int(ds[1])),
                   rig_id=data.get("rig_id"), table_id=data.get("table_id"))

    def validate(self, frame: Optional[np.ndarray] = None, *, max_residual: float = CALIBRATION_MAX_RESIDUAL,
                 max_age_days: Optional[float] = CALIBRATION_MAX_AGE_DAYS,
                 schema_version: int = CALIBRATION_SCHEMA, now: Optional[float] = None) -> List[str]:
        """Why this saved calibration can't be trusted for `frame` (empty: it may be used).

        Checked: the frame's size against the one the calibration was measured in; the saved
        corner fit's residual against `max_residual`; and staleness, both a schema version that
        no longer matches and an age past `max_age_days` (when `created_at` is known). This does
        not re-find the screen or decide the camera moved: `check_camera_moved` does that."""
        out: List[str] = []
        if frame is not None and self.frame_size is not None:
            fh, fw = frame.shape[:2]
            if (fw, fh) != tuple(self.frame_size):
                out.append(f"frame is {fw}x{fh}, the calibration was measured on "
                           f"{self.frame_size[0]}x{self.frame_size[1]}")
        if self.residual > max_residual:
            out.append(f"corner fit residual {self.residual:.2f} px is over the {max_residual:.2f} px tolerance")
        if int(self.schema_version) != int(schema_version):
            out.append(f"calibration schema {self.schema_version}, this build expects {schema_version} "
                       "(recalibrate)")
        if max_age_days is not None and self.created_at is not None:
            age_days = max(0.0, ((time.time() if now is None else now) - self.created_at) / 86400.0)
            if age_days > max_age_days:
                out.append(f"calibration is {age_days:.1f} days old (over {max_age_days:.0f}); recalibrate")
        return out

    def save(self, path=None):
        """Write the calibration to `path` (default: camera_calibration_path()). The one place
        that persists a calibration; the app only loaded one before. Returns the path written."""
        import json as _json
        from pathlib import Path as _Path

        if path is None:
            from app.config.settings import camera_calibration_path
            path = camera_calibration_path()
        path = _Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(_json.dumps(self.to_json()), encoding="utf-8")
        return path

    @classmethod
    def load(cls, path=None) -> Optional["Calibration"]:
        """Read a saved calibration, or None if there is none (or it can't be parsed)."""
        import json as _json
        from pathlib import Path as _Path

        if path is None:
            from app.config.settings import camera_calibration_path
            path = camera_calibration_path()
        try:
            data = _json.loads(_Path(path).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        return cls.from_json(data) if isinstance(data, dict) else None


# ------------------------------------------------------------------ did the camera move?
# The largest a screen corner may shift, in frame pixels, before the saved calibration is called
# stale and a recalibration is asked for. Chosen on the camera_sim development seeds (a steady rig
# re-fits its own corners to well under a pixel; a nudge of a degree or a few millimetres moves a
# corner by tens of pixels), with a margin over the fit's own noise; documented and frozen in the
# Stage E pre-registration (docs/research/runs/capture_bench/2026-12-03_calibration/README.md).
CAMERA_MOVED_TOLERANCE = 6.0


@dataclass
class MoveCheck:
    """Whether a live frame's screen still sits where the calibration says."""
    moved: bool
    displacement: Optional[float]  # the largest corner shift (px), or None if the screen wasn't found
    reason: Optional[str]  # why (moved, or screen not found); None when the camera is steady
    corners: Optional[np.ndarray] = None  # the corners re-fitted in this frame, if found


def check_camera_moved(frame: np.ndarray, calibration: Calibration, tol: float = CAMERA_MOVED_TOLERANCE,
                       search: float = 8.0) -> MoveCheck:
    """Re-find the screen in a live/incoming frame and compare it to the saved corners: if the
    largest corner displacement is over `tol`, the camera moved and must be recalibrated.

    A helper, not wired to any live capture (CAPTURE_REQUIREMENTS.md, Stage B): the app may call
    it on an occasional frame, but the normal read path (FrameNormalizer) is untouched. The screen
    is found the same way the calibration chart is (`find_screen_quad`), so it needs a frame whose
    lit screen stands out from its bezel; on a frame where it can't be found, the check says so
    rather than guessing the camera moved."""
    fit = find_screen_quad(frame, search=search)
    if fit is None:
        return MoveCheck(False, None, "the screen wasn't found in this frame, so a move can't be judged "
                         "(show the calibration chart to recheck)")
    disp = float(np.linalg.norm(np.asarray(fit.corners) - np.asarray(calibration.corners), axis=1).max())
    if disp > tol:
        return MoveCheck(True, disp, f"camera moved, recalibrate (a screen corner shifted {disp:.1f} px, "
                         f"over the {tol:.1f} px tolerance)", fit.corners)
    return MoveCheck(False, disp, None, fit.corners)


# ------------------------------------------------------------------ quality
@dataclass
class FrameQuality:
    sharpness: float  # variance of the Laplacian of the flat picture (lightly smoothed first)
    blur: float  # the blur's width in screen pixels, from the Laplacian at two scales
    glare: float  # share of the flat picture where stray light lifts even the darkest pixels
    exposure: float  # mean brightness of the screen as the camera gave it, 0 to 1
    residual: float  # the corner fit's residual (px)
    age: float  # seconds from capture to now

    def to_json(self) -> dict:
        return {k: round(float(v), 5) for k, v in asdict(self).items()}


SHARP_SIGMA = 0.7  # the light smoothing before the Laplacian
GLARE_LIGHT = 0.2  # the light (0 to 1, screen white 1) the darkest pixel nearby must exceed for glare


def sharpness_of(gray: np.ndarray) -> float:
    g = cv2.GaussianBlur(gray.astype(np.float32), (0, 0), SHARP_SIGMA)
    return float(cv2.Laplacian(g, cv2.CV_32F, ksize=3).var())


EDGE_REACH = 24  # how far (px) along an edge's gradient its rise is followed
EDGES_PER_GROUP = 400


def _edge_points(g: np.ndarray, noise: float):
    """Edge centres (local maxima of the gradient across the edge), their gradient direction,
    and an orientation group 0 to 3 (horizontal, two diagonals, vertical normals)."""
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3) / 8.0
    gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3) / 8.0
    mag = cv2.magnitude(gx, gy)
    h, w = g.shape
    m = EDGE_REACH + 2
    cand = mag[m:h - m, m:w - m] > max(1.0, 4.0 * noise)
    ys, xs = np.nonzero(cand)
    ys, xs = ys + m, xs + m
    ex, ey, em = gx[ys, xs], gy[ys, xs], mag[ys, xs]
    ang = (np.degrees(np.arctan2(ey, ex)) + 180.0) % 180.0
    group = (((ang + 22.5) // 45.0) % 4).astype(np.int8)  # 0: normal along x, 2: along y
    step = np.array([(0, 1), (1, 1), (1, 0), (1, -1)])  # (dy, dx) across the edge, per group
    dy, dx = step[group, 0], step[group, 1]
    keep = (em >= mag[ys + dy, xs + dx]) & (em >= mag[ys - dy, xs - dx])
    return xs[keep], ys[keep], ex[keep], ey[keep], em[keep], group[keep]


def _rise_widths(g: np.ndarray, xs, ys, nx, ny, tol: float) -> np.ndarray:
    """For each edge, the distance over which the brightness rises from 10% to 90% of the
    edge's own step, followed along the gradient while it keeps rising (or falling)."""
    t = np.arange(-EDGE_REACH, EDGE_REACH + 1, dtype=np.float32)
    px = (xs[:, None] + t[None, :] * nx[:, None]).astype(np.float32)
    py = (ys[:, None] + t[None, :] * ny[:, None]).astype(np.float32)
    prof = cv2.remap(g, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    c = EDGE_REACH
    right = prof[:, c:]
    left = prof[:, :c + 1][:, ::-1]
    rmax = np.maximum.accumulate(right, axis=1)
    lmin = np.minimum.accumulate(left, axis=1)
    rstop = np.argmax(right < rmax - tol, axis=1)
    rstop[~(right < rmax - tol).any(axis=1)] = right.shape[1]
    lstop = np.argmax(left > lmin + tol, axis=1)
    lstop[~(left > lmin + tol).any(axis=1)] = left.shape[1]
    idx = np.arange(len(xs))
    hi = rmax[idx, np.maximum(rstop - 1, 0)]
    lo = lmin[idx, np.maximum(lstop - 1, 0)]
    step = np.maximum(hi - lo, 1e-6)
    # the rising stretch round the centre, in the whole profile's indexes: [first, last]
    first = c - (lstop - 1)
    last = c + (rstop - 1)
    cols = np.arange(prof.shape[1])[None, :]
    inside = (cols >= first[:, None]) & (cols <= last[:, None])
    f = (prof - lo[:, None]) / step[:, None]
    out = np.full(len(xs), np.nan, np.float32)
    rising = (hi - lo) > 4 * tol
    crossings = []
    for level in (0.1, 0.9):
        above = inside & (f >= level)
        has = above.any(axis=1)
        i = np.argmax(above, axis=1)
        prev = np.maximum(i - 1, 0)
        a, b = f[idx, prev], f[idx, i]
        frac = np.where((i > first) & (b != a), (level - a) / np.where(b != a, b - a, 1.0), 1.0)
        crossings.append((prev + frac * (i - prev)).astype(np.float32))
        rising &= has
    out[rising] = (crossings[1] - crossings[0])[rising]
    return out


def blur_of(gray: np.ndarray) -> float:
    """The blur's width, as the Gaussian sigma (screen pixels) whose edges rise as slowly. Each
    edge's rise from 10% to 90% of its own step is measured across it (2.56 sigma for a Gaussian
    blur, 0.8 of the length for a smear); edges are grouped by direction, and the group whose
    median rise is slowest is kept, so a smear in one direction counts in full and how much is on
    the table doesn't. Noise is estimated from the flat areas and edges below it are left out."""
    g = cv2.GaussianBlur(gray.astype(np.float32), (0, 0), 0.5)
    lap = cv2.Laplacian(gray.astype(np.float32), cv2.CV_32F, ksize=1)
    noise = 1.4826 * float(np.median(np.abs(lap))) / np.sqrt(20.0)
    xs, ys, gx, gy, mag, group = _edge_points(g, noise)
    if len(xs) < 20:
        return float("inf")
    worst = 0.0
    found = 0
    for gi in range(4):
        sel = np.nonzero(group == gi)[0]
        if len(sel) < 20:
            continue
        sel = sel[np.argsort(-mag[sel])[:EDGES_PER_GROUP]]
        n = np.maximum(mag[sel], 1e-6)
        w = _rise_widths(g, xs[sel].astype(np.float32), ys[sel].astype(np.float32), gx[sel] / n, gy[sel] / n,
                         tol=max(1.5, 2.0 * noise))
        w = w[np.isfinite(w)]
        if len(w) < 10:
            continue
        found += 1
        worst = max(worst, float(np.median(w)) / 2.56)
    return worst if found else float("inf")


def glare_of(gray: np.ndarray, light: float = GLARE_LIGHT) -> float:
    """Share of pixels where even the darkest pixel in a neighbourhood bigger than any card is
    lit above `light`: a lamp's reflection lifts a whole area, dark felt and text included; a
    card or a white label doesn't fill such an area."""
    h, w = gray.shape[:2]
    small = 4 if min(w, h) >= 400 else 1
    g = gray if small == 1 else cv2.resize(gray, (w // small, h // small), interpolation=cv2.INTER_AREA)
    k = max(3, int(round(0.11 * min(w, h) / small)) | 1)
    eroded = cv2.erode(g, np.ones((k, k), np.uint8))
    level = 255.0 * light ** (1 / 2.2)
    return float(np.mean(eroded >= level))


def measure(raw_flat: np.ndarray, flat: np.ndarray, residual: float, timestamp: Optional[float]) -> FrameQuality:
    gray = cv2.cvtColor(flat, cv2.COLOR_BGR2GRAY) if flat.ndim == 3 else flat
    raw_gray = cv2.cvtColor(raw_flat, cv2.COLOR_BGR2GRAY) if raw_flat.ndim == 3 else raw_flat
    age = 0.0 if timestamp is None else max(0.0, time.monotonic() - timestamp)
    return FrameQuality(sharpness=sharpness_of(gray), blur=blur_of(gray), glare=glare_of(gray),
                        exposure=float(raw_gray.mean()) / 255.0, residual=float(residual), age=age)


@dataclass
class QualityGate:
    """The thresholds a frame must meet to be read. The defaults were set on Stage 1's
    synthetic fixtures (docs/research/runs/capture_bench/2026-12-03_synthetic_stage1/); the paired
    benchmark freezes them in its pre-registration before measuring
    (docs/research/CAPTURE_REQUIREMENTS.md)."""
    max_blur: float = 3.0
    max_glare: float = 0.02
    min_exposure: float = 0.03
    max_exposure: float = 0.85
    max_residual: float = 1.5
    max_age: float = 1.0

    def check(self, q: FrameQuality) -> List[str]:
        """The reasons the frame is unusable; empty when it may be read."""
        out = []
        if not q.blur <= self.max_blur:
            out.append("blurred")
        if q.glare > self.max_glare:
            out.append("glare")
        if q.exposure < self.min_exposure:
            out.append("too dark")
        if q.exposure > self.max_exposure:
            out.append("too bright")
        if q.residual > self.max_residual:
            out.append("screen corners don't fit")
        if q.age > self.max_age:
            out.append("frame too old")
        return out

    def to_json(self) -> dict:
        return asdict(self)


@dataclass
class NormalizedFrame:
    image: np.ndarray  # the flat screen picture, BGR uint8, at the screen's size
    quality: FrameQuality
    reasons: List[str] = field(default_factory=list)  # why the gate rejected it (empty: usable)
    corners: Optional[np.ndarray] = None
    timings: Dict[str, float] = field(default_factory=dict)

    @property
    def usable(self) -> bool:
        return not self.reasons


class FrameNormalizer:
    """Frame in, flat screen picture out (with its quality and the gate's verdict).

    - With a `Calibration`: its corners, size and tone table.
    - Without one and `find_quad`: the screen is looked for in each frame; if it isn't found,
      the whole frame is used.
    - Otherwise the whole frame is the screen (an HDMI/UVC capture), scaled to `size` if given.
    """

    def __init__(self, calibration: Optional[Calibration] = None, size: Optional[Size] = None,
                 find_quad: bool = False, normalize_exposure: bool = True,
                 gate: Optional[QualityGate] = None):
        self.calibration = calibration
        self.size = tuple(size) if size else (calibration.size if calibration else None)
        self.find_quad = find_quad
        self.normalize_exposure = normalize_exposure
        self.gate = gate if gate is not None else QualityGate()

    def corners_for(self, frame: np.ndarray) -> Tuple[np.ndarray, float]:
        fh, fw = frame.shape[:2]
        if self.calibration is not None:
            return self.calibration.corners, self.calibration.residual
        if self.find_quad:
            fit = find_screen_quad(frame)
            if fit is not None:
                return fit.corners, fit.residual
        return outer_corners((fw, fh)), 0.0

    def normalize(self, frame: np.ndarray, timestamp: Optional[float] = None) -> NormalizedFrame:
        if frame is None or frame.ndim != 3 or frame.shape[2] < 3:
            raise ValueError("Not a colour frame.")
        frame = np.ascontiguousarray(frame[:, :, :3])
        t0 = time.perf_counter()
        corners, residual = self.corners_for(frame)
        fh, fw = frame.shape[:2]
        size = self.size or (fw, fh)
        raw = warp_to_screen(frame, corners, size)
        t1 = time.perf_counter()
        flat = raw
        if self.normalize_exposure and self.calibration is not None and self.calibration.tone is not None:
            flat = apply_tone_table(raw, self.calibration.tone)
        t2 = time.perf_counter()
        q = measure(raw, flat, residual, timestamp)
        t3 = time.perf_counter()
        return NormalizedFrame(image=flat, quality=q, reasons=self.gate.check(q), corners=corners,
                               timings={"warp": t1 - t0, "tone": t2 - t1, "quality": t3 - t2})
