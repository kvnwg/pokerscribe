"""Labeled test pictures per interface, and the accuracy report kept for each.

A fixture is a picture with its truth checked by a person:

    <root>/<interface>/<name>.png
    <root>/<interface>/<name>.truth.json     (evaluation.py format, "checked_by_person": true)
    <root>/<interface>/profile.json          (optional: the interface's profile, profiles.py)

The test viewer saves corrected reads here (File, "Save as fixture"). The default root is
~/Documents/PokerScribe fixtures, outside the repository: pictures of other people's tables stay
private (rule 4a; docs/research/VISION_TRAINING.md). Only scores are copied into the repository.

    python -m pokerscribe_vision report [ROOT] [--backend classic]

reads every interface folder, scores every picture against its truth, and updates
<root>/ACCURACY.md (latest numbers per interface and per category) and appends one line per
interface to <root>/accuracy_history.jsonl, so the history of every interface is kept.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import time
from pathlib import Path
from typing import Dict, List, Optional, Union

import numpy as np

FIXTURE_ROOT = Path(os.environ.get("POKERSCRIBE_FIXTURES", Path.home() / "Documents" / "PokerScribe fixtures"))
_SAFE = re.compile(r"[^A-Za-z0-9._-]+")


def safe_name(s: str) -> str:
    return _SAFE.sub("-", s).strip("-") or "unnamed"


def save_fixture(image: np.ndarray, truth: dict, interface: str, name: Optional[str] = None,
                 root: Union[str, Path, None] = None, source: Optional[dict] = None) -> Path:
    """Write the picture and its checked truth; returns the truth file's path. Never overwrites:
    a name already used gets a number."""
    import cv2

    folder = Path(root or FIXTURE_ROOT) / safe_name(interface)
    folder.mkdir(parents=True, exist_ok=True)
    base = safe_name(name or time.strftime("%Y%m%d-%H%M%S"))
    stem, k = base, 2
    while (folder / f"{stem}.png").exists() or (folder / f"{stem}.truth.json").exists():
        stem, k = f"{base}-{k}", k + 1
    if not cv2.imwrite(str(folder / f"{stem}.png"), image):
        raise OSError(f"could not write {folder / (stem + '.png')}")
    t = dict(truth)
    t["checked_by_person"] = True
    t["saved"] = time.strftime("%Y-%m-%d %H:%M:%S")
    t["interface"] = interface
    if source:
        t["source"] = source
    path = folder / f"{stem}.truth.json"
    path.write_text(json.dumps(t, indent=1) + "\n")
    return path


def interfaces(root: Union[str, Path, None] = None) -> List[Path]:
    r = Path(root or FIXTURE_ROOT)
    return sorted(p for p in r.iterdir() if p.is_dir() and any(p.glob("*.truth.json"))) if r.exists() else []


def _commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                              cwd=Path(__file__).parent, timeout=5).stdout.strip() or "unknown"
    except Exception:
        return "unknown"


def score_interface(folder: Union[str, Path], backend: str = "classic", only_checked: bool = True) -> dict:
    """Read every picture of one interface folder and score it. Uses the folder's profile.json,
    or a profile of the same name in vision/profiles, when there is one."""
    from . import VisionConfig, create_engine
    from .evaluation import Score, score_frame
    from .profiles import PROFILE_DIR, InterfaceProfile, load_folder

    folder = Path(folder)
    profile = None
    for cand in (folder / "profile.json", PROFILE_DIR / f"{folder.name}.json"):
        if cand.exists():
            profile = InterfaceProfile.load(cand)
            break
    items = load_folder(folder)
    if only_checked:
        items = [it for it in items if it[2].get("checked_by_person", True)]
    eng = create_engine(backend, VisionConfig(include_text=False), profile=profile)
    total = Score(frames=0)
    ms: List[float] = []
    wrong: List[str] = []
    for name, img, truth in items:
        t = time.perf_counter()
        fr = eng.recognize(img, frame_id=name)
        ms.append(1000 * (time.perf_counter() - t))
        sc = score_frame(fr, truth)
        total.add(sc)
        wrong += [f"{name}: {m.category} {m.outcome}: {m.detail}" for m in sc.mistakes
                  if m.outcome in ("incorrect", "false_positive")]
    o = total.overall()
    return {"interface": folder.name, "pictures": len(items), "profile": profile.name if profile else None,
            "backend": backend, "correct": o.correct, "incorrect": o.incorrect, "missed": o.missed,
            "false_positive": o.false_positive, "precision": o.precision, "recall": o.recall,
            "ms_median": float(np.median(ms)) if ms else None, "ms_p95": float(np.percentile(ms, 95)) if ms else None,
            "categories": {c: s.to_dict() for c, s in total.categories.items() if s.total},
            "wrong": wrong[:50]}


def accuracy_report(root: Union[str, Path, None] = None, backend: str = "classic", log=print) -> Path:
    """Score every interface under root; rewrite ACCURACY.md, append to accuracy_history.jsonl."""
    r = Path(root or FIXTURE_ROOT)
    r.mkdir(parents=True, exist_ok=True)
    date, commit = time.strftime("%Y-%m-%d %H:%M"), _commit()
    results = []
    for folder in interfaces(r):
        log(f"scoring {folder.name} ...")
        res = score_interface(folder, backend)
        res.update(date=date, commit=commit)
        results.append(res)
        with open(r / "accuracy_history.jsonl", "a") as fh:
            fh.write(json.dumps({k: v for k, v in res.items() if k != "wrong"}) + "\n")
    history: Dict[str, List[dict]] = {}
    hp = r / "accuracy_history.jsonl"
    if hp.exists():
        for line in hp.read_text().splitlines():
            try:
                h = json.loads(line)
            except ValueError:
                continue
            history.setdefault(h["interface"], []).append(h)

    def pct(v):
        return "n/a" if v is None else f"{100 * v:.1f}%"

    lines = ["# Reader accuracy per interface", "",
             f"Updated {date}, commit {commit}, backend `{backend}`. Pictures with truth checked by a person; "
             "precision = right among values shown, recall = right among values on the picture. "
             "Written by `python -m pokerscribe_vision report`.", "",
             "| Interface | Pictures | Precision | Recall | Wrong values | Missed | Median ms | p95 ms | Profile |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |"]
    for res in results:
        lines.append(f"| {res['interface']} | {res['pictures']} | {pct(res['precision'])} | {pct(res['recall'])} | "
                     f"{res['incorrect'] + res['false_positive']} | {res['missed']} | "
                     f"{res['ms_median']:.0f} | {res['ms_p95']:.0f} | {res['profile'] or '-'} |"
                     if res["pictures"] else f"| {res['interface']} | 0 | | | | | | | |")
    for res in results:
        lines += ["", f"## {res['interface']}", "", "| Category | Correct | Incorrect | Missed | False positive | "
                  "Precision | Recall |", "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
        for c, s in res["categories"].items():
            lines.append(f"| {c} | {s['correct']} | {s['incorrect']} | {s['missed']} | {s['false_positive']} | "
                         f"{pct(s['precision'])} | {pct(s['recall'])} |")
        if res["wrong"]:
            lines += ["", "Wrong values:", ""] + [f"- {w}" for w in res["wrong"][:20]]
        past = history.get(res["interface"], [])[-10:]
        if len(past) > 1:
            lines += ["", "History (last 10 runs):", "", "| Date | Commit | Pictures | Precision | Recall | Wrong |",
                      "| --- | --- | ---: | ---: | ---: | ---: |"]
            lines += [f"| {h['date']} | {h['commit']} | {h['pictures']} | {pct(h['precision'])} | {pct(h['recall'])} | "
                      f"{h['incorrect'] + h['false_positive']} |" for h in past]
    out = r / "ACCURACY.md"
    out.write_text("\n".join(lines) + "\n")
    return out
