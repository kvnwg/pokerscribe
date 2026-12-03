"""Calibration benchmark (docs/research/CAPTURE_REQUIREMENTS.md, Stages D and E).

Two things, both at $0 in the container, both through the one unchanged reader and the one scorer:

- Stage D, a recognition-region acceptance check (`recognition_region_check`): normalise a known
  demo-table picture with a calibration and read it with the UNCHANGED TableRecognizer, then
  confirm the key fields read correctly. A pixel round-trip (test_camera.py) says the warp is
  right; this says the reader can still read what the warp produced, which is what a calibration
  is actually for.

- Stage E, the report (`run_bench` / `python tools/calibration_bench.py report`): over camera_sim
  profiles and seeds, the calibration's corner RMS error against the truth, recognition accuracy
  BEFORE vs AFTER perspective normalisation (the same camera frames, normalise off vs on), and the
  latency of each step (warp, tone, quality, recognise; p50/p95). Written to
  docs/research/runs/capture_bench/<date>_calibration/README.md.

Nothing here changes the reader, the OCR or the camera pipeline. It imports the reader
(tools/selftest.Scribe) and the scorer (tools/fieldscore); it is a benchmark tool, so it is not
under app/capture (which may not import recognition; app/tests/test_camera.py checks that).

The "off vs on" pair is the same split as tools/camera_bench.py's camera (cropped) vs camera
(straightened), and tools/capture_channels.py's camera:PROFILE:raw vs camera:PROFILE:

    off  the camera's own frame cut to the table's box, not straightened (configuration A)
    on   the frame flattened by the calibration's homography, the table cut out (configuration B)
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
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np  # noqa: E402

from tools.fieldscore import CORRECT, INCORRECT, MISSING, Tally, outcome4  # noqa: E402

CAMERA_SEEDS_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                 "app", "tests", "data", "camera_seeds.json")

# The fields a calibration acceptance check insists on (Stage D): the cards, the money and the
# action indicators the advice reads. "seat" (the name) and "in hand" are not required: names are
# not needed for a decision, and folded flags are read from the plates the same way regardless of
# the warp.
KEY_FIELDS = ("hero rank", "hero suit", "board rank", "board suit", "board count", "stack", "bet",
              "pot", "position", "acting seat", "to call", "hero to act")


def camera_seeds() -> Dict[str, List[int]]:
    with open(CAMERA_SEEDS_PATH) as fh:
        data = json.load(fh)
    return {"development": list(data["development"]), "measurement": list(data["measurement"])}


# ------------------------------------------------------------------ fixtures
def collect_fixtures(layout_names: List[str], hands: int, seed: int, players: int = 6) -> List[dict]:
    """Play the self-test's simulator table and keep each picture as drawn with its truth, in
    memory (the same data tools/camera_bench.py `make` writes to disk)."""
    from app.tests.demo_table import for_players, layouts
    from tools.selftest import Run

    out: List[dict] = []

    def on_frame(run, drawn, drawn_meta, _img, _meta, _cap, h, view, _res, _info, _adv, _score, hero_turn):
        import copy
        out.append({"index": len(out), "layout": run.lay.name, "drawn": drawn,
                    "phase": "play" if view.phase_play else "between", "hero_turn": hero_turn,
                    "h": copy.deepcopy(h), "view": copy.deepcopy(view), "meta": copy.deepcopy(drawn_meta),
                    "unit": run.lay.unit, "show_bets": run.lay.show_bets,
                    "size": (drawn.shape[1], drawn.shape[0])})

    lays = layouts()
    for name in layout_names:
        lay = for_players(lays[name], players)
        if lay is None:
            continue
        Run(lay, seed, None, 0.0, players, on_frame=on_frame, hero_follows_truth=True).go(hands)
    return out


# ------------------------------------------------------------------ reading one picture
def _read_score(scribe, shim, img, plates, fx):
    """Read `img` with the unchanged reader (confirming cards as the app does) and score it, or an
    empty read if `img` is None (the gate refused the frame)."""
    from app.poker.calculator import pot_for_odds
    from tools.fieldscore import score_frame, unread_frame
    from tools.selftest import Run

    if img is None:
        sc = unread_frame(fx["h"], fx["view"], plates, fx["unit"], fx["hero_turn"], fx["show_bets"], pot_for_odds)
        return sc, 0.0
    t = time.perf_counter()
    res, _info, _adv = Run.read_picture(shim, scribe, img, fx["view"], fx["h"], fx["hero_turn"], fx["phase"])
    dt = time.perf_counter() - t
    sc = score_frame(res.state, res.layout, plates, fx["h"], fx["view"], fx["unit"], fx["hero_turn"],
                     fx["show_bets"], pot_for_odds)
    return sc, dt


def _fresh_scribe():
    import tempfile

    from app.vision.ocr import FallbackOcr
    from tools.selftest import Scribe

    learned = tempfile.mkdtemp(prefix="calibration-bench-")
    scribe = Scribe(learned)
    scribe.rec.ocr = FallbackOcr("auto")
    return scribe, learned


# ------------------------------------------------------------------ Stage D: acceptance check
@dataclass
class RegionCheck:
    passed: bool
    checked: int  # key fields the reader read correctly on the drawn picture (the ones at stake)
    regressions: List[Tuple]  # (field, index, camera outcome, read, truth): correct drawn, wrong normalised
    correct_both: int  # key fields correct on both the drawn picture and the normalised camera one
    refused: int  # fixtures the gate refused (counted as missing)
    note: str = ""


def recognition_region_check(profile_name: str = "uvc-clean", seed: int = 1, layout_names=("wireframe",),
                             hands: int = 1, players: int = 6, require=KEY_FIELDS,
                             fixtures: Optional[List[dict]] = None) -> RegionCheck:
    """Read known demo tables twice with the UNCHANGED recognizer, as the self-test's ground
    truth: once from the picture as drawn (the reader's own baseline) and once from the same
    picture normalised through `profile_name`'s calibration. The check passes when every key field
    the reader reads correctly on the drawn picture is still read correctly after normalisation.

    Comparing against the reader's own drawn read, not absolute truth, is deliberate: it isolates
    the calibration (does the warp preserve what the reader could read?) from the reader's own
    limits and from card-learning warm-up, which affect both reads equally. A pixel round-trip
    (test_camera.py) checks the warp's geometry; this checks that the reader can still read the
    result, which is what a calibration is for."""
    from tools.capture_channels import make_channel

    if fixtures is None:
        fixtures = collect_fixtures(list(layout_names), hands, seed, players)
    require = set(require)
    regressions: List[Tuple] = []
    refused = 0
    checked = 0
    correct_both = 0
    shim = SimpleNamespace(rep=SimpleNamespace(c=Counter()))
    by_layout: Dict[str, List[dict]] = defaultdict(list)
    for fx in fixtures:
        by_layout[fx["layout"]].append(fx)
    for lay, fxs in by_layout.items():
        cam = make_channel(f"camera:{profile_name}", seed=seed)
        direct = make_channel("direct")
        # parallel readers so card-learning state matches between the drawn and camera reads
        s_cam, learned_cam = _fresh_scribe()
        s_dir, learned_dir = _fresh_scribe()
        try:
            for fx in fxs:
                dimg, dmeta, _ = direct.acquire(fx["drawn"], fx["meta"])
                cimg, cmeta, _ = cam.acquire(fx["drawn"], fx["meta"])
                if cimg is None:
                    refused += 1
                dsc, _ = _read_score(s_dir, shim, dimg, dmeta.get("plates", fx["meta"]["plates"]), fx)
                csc, _ = _read_score(s_cam, shim, cimg, cmeta.get("plates", fx["meta"]["plates"]), fx)
                cam_by = csc.by_key()
                for f in dsc.fields:
                    if f.name not in require or f.outcome != CORRECT:
                        continue  # only fields the reader could read on the drawn picture are at stake
                    checked += 1
                    cf = cam_by.get(f.key)
                    if cf is not None and cf.outcome == CORRECT:
                        correct_both += 1
                    else:
                        regressions.append((f.name, str(f.key[1]), outcome4(cf) if cf else "missing",
                                            cf.read if cf else None, f.truth))
        finally:
            import shutil
            shutil.rmtree(learned_cam, ignore_errors=True)
            shutil.rmtree(learned_dir, ignore_errors=True)
    return RegionCheck(passed=not regressions, checked=checked, regressions=regressions,
                       correct_both=correct_both, refused=refused,
                       note=f"{profile_name} seed {seed}, {len(fixtures)} fixtures")


# ------------------------------------------------------------------ Stage E: the report
@dataclass
class ConfigResult:
    tally: Tally = field(default_factory=Tally)
    recognize_s: List[float] = field(default_factory=list)
    step_s: Dict[str, List[float]] = field(default_factory=lambda: defaultdict(list))
    refused: int = 0
    submitted: int = 0


@dataclass
class ProfileResult:
    corner_rms: List[float] = field(default_factory=list)  # per seed
    corner_max: List[float] = field(default_factory=list)
    off: ConfigResult = field(default_factory=ConfigResult)
    on: ConfigResult = field(default_factory=ConfigResult)
    blur: List[float] = field(default_factory=list)
    glare: List[float] = field(default_factory=list)


def _corner_error(profile_name: str, seed: int, size: Tuple[int, int]) -> Tuple[float, float]:
    """RMS and worst corner error (px) of the calibration's corners against the rig's truth."""
    from app.tests.camera_sim import CameraRig, profile

    rig = CameraRig(profile(profile_name), seed, size)
    cal = rig.calibrate()
    d = np.linalg.norm(np.asarray(cal.corners) - np.asarray(rig.desktop_corners()), axis=1)
    return float(np.sqrt(np.mean(d ** 2))), float(d.max())


def run_bench(profiles: List[str], seeds: List[int], layout_names: List[str], hands: int,
              players: int = 6, progress=None) -> Dict[str, ProfileResult]:
    """The Stage E measurement: for every profile and seed, the corner error, and the same camera
    frames read with normalisation off and on, scored and timed."""
    from tools.capture_channels import make_channel

    fixtures = collect_fixtures(layout_names, hands, seeds[0], players)
    sizes = {fx["size"] for fx in fixtures}
    results: Dict[str, ProfileResult] = {p: ProfileResult() for p in profiles}
    by_layout: Dict[str, List[dict]] = defaultdict(list)
    for fx in fixtures:
        by_layout[fx["layout"]].append(fx)
    shim = SimpleNamespace(rep=SimpleNamespace(c=Counter()))
    done = 0
    for profile_name in profiles:
        pr = results[profile_name]
        for seed in seeds:
            for size in sizes:
                rms, mx = _corner_error(profile_name, seed, size)
                pr.corner_rms.append(rms)
                pr.corner_max.append(mx)
            for cfg_name, raw in (("off", True), ("on", False)):
                cfg = pr.off if raw else pr.on
                for lay, fxs in by_layout.items():
                    channel = make_channel(f"camera:{profile_name}" + (":raw" if raw else ""), seed=seed)
                    scribe, learned = _fresh_scribe()
                    try:
                        for fx in fxs:
                            img, meta2, info = channel.acquire(fx["drawn"], fx["meta"])
                            cfg.submitted += 1
                            if img is None:
                                cfg.refused += 1
                            else:
                                for k, v in info.steps.items():
                                    cfg.step_s[k].append(v)
                                if not raw and info.quality:
                                    pr.blur.append(info.quality.get("blur", float("nan")))
                                    pr.glare.append(info.quality.get("glare", float("nan")))
                            sc, dt = _read_score(scribe, shim, img, meta2.get("plates", fx["meta"]["plates"]), fx)
                            if img is not None:
                                cfg.recognize_s.append(dt)
                            cfg.tally.add(sc)
                            done += 1
                            if progress and done % 50 == 0:
                                progress(done)
                    finally:
                        import shutil
                        shutil.rmtree(learned, ignore_errors=True)
    return results


def _pct(values: List[float], scale: float = 1.0) -> str:
    if not values:
        return "-"
    a = np.asarray(values, dtype=float) * scale
    return " / ".join(f"{np.percentile(a, q):.1f}" for q in (50, 95))


def _accuracy(tally: Tally) -> Tuple[float, int, int]:
    c = tally.total()
    n = max(1, sum(c.values()))
    return 100 * c[CORRECT] / n, c[INCORRECT], c[MISSING]


def report_text(results: Dict[str, ProfileResult], profiles, seeds, layout_names, hands, players,
                dev_seeds) -> str:
    out = ["# Calibration benchmark (Stages D and E)", "",
           f"- made on: {platform.platform()}, Python {platform.python_version()}",
           f"- profiles: {', '.join(profiles)}",
           f"- measurement seeds (camera_sim rigs): {seeds}",
           f"- layouts: {', '.join(layout_names)}; hands per layout: {hands}; players: {players}",
           "- all $0 in the container. Absolute latency is a container proxy; the real figure needs "
           "Kevin's Mac (criterion 6).", ""]
    out += ["## Pre-registration", "",
            "Thresholds were fixed before this run, on the development seeds "
            f"({dev_seeds}), and are not tuned on the measurement seeds above:", "",
            "- Camera-moved tolerance (Stage B): 6.0 px. Measured on the development seeds (phone-nominal, "
            "9 seeds): a steady rig re-fits its own screen corners to 0.0 px, and a changed pose moves a "
            "corner by at least 27.7 px (median 53 px; phone-hard at least 63 px). 6.0 px sits well above "
            "the fit's own noise and well below any real move. (The check needs the screen to sit inside the "
            "frame, so it is for a phone camera; a UVC device whose whole frame is the screen can't move "
            "within it.)",
            "- Quality gate thresholds: the QualityGate defaults (set on Stage 1's synthetic fixtures); "
            "unchanged here.",
            "- Stage D acceptance: every key field "
            f"({', '.join(KEY_FIELDS)}) read correctly on the accepted frames.", ""]

    out += ["## Calibration accuracy (corner error vs truth)", "",
            "The corners the calibration found against where the rig put the screen, over the "
            "measurement seeds (and picture sizes). RMS over the four corners, and the worst corner.", "",
            "| Profile | corner RMS (px) median / p95 | worst corner (px) |",
            "| --- | ---: | ---: |"]
    for p in profiles:
        pr = results[p]
        out.append(f"| {p} | {_pct(pr.corner_rms)} | {max(pr.corner_max) if pr.corner_max else 0:.1f} |")
    out.append("")

    out += ["## Recognition accuracy, before vs after normalisation", "",
            "The same camera frames, read with perspective normalisation off (the frame cut to the "
            "table, not straightened) and on (flattened by the calibration, then cut). Over every "
            "submitted picture, a gate-refused frame counting as an empty read.", "",
            "| Profile | off: accuracy | off: incorrect | off: missing | on: accuracy | on: incorrect | "
            "on: missing | refused (on) |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for p in profiles:
        pr = results[p]
        oa, oi, om = _accuracy(pr.off.tally)
        na, ni, nm = _accuracy(pr.on.tally)
        out.append(f"| {p} | {oa:.2f}% | {oi} | {om} | {na:.2f}% | {ni} | {nm} | "
                   f"{pr.on.refused}/{pr.on.submitted} |")
    out.append("")

    out += ["## Latency per step (ms, p50 / p95)", "",
            "Camera-path steps on the normalised (on) path, and the reader. Container proxy.", "",
            "| Profile | capture | warp | tone | quality | recognise |", "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for p in profiles:
        cfg = results[p].on
        out.append(f"| {p} | {_pct(cfg.step_s.get('capture', []), 1000)} | {_pct(cfg.step_s.get('warp', []), 1000)} | "
                   f"{_pct(cfg.step_s.get('tone', []), 1000)} | {_pct(cfg.step_s.get('quality', []), 1000)} | "
                   f"{_pct(cfg.recognize_s, 1000)} |")
    out.append("")

    out += ["## Limitations", "",
            "- Synthetic camera frames only (camera_sim); the synthetic-to-real gap is Stage S4, and "
            "waits for the iPhone run.",
            "- Absolute latency is a container figure, not Kevin's M3 (criterion 6 is measured there).",
            "- The corner error is against the simulator's own geometry; a real rig adds lens and "
            "mount error the model only approximates.",
            "- One scorer, one reader, one camera pipeline throughout; nothing here is tuned to raise a "
            "number.", ""]
    return "\n".join(out)


# ------------------------------------------------------------------ main
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="Stage D: recognition-region acceptance check")
    c.add_argument("--profile", default="uvc-clean")
    c.add_argument("--seed", type=int, default=1)
    c.add_argument("--layouts", default="wireframe")
    c.add_argument("--hands", type=int, default=1)
    c.add_argument("--players", type=int, default=6)
    r = sub.add_parser("report", help="Stage E: the calibration benchmark report")
    r.add_argument("--profiles", default="uvc-clean,phone-nominal")
    r.add_argument("--seeds", default="", help="measurement seeds (default: camera_seeds.json measurement)")
    r.add_argument("--layouts", default="wireframe,green")
    r.add_argument("--hands", type=int, default=2)
    r.add_argument("--players", type=int, default=6)
    r.add_argument("--out", default=None, help="folder for README.md")
    args = ap.parse_args()
    if args.cmd == "check":
        res = recognition_region_check(args.profile, args.seed, args.layouts.split(","), args.hands, args.players)
        print(f"{'PASS' if res.passed else 'FAIL'}: {res.note}; {res.checked} key fields readable on the "
              f"drawn picture, {res.correct_both} still correct after normalisation, "
              f"{len(res.regressions)} regressed, {res.refused} refused")
        for p in res.regressions[:40]:
            print("  ", p)
        sys.exit(0 if res.passed else 1)
    else:
        seeds = [int(s) for s in args.seeds.split(",") if s] or camera_seeds()["measurement"]
        profiles = args.profiles.split(",")
        layout_names = args.layouts.split(",")
        results = run_bench(profiles, seeds, layout_names, args.hands, args.players,
                            progress=lambda n: print(f"{n} reads", file=sys.stderr))
        text = report_text(results, profiles, seeds, layout_names, args.hands, args.players,
                           camera_seeds()["development"])
        if args.out:
            os.makedirs(args.out, exist_ok=True)
            with open(os.path.join(args.out, "README.md"), "w") as fh:
                fh.write(text + "\n")
        print(text)


if __name__ == "__main__":
    main()
