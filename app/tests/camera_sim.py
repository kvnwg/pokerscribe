"""Synthetic camera fixtures: a demo-table picture as a capture device or a phone would see it
(docs/research/CAPTURE_REQUIREMENTS.md, the synthetic dataset).

    rig = CameraRig(profile("phone-nominal"), seed=7, table_size=(1280, 900))
    cal = rig.calibrate()                    # the chart shown full screen once, as in the app
    shot = rig.shoot(table_img, frame=12)    # shot.frame: what the camera gives; shot.truth...
    flat = FrameNormalizer(cal).normalize(shot.frame).image
    table = crop(flat, rig.table_rect)       # what the reader gets, the screen picture's pixels

Each fixture comes with its screen picture (the input) and the same truth, so every comparison
is paired: the same deal, read from the screen and from the camera.

The model, in the order light goes through it:

- the screen: the table full screen (letterboxed to the monitor's aspect), decoded from sRGB-like
  gamma 2.2 to light, its sub-pixel stripes (moire, where the camera's pixel grid beats against
  the screen's) and a black level lifted by the room's light;
- the rig (phone): a pinhole camera at a tilt (yaw, pitch, roll) and offset, residual lens
  distortion (k1), the monitor's bezel and the room around it, a stand that jitters a little;
- optics: defocus, depth of field (a tilted screen is sharp where the camera focused and
  softer with the depth away from there), motion blur, a lamp reflected in the screen (glare),
  vignetting;
- the sensor and its processing: exposure (with flicker), a colour cast, shot and read noise, the
  camera's own tone curve, JPEG;
- HDMI/UVC instead: the desktop scaled to the capture size, chroma subsampling (4:2:2 or 4:2:0),
  MJPEG. No optics, no noise.

The parameters are committed in app/tests/data/camera_profiles.json. Everything is seeded: the
same profile, seed and frame number give the same picture, bit for bit.
"""
from __future__ import annotations

import json
import math
import os
import random
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np

from app.capture.normalize import Calibration, calibration_chart, outer_corners

PROFILES_PATH = os.path.join(os.path.dirname(__file__), "data", "camera_profiles.json")
NAMES = ("uvc-clean", "uvc-mjpeg", "phone-nominal", "phone-hard", "bad")


@dataclass
class CameraProfile:
    name: str
    kind: str  # "uvc" or "phone"
    params: Dict[str, object]
    note: str = ""

    def __getitem__(self, key: str):
        return self.params[key]


def load_profiles(path: str = PROFILES_PATH) -> Dict[str, CameraProfile]:
    with open(path) as fh:
        data = json.load(fh)
    out = {}
    for name, spec in data["profiles"].items():
        params = dict(data["defaults"])
        params.update({k: v for k, v in spec.items() if k not in ("kind", "note")})
        out[name] = CameraProfile(name, spec["kind"], params, spec.get("note", ""))
    return out


def profile(name: str) -> CameraProfile:
    profiles = load_profiles()
    if name not in profiles:
        raise KeyError(f"No camera profile {name!r}: {', '.join(profiles)}")
    return profiles[name]


def profiles_sha256(path: str = PROFILES_PATH) -> str:
    import hashlib

    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


# ---------------------------------------------------------------- the desktop
def desktop_layout(table_size: Tuple[int, int], aspect: float, margin: float) -> Tuple[Tuple[int, int],
                                                                                       Tuple[int, int, int, int]]:
    """The monitor's pixels with the table full screen: (desktop size, table rect in it)."""
    w, h = table_size
    dw = int(math.ceil(max(w * (1 + 2 * margin), h * (1 + 2 * margin) * aspect)))
    dh = int(math.ceil(dw / aspect))
    dh = max(dh, int(math.ceil(h * (1 + 2 * margin))))
    x0, y0 = (dw - w) // 2, (dh - h) // 2
    return (dw, dh), (x0, y0, w, h)


def place_on_desktop(img: np.ndarray, desktop_size: Tuple[int, int], rect: Tuple[int, int, int, int],
                     bg: Tuple[int, int, int]) -> np.ndarray:
    dw, dh = desktop_size
    x, y, w, h = rect
    out = np.empty((dh, dw, 3), np.uint8)
    out[:, :] = bg
    out[y:y + h, x:x + w] = img[:h, :w, :3]
    return out


def crop(img: np.ndarray, rect: Tuple[int, int, int, int]) -> np.ndarray:
    x, y, w, h = rect
    return np.ascontiguousarray(img[y:y + h, x:x + w])


# ---------------------------------------------------------------- helpers
def _draw(rng: random.Random, v, signed: bool = False) -> float:
    if isinstance(v, (list, tuple)):
        x = rng.uniform(float(v[0]), float(v[1]))
    else:
        x = float(v)
    if signed and rng.random() < 0.5:
        x = -x
    return x


def _rot(yaw: float, pitch: float, roll: float) -> np.ndarray:
    a, b, c = (math.radians(t) for t in (yaw, pitch, roll))
    ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
    rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return rz @ ry @ rx


def chroma_subsample(img: np.ndarray, mode: str) -> np.ndarray:
    """4:4:4 (unchanged), 4:2:2 (colour at half the width) or 4:2:0 (half the width and height),
    as a capture device's YUV formats carry it."""
    if mode == "444":
        return img
    ycc = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
    h, w = img.shape[:2]
    fx, fy = (2, 1) if mode == "422" else (2, 2)
    for ch in (1, 2):
        small = cv2.resize(ycc[:, :, ch], ((w + fx - 1) // fx, (h + fy - 1) // fy), interpolation=cv2.INTER_AREA)
        ycc[:, :, ch] = cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR)
    return cv2.cvtColor(ycc, cv2.COLOR_YCrCb2BGR)


def jpeg(img: np.ndarray, quality: int, sampling_420: bool = True) -> np.ndarray:
    params = [cv2.IMWRITE_JPEG_QUALITY, int(quality)]
    if hasattr(cv2, "IMWRITE_JPEG_SAMPLING_FACTOR"):
        params += [cv2.IMWRITE_JPEG_SAMPLING_FACTOR,
                   cv2.IMWRITE_JPEG_SAMPLING_FACTOR_420 if sampling_420 else cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]
    ok, enc = cv2.imencode(".jpg", img, params)
    if not ok:
        raise RuntimeError("JPEG encoding failed")
    return cv2.imdecode(enc, cv2.IMREAD_COLOR)


def _motion_kernel(length: float, angle: float) -> np.ndarray:
    n = max(3, int(math.ceil(length)) | 1)
    k = np.zeros((n, n), np.float32)
    c = n // 2
    dx, dy = math.cos(angle), math.sin(angle)
    for t in np.linspace(-length / 2, length / 2, max(2, int(length * 4))):
        x, y = c + t * dx, c + t * dy
        x0, y0 = int(math.floor(x)), int(math.floor(y))
        fx, fy = x - x0, y - y0
        for (xx, yy, wgt) in ((x0, y0, (1 - fx) * (1 - fy)), (x0 + 1, y0, fx * (1 - fy)),
                              (x0, y0 + 1, (1 - fx) * fy), (x0 + 1, y0 + 1, fx * fy)):
            if 0 <= xx < n and 0 <= yy < n:
                k[yy, xx] += wgt
    return k / k.sum()


BLUR_STEP = 0.2  # the spacing (sigma, pixels) of the blur levels varying_blur blends between


def varying_blur(img: np.ndarray, sigma: np.ndarray, step: float = BLUR_STEP) -> np.ndarray:
    """A Gaussian blur whose sigma changes from pixel to pixel (`sigma`, the image's height and
    width): the image is blurred at levels `step` apart spanning the map's range, and each pixel
    blends linearly between the two levels around its own sigma. Below 0.05 a level is the image
    itself. The result is within a fraction of `step` of the exact blur, as the tests check."""
    sigma = np.asarray(sigma, np.float32)
    lo, hi = float(sigma.min()), float(sigma.max())
    n = max(1, int(math.ceil((hi - lo) / step)))
    levels = np.linspace(lo, hi, n + 1) if hi > lo else np.array([lo])
    out = np.zeros_like(img, dtype=np.float32)
    for i, s in enumerate(levels):
        b = img if s <= 0.05 else cv2.GaussianBlur(img, (0, 0), sigmaX=float(s), sigmaY=float(s))
        if len(levels) == 1:
            return b.astype(np.float32)
        gap = levels[1] - levels[0]
        w = np.clip(1.0 - np.abs(sigma - s) / gap, 0.0, 1.0)  # the hat around level i
        out += b * (w[:, :, None] if img.ndim == 3 else w)
    return out


# ---------------------------------------------------------------- the shot
@dataclass
class Shot:
    frame: np.ndarray  # what the camera or capture device gives, BGR uint8
    corners: np.ndarray  # the true outer corners of the desktop in the frame (4 x 2, corner order)
    params: Dict[str, object] = field(default_factory=dict)  # what was drawn for this frame


class CameraRig:
    """One profile, one seed: the pose, optics, exposure and lamp are fixed for the run (a rig
    on a stand); noise, flicker, jitter and motion change per frame."""

    def __init__(self, prof: CameraProfile, seed: int, table_size: Tuple[int, int]):
        self.profile = prof
        self.seed = int(seed)
        p = prof.params
        self.desktop_size, self.table_rect = desktop_layout(table_size, float(p["monitor_aspect"]),
                                                           float(p["margin"]))
        self.bg = tuple(int(c) for c in p["desktop_bg"])
        rng = random.Random(f"{prof.name}/{seed}/rig")
        self.run = self._draw_run(rng, p)
        if prof.kind == "phone":
            self._setup_phone()

    # ----------------------------------------------------------- per run
    def _draw_run(self, rng: random.Random, p: Dict[str, object]) -> Dict[str, object]:
        r: Dict[str, object] = {}
        r["yaw"] = _draw(rng, p["yaw_deg"], signed=True)
        r["pitch"] = _draw(rng, p["pitch_deg"], signed=True)
        r["roll"] = _draw(rng, p["roll_deg"], signed=True)
        r["offset"] = (_draw(rng, [-p["offset"][0], p["offset"][0]]), _draw(rng, [-p["offset"][1], p["offset"][1]]))
        r["defocus"] = _draw(rng, p["defocus"])
        r["exposure"] = _draw(rng, p["exposure"])
        cast = float(p["cast"])
        r["cast"] = tuple(1.0 + rng.uniform(-cast, cast) for _ in range(3))
        r["black"] = _draw(rng, p["black_level"])
        r["glare"] = rng.random() < float(p["glare_prob"])
        r["glare_strength"] = _draw(rng, p["glare_strength"])
        r["glare_radius"] = _draw(rng, p["glare_radius"])
        r["glare_at"] = (rng.uniform(0.15, 0.85), rng.uniform(0.15, 0.85))  # share of the desktop
        # depth of field: its own stream, so a profile without it draws everything else as before
        frng = random.Random(f"{self.profile.name}/{self.seed}/focus")
        r["dof_px"] = _draw(frng, p.get("dof_px", 0.0))
        fa = p.get("focus_at", [0.5, 0.5])
        r["focus_at"] = (_draw(frng, fa), _draw(frng, fa))  # where the camera focused, share of the desktop
        return r

    def _setup_phone(self) -> None:
        p = self.profile.params
        fw, fh = (int(v) for v in p["frame"])
        dw, dh = self.desktop_size
        bz = int(round(float(p["bezel"]) * dw))
        self.bezel_px = bz
        f = (fw / 2.0) / math.tan(math.radians(float(p["hfov_deg"])) / 2.0)
        ww, wh = dw + 2 * bz, dh + 2 * bz
        scale = min(float(p["fill"]) * fw / ww, float(p["fill"]) * fh / wh)
        dist = f / scale
        rmat = _rot(float(self.run["yaw"]), float(self.run["pitch"]), float(self.run["roll"]))
        ox, oy = self.run["offset"]
        t = np.array([ox * fw * dist / f, oy * fh * dist / f, dist])
        self._rmat, self._t = rmat, t  # world (desktop pixels, centred) -> camera
        # the world picture: the desktop inside its bezel; edge coordinates, centred on the desktop
        world_edges = np.array([[0, 0], [ww, 0], [ww, wh], [0, wh]], dtype=np.float64)
        pts3 = np.c_[world_edges - [ww / 2.0, wh / 2.0], np.zeros(4)]
        cam = (rmat @ pts3.T).T + t
        uv = f * cam[:, :2] / cam[:, 2:3] + [fw / 2.0, fh / 2.0]  # frame edge coordinates
        # homography world (OpenCV pixel coords) -> frame (OpenCV pixel coords, undistorted)
        self.H_world = cv2.getPerspectiveTransform(outer_corners((ww, wh)).astype(np.float32),
                                                   (uv - 0.5).astype(np.float32))
        self.frame_size = (fw, fh)
        self.focal = f
        self.world_size = (ww, wh)
        self.ratio = scale  # frame pixels per desktop pixel, square on
        ys, xs = np.mgrid[0:fh, 0:fw].astype(np.float64)
        k1 = float(p["k1"])
        xd = (xs + 0.5 - fw / 2.0) / f
        yd = (ys + 0.5 - fh / 2.0) / f
        r2 = xd * xd + yd * yd
        self._undist = np.stack([xd * (1 + k1 * r2) * f + fw / 2.0 - 0.5,
                                 yd * (1 + k1 * r2) * f + fh / 2.0 - 0.5], axis=-1)  # fh x fw x 2
        rr = ((xs + 0.5 - fw / 2.0) ** 2 + (ys + 0.5 - fh / 2.0) ** 2) / ((fw / 2.0) ** 2 + (fh / 2.0) ** 2)
        self._vignette = (1.0 - float(p["vignette"]) * rr).astype(np.float32)

    # ----------------------------------------------------------- truth helpers
    def _distort(self, pts: np.ndarray) -> np.ndarray:
        """Undistorted frame points -> where they appear in the frame (lens distortion)."""
        fw, fh = self.frame_size
        f = self.focal
        k1 = float(self.profile.params["k1"])
        xu = (pts[:, 0] + 0.5 - fw / 2.0) / f
        yu = (pts[:, 1] + 0.5 - fh / 2.0) / f
        xd, yd = xu.copy(), yu.copy()
        for _ in range(20):
            r2 = xd * xd + yd * yd
            xd, yd = xu / (1 + k1 * r2), yu / (1 + k1 * r2)
        return np.c_[xd * f + fw / 2.0 - 0.5, yd * f + fh / 2.0 - 0.5]

    def _frame_h(self, jitter: Tuple[float, float]) -> np.ndarray:
        t = np.array([[1, 0, jitter[0]], [0, 1, jitter[1]], [0, 0, 1]], dtype=np.float64)
        return t @ self.H_world

    def desktop_corners(self, jitter: Tuple[float, float] = (0.0, 0.0)) -> np.ndarray:
        """Where the desktop's outer corners appear in the frame."""
        if self.profile.kind == "uvc":
            dw, dh = self.desktop_size
            s = float(self.profile.params["uvc_scale"])
            return outer_corners((int(round(dw * s)), int(round(dh * s))))
        bz = self.bezel_px
        dw, dh = self.desktop_size
        world = outer_corners((dw, dh)) + bz
        pts = cv2.perspectiveTransform(world.reshape(-1, 1, 2), self._frame_h(jitter)).reshape(-1, 2)
        return self._distort(pts)

    def desktop_to_frame(self, pts: np.ndarray, jitter: Tuple[float, float] = (0.0, 0.0)) -> np.ndarray:
        """Desktop pixel coordinates (OpenCV pixel centres) -> where they appear in the frame, lens
        distortion included. `jitter` is the shot's own (Shot.params["jitter"])."""
        pts = np.asarray(pts, np.float64).reshape(-1, 2)
        if self.profile.kind == "uvc":
            s = float(self.profile.params["uvc_scale"])
            return (pts + 0.5) * s - 0.5
        world = pts + self.bezel_px
        out = cv2.perspectiveTransform(world.reshape(-1, 1, 2), self._frame_h(jitter)).reshape(-1, 2)
        return self._distort(out)

    def table_box_in_frame(self, shot: "Shot", boxes=()) -> Tuple[Tuple[int, int, int, int], list]:
        """The table's bounding box in the shot's frame (x0, y0, x1, y1), clipped to the frame, and
        each (cx, cy, w, h) box of the table picture (seat plates) as the bounding box of its
        corners in that cut-out's pixels. What a camera pointed at the table gives with only a
        region chosen: configuration A, no straightening."""
        jitter = tuple(shot.params.get("jitter", (0.0, 0.0))) if shot.params else (0.0, 0.0)
        x, y, w, h = self.table_rect
        c = self.desktop_to_frame(outer_corners((w, h)) + [x, y], jitter)
        fh, fw = shot.frame.shape[:2]
        x0, y0 = int(max(0, math.floor(c[:, 0].min()))), int(max(0, math.floor(c[:, 1].min())))
        x1, y1 = int(min(fw, math.ceil(c[:, 0].max()) + 1)), int(min(fh, math.ceil(c[:, 1].max()) + 1))
        out = []
        for cx, cy, bw, bh in boxes:
            q = np.array([[cx - bw / 2, cy - bh / 2], [cx + bw / 2, cy - bh / 2], [cx + bw / 2, cy + bh / 2],
                          [cx - bw / 2, cy + bh / 2]]) + [x, y]
            q = self.desktop_to_frame(q, jitter) - [x0, y0]
            out.append(((q[:, 0].min() + q[:, 0].max()) / 2, (q[:, 1].min() + q[:, 1].max()) / 2,
                        q[:, 0].max() - q[:, 0].min(), q[:, 1].max() - q[:, 1].min()))
        return (x0, y0, x1, y1), out

    # ----------------------------------------------------------- depth of field
    def _depth(self, wx: np.ndarray, wy: np.ndarray) -> np.ndarray:
        """Distance from the camera (desktop pixels) of world points given in world pixel
        coordinates (OpenCV pixel centres of the desktop inside its bezel)."""
        ww, wh = self.world_size
        r = self._rmat[2]
        return r[0] * (wx + 0.5 - ww / 2.0) + r[1] * (wy + 0.5 - wh / 2.0) + self._t[2]

    def blur_sigma(self, wx: np.ndarray, wy: np.ndarray, defocus: Optional[float] = None) -> np.ndarray:
        """The optical blur (Gaussian sigma, frame pixels) at world points: the run's defocus
        (the focus error where the camera focused) combined with the depth of field. A thin lens
        focused at distance z_f blurs a point at distance z into a disc whose diameter is
        proportional to |1 - z_f / z|; `dof_px` is the sigma for |1 - z_f / z| = 1 (the
        aperture's image, a quarter of the disc's diameter at that depth error)."""
        d = float(self.run["defocus"] if defocus is None else defocus)
        k = float(self.run.get("dof_px", 0.0))
        wx = np.asarray(wx, np.float64)
        wy = np.asarray(wy, np.float64)
        if self.profile.kind != "phone" or k <= 0:
            return np.full(np.broadcast(wx, wy).shape, d)
        dw, dh = self.desktop_size
        fx, fy = self.run["focus_at"]
        zf = self._depth(np.float64(self.bezel_px + fx * dw - 0.5), np.float64(self.bezel_px + fy * dh - 0.5))
        z = np.maximum(self._depth(wx, wy), 1e-6 * abs(zf))
        return np.sqrt(d * d + (k * np.abs(1.0 - zf / z)) ** 2)

    def blur_map(self, jitter: Tuple[float, float] = (0.0, 0.0), defocus: Optional[float] = None) -> np.ndarray:
        """The optical blur at every frame pixel (fh x fw, sigma in frame pixels)."""
        mx, my = self._frame_to_world(jitter)
        return self.blur_sigma(mx, my, defocus)

    def _frame_to_world(self, jitter: Tuple[float, float]) -> Tuple[np.ndarray, np.ndarray]:
        fw, fh = self.frame_size
        hinv = np.linalg.inv(self._frame_h(jitter))
        u = self._undist.reshape(-1, 2)
        den = hinv[2, 0] * u[:, 0] + hinv[2, 1] * u[:, 1] + hinv[2, 2]
        mx = ((hinv[0, 0] * u[:, 0] + hinv[0, 1] * u[:, 1] + hinv[0, 2]) / den).reshape(fh, fw).astype(np.float32)
        my = ((hinv[1, 0] * u[:, 0] + hinv[1, 1] * u[:, 1] + hinv[1, 2]) / den).reshape(fh, fw).astype(np.float32)
        return mx, my

    # ----------------------------------------------------------- shooting
    def shoot(self, table_img: np.ndarray, frame: int = 0) -> Shot:
        """The camera's frame of the table picture `table_img` shown full screen."""
        desk = place_on_desktop(table_img, self.desktop_size, self.table_rect, self.bg)
        return self.shoot_desktop(desk, frame)

    def calibrate(self, tone: bool = True) -> Calibration:
        """What the app learns when the calibration chart is shown full screen: for a phone, the
        screen's corners and the tone table; for HDMI/UVC, only the desktop's size (the frame is
        the screen)."""
        if self.profile.kind == "uvc":
            s = float(self.profile.params["uvc_scale"])
            dw, dh = self.desktop_size
            return Calibration(corners=outer_corners((int(round(dw * s)), int(round(dh * s)))),
                               size=self.desktop_size)
        chart, _ = calibration_chart(self.desktop_size)
        shot = self.shoot_desktop(chart, frame=-1, base_only=True)
        return Calibration.from_chart(shot.frame, self.desktop_size, tone=tone)

    def shoot_desktop(self, desk: np.ndarray, frame: int = 0, base_only: bool = False) -> Shot:
        p = self.profile.params
        rng = random.Random(f"{self.profile.name}/{self.seed}/frame/{frame}")
        nrng = np.random.default_rng(_np_seed(self.profile.name, self.seed, frame))
        if self.profile.kind == "uvc":
            return self._shoot_uvc(desk)
        run = dict(self.run)
        over: Dict[str, object] = {}
        if p["mix"] and not base_only:
            over = dict(rng.choice(p["mix"]))
        par = dict(p)
        par.update(over)
        if "defocus" in over:
            run["defocus"] = _draw(rng, over["defocus"])
        if any(k.startswith("glare") for k in over):
            run["glare"] = rng.random() < float(par["glare_prob"])
            run["glare_strength"] = _draw(rng, par["glare_strength"])
            run["glare_radius"] = _draw(rng, par["glare_radius"])
            run["glare_at"] = (rng.uniform(0.25, 0.75), rng.uniform(0.25, 0.75))
        jit = float(par["jitter_px"])
        jitter = (rng.gauss(0, jit), rng.gauss(0, jit)) if jit > 0 and not base_only else (0.0, 0.0)
        motion = 0.0
        if not base_only and rng.random() < float(par["motion_prob"]):
            motion = _draw(rng, par["motion_px"])
        angle = rng.uniform(0, math.pi)
        flick = 1.0 + (rng.gauss(0, float(par["exposure_jitter"])) if not base_only else 0.0)

        fw, fh = self.frame_size
        dw, dh = self.desktop_size
        bz = self.bezel_px
        ww, wh = self.world_size
        # the world: desktop inside its bezel, in linear light
        world = np.empty((wh, ww, 3), np.uint8)
        world[:, :] = [int(c) for c in par["bezel_color"]]
        world[bz:bz + dh, bz:bz + dw] = desk
        lin = (world.astype(np.float32) / 255.0) ** 2.2
        if self.ratio < 0.85:  # the sensor integrates over its pixels
            s = 0.45 / self.ratio
            lin = cv2.GaussianBlur(lin, (0, 0), sigmaX=s, sigmaY=s)
        # frame pixel -> world pixel
        mx, my = self._frame_to_world(jitter)
        room = tuple(((float(c) / 255.0) ** 2.2) for c in par["room_color"])
        img = cv2.remap(lin, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=room)
        # the screen's own area in the frame
        dx, dy = mx - bz, my - bz
        on_screen = ((dx >= -0.5) & (dx < dw - 0.5) & (dy >= -0.5) & (dy < dh - 0.5)).astype(np.float32)
        m = float(par["moire"])
        if m > 0:  # sub-pixel stripes, R G B left to right; channel 0 is blue
            for ch, phase in ((2, 0.0), (1, 2 * math.pi / 3), (0, 4 * math.pi / 3)):
                img[:, :, ch] *= 1.0 + m * on_screen * np.cos(2 * math.pi * (dx + 0.5) - phase).astype(np.float32)
        img += float(run["black"]) * on_screen[:, :, None]
        if run["glare"] and float(run["glare_strength"]) > 0:
            gx, gy = run["glare_at"]
            c = self.desktop_corners(jitter)
            hq = cv2.getPerspectiveTransform(outer_corners((dw, dh)).astype(np.float32), c.astype(np.float32))
            pt = cv2.perspectiveTransform(np.array([[[gx * dw, gy * dh]]], np.float32), hq)[0, 0]
            side = min(np.linalg.norm(c[1] - c[0]), np.linalg.norm(c[3] - c[0]))
            sig = float(run["glare_radius"]) * side
            ys, xs = np.ogrid[0:fh, 0:fw]
            blob = np.exp(-((xs - pt[0]) ** 2 + (ys - pt[1]) ** 2) / (2 * sig * sig)).astype(np.float32)
            img += float(run["glare_strength"]) * blob[:, :, None]
        d = float(run["defocus"])
        blur_range = (d, d)
        if float(run.get("dof_px", 0.0)) > 0:
            sig = self.blur_sigma(mx, my, d).astype(np.float32)
            scr = sig[on_screen > 0]
            blur_range = (float(scr.min()), float(scr.max())) if scr.size else (d, d)
            img = varying_blur(img, sig)
        elif d > 0.05:
            img = cv2.GaussianBlur(img, (0, 0), sigmaX=d, sigmaY=d)
        if motion > 0.5:
            img = cv2.filter2D(img, -1, _motion_kernel(motion, angle), borderType=cv2.BORDER_REPLICATE)
        img *= self._vignette[:, :, None]
        gains = np.array(run["cast"], np.float32)[::-1] * float(run["exposure"]) * flick  # cast drawn as R, G, B
        img *= gains[None, None, :]
        rn, sn = float(par["read_noise"]), float(par["shot_noise"])
        if rn > 0 or sn > 0:
            sd = np.sqrt(rn * rn + sn * np.clip(img, 0, None)).astype(np.float32)
            img += sd * nrng.standard_normal(img.shape, dtype=np.float32)
        out = (255.0 * np.clip(img, 0, 1) ** (1.0 / float(par["cam_gamma"])) + 0.5).astype(np.uint8)
        q = par["jpeg_quality"]
        if q:
            out = jpeg(out, int(q))
        return Shot(out, self.desktop_corners(jitter),
                    {"jitter": jitter, "motion": motion, "motion_angle": angle, "defocus": run["defocus"],
                     "flicker": flick, "glare": run["glare_strength"] if run["glare"] else 0.0,
                     "glare_radius": run["glare_radius"] if run["glare"] else 0.0, "mode": over,
                     "blur_range": blur_range})

    def _shoot_uvc(self, desk: np.ndarray) -> Shot:
        p = self.profile.params
        s = float(p["uvc_scale"])
        dw, dh = self.desktop_size
        out = desk
        if s != 1.0:
            size = (int(round(dw * s)), int(round(dh * s)))
            out = cv2.resize(desk, size, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
        out = chroma_subsample(out, str(p["chroma"]))
        if p["jpeg_quality"]:
            out = jpeg(out, int(p["jpeg_quality"]), sampling_420=str(p["chroma"]) == "420")
        return Shot(np.ascontiguousarray(out), self.desktop_corners(), {})


def _np_seed(name: str, seed: int, frame: int) -> int:
    import zlib

    return zlib.crc32(f"{name}/{seed}/noise/{frame}".encode()) & 0xFFFFFFFF


# ---------------------------------------------------------------- the camera path
class CameraPath:
    """Screen picture in, the picture the reader gets out, through the whole camera path:
    `camera_sim` -> `CameraSource` (in-memory backend) -> `FrameNormalizer` and the quality gate
    -> the table box cropped. The table box is where the table sits on the desktop, as the user
    draws it once in the app."""

    def __init__(self, prof: CameraProfile, seed: int, table_size: Tuple[int, int], gate=None,
                 normalize_exposure: bool = True):
        from app.capture.camera import ArrayBackend, CameraSource
        from app.capture.normalize import FrameNormalizer

        self.rig = CameraRig(prof, seed, table_size)
        self.calibration = self.rig.calibrate()
        self.backend = ArrayBackend()
        self.source = CameraSource(self.backend, FrameNormalizer(self.calibration, gate=gate,
                                                                 normalize_exposure=normalize_exposure),
                                   description=f"camera_sim {prof.name}")
        self.frames = 0

    def read(self, table_img: np.ndarray):
        """(the cropped picture or None if the gate rejected the frame, the NormalizedFrame,
        the Shot)."""
        shot = self.rig.shoot(table_img, self.frames)
        self.frames += 1
        self.backend.push(shot.frame)
        nf = self.source.grab()
        img = crop(nf.image, self.rig.table_rect) if nf.usable else None
        return img, nf, shot
