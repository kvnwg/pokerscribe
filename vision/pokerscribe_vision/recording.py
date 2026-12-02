"""Read a recording: only the frames where the table changed, into a log of raw observations.

    python -m pokerscribe_vision recording VIDEO --out observations.jsonl [--profile P]

A poker table holds still most of the time, so most frames of a recording repeat the one before.
`distinct_frames` keeps a frame only when part of the table changed, and only once the change
has settled (cards sliding in, chips moving: the frames in between are no table state anyone
saw for long). Each kept frame is read with the engine and written as one line of JSON:

    {"t": seconds, "frame": index, "changed": fraction of tiles, "result": FrameResult.to_dict()}

The log holds what the reader saw, untouched. Working out what happened in the hand (who
checked, folded, bet) is a later step that reads this log and adds its conclusions beside the
observations, never over them (docs/research/VISION_PLAN.md).

Recordings of finished sessions only, with the player's consent and within the platform's
terms (rule 4a, docs/research/README.md). This reads files; it captures nothing.
"""
from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterator, Optional, Tuple, Union

import numpy as np

TILE = 16  # the frame is compared on a grid of tiles this many pixels wide (at the small size)
SMALL_W = 320  # compared at this width


@dataclass
class ChangeSettings:
    tile_diff: float = 12.0  # mean difference of the most changed colour (0-255) for a tile to count as changed
    min_tiles: int = 1  # a frame is new when at least this many tiles changed
    settle_frames: int = 2  # ...and the next frames sampled show no further change
    sample_every: float = 0.2  # seconds between frames looked at


def _small(img: np.ndarray) -> np.ndarray:
    import cv2

    h, w = img.shape[:2]
    s = SMALL_W / float(w)
    # in colour: a red chip on green felt has the felt's grey
    return cv2.resize(img, (SMALL_W, max(1, int(round(h * s)))), interpolation=cv2.INTER_AREA).astype(np.float32)


def changed_tiles(a: np.ndarray, b: np.ndarray, tile_diff: float = 12.0) -> np.ndarray:
    """Boolean grid: which tiles of two small frames differ (the most changed colour channel)."""
    d = np.abs(a - b)
    if d.ndim == 3:
        d = d.max(axis=2)
    h, w = d.shape
    gh, gw = h // TILE, w // TILE
    d = d[: gh * TILE, : gw * TILE].reshape(gh, TILE, gw, TILE).mean(axis=(1, 3))
    return d > tile_diff


def distinct_frames(source: Union[str, Path, Iterator[Tuple[float, np.ndarray]]],
                    settings: Optional[ChangeSettings] = None,
                    crop: Optional[Callable[[np.ndarray], np.ndarray]] = None
                    ) -> Iterator[Tuple[float, int, np.ndarray, float]]:
    """(time, frame index, frame, fraction of tiles changed) for each settled new table state.

    `source`: a video path, or an iterator of (time, frame). `crop`: a function applied before
    comparing (the table area: a broadcast's moving webcams must not count as changes)."""
    st = settings or ChangeSettings()
    frames = _video(source, st.sample_every) if isinstance(source, (str, Path)) else source
    kept = None  # small copy of the last frame kept
    pending = None  # a changed frame waiting to settle: (t, i, frame, small, fraction)
    prev = None
    still = 0
    for i, (t, frame) in enumerate(frames):
        area = crop(frame) if crop else frame
        small = _small(area)
        if kept is None:
            kept = small
            yield t, i, frame, 1.0
            prev = small
            continue
        moving = prev is not None and changed_tiles(prev, small, st.tile_diff).sum() >= st.min_tiles
        prev = small
        if moving:
            pending, still = None, 0  # still changing: wait for it to stop
            continue
        diff = changed_tiles(kept, small, st.tile_diff)
        if diff.sum() < st.min_tiles:
            pending, still = None, 0
            continue
        if pending is None:
            pending, still = (t, i, frame, small, float(diff.mean())), 1
        else:
            still += 1
        if still >= st.settle_frames:
            pt, pi, pframe, psmall, frac = pending
            kept = psmall
            pending, still = None, 0
            yield pt, pi, pframe, frac


def _video(path: Union[str, Path], every: float) -> Iterator[Tuple[float, np.ndarray]]:
    import cv2

    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise OSError(f"could not open the recording {path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    step = max(1, int(round(every * fps)))
    n = 0
    try:
        while True:
            ok = cap.grab()
            if not ok:
                break
            if n % step == 0:
                ok, frame = cap.retrieve()
                if not ok:
                    break
                yield n / fps, frame
            n += 1
    finally:
        cap.release()


def read_recording(path: Union[str, Path], out: Union[str, Path], engine, profile=None,
                   settings: Optional[ChangeSettings] = None, log=print) -> dict:
    """Read the distinct frames of a recording and write the observation log. Returns a
    summary: frames looked at, frames read, time taken."""
    crop = None
    if profile is not None and profile.crop:
        x0, y0, x1, y1 = profile.crop

        def crop(img, x0=x0, y0=y0, x1=x1, y1=y1):
            h, w = img.shape[:2]
            return img[int(y0 * h): int(y1 * h), int(x0 * w): int(x1 * w)]
    st = settings or ChangeSettings()
    looked = 0

    def counted(frames):
        nonlocal looked
        for item in frames:
            looked += 1
            yield item

    start = time.perf_counter()
    read = 0
    read_ms = []
    with open(out, "w") as fh:
        for t, i, frame, frac in distinct_frames(counted(_video(path, st.sample_every)), st, crop):
            t0 = time.perf_counter()
            fr = engine.recognize(frame, frame_id=f"t{t:.2f}")
            read_ms.append(1000 * (time.perf_counter() - t0))
            fh.write(json.dumps({"t": round(t, 3), "frame": i, "changed": round(frac, 4),
                                 "result": fr.to_dict(include_debug=False)}) + "\n")
            read += 1
            if log and read % 10 == 0:
                log(f"  {read} frames read ({looked} looked at, {t:.0f} s into the recording)")
    return {"looked_at": looked, "read": read, "seconds": round(time.perf_counter() - start, 1),
            "read_ms_median": float(np.median(read_ms)) if read_ms else None, "out": str(out)}


def load_observations(path: Union[str, Path]):
    """The observation log back as (time, frame index, FrameResult) tuples."""
    from .schema import FrameResult

    out = []
    for line in Path(path).read_text().splitlines():
        if line.strip():
            d = json.loads(line)
            out.append((d["t"], d["frame"], FrameResult.from_dict(d["result"])))
    return out
