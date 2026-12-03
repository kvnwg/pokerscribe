"""Camera image benchmark (R13): the same demo-table fixtures, with known truth, read by the same
PokerScribe reader from a screen grab through mss and from iPhone images of the screen, saved
before analysis. Capture is the only thing that changes.

    python tools/camera_bench.py make  DIR [--layouts wireframe,green] [--hands 2] [--seed 1] [--players 6]
    python tools/camera_bench.py show  DIR [--interval 3] [--countdown 10]
    python tools/camera_bench.py score DIR CAMERA_FILE_OR_FOLDER ... [--ocr auto] [--out REPORT_DIR]
    python tools/camera_bench.py synth DIR [--profiles phone-nominal,...] [--seed 1] [--out FOLDER]

make   plays the self-test's simulator table (tools/selftest.py, the hero playing the true table's
       instruction, so `--seed` fixes every picture) and saves each picture as drawn
       (DIR/fixtures/NNNN.png) with its truth (DIR/fixtures.pkl): the hand, what the table showed,
       whose turn, where each seat plate was drawn.
show   shows each fixture on this screen in a frameless window, framed by four ArUco markers that
       carry its number, and grabs it back through the mss channel of the capture benchmark
       (tools/capture_channels.py ScreenChannel: a frame code under the picture, stale grabs
       rejected). The grab, cut to the table, is the mss reference (DIR/mss/NNNN.png). Each
       fixture then stays up `--interval` seconds for the iPhone: a photo of each, or one video
       of the whole run, taken with the iPhone's own camera and saved. This tool never opens a
       camera.
score  imports the saved camera images (photos: JPEG, PNG, TIFF; videos: MOV, MP4; HEIC must be
       converted first, `sips -s format jpeg IN --out OUT` on a Mac), finds each fixture by its
       markers (a video: the middle frame of the longest run of frames showing that fixture alone),
       and reads every fixture present in every source through the same TableRecognizer, text
       reader, thresholds and layout profiles, then scores them all with tools/fieldscore.py.
synth  the synthetic dataset: each fixture, framed by its markers as `show` draws it, photographed
       by a simulated camera (app/tests/camera_sim.py, a profile from
       app/tests/data/camera_profiles.json), saved as DIR/synthetic/PROFILE/IMG_NNNN.png with every
       image's seed and drawn parameters in params.jsonl. `score` then reads these folders exactly
       as it reads iPhone photos: one import, one reader, one scorer for simulated and real images.

The sources read, each with its own hand memory and card learning, fixture by fixture in the same
order (only fixtures every source has, so the sequences are identical):

    drawn                  the picture as drawn: the reader's own baseline, nothing captured
    mss                    the screen grab
    camera (straightened)  the camera image mapped onto the drawn picture's pixels through the
                           markers (a perspective warp): geometry matches, optics don't
    camera (cropped)       the camera image cut to the table's bounding box, not straightened:
                           what a camera pointed at the window gives with only a region chosen

Every fixture shown and grabbed through mss is submitted. drawn and mss read every submitted
fixture; a camera source reads the fixtures it has a usable image of, in the same order, and each
fixture it has none of (no photo, markers not found or not fitting, the table outside the photo)
is scored as an empty read (tools/fieldscore.py unread_frame): the "every submitted fixture"
figures, so a camera can't pass by losing images. The per-source sections below them are over
the fixtures every source has (paired). Each camera image's quality (app/capture/normalize.py:
blur width, glare share, exposure, the markers' fit) is measured on the straightened image, with
what the quality gate would decide, reported beside the accuracy; nothing is dropped for it.

Each field is correct, incorrect, missing or a false positive (something read where the table
shows nothing: an extra seat or card, a bet where none is, an acting seat or "your turn" when
there is none). Reported by category (cards, ranks, suits, stacks, bets, pot, positions, action
indicators) and overall, and paired camera against mss field by field.

Nothing here changes the reader or compensates for the camera inside it; the straightened source
is a capture-side mapping, reported apart from the cropped one.

For photos that can't carry the marker frame (247 Free Poker, or any photo taken without it), the
free-form path is tools/camera_photo_bench.py: a manual ground-truth label per image
(tools/camera_labels.py) places the screen and the seats instead of the markers, and the same
unchanged reader and scorer are used.
"""
from __future__ import annotations

import argparse
import copy
import glob
import json
import os
import pickle
import platform
import shutil
import sys
import tempfile
import time
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from types import SimpleNamespace
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2  # noqa: E402
import numpy as np  # noqa: E402

from tools.fieldscore import (CORRECT, FALSE_POSITIVE, FIELDS, INCORRECT, MISSING, OUTCOMES4,  # noqa: E402,F401
                              is_button, outcome4)
DRAWN, MSS, CAM_STRAIGHT, CAM_CROP = "drawn", "mss", "camera (straightened)", "camera (cropped)"
SOURCES = (DRAWN, MSS, CAM_STRAIGHT, CAM_CROP)
CATEGORIES = [
    ("cards (rank and suit)", ["hero rank", "hero suit", "board rank", "board suit"]),
    ("ranks", ["hero rank", "board rank"]),
    ("suits", ["hero suit", "board suit"]),
    ("board card count", ["board count"]),
    ("stacks", ["stack"]),
    ("bets", ["bet"]),
    ("pot", ["pot"]),
    ("to call", ["to call"]),
    ("positions", ["position"]),
    ("button (its seat's position, in positions)", ["button"]),
    ("action indicators", ["acting seat", "hero to act", "in hand"]),
    ("seats (names)", ["seat"]),
]
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp", ".webp"}
VIDEO_EXT = {".mov", ".mp4", ".m4v", ".avi"}
HEIC_EXT = {".heic", ".heif"}
MAX_FIXTURES = 1000  # marker ids in DICT_6X6_1000
DICT = cv2.aruco.DICT_6X6_1000


# ------------------------------------------------------------- fixtures
def fixture_paths(d: str) -> Tuple[str, str, str]:
    return os.path.join(d, "fixtures.pkl"), os.path.join(d, "fixtures"), os.path.join(d, "mss")


def load(d: str) -> dict:
    with open(fixture_paths(d)[0], "rb") as fh:
        return pickle.load(fh)


def drawn_image(d: str, i: int) -> np.ndarray:
    img = cv2.imread(os.path.join(fixture_paths(d)[1], f"{i:04d}.png"), cv2.IMREAD_COLOR)
    if img is None:
        raise FileNotFoundError(f"fixture {i} is missing from {d}")
    return img


def make(d: str, layout_names: List[str], hands: int, seed: int, players: int) -> int:
    """Play the simulator table and save every picture as drawn, with its truth."""
    from app.tests.demo_table import for_players, layouts
    from tools.selftest import Run

    pkl, fdir, _ = fixture_paths(d)
    os.makedirs(fdir, exist_ok=True)
    fixtures: List[dict] = []

    def on_frame(run, drawn, drawn_meta, _img, _meta, _cap, h, view, _res, _info, _adv, _score, hero_turn):
        i = len(fixtures)
        if i >= MAX_FIXTURES:
            raise ValueError(f"more than {MAX_FIXTURES} fixtures: use fewer layouts or hands")
        cv2.imwrite(os.path.join(fdir, f"{i:04d}.png"), drawn)
        fixtures.append({"index": i, "layout": run.lay.name, "hand": view.hand_no,
                         "phase": "play" if view.phase_play else "between", "hero_turn": hero_turn,
                         "h": copy.deepcopy(h), "view": copy.deepcopy(view), "meta": copy.deepcopy(drawn_meta),
                         "unit": run.lay.unit, "show_bets": run.lay.show_bets,
                         "size": (drawn.shape[1], drawn.shape[0])})

    lays = layouts()
    for name in layout_names:
        lay = for_players(lays[name], players)
        if lay is None:
            print(f"{name}: skipped, it has seats for {len(lays[name].slots)} players", file=sys.stderr)
            continue
        Run(lay, seed, None, 0.0, players, on_frame=on_frame, hero_follows_truth=True).go(hands)
        print(f"{name}: {len(fixtures)} fixtures so far", file=sys.stderr)
    with open(pkl, "wb") as fh:
        pickle.dump({"version": 1, "fixtures": fixtures,
                     "setup": {"made on": f"{platform.platform()}, Python {platform.python_version()}",
                               "layouts": ", ".join(layout_names), "hands per layout": hands, "seed": seed,
                               "players": players}}, fh)
    return len(fixtures)


# --------------------------------------------------------------- markers
@dataclass
class Frame:
    """Where the table and the four markers sit in the shown picture (composite pixels)."""
    w: int  # the table picture
    h: int
    marker: int  # side of a marker
    pad: int  # white around each marker (its quiet zone)

    @property
    def border(self) -> int:
        return self.marker + 2 * self.pad

    @property
    def size(self) -> Tuple[int, int]:
        return self.w + 2 * self.border, self.h + 2 * self.border

    def marker_origin(self, place: str) -> Tuple[int, int]:
        W, H = self.size
        far_x, far_y = W - self.pad - self.marker, H - self.pad - self.marker
        return {"tl": (self.pad, self.pad), "tr": (far_x, self.pad), "br": (far_x, far_y),
                "bl": (self.pad, far_y)}[place]

    def marker_corners(self, place: str) -> np.ndarray:
        x, y = self.marker_origin(place)
        m = self.marker
        return np.float32([[x, y], [x + m, y], [x + m, y + m], [x, y + m]])

    def table_corners(self) -> np.ndarray:
        b = self.border
        return np.float32([[b, b], [b + self.w, b], [b + self.w, b + self.h], [b, b + self.h]])


def frame_for(w: int, h: int) -> Frame:
    m = max(48, int(round(0.11 * min(w, h))))
    return Frame(w, h, m, max(8, m // 4))


def composite(drawn: np.ndarray, index: int) -> Tuple[np.ndarray, Frame]:
    """The table picture in a white frame with marker `index` in each corner."""
    h, w = drawn.shape[:2]
    fr = frame_for(w, h)
    W, H = fr.size
    out = np.full((H, W, 3), 255, np.uint8)
    b = fr.border
    out[b:b + h, b:b + w] = drawn
    mk = cv2.aruco.generateImageMarker(cv2.aruco.getPredefinedDictionary(DICT), index, fr.marker)
    for place in ("tl", "tr", "br", "bl"):
        x, y = fr.marker_origin(place)
        out[y:y + fr.marker, x:x + fr.marker] = mk[:, :, None]
    cv2.putText(out, f"fixture {index}", (b, fr.pad + fr.marker // 2), cv2.FONT_HERSHEY_SIMPLEX,
                max(0.5, fr.marker / 80), (0, 0, 0), 2, cv2.LINE_AA)
    return out, fr


_DETECTOR = None


def detect(img: np.ndarray) -> Optional[Tuple[int, Dict[str, np.ndarray]]]:
    """The fixture shown in a camera image and each marker's corners, by place; None unless
    exactly four markers of one fixture are seen, one in each corner."""
    global _DETECTOR
    if _DETECTOR is None:
        _DETECTOR = cv2.aruco.ArucoDetector(cv2.aruco.getPredefinedDictionary(DICT), cv2.aruco.DetectorParameters())
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img
    corners, ids, _ = _DETECTOR.detectMarkers(gray)
    if ids is None:
        return None
    # the picture itself can look like a stray marker now and then: only an id seen exactly four
    # times counts, and only one such id (two means a video frame caught the change of fixture)
    n = Counter(int(i) for i in ids.ravel())
    four = [i for i, k in n.items() if k == 4]
    if len(four) != 1 or any(k > 1 and i not in four for i, k in n.items()):
        return None
    fid = four[0]
    cs = [c.reshape(4, 2).astype(np.float64) for c, i in zip(corners, ids.ravel()) if int(i) == fid]
    # the markers are upright in the picture shown: a marker's own corner order gives the picture's axes
    xdir = np.mean([c[1] - c[0] for c in cs], axis=0)
    ydir = np.mean([c[3] - c[0] for c in cs], axis=0)
    centroid = np.mean([c.mean(axis=0) for c in cs], axis=0)
    places = {}
    for c in cs:
        v = c.mean(axis=0) - centroid
        u, w = float(v @ xdir), float(v @ ydir)
        place = ("t" if w < 0 else "b") + ("l" if u < 0 else "r")
        places[place] = c.astype(np.float32)
    if len(places) != 4:
        return None
    return fid, places


def homography(places: Dict[str, np.ndarray], fr: Frame) -> Optional[np.ndarray]:
    """Camera pixels to shown-picture pixels, from the markers' 16 corners."""
    src = np.concatenate([places[p] for p in ("tl", "tr", "br", "bl")])
    dst = np.concatenate([fr.marker_corners(p) for p in ("tl", "tr", "br", "bl")])
    G, _ = cv2.findHomography(src, dst, 0)
    if G is None:
        return None
    err = np.linalg.norm(cv2.perspectiveTransform(src[None], G)[0] - dst, axis=1)
    return G if float(err.max()) < 0.05 * fr.marker else None


def straighten(photo: np.ndarray, G: np.ndarray, fr: Frame) -> np.ndarray:
    """The table, mapped onto the drawn picture's pixels: the app's own warp
    (app/capture/normalize.py warp_to_screen, anti-aliased when it shrinks), given the table's
    outer corners in the photo."""
    from app.capture.normalize import outer_corners, warp_to_screen

    corners = cv2.perspectiveTransform((outer_corners((fr.w, fr.h)) + fr.border)[None].astype(np.float64),
                                       np.linalg.inv(G))[0]
    return warp_to_screen(photo, corners, (fr.w, fr.h))


def fit_error(places: Dict[str, np.ndarray], fr: Frame, G: np.ndarray) -> float:
    """The markers' corners against where the homography puts them, worst corner, in shown-picture
    pixels (the corner residual of the quality measures)."""
    src = np.concatenate([places[p] for p in ("tl", "tr", "br", "bl")])
    dst = np.concatenate([fr.marker_corners(p) for p in ("tl", "tr", "br", "bl")])
    return float(np.linalg.norm(cv2.perspectiveTransform(src[None].astype(np.float64), G)[0] - dst, axis=1).max())


def crop(photo: np.ndarray, G: np.ndarray, fr: Frame, plates) -> Tuple[Optional[np.ndarray], list]:
    """The table's bounding box in the camera image, not straightened, and the seat plates
    (cx, cy, w, h) in its pixels."""
    Ginv = np.linalg.inv(G)
    tc = cv2.perspectiveTransform(fr.table_corners()[None], Ginv)[0]
    H, W = photo.shape[:2]
    x0, y0 = int(max(0, np.floor(tc[:, 0].min()))), int(max(0, np.floor(tc[:, 1].min())))
    x1, y1 = int(min(W, np.ceil(tc[:, 0].max()))), int(min(H, np.ceil(tc[:, 1].max())))
    if x1 - x0 < 16 or y1 - y0 < 16:
        return None, []
    b = fr.border
    out = []
    for cx, cy, pw, ph in plates:
        pts = np.float32([[cx - pw / 2, cy - ph / 2], [cx + pw / 2, cy - ph / 2], [cx + pw / 2, cy + ph / 2],
                          [cx - pw / 2, cy + ph / 2]]) + b
        q = cv2.perspectiveTransform(pts[None], Ginv)[0] - [x0, y0]
        out.append(((q[:, 0].min() + q[:, 0].max()) / 2, (q[:, 1].min() + q[:, 1].max()) / 2,
                    q[:, 0].max() - q[:, 0].min(), q[:, 1].max() - q[:, 1].min()))
    return np.ascontiguousarray(photo[y0:y1, x0:x1]), out


# ------------------------------------------------------------------- show
def show(d: str, interval: float, countdown: float) -> dict:
    """Each fixture on screen with its markers, grabbed through mss; then held for the camera."""
    from tools.capture_channels import ScreenChannel

    data = load(d)
    _, _, mdir = fixture_paths(d)
    os.makedirs(mdir, exist_ok=True)
    ch = ScreenChannel(timeout=5.0)
    counts = Counter()
    log = open(os.path.join(mdir, "log.jsonl"), "w")

    def hold(seconds: float) -> None:
        end = time.perf_counter() + seconds
        while time.perf_counter() < end:
            ch.app.processEvents()
            time.sleep(0.02)

    try:
        fxs = data["fixtures"]
        if fxs and countdown > 0:
            ch.acquire(composite(drawn_image(d, 0), 0)[0], {})
            for k in range(int(np.ceil(countdown)), 0, -1):
                print(f"starting in {k} (aim the camera at the table)", file=sys.stderr)
                hold(1.0)
        for fx in fxs:
            i = fx["index"]
            comp, fr = composite(drawn_image(d, i), i)
            grab, _m, cap = ch.acquire(comp, {})
            sx, sy = cap.scale
            b = fr.border
            ref = grab[int(round(b * sy)):int(round((b + fr.h) * sy)), int(round(b * sx)):int(round((b + fr.w) * sx))]
            row = {"index": i, "fresh": cap.fresh, "stale_grabs": cap.stale, "scale": [sx, sy],
                   "acquire_s": round(cap.seconds, 4)}
            if cap.fresh:
                cv2.imwrite(os.path.join(mdir, f"{i:04d}.png"), ref)
                counts["grabbed"] += 1
            else:
                counts["no fresh grab (not saved)"] += 1  # never read a stale grab
            log.write(json.dumps(row) + "\n")
            print(f"fixture {i + 1}/{len(fxs)} shown", file=sys.stderr)
            hold(interval)
    finally:
        log.close()
        ch.close()
    return dict(counts)


# ---------------------------------------------------------------- import
@dataclass
class CameraShot:
    index: int
    source: str  # file (and frame, for a video)
    image: np.ndarray
    places: Dict[str, np.ndarray]


def camera_files(paths: List[str]) -> List[str]:
    out = []
    for p in paths:
        if os.path.isdir(p):
            out += sorted(f for f in glob.glob(os.path.join(p, "*")) if os.path.isfile(f))
        else:
            out.append(p)
    return out


def _from_video(path: str, notes: Counter) -> List[CameraShot]:
    """Each fixture's middle frame in its longest run of frames that show it alone."""
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        raise ValueError(f"can't open the video {path}")
    seen: List[Optional[int]] = []
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        small = frame
        long_side = max(frame.shape[:2])
        if long_side > 1600:
            f = 1600 / long_side
            small = cv2.resize(frame, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
        got = detect(small)
        seen.append(got[0] if got else None)
    cap.release()
    notes["video frames"] += len(seen)
    notes["video frames with no single fixture"] += sum(1 for s in seen if s is None)
    runs: Dict[int, Tuple[int, int]] = {}  # fixture -> (start, length) of its longest run
    k = 0
    while k < len(seen):
        if seen[k] is None:
            k += 1
            continue
        j = k
        while j < len(seen) and seen[j] == seen[k]:
            j += 1
        if seen[k] not in runs or j - k > runs[seen[k]][1]:
            runs[seen[k]] = (k, j - k)
        k = j
    want = {start + length // 2: idx for idx, (start, length) in runs.items()}
    shots = []
    cap = cv2.VideoCapture(path)
    n = 0
    while want:
        ok, frame = cap.read()
        if not ok:
            break
        if n in want:
            idx = want.pop(n)
            got = detect(frame)
            if got is not None and got[0] == idx:
                shots.append(CameraShot(idx, f"{os.path.basename(path)} frame {n}", frame, got[1]))
            else:
                notes["video frames lost at full size"] += 1
        n += 1
    cap.release()
    return shots


def import_camera(paths: List[str]) -> Tuple[Dict[int, CameraShot], Counter]:
    """Camera images by fixture. The first image of a fixture is kept (files in name order)."""
    shots: Dict[int, CameraShot] = {}
    notes: Counter = Counter()
    for path in camera_files(paths):
        ext = os.path.splitext(path)[1].lower()
        if ext in HEIC_EXT:
            raise ValueError(f"{path}: HEIC can't be read here; convert it first, on a Mac: "
                             f"sips -s format jpeg \"{path}\" --out \"{os.path.splitext(path)[0]}.jpg\"")
        if ext in VIDEO_EXT:
            found = _from_video(path, notes)
        elif ext in IMAGE_EXT:
            img = cv2.imread(path, cv2.IMREAD_COLOR)
            if img is None:
                raise ValueError(f"can't read the image {path}")
            notes["photos"] += 1
            got = detect(img)
            if got is None:
                notes["photos with no single fixture"] += 1
                found = []
            else:
                found = [CameraShot(got[0], os.path.basename(path), img, got[1])]
        else:
            notes[f"skipped ({ext or 'no extension'})"] += 1
            continue
        for s in found:
            if s.index in shots:
                notes["second images of a fixture (not used)"] += 1
            else:
                shots[s.index] = s
    return shots, notes


# ----------------------------------------------------------------- score
class Tally4:
    def __init__(self) -> None:
        self.counts: Dict[str, Counter] = defaultdict(Counter)
        self.frames = 0
        self.complete = 0
        self.guesses = 0  # missing cards whose guess waits for "Are these cards right?"
        self.button: Counter = Counter()  # the true button seat's position field (already in positions)

    def add(self, score) -> None:
        self.frames += 1
        self.complete += score.complete
        for f in score.fields:
            self.counts[f.name][outcome4(f)] += 1
            self.guesses += isinstance(f.read, str) and f.read.startswith("guess")
            if is_button(f):
                self.button[outcome4(f)] += 1

    def group(self, names: List[str]) -> Counter:
        if names == ["button"]:
            return Counter(self.button)
        c = Counter()
        for n in names:
            c.update(self.counts.get(n, Counter()))
        return c

    def total(self) -> Counter:
        return self.group(list(self.counts))


def row(name: str, c: Counter) -> str:
    n = sum(c.values())
    if not n:
        return f"| {name} | 0 | - | - | - | - | - |"
    pct = lambda k: f"{c[k]} ({100 * c[k] / n:.2f}%)"  # noqa: E731
    return (f"| {name} | {n} | {100 * c[CORRECT] / n:.2f}% | {pct(INCORRECT)} | {pct(MISSING)} | "
            f"{pct(FALSE_POSITIVE)} | {c[CORRECT]} |")


HEAD = ("| Category | checked | accuracy | incorrect | missing | false positive | correct |\n"
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |")


@dataclass
class SourceResult:
    tally: Tally4 = field(default_factory=Tally4)  # the fixtures every source has (paired)
    every: Tally4 = field(default_factory=Tally4)  # every submitted fixture, an unread one as an empty read
    scores: Dict[int, object] = field(default_factory=dict)
    read_s: List[float] = field(default_factory=list)


def read_sources(fixtures: List[dict], images: Dict[str, Dict[int, Tuple[np.ndarray, list]]], ocr,
                 progress=None) -> Dict[str, SourceResult]:
    """Every source read the same way: per layout a fresh reader (its own hand memory and card
    learning), the fixtures in the order they were played, "Are these cards right?" answered as
    the self-test does. A source without an image of a fixture skips it, as the app's reader never
    sees a refused frame. Only the scores are kept here; `score` tallies them."""
    from app.poker.calculator import pot_for_odds
    from tools.fieldscore import score_frame
    from tools.selftest import Run, Scribe

    shim = SimpleNamespace(rep=SimpleNamespace(c=Counter()))  # Run.read_picture counts confirmations here
    out = {name: SourceResult() for name in images}
    by_layout: Dict[str, List[dict]] = defaultdict(list)
    for fx in fixtures:
        by_layout[fx["layout"]].append(fx)
    for lay, fxs in by_layout.items():
        for name, imgs in images.items():
            learned = tempfile.mkdtemp(prefix="camera-bench-learned-")
            try:
                scribe = Scribe(learned)
                scribe.rec.ocr = ocr
                for fx in fxs:
                    if fx["index"] not in imgs:
                        continue
                    img, plates = imgs[fx["index"]]
                    t = time.perf_counter()
                    res, _info, _adv = Run.read_picture(shim, scribe, img, fx["view"], fx["h"], fx["hero_turn"],
                                                        fx["phase"])
                    out[name].read_s.append(time.perf_counter() - t)
                    sc = score_frame(res.state, res.layout, plates, fx["h"], fx["view"], fx["unit"], fx["hero_turn"],
                                     fx["show_bets"], pot_for_odds)
                    out[name].scores[fx["index"]] = sc
                    if progress:
                        progress(name, lay, fx["index"])
            finally:
                shutil.rmtree(learned, ignore_errors=True)
    return out


def score(d: str, camera_paths: List[str], ocr_name: str = "auto", out: Optional[str] = None,
          ocr=None) -> str:
    from app.capture.normalize import QualityGate, measure
    from app.poker.calculator import pot_for_odds
    from app.vision.ocr import FallbackOcr
    from tools.capture_channels import scale_meta
    from tools.fieldscore import unread_frame

    data = load(d)
    fixtures = data["fixtures"]
    _, _, mdir = fixture_paths(d)
    shots, notes = import_camera(camera_paths)
    ocr = ocr or FallbackOcr(ocr_name)
    images: Dict[str, Dict[int, Tuple[np.ndarray, list]]] = {s: {} for s in SOURCES}
    scales = []
    lost = Counter()
    gate = QualityGate()
    quality: Dict[int, dict] = {}  # fixture -> the straightened camera image's quality and the gate's verdict
    for fx in fixtures:
        i = fx["index"]
        drawn = drawn_image(d, i)
        plates = fx["meta"]["plates"]
        images[DRAWN][i] = (drawn, plates)
        ref = cv2.imread(os.path.join(mdir, f"{i:04d}.png"), cv2.IMREAD_COLOR)
        if ref is None:
            lost["no mss reference"] += 1
            continue
        sx, sy = ref.shape[1] / drawn.shape[1], ref.shape[0] / drawn.shape[0]
        images[MSS][i] = (ref, scale_meta(fx["meta"], sx, sy)["plates"])
        shot = shots.get(i)
        if shot is None:
            lost["no camera image"] += 1
            continue
        fr = frame_for(drawn.shape[1], drawn.shape[0])
        G = homography(shot.places, fr)
        if G is None:
            lost["markers didn't fit (rejected)"] += 1
            continue
        flat = straighten(shot.image, G, fr)
        q = measure(flat, flat, fit_error(shot.places, fr, G), None)
        quality[i] = {"quality": q.to_json(), "gate": gate.check(q)}
        images[CAM_STRAIGHT][i] = (flat, plates)
        cimg, cplates = crop(shot.image, G, fr, plates)
        if cimg is None:
            lost["table not in the camera image"] += 1
            continue
        images[CAM_CROP][i] = (cimg, cplates)
        scales.append(cimg.shape[1] / drawn.shape[1])
    submitted = [fx for fx in fixtures if fx["index"] in images[MSS]]  # shown, and grabbed through mss
    paired = [fx for fx in submitted if all(fx["index"] in images[s] for s in SOURCES)]
    for s in SOURCES:
        images[s] = {fx["index"]: images[s][fx["index"]] for fx in submitted if fx["index"] in images[s]}
    unknown = sorted(set(shots) - {fx["index"] for fx in fixtures})
    if not paired:
        raise ValueError("no fixture has a drawn picture, an mss reference and a camera image: "
                         f"{dict(lost)}; camera import {dict(notes)}")
    n_done = [0]

    n_reads = sum(len(images[s]) for s in SOURCES)

    def progress(name, lay, i):
        n_done[0] += 1
        if n_done[0] % 20 == 0:
            print(f"{n_done[0]}/{n_reads} reads ({lay}, {name})", file=sys.stderr)

    results = read_sources(submitted, images, ocr, progress)
    paired_ids = {fx["index"] for fx in paired}
    for s in SOURCES:
        r = results[s]
        for fx in submitted:
            i = fx["index"]
            sc = r.scores.get(i)
            if sc is None:  # no usable camera image: nothing was read
                sc = unread_frame(fx["h"], fx["view"], fx["meta"]["plates"], fx["unit"], fx["hero_turn"],
                                  fx["show_bets"], pot_for_odds)
            r.every.add(sc)
            if i in paired_ids:
                r.tally.add(sc)
    text = report(data, results, paired, fixtures, notes, lost, unknown, scales, ocr.name, camera_paths,
                  submitted, quality)
    if out:
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, "report.md"), "w") as fh:
            fh.write(text + "\n")
        with open(os.path.join(out, "fields.jsonl"), "w") as fh:
            for fx in paired:
                i = fx["index"]
                for s in SOURCES:
                    sc = results[s].scores[i]
                    fh.write(json.dumps({
                        "fixture": i, "layout": fx["layout"], "source": s, "complete": sc.complete,
                        "camera_file": shots[i].source, "quality": quality.get(i),
                        "problems": [{"field": f.name, "index": str(f.key[1]), "outcome": outcome4(f), "read": f.read,
                                      "truth": f.truth} for f in sc.fields if f.outcome != CORRECT]},
                        default=str) + "\n")
    return text


def _pct(values: List[float]) -> str:
    if not values:
        return "-"
    a = np.asarray(values) * 1000.0
    return " / ".join(f"{np.percentile(a, q):.0f}" for q in (50, 95))


def report(data, results, paired, fixtures, notes, lost, unknown, scales, ocr_name, camera_paths,
           submitted=None, quality=None) -> str:
    out = ["# Camera image benchmark (R13)", ""]
    out += [f"- {k}: {v}" for k, v in data["setup"].items()]
    out += [f"- scored on: {platform.platform()}, Python {platform.python_version()}",
            f"- text reader (every source): {ocr_name}",
            f"- camera files: {', '.join(os.path.basename(p.rstrip('/')) for p in camera_paths)}",
            f"- camera import: " + (", ".join(f"{k} {v}" for k, v in sorted(notes.items())) or "nothing"),
            f"- fixtures: {len(fixtures)}; scored (every source has it): {len(paired)}"
            + ("; not scored: " + ", ".join(f"{k} {v}" for k, v in sorted(lost.items())) if lost else ""),
            ]
    if unknown:
        out.append(f"- camera images of fixtures not in this set (ignored): {unknown[:10]}")
    if scales:
        out.append(f"- camera pixels per drawn pixel (table width): median {np.median(scales):.2f}, "
                   f"min {min(scales):.2f}, max {max(scales):.2f}")
    out.append("")
    if submitted is not None:
        out += [f"## Every submitted fixture ({len(submitted)}: shown and grabbed through mss)", "",
                "A fixture a source has no usable image of is an empty read (missing, except where the table "
                "shows nothing), so losing images can't raise a camera's figure.", "",
                "| Source | images read | accuracy | incorrect | missing | false positive | complete states |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
        for s in SOURCES:
            t = results[s].every
            c = t.total()
            n = max(1, sum(c.values()))
            out.append(f"| {s} | {len(results[s].scores)}/{len(submitted)} | {100 * c[CORRECT] / n:.2f}% | "
                       f"{c[INCORRECT]} | {c[MISSING]} | {c[FALSE_POSITIVE]} | {t.complete}/{t.frames} |")
        out.append("")
    if quality:
        out += quality_section(results, paired, quality)
    out += ["## Paired: the fixtures every source has", ""]
    for s in SOURCES:
        t = results[s].tally
        out += [f"## {s}", "", HEAD]
        for name, names in CATEGORIES:
            out.append(row(name, t.group(names)))
        out.append(row("**overall**", t.total()))
        out.append("")
        out.append(f"Complete game states (every field correct): {t.complete}/{t.frames} "
                   f"({100 * t.complete / max(1, t.frames):.2f}%). Missing cards still waiting to be learned "
                   f"(guess shown): {t.guesses}. Read time, ms median / p95: {_pct(results[s].read_s)}.")
        out.append("")
    # field by field, every source
    out += ["## Accuracy by field, every source", "",
            "| Field | " + " | ".join(SOURCES) + " |", "| --- |" + " ---: |" * len(SOURCES)]
    names = [n for n in FIELDS if any(n in results[s].tally.counts for s in SOURCES)]
    for n in names + ["overall"]:
        cells = []
        for s in SOURCES:
            c = results[s].tally.total() if n == "overall" else results[s].tally.counts.get(n, Counter())
            tot = sum(c.values())
            cells.append(f"{100 * c[CORRECT] / tot:.2f}%" if tot else "-")
        out.append(f"| {n} | " + " | ".join(cells) + " |")
    out.append("")
    # camera against mss, paired
    for cam in (CAM_STRAIGHT, CAM_CROP):
        paired_c = Counter()
        start = defaultdict(Counter)
        for fx in paired:
            i = fx["index"]
            ref = {f.key: f for f in results[MSS].scores[i].fields}
            for f in results[cam].scores[i].fields:
                r = ref.get(f.key)
                if r is not None:
                    a, b = f.outcome == CORRECT, r.outcome == CORRECT
                    paired_c["same" if a == b else ("worse" if b else "better")] += 1
                if f.outcome != CORRECT:
                    where = "capture (right through mss)" if r is not None and r.outcome == CORRECT else \
                        "also wrong through mss"
                    start[where][outcome4(f)] += 1
        out += [f"## {cam} against mss, field by field", "",
                f"{paired_c['worse']} worse, {paired_c['better']} better, {paired_c['same']} the same.", "",
                "| Where the camera's failures start | incorrect | missing | false positive |",
                "| --- | ---: | ---: | ---: |"]
        for where in ("capture (right through mss)", "also wrong through mss"):
            c = start[where]
            out.append(f"| {where} | {c[INCORRECT]} | {c[MISSING]} | {c[FALSE_POSITIVE]} |")
        out.append("")
    return "\n".join(out)


def quality_section(results, paired, quality) -> List[str]:
    """The camera images' quality (on the straightened image) and the quality gate's verdict,
    beside the straightened source's accuracy on the images the gate would accept and refuse."""
    qs = [quality[i]["quality"] for i in sorted(quality)]
    out = [f"## Camera image quality ({len(qs)} images with fitting markers)", "",
           "Measured on the straightened image (app/capture/normalize.py); the residual is the markers' worst "
           "corner against the fit, in shown-picture pixels. Nothing is dropped for it.", "",
           "| Measure | median | p95 | max |", "| --- | ---: | ---: | ---: |"]
    for k in ("blur", "glare", "exposure", "residual", "sharpness"):
        v = np.array([q[k] for q in qs], dtype=float)
        out.append(f"| {k} | {np.median(v):.3f} | {np.percentile(v, 95):.3f} | {v.max():.3f} |")
    reasons = Counter(r for i in quality for r in quality[i]["gate"])
    refused = [i for i in quality if quality[i]["gate"]]
    out += ["", f"The quality gate (default thresholds) would refuse {len(refused)} of {len(qs)}"
            + (" (" + ", ".join(f"{k} {n}" for k, n in reasons.most_common()) + ")" if reasons else "") + "."]
    ids = {fx["index"] for fx in paired}
    for label, keep in (("would accept", lambda i: not quality[i]["gate"]), ("would refuse", lambda i: bool(quality[i]["gate"]))):
        t = Tally4()
        for i in sorted(ids):
            if i in quality and keep(i):
                t.add(results[CAM_STRAIGHT].scores[i])
        c = t.total()
        n = sum(c.values())
        if n:
            out.append(f"Straightened, the {t.frames} paired images the gate {label}: {100 * c[CORRECT] / n:.2f}% "
                       f"correct, {c[INCORRECT]} incorrect, {c[MISSING]} missing.")
    out.append("")
    return out


# ------------------------------------------------------------------ synth
def synth(d: str, profiles: List[str], seed: int, out: Optional[str] = None) -> Dict[str, int]:
    """Simulated camera photos of every fixture, framed by its markers as `show` draws it."""
    from app.tests.camera_sim import CameraRig, load_profiles, profiles_sha256

    data = load(d)
    profs = load_profiles()
    sha = profiles_sha256()
    base = out or os.path.join(d, "synthetic")
    done = {}

    def plain(o):
        if isinstance(o, (np.floating, np.integer)):
            return o.item()
        if isinstance(o, (tuple, np.ndarray)):
            return list(o)
        return str(o)

    for name in profiles:
        if name not in profs:
            raise ValueError(f"no camera profile {name!r}: {', '.join(profs)}")
        pdir = os.path.join(base, name)
        os.makedirs(pdir, exist_ok=True)
        rigs: Dict[Tuple[int, int], CameraRig] = {}
        with open(os.path.join(pdir, "params.jsonl"), "w") as log:
            for fx in data["fixtures"]:
                i = fx["index"]
                comp, _fr = composite(drawn_image(d, i), i)
                size = (comp.shape[1], comp.shape[0])
                if size not in rigs:
                    rigs[size] = CameraRig(profs[name], seed, size)
                rig = rigs[size]
                shot = rig.shoot(comp, frame=i)
                fn = f"IMG_{i:04d}.png"
                cv2.imwrite(os.path.join(pdir, fn), shot.frame)
                log.write(json.dumps({"file": fn, "fixture": i, "profile": name, "seed": seed, "frame": i,
                                      "profiles_sha256": sha, "rig": rig.run, "shot": shot.params}, default=plain)
                          + "\n")
        done[name] = len(data["fixtures"])
    return done


# ------------------------------------------------------------------ main
def main() -> None:
    from app.tests.demo_table import layouts

    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make", help="save the fixtures and their truth")
    m.add_argument("dir")
    m.add_argument("--layouts", default="wireframe,green", help=f"any of {', '.join(layouts())}")
    m.add_argument("--hands", type=int, default=2)
    m.add_argument("--seed", type=int, default=1)
    m.add_argument("--players", type=int, default=6)
    s = sub.add_parser("show", help="show each fixture, grab it through mss, hold it for the camera")
    s.add_argument("dir")
    s.add_argument("--interval", type=float, default=3.0, help="seconds each fixture stays up")
    s.add_argument("--countdown", type=float, default=10.0, help="seconds to aim before the first fixture")
    c = sub.add_parser("score", help="read every source the same way and score it")
    c.add_argument("dir")
    c.add_argument("camera", nargs="+", help="camera photos or videos, or folders of them")
    c.add_argument("--ocr", default="auto", help="text reader: auto, rapidocr, apple_vision, tesseract")
    c.add_argument("--out", default=None, help="folder for report.md and fields.jsonl")
    y = sub.add_parser("synth", help="simulated camera photos of every fixture (the synthetic dataset)")
    y.add_argument("dir")
    y.add_argument("--profiles", default="phone-nominal", help="camera_sim profiles, comma separated")
    y.add_argument("--seed", type=int, default=1, help="the rig's seed (pose, optics, lamp)")
    y.add_argument("--out", default=None, help="folder (default DIR/synthetic); one subfolder per profile")
    args = ap.parse_args()
    if args.cmd == "make":
        n = make(args.dir, args.layouts.split(","), args.hands, args.seed, args.players)
        print(f"{n} fixtures in {args.dir}")
    elif args.cmd == "show":
        print(show(args.dir, args.interval, args.countdown))
    elif args.cmd == "synth":
        print(synth(args.dir, args.profiles.split(","), args.seed, args.out))
    else:
        print(score(args.dir, args.camera, args.ocr, args.out))


if __name__ == "__main__":
    main()
