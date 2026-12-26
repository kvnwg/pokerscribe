"""Manual ground-truth labels for free-form camera photos (docs/research/CAPTURE_REQUIREMENTS.md,
R13 and the saved-photo benchmark, Deliverable 2).

tools/camera_bench.py scores photos that carry four ArUco markers, which place the table for it.
Many photos can't be framed that way (247 Free Poker, or any photo taken without the marker
frame). This module is the free-form path: a human writes one JSON label per image (or per video,
with a frame timestamp), giving the field values and where the screen and the seat plates are, and
the benchmark (tools/camera_photo_bench.py) reads each labeled image through the UNCHANGED
FrameNormalizer and recognizer and scores it with tools/fieldscore.py.

The label is plain JSON a person can write by looking at the photo. The committed example set
(app/tests/data/camera_photo_fixtures/) is generated from our own demo table and camera_sim, in
exactly this schema, so the benchmark and its test run in CI with no external files.

One label (schema "pokerscribe-camera-label/1"):

    {
      "schema": "pokerscribe-camera-label/1",
      "image": "IMG_0000.png",          # the photo, beside the label
      "source": "demo_table/wireframe",  # provenance (our own inputs only; never a real-money client)
      "table_size": [W, H],              # the reader's picture size (the table, screen pixels)
      "unit": 1.0,                       # screen amount = game amount * unit
      "show_bets": true,
      "phase": "play",                   # or "between" (no board, bets or action)
      "hero_turn": true,
      "video_time_s": 12.5,              # optional: the second in a video this label is for
      "normalize": {                     # optional: how to flatten the screen in the photo
        "corners": [[x,y],[x,y],[x,y],[x,y]],   # the screen's 4 corners in the photo (tl,tr,br,bl)
        "screen_size": [DW, DH]          # the flattened screen size
      },
      "table_rect": [x, y, w, h],        # the table's rect inside the flattened screen
      "seats": [                         # seat 0 is the hero; order matches the plates
        {"name":"You","stack":200.0,"bet":0.0,"folded":false,"position":"BTN",
         "is_hero":true,"plate":[cx,cy,w,h],"cards":["As","Kd"]},
        ...
      ],
      "board": ["2c","7h","Ts"],
      "pot": 30.0,
      "acting_seat": 3,                  # screen seat index, or null
      "to_call": 2.0                     # null off the hero's turn
    }

Coordinates: the plates and `table_rect` are in the flattened screen's pixels (the same frame the
reader sees after normalisation); `normalize.corners` are in the raw photo's pixels. Without a
`normalize` block the whole photo is taken to be the table already (no geometric straightening,
so before and after are the same): useful for an already-cropped screenshot.

This module only describes and loads labels and builds the truth objects tools/fieldscore.py
wants; it reads no cards and decides nothing.
"""
from __future__ import annotations

import json
import math
import os
from types import SimpleNamespace
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np

SCHEMA = "pokerscribe-camera-label/1"


# ------------------------------------------------------------------ load
def load_label(path: str) -> dict:
    with open(path) as fh:
        data = json.load(fh)
    if data.get("schema") != SCHEMA:
        raise ValueError(f"{path}: not a {SCHEMA} label (schema {data.get('schema')!r})")
    for key in ("image", "table_size", "seats"):
        if key not in data:
            raise ValueError(f"{path}: label is missing {key!r}")
    return data


def find_labels(folder: str) -> List[str]:
    """Every *.json label in a folder, in name order."""
    return sorted(os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith(".json"))


# ------------------------------------------------------------------ truth objects for fieldscore
def build_truth(label: dict):
    """The duck-typed truth objects tools/fieldscore.score_frame reads: a hand `h` (seats, pot,
    the current bet, a position(i) method) and a `view` (hero cards, board, acting seat, phase),
    plus the seat plates, unit, show_bets, hero_turn and phase. The same shape score_frame gets
    from the demo table, so the one scorer is used unchanged."""
    seats_in = label["seats"]
    positions = [s.get("position") for s in seats_in]
    seats = []
    for s in seats_in:
        seats.append(SimpleNamespace(name=s.get("name"), stack=float(s["stack"]), bet=float(s.get("bet", 0.0)),
                                     folded=bool(s.get("folded", False)),
                                     cards=tuple(s.get("cards") or ()), all_in=bool(s.get("all_in", False))))
    hero_bet = seats[0].bet if seats else 0.0
    to_call = label.get("to_call")
    current = (float(to_call) + hero_bet) if to_call is not None else max((s.bet for s in seats), default=0.0)
    h = SimpleNamespace(seats=seats, pot=float(label.get("pot", 0.0)), current=float(current),
                        button=next((i for i, s in enumerate(seats_in) if s.get("position") == "BTN"), 0),
                        position=(lambda pos: (lambda i: pos[i]))(positions))
    phase = label.get("phase", "play")
    hero = seats_in[0] if seats_in else {}
    view = SimpleNamespace(hero_cards=list(hero.get("cards") or []) if phase != "between" and not seats[0].folded
                           else [],
                           board=list(label.get("board") or []) if phase != "between" else [],
                           acting=label.get("acting_seat"), phase_play=phase != "between",
                           hand_no=label.get("hand", 0))
    plates = [tuple(s["plate"]) for s in seats_in if s.get("plate") is not None]
    return {"h": h, "view": view, "plates": plates, "unit": float(label.get("unit", 1.0)),
            "show_bets": bool(label.get("show_bets", True)), "hero_turn": bool(label.get("hero_turn", False)),
            "phase": phase}


# ------------------------------------------------------------------ geometry: before and after
def _screen_to_image_h(corners, screen_size) -> np.ndarray:
    from app.capture.normalize import outer_corners

    return cv2.getPerspectiveTransform(outer_corners(screen_size).astype(np.float32),
                                        np.asarray(corners, dtype=np.float32).reshape(4, 2))


def _map_plates(plates, offset=(0.0, 0.0), H=None) -> List[Tuple[float, float, float, float]]:
    """Plates (cx, cy, w, h) in one frame mapped to another (through H, then minus offset)."""
    out = []
    for cx, cy, w, h in plates:
        q = np.array([[cx - w / 2, cy - h / 2], [cx + w / 2, cy - h / 2], [cx + w / 2, cy + h / 2],
                      [cx - w / 2, cy + h / 2]], dtype=np.float64)
        if H is not None:
            q = cv2.perspectiveTransform(q[None], H)[0]
        q = q - np.asarray(offset)
        out.append(((q[:, 0].min() + q[:, 0].max()) / 2, (q[:, 1].min() + q[:, 1].max()) / 2,
                    q[:, 0].max() - q[:, 0].min(), q[:, 1].max() - q[:, 1].min()))
    return out


def normalized_and_raw(image: np.ndarray, label: dict, gate=None):
    """Both reader inputs for one labeled photo, with the same unchanged pipeline:

    - after: the photo flattened by the label's screen corners (app/capture/normalize), the table
      cut out at `table_rect`; its FrameQuality and the gate's verdict come with it.
    - before: the photo cut to the table's bounding box, not straightened (the plates mapped in).

    Without a `normalize` block the whole photo is the table (no straightening); before == after.
    Returns a dict per configuration: image (or None if the gate refused it), plates, quality, reasons.
    """
    from app.capture.normalize import (Calibration, FrameNormalizer, QualityGate, measure, outer_corners,
                                        warp_to_screen)

    gate = gate if gate is not None else QualityGate()
    norm = label.get("normalize")
    table_rect = label.get("table_rect")
    table_plates = [tuple(s["plate"]) for s in label["seats"] if s.get("plate") is not None]
    if not norm or not norm.get("corners"):
        # the photo is the table already: measure it, no geometric change
        q = measure(image, image, 0.0, None)
        both = {"image": image, "plates": table_plates, "quality": q.to_json(), "reasons": gate.check(q)}
        return {"after": dict(both), "before": dict(both)}

    corners = norm["corners"]
    screen_size = tuple(norm["screen_size"])
    tx, ty, tw, th = table_rect if table_rect else (0, 0, screen_size[0], screen_size[1])
    # after: flatten the whole screen, measure quality there, then cut the table out
    cal = Calibration.from_corners(corners, screen_size)
    nf = FrameNormalizer(cal, gate=gate).normalize(image)
    flat = nf.image
    after_img = np.ascontiguousarray(flat[int(ty):int(ty + th), int(tx):int(tx + tw)])
    after = {"image": None if nf.reasons else after_img, "plates": table_plates,
             "quality": nf.quality.to_json(), "reasons": list(nf.reasons)}
    # before: cut the table's bounding box from the raw photo, map the plates into it
    H = _screen_to_image_h(corners, screen_size)
    tc = cv2.perspectiveTransform((outer_corners((tw, th)) + [tx, ty])[None].astype(np.float64), H)[0]
    ih, iw = image.shape[:2]
    x0, y0 = int(max(0, math.floor(tc[:, 0].min()))), int(max(0, math.floor(tc[:, 1].min())))
    x1, y1 = int(min(iw, math.ceil(tc[:, 0].max()))), int(min(ih, math.ceil(tc[:, 1].max())))
    if x1 - x0 < 16 or y1 - y0 < 16:
        before = {"image": None, "plates": [], "quality": after["quality"], "reasons": ["table not in the photo"]}
    else:
        screen_plates = [(cx + tx, cy + ty, w, h) for cx, cy, w, h in table_plates]
        before = {"image": np.ascontiguousarray(image[y0:y1, x0:x1]),
                  "plates": _map_plates(screen_plates, offset=(x0, y0), H=H),
                  "quality": after["quality"], "reasons": []}
    return {"after": after, "before": before}
