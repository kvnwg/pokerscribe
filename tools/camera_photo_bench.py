"""Free-form saved-photo recognition benchmark (docs/research/CAPTURE_REQUIREMENTS.md, R13,
Deliverable 2).

tools/camera_bench.py scores marker-framed photos. This scores photos with no markers, placed by a
human-written ground-truth label (tools/camera_labels.py) instead. Every labeled image goes
through the UNCHANGED FrameNormalizer and the UNCHANGED recognizer, and is scored by the one
scorer, tools/fieldscore.py. Nothing here changes the reader, the OCR or the camera pipeline.

    python tools/camera_photo_bench.py generate DIR [--profiles uvc-clean,phone-nominal] [--layouts ...]
    python tools/camera_photo_bench.py score    DIR [--ocr auto] [--out REPORT_DIR]

generate  makes a tiny example set from OUR OWN demo table and camera_sim: a photo and its label
          (the same schema a person writes), so the benchmark and its test run in CI with no
          external files. Never ingests a real-money client (hard constraint; R-a is gated).
score     reads every label in DIR, runs its image through the pipeline with normalisation off
          (the photo cut to the table) and on (flattened by the labeled screen corners), scores
          each field correct / incorrect (confident) / missing (false positives apart), and
          reports per field and overall, broken down by glare and blur buckets from FrameQuality,
          and before vs after normalisation.

A field is correct, incorrect (a value read that isn't the truth), missing (truth on the table,
nothing read) or a false positive (read where the table shows nothing). Accuracy is over every
submitted label; a gate-refused image is an empty read, so refusing can't raise the figure.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from types import SimpleNamespace
from typing import Dict, List, Optional

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2  # noqa: E402
import numpy as np  # noqa: E402

from tools.camera_labels import SCHEMA, build_truth, find_labels, load_label, normalized_and_raw  # noqa: E402
from tools.fieldscore import CORRECT, FALSE_POSITIVE, INCORRECT, MISSING, Tally, outcome4  # noqa: E402

CONFIGS = ("before", "after")  # normalisation off, on


# ------------------------------------------------------------------ quality buckets
def blur_bucket(blur: float, edge: float = 3.0) -> str:
    if not np.isfinite(blur):
        return "blurred"
    if blur <= 1.5:
        return "sharp (<=1.5)"
    if blur <= edge:
        return f"soft (<={edge:g})"
    return f"blurred (>{edge:g})"


def glare_bucket(glare: float, edge: float = 0.02) -> str:
    if glare <= 1e-6:
        return "none"
    if glare <= edge:
        return f"low (<={edge:g})"
    return f"high (>{edge:g})"


# ------------------------------------------------------------------ score
def _read_score(scribe, shim, img, plates, truth):
    from app.poker.calculator import pot_for_odds
    from tools.fieldscore import score_frame, unread_frame
    from tools.selftest import Run

    if img is None:
        sc = unread_frame(truth["h"], truth["view"], plates, truth["unit"], truth["hero_turn"],
                          truth["show_bets"], pot_for_odds)
        return sc, 0.0
    t = time.perf_counter()
    res, _info, _adv = Run.read_picture(shim, scribe, img, truth["view"], truth["h"], truth["hero_turn"],
                                        truth["phase"])
    dt = time.perf_counter() - t
    sc = score_frame(res.state, res.layout, plates, truth["h"], truth["view"], truth["unit"],
                     truth["hero_turn"], truth["show_bets"], pot_for_odds)
    return sc, dt


def _fresh_scribe(ocr):
    import tempfile

    from tools.selftest import Scribe

    learned = tempfile.mkdtemp(prefix="camera-photo-bench-")
    scribe = Scribe(learned)
    if ocr is not None:
        scribe.rec.ocr = ocr
    return scribe, learned


@dataclass
class ConfigResult:
    tally: Tally = field(default_factory=Tally)  # every submitted label (refused = empty read)
    refused: int = 0
    submitted: int = 0
    read_s: List[float] = field(default_factory=list)


def score_labels(folder: str, ocr=None, gate=None, progress=None):
    """Read every labeled image in `folder` with normalisation off and on, scored by field.

    Returns (results, buckets, per_image): results[config] is a ConfigResult; buckets maps a
    quality bucket name to a Tally (on the normalised read); per_image is a list of per-image rows
    for the detail file."""
    import shutil

    from app.vision.ocr import FallbackOcr

    ocr = ocr or FallbackOcr("auto")
    labels = find_labels(folder)
    if not labels:
        raise ValueError(f"no *.json labels in {folder}")
    rows = [(p, load_label(p)) for p in labels]
    # group by source so a reader learns cards across a session, as the app does
    by_source: Dict[str, List[tuple]] = defaultdict(list)
    for p, lab in rows:
        by_source[lab.get("source", "default")].append((p, lab))

    results = {c: ConfigResult() for c in CONFIGS}
    buckets: Dict[str, Tally] = defaultdict(Tally)
    per_image: List[dict] = []
    shim = SimpleNamespace(rep=SimpleNamespace(c=Counter()))
    done = 0
    for source, items in by_source.items():
        scribes = {c: _fresh_scribe(ocr) for c in CONFIGS}
        try:
            for p, lab in items:
                img = cv2.imread(os.path.join(folder, lab["image"]), cv2.IMREAD_COLOR)
                if img is None:
                    raise ValueError(f"{p}: can't read image {lab['image']!r}")
                truth = build_truth(lab)
                pix = normalized_and_raw(img, lab, gate=gate)
                row = {"label": os.path.basename(p), "image": lab["image"], "source": source}
                for cfg in CONFIGS:
                    part = pix[cfg]
                    sc, dt = _read_score(scribes[cfg][0], shim, part["image"], part["plates"], truth)
                    r = results[cfg]
                    r.submitted += 1
                    r.refused += part["image"] is None
                    if part["image"] is not None:
                        r.read_s.append(dt)
                    r.tally.add(sc)
                    row[cfg] = {"complete": sc.complete, "refused": part["image"] is None,
                                "problems": [{"field": f.name, "index": str(f.key[1]), "outcome": outcome4(f),
                                              "read": f.read, "truth": f.truth}
                                             for f in sc.fields if f.outcome != CORRECT]}
                    if cfg == "after":
                        q = part["quality"] or {}
                        bb, gb = blur_bucket(q.get("blur", float("nan"))), glare_bucket(q.get("glare", 0.0))
                        buckets[f"blur: {bb}"].add(sc)
                        buckets[f"glare: {gb}"].add(sc)
                        row["quality"] = q
                        row["reasons"] = part["reasons"]
                per_image.append(row)
                done += 1
                if progress and done % 10 == 0:
                    progress(done)
        finally:
            for _s, learned in scribes.values():
                shutil.rmtree(learned, ignore_errors=True)
    return results, buckets, per_image


# ------------------------------------------------------------------ report
def _overall(tally: Tally):
    c = tally.total()
    n = max(1, sum(c.values()))
    return 100 * c[CORRECT] / n, c[INCORRECT], c[MISSING]


def _pct(values, scale=1000.0):
    if not values:
        return "-"
    a = np.asarray(values, dtype=float) * scale
    return " / ".join(f"{np.percentile(a, q):.1f}" for q in (50, 95))


def report(folder, results, buckets, ocr_name) -> str:
    out = ["# Free-form saved-photo recognition benchmark (R13, Deliverable 2)", "",
           f"- made on: {platform.platform()}, Python {platform.python_version()}",
           f"- labels: {folder}", f"- text reader (both configurations): {ocr_name}",
           "- our own inputs only (demo table / 247 / camera_sim); no real-money client (R-a is gated).",
           "- External validity: these numbers do NOT establish recognition accuracy on any commercial "
           "client (domain gap: rendering, themes, anti-aliasing, animations). Never present our-own-data "
           "success as commercial-client accuracy. A held-out verdict is a separate capture session, not a "
           "fresh seed. (CAPTURE_REQUIREMENTS.md section 6, External validity.)", "",
           "## Every submitted label, before vs after normalisation", "",
           "before: the photo cut to the table, not straightened. after: flattened by the labeled "
           "screen corners. A gate-refused image is an empty read.", "",
           "| Config | images read | accuracy | incorrect | missing | refused | read ms p50/p95 |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for cfg in CONFIGS:
        r = results[cfg]
        acc, inc, mis = _overall(r.tally)
        out.append(f"| {cfg} | {r.submitted - r.refused}/{r.submitted} | {acc:.2f}% | {inc} | {mis} | "
                   f"{r.refused} | {_pct(r.read_s)} |")
    out.append("")
    # per field, both configs
    out += ["## Accuracy by field", "", "| Field | before | after |", "| --- | ---: | ---: |"]
    from tools.fieldscore import FIELDS

    names = [n for n in FIELDS if any(n in results[c].tally.counts for c in CONFIGS)]
    for n in names + ["overall"]:
        cells = []
        for cfg in CONFIGS:
            c = results[cfg].tally.total() if n == "overall" else results[cfg].tally.counts.get(n, Counter())
            tot = sum(c.values())
            cells.append(f"{100 * c[CORRECT] / tot:.2f}%" if tot else "-")
        out.append(f"| {n} | " + " | ".join(cells) + " |")
    out.append("")
    # buckets (after)
    out += ["## After normalisation, by glare and blur bucket (FrameQuality)", "",
            "Accuracy of the normalised read, split by the quality of the normalised image.", "",
            "| Bucket | fields | accuracy | incorrect | missing |", "| --- | ---: | ---: | ---: | ---: |"]
    for b in sorted(buckets):
        acc, inc, mis = _overall(buckets[b])
        out.append(f"| {b} | {sum(buckets[b].total().values())} | {acc:.2f}% | {inc} | {mis} |")
    out.append("")
    out += ["## The one scorer, per field (after)", "", results["after"].tally.table("Field"), ""]
    return "\n".join(out)


# ------------------------------------------------------------------ generate examples
def generate_examples(out_dir: str, profiles=("uvc-clean", "phone-nominal"), layout_names=("wireframe",),
                      hands: int = 1, seed: int = 1, limit: int = 3) -> int:
    """A tiny committed example set from our own demo table and camera_sim: for a few fixtures, a
    simulated photo of the table on a desktop and its label (the schema a person would write)."""
    from app.tests.camera_sim import CameraRig, profile
    from tools.calibration_bench import collect_fixtures

    os.makedirs(out_dir, exist_ok=True)
    fixtures = collect_fixtures(list(layout_names), hands, seed, players=6)
    # a spread of fixtures: prefer ones on the hero's turn, then any play phase (chosen by index,
    # never by comparing fixture dicts, which hold numpy arrays)
    order = [fx for fx in fixtures if fx["hero_turn"]] + [fx for fx in fixtures if fx["phase"] == "play"] + fixtures
    chosen, seen = [], set()
    for fx in order:
        if fx["index"] not in seen:
            seen.add(fx["index"])
            chosen.append(fx)
        if len(chosen) >= limit:
            break
    n = 0
    rigs: Dict[tuple, CameraRig] = {}
    for prof_name in profiles:
        for fx in chosen:
            size = fx["size"]
            key = (prof_name, size)
            if key not in rigs:
                rigs[key] = CameraRig(profile(prof_name), seed, size)
            rig = rigs[key]
            shot = rig.shoot(fx["drawn"], frame=fx["index"])
            stem = f"IMG_{prof_name}_{fx['index']:03d}"
            # a phone photo is a noisy full-sensor frame: save it as JPEG (as a phone would), so the
            # committed example set stays small; the clean UVC frame keeps PNG.
            ext, params = (".jpg", [cv2.IMWRITE_JPEG_QUALITY, 92]) if rig.profile.kind == "phone" else (".png", [])
            cv2.imwrite(os.path.join(out_dir, stem + ext), shot.frame, params)
            label = _label_from_fixture(fx, shot, rig, stem + ext, prof_name)
            with open(os.path.join(out_dir, stem + ".json"), "w") as fh:
                json.dump(label, fh, indent=2)
            n += 1
    return n


def _label_from_fixture(fx, shot, rig, image_name, profile_name) -> dict:
    h, view = fx["h"], fx["view"]
    hero = h.seats[0]
    to_call = None
    if fx["hero_turn"]:
        to_call = round(min(max(0.0, h.current - hero.bet), hero.stack), 2)
    seats = []
    for i, s in enumerate(h.seats):
        cards = list(view.hero_cards) if i == 0 else None
        seats.append({"name": s.name, "stack": round(s.stack, 2), "bet": round(s.bet, 2),
                      "folded": bool(s.folded), "position": h.position(i), "is_hero": i == 0,
                      "all_in": bool(getattr(s, "all_in", False)),
                      "plate": [round(float(v), 1) for v in fx["meta"]["plates"][i]] if i < len(fx["meta"]["plates"])
                      else None, "cards": cards})
    corners = [[round(float(x), 1), round(float(y), 1)] for x, y in rig.desktop_corners()]
    return {"schema": SCHEMA, "image": image_name, "source": f"demo_table/{fx['layout']}/{profile_name}",
            "table_size": list(fx["size"]), "unit": fx["unit"], "show_bets": bool(fx["show_bets"]),
            "phase": fx["phase"], "hero_turn": bool(fx["hero_turn"]), "hand": view.hand_no,
            "normalize": {"corners": corners, "screen_size": list(rig.desktop_size)},
            "table_rect": [int(v) for v in rig.table_rect],
            "seats": seats, "board": list(view.board) if fx["phase"] != "between" else [],
            "pot": round(h.pot, 2), "acting_seat": view.acting, "to_call": to_call}


# ------------------------------------------------------------------ main
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate", help="make a tiny example set from our own demo table")
    g.add_argument("dir")
    g.add_argument("--profiles", default="uvc-clean,phone-nominal")
    g.add_argument("--layouts", default="wireframe")
    g.add_argument("--hands", type=int, default=1)
    g.add_argument("--seed", type=int, default=1)
    g.add_argument("--limit", type=int, default=3)
    s = sub.add_parser("score", help="read every labeled image and score it")
    s.add_argument("dir")
    s.add_argument("--ocr", default="auto")
    s.add_argument("--out", default=None, help="folder for README.md and per_image.jsonl")
    args = ap.parse_args()
    if args.cmd == "generate":
        n = generate_examples(args.dir, args.profiles.split(","), args.layouts.split(","), args.hands,
                              args.seed, args.limit)
        print(f"{n} example photos and labels in {args.dir}")
    else:
        from app.vision.ocr import FallbackOcr

        ocr = FallbackOcr(args.ocr)
        results, buckets, per_image = score_labels(args.dir, ocr=ocr,
                                                    progress=lambda n: print(f"{n} images", file=sys.stderr))
        text = report(args.dir, results, buckets, ocr.name)
        if args.out:
            os.makedirs(args.out, exist_ok=True)
            with open(os.path.join(args.out, "README.md"), "w") as fh:
                fh.write(text + "\n")
            with open(os.path.join(args.out, "per_image.jsonl"), "w") as fh:
                for row in per_image:
                    fh.write(json.dumps(row, default=str) + "\n")
        print(text)


if __name__ == "__main__":
    main()
