"""Command line.

    python -m pokerscribe_vision read IMAGE [--backend classic] [--config cfg.json]   # FrameResult JSON
    python -m pokerscribe_vision diagnose IMAGE --out DIR [--truth truth.json]         # HTML report
    python -m pokerscribe_vision view [IMAGE-OR-VIDEO] [--truth truth.json]            # test window
    python -m pokerscribe_vision calibrate DIR --name NAME [--out profile.json]       # interface profile
    python -m pokerscribe_vision report [ROOT]                                          # accuracy per interface
    python -m pokerscribe_vision recording VIDEO --out obs.jsonl [--profile P]         # raw reads of a recording
    python -m pokerscribe_vision schema                                                # the JSON Schema
    python -m pokerscribe_vision version
"""
from __future__ import annotations

import argparse
import json
import sys

from . import SCHEMA_PATH, SCHEMA_VERSION, VisionConfig, __version__, create_engine


def _engine(args):
    cfg = VisionConfig.load(args.config) if args.config else VisionConfig()
    if args.command == "diagnose":
        cfg.debug = True
    return create_engine(args.backend, cfg)


def _image(path: str):
    import cv2

    img = cv2.imread(path, cv2.IMREAD_COLOR)
    if img is None:
        sys.exit(f"could not read the image {path}")
    return img


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m pokerscribe_vision")
    sub = ap.add_subparsers(dest="command", required=True)
    for name in ("read", "diagnose"):
        p = sub.add_parser(name)
        p.add_argument("image")
        p.add_argument("--backend", default="classic")
        p.add_argument("--config", help="VisionConfig as JSON")
        if name == "diagnose":
            p.add_argument("--out", required=True)
            p.add_argument("--truth", help="truth JSON for this image (evaluation.py)")
        else:
            p.add_argument("--no-text", action="store_true", help="leave out the raw OCR lines")
    v = sub.add_parser("view", help="open the test window (needs PySide6)")
    v.add_argument("path", nargs="?", help="a picture or a recording")
    v.add_argument("--truth", help="truth JSON to score the read against")
    v.add_argument("--backend", default="classic")
    v.add_argument("--profile", help="interface profile (name in vision/profiles or a path)")
    c = sub.add_parser("calibrate", help="choose an interface profile's scale and thresholds on pictures with truth")
    c.add_argument("folder")
    c.add_argument("--name", required=True)
    c.add_argument("--base", help="a profile to start from (crop, ignore regions)")
    c.add_argument("--backend", default="classic")
    c.add_argument("--out", help="where to write the profile (default vision/profiles/NAME.json)")
    r = sub.add_parser("report", help="score every interface folder of labeled pictures; update ACCURACY.md")
    r.add_argument("root", nargs="?")
    r.add_argument("--backend", default="classic")
    rc = sub.add_parser("recording", help="read the frames of a recording where the table changed; "
                                          "write the raw observations as JSON lines")
    rc.add_argument("video")
    rc.add_argument("--out", required=True)
    rc.add_argument("--profile", help="interface profile (its crop decides which part must change)")
    rc.add_argument("--backend", default="classic")
    rc.add_argument("--every", type=float, default=0.2, help="seconds between frames looked at")
    sub.add_parser("schema")
    sub.add_parser("version")
    args = ap.parse_args(argv)

    if args.command == "version":
        print(f"pokerscribe_vision {__version__} ({SCHEMA_VERSION})")
        return 0
    if args.command == "schema":
        print(SCHEMA_PATH.read_text())
        return 0
    if args.command == "view":
        from .viewer import main as view_main

        return view_main(backend=args.backend, path=args.path, truth=args.truth, profile=args.profile)
    if args.command == "calibrate":
        from .profiles import PROFILE_DIR, InterfaceProfile, calibrate, load_folder

        items = load_folder(args.folder)
        print(f"{len(items)} pictures with truth in {args.folder}")
        base = InterfaceProfile.load(args.base) if args.base else None
        prof, info = calibrate(items, args.name, backend=args.backend, base=base)
        out = prof.save(args.out or PROFILE_DIR / f"{args.name}.json")
        print(json.dumps(prof.verified, indent=1))
        print(out)
        return 0
    if args.command == "recording":
        from .profiles import InterfaceProfile
        from .recording import ChangeSettings, read_recording

        prof = InterfaceProfile.load(args.profile) if args.profile else None
        eng = create_engine(args.backend, VisionConfig(include_text=False), profile=prof)
        print(json.dumps(read_recording(args.video, args.out, eng, prof, ChangeSettings(sample_every=args.every)),
                         indent=1))
        return 0
    if args.command == "report":
        from .fixtures import accuracy_report

        print(accuracy_report(args.root, backend=args.backend))
        return 0
    engine = _engine(args)
    if args.command == "read" and args.no_text:
        engine.config.include_text = False
    img = _image(args.image)
    frame = engine.recognize(img, frame_id=args.image, source={"kind": "file", "path": args.image})
    if args.command == "read":
        print(json.dumps(frame.to_dict(), indent=1))
        return 0 if not frame.errors else 1
    from .diagnostics import write_report

    truth = json.load(open(args.truth)) if args.truth else None
    path = write_report(args.out, img, frame, truth)
    print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
