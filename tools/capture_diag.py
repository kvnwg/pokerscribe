"""Capture diagnostics: the self-test's simulator table, read through a capture channel and, on the
same picture, read as drawn. Every field is scored correct / incorrect / missing against the truth,
and every field the channel gets wrong is put down to where it starts.

    python tools/capture_diag.py [--channels direct,screen:mss,camera:phone-nominal,...]
                                 [--layouts wireframe,green,...] [--hands 10] [--seed 1] [--players 6]
                                 [--ocr auto] [--camera-seed N] [--stability 0] [--gui] [--out DIR]

The screen channel needs a display: on Linux run it under `xvfb-run -a -s "-screen 0 2560x1600x24"`.
Camera channels (camera:PROFILE, camera:PROFILE:raw; tools/capture_channels.py) need none: a
simulated camera from app/tests/camera_sim.py, its rig set by --camera-seed (default --seed). A
picture a camera channel refuses (the quality gate) is never read; it is scored as an empty read,
so the channel's figures are over every picture submitted, and the figures over the accepted
pictures alone are given beside them.

Per picture, the reader reads the picture as drawn (the reader's baseline, no capture) and the
picture as the channel delivered it. Both are scored with tools/fieldscore.py on the same truth,
so the two reads are paired field by field. The hero plays the true table's instruction, so every
channel sees the same pictures in the same order (`--seed` decides them). The read as drawn is
made once and shared by every channel (it is the same read: same picture, same order, and the
reader is deterministic on one machine); a picture that doesn't match the one shared, checked by
its digest, is read again, and the report counts those.

DIR/frames_CHANNEL.jsonl has one line per picture: the layout, the hand (the deal), the picture's
number in its layout, the fields scored, the fields the truth alone fixes (`base`, the same on
every channel; tools/fieldscore.py truth_keys) and how many of them were correct, the refusals, the frame's quality and camera parameters,
and every field not correct. tools/capture_stats.py pairs these across channels and runs.

Where a channel's wrong or missing field starts:
    capture                 right when read as drawn, wrong as captured: the image changed
    layout                  the seat wasn't found on the picture as drawn
    character recognition   a stack: the text reader on that seat's plate alone doesn't give it
    parsing / assembly      a stack: the plate alone reads right, but the state has another value
    card recognition        a card's rank or suit, wrong or missing as drawn
    not learned yet         a card the reader hasn't been taught yet: it waits for "Are these cards
                            right?" (its guess is shown); the app's designed first sight of a card
    reader (not isolated)   the other fields, wrong as drawn: the stage isn't isolated yet
                            (bets, pot, position, in hand, acting seat, to call, hero to act)

--stability K captures and reads each picture K more times (the reader without its hand memory)
and counts fields whose value changed between reads of the same picture.

--gui shows the capture channels and screens, the picture the channel delivered, each field
(expected, read as drawn, read through the channel, confidence, outcome, where it starts), the
times, and the accuracy so far. Without it a report is printed (and written to DIR/report.md).

Nothing here changes the reader; it only feeds it pictures and compares what it read.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import resource
import sys
import time
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Optional

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2  # noqa: E402
import numpy as np  # noqa: E402

from app.poker.calculator import pot_for_odds  # noqa: E402
from app.recognition.amounts import find_amounts  # noqa: E402
from app.tests.demo_table import for_players, layouts  # noqa: E402
from app.vision.ocr import FallbackOcr  # noqa: E402
from tools.capture_channels import make_channel  # noqa: E402
from tools.fieldscore import CORRECT, FIELDS, MISSING, Tally, close, merge, score_frame, truth_keys  # noqa: E402
from tools.selftest import Run, Scribe  # noqa: E402

CAPTURE, LAYOUT, CHARS, PARSING, CARDS, LEARNING, READER = (
    "capture", "layout", "character recognition", "parsing / assembly", "card recognition", "not learned yet",
    "reader (not isolated)")
ORIGINS = [CAPTURE, LAYOUT, CHARS, PARSING, CARDS, LEARNING, READER]


def is_guess(v) -> bool:
    return isinstance(v, str) and v.startswith("guess")


def percentiles(values: List[float]) -> str:
    if not values:
        return "- / - / -"
    a = np.asarray(values) * 1000.0
    return " / ".join(f"{np.percentile(a, q):.1f}" for q in (50, 95, 99))


def rss_mb() -> float:
    """Peak resident memory of this process so far, in MB."""
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return peak / (1024 * 1024) if sys.platform == "darwin" else peak / 1024


def plate_values(ocr, img, plate, margin: float = 0.15) -> List[float]:
    """Every amount the text reader finds on one seat plate alone, cut from `img`."""
    cx, cy, w, h = plate
    x0, y0 = int(max(0, cx - w / 2 - margin * w)), int(max(0, cy - h / 2 - margin * h))
    x1, y1 = int(min(img.shape[1], cx + w / 2 + margin * w)), int(min(img.shape[0], cy + h / 2 + margin * h))
    if x1 - x0 < 4 or y1 - y0 < 4:
        return []
    out = []
    for box in ocr.read(np.ascontiguousarray(img[y0:y1, x0:x1])):
        out += [a.value for a, _s, _e in find_amounts(box.text)]
    return out


@dataclass
class ChannelStats:
    name: str
    description: str = ""
    channel: Tally = field(default_factory=Tally)  # read through the channel (refused pictures as empty reads)
    accepted: Tally = field(default_factory=Tally)  # the same, the pictures the channel accepted only
    refused: Counter = field(default_factory=Counter)  # pictures refused, and by reason
    quality: List[Dict[str, float]] = field(default_factory=list)  # each camera frame's quality
    camera_steps: Dict[str, List[float]] = field(default_factory=lambda: defaultdict(list))
    drawn: Tally = field(default_factory=Tally)  # the same pictures read as drawn
    origins: Dict[str, Counter] = field(default_factory=lambda: defaultdict(Counter))  # field -> origin -> n
    paired: Counter = field(default_factory=Counter)  # worse / better / same, field by field
    acquire: List[float] = field(default_factory=list)
    latency: List[float] = field(default_factory=list)
    grab: List[float] = field(default_factory=list)
    read: List[float] = field(default_factory=list)
    end_to_end: List[float] = field(default_factory=list)
    stage: Dict[str, List[float]] = field(default_factory=lambda: defaultdict(list))
    grabs: int = 0
    stale: int = 0
    not_fresh: int = 0
    scales: Counter = field(default_factory=Counter)
    stability_reads: int = 0
    drawn_shared: int = 0  # reads as drawn taken from the first channel's
    drawn_reread: int = 0  # pictures that weren't the one shared, read again here
    stability_flips: Counter = field(default_factory=Counter)
    stability_fields: int = 0
    cpu: float = 0.0
    cpu_frame: List[float] = field(default_factory=list)  # the channel's own capture and read
    wall: float = 0.0
    rss: float = 0.0
    examples: Dict[str, List[str]] = field(default_factory=lambda: defaultdict(list))


class Diag:
    def __init__(self, args, stats: ChannelStats, channel, gui=None, drawn_cache: Optional[Dict] = None):
        self.args = args
        self.s = stats
        self.ch = channel
        self.gui = gui
        self.drawn_scribe = None  # made per run (each layout learns its own deck)
        self.drawn_cache = drawn_cache if drawn_cache is not None else {}  # (layout, picture) -> (digest, score)
        self.picture = 0
        self.log = None
        if args.out:
            os.makedirs(args.out, exist_ok=True)
            self.log = open(os.path.join(args.out, f"frames_{stats.name.replace(':', '_')}.jsonl"), "a")

    def start(self, run: Run) -> None:
        self.drawn_scribe = Scribe(run.learned + "-drawn")
        self.drawn_scribe.rec.ocr = run.scribe.rec.ocr
        self.picture = 0
        self.shared = False  # this run's reads as drawn come from the cache (decided at its first picture)

    def read_as_drawn(self, run, drawn, drawn_meta, view, h, hero_turn):
        """The picture read as drawn, shared between channels: the first channel reads it, the
        others take its score when their picture is the same (by digest)."""
        key = (run.lay.name, self.picture)
        digest = hashlib.sha1(drawn.tobytes()).hexdigest()
        hit = self.drawn_cache.get(key)
        same = hit is not None and hit[0] == digest
        if self.picture == 0:
            self.shared = same
        if self.shared:
            if same:
                self.s.drawn_shared += 1
                return hit[1]
            self.s.drawn_reread += 1  # not the picture shared: read here, by a scribe that missed the earlier ones
        phase = "play" if view.phase_play else "between"
        d_res, _i, _a = run.read_picture(self.drawn_scribe, drawn, view, h, hero_turn, phase)
        d_score = score_frame(d_res.state, d_res.layout, drawn_meta["plates"], h, view, run.lay.unit, hero_turn,
                              run.lay.show_bets, pot_for_odds)
        if hit is None:
            self.drawn_cache[key] = (digest, d_score)
        return d_score

    def origin(self, run, key, name, drawn_score, drawn_img, drawn_meta, h, read=None) -> str:
        d = drawn_score.get(key)
        if is_guess(read):
            return LEARNING
        if d is not None and d.outcome == CORRECT:
            return CAPTURE
        if name in ("hero rank", "hero suit", "board rank", "board suit", "board count"):
            return CARDS
        if name == "seat" or (d is not None and d.outcome == MISSING and name in ("stack", "position", "in hand")
                              and drawn_score.get(("seat", key[1])) is not None
                              and drawn_score[("seat", key[1])].outcome == MISSING):
            return LAYOUT
        if name == "stack" and isinstance(key[1], int) and key[1] < len(drawn_meta["plates"]):
            truth = h.seats[key[1]].stack
            vals = plate_values(run.scribe.rec.ocr, drawn_img, drawn_meta["plates"][key[1]])
            return PARSING if any(close(v / run.lay.unit, truth) for v in vals) else CHARS
        return READER

    def __call__(self, run, drawn, drawn_meta, img, meta, cap, h, view, res, info, adv, score, hero_turn):
        s = self.s
        c0 = time.process_time()
        refused = res is None  # the channel refused the picture: nothing was read (score: an empty read)
        # the same picture, read as drawn
        same = self.ch.name == "direct"
        if same:
            d_score = score
        else:
            d_score = self.read_as_drawn(run, drawn, drawn_meta, view, h, hero_turn)
        picture = self.picture
        self.picture += 1
        s.channel.add(score)
        if refused:
            s.refused["pictures"] += 1
            for r in (cap.refused if cap is not None else []):
                s.refused[r] += 1
        else:
            s.accepted.add(score)
        if cap is not None and cap.quality:
            s.quality.append(cap.quality)
        if cap is not None:
            for k, v in cap.steps.items():
                s.camera_steps[k].append(v)
        s.drawn.add(d_score)
        dk = d_score.by_key()
        rows = []
        for f in score.fields:
            d = dk.get(f.key)
            if d is not None:
                rank = {CORRECT: 0, MISSING: 1}.get
                a, b = rank(f.outcome, 2), rank(d.outcome, 2)
                s.paired["same" if a == b else ("worse" if a > b else "better")] += 1
            org = ""
            if f.outcome != CORRECT:
                org = self.origin(run, f.key, f.name, dk, drawn, drawn_meta, h, f.read)
                s.origins[f.name][org] += 1
                ex = s.examples[f"{f.name} | {org}"]
                if len(ex) < 3 and self.args.out and img is not None:
                    path = os.path.join(self.args.out, "examples", s.name.replace(":", "_"),
                                        f"{f.name.replace(' ', '_')}_{org.split()[0]}_{len(ex)}.png")
                    os.makedirs(os.path.dirname(path), exist_ok=True)
                    cv2.imwrite(path, img)
                    ex.append(f"{os.path.relpath(path, self.args.out)}: read {f.read!r}, true {f.truth!r}")
            rows.append((f, d, org))
        # times
        if cap is not None:
            s.acquire.append(cap.seconds)
            if cap.latency is not None:
                s.latency.append(cap.latency)
            s.grab += cap.grab_seconds
            s.grabs += cap.grabs
            s.stale += cap.stale
            s.not_fresh += not cap.fresh
            s.scales[f"{cap.scale[0]:.3f} x {cap.scale[1]:.3f}"] += 1
        if not refused:  # a refused picture has no read and no instruction: no read or end-to-end time
            s.read.append(run.read_seconds)
            s.end_to_end.append((cap.seconds if cap is not None else 0.0) + run.read_seconds)
            for k, v in res.timings.items():
                s.stage[k].append(v)
        # stability: the same picture again, read without the hand memory
        if self.args.stability and self.ch.name != "direct" and not refused:
            first = {f.key: f.read for f in score.fields}
            for _ in range(self.args.stability):
                img2, meta2, _cap2 = self.ch.acquire(drawn, drawn_meta)
                if img2 is None:
                    continue
                r2 = run.scribe.rec.recognize(img2)
                sc2 = score_frame(r2.state, r2.layout, meta2["plates"], h, view, run.lay.unit, hero_turn,
                                  run.lay.show_bets, pot_for_odds)
                s.stability_reads += 1
                for f in sc2.fields:
                    if is_guess(first.get(f.key)) or is_guess(f.read):
                        continue  # a card learned in between is no instability
                    s.stability_fields += 1
                    if f.key in first and f.read != first[f.key]:
                        s.stability_flips[f.name] += 1
        s.cpu_frame.append(run.cpu_seconds)
        if self.log:
            base = truth_keys(h, view, drawn_meta["plates"], run.lay.unit, hero_turn, run.lay.show_bets, pot_for_odds)
            self.log.write(json.dumps({
                "layout": run.lay.name, "hand": view.hand_no, "picture": picture, "fields": len(score.fields),
                "base": len(base), "correct_base": sum(1 for f in score.fields if f.outcome == CORRECT and f.key in base),
                "frame": cap.frame if cap else None,
                "fresh": cap.fresh if cap else True, "stale_grabs": cap.stale if cap else 0,
                "acquire_s": round(cap.seconds, 5) if cap else 0.0, "read_s": round(run.read_seconds, 4),
                "complete": score.complete, "complete_as_drawn": d_score.complete,
                "refused": cap.refused if cap is not None else [],
                "quality": cap.quality if cap is not None else None,
                "camera": cap.params if cap is not None else None,
                "problems": [{"field": f.name, "index": str(f.key[1]), "outcome": f.outcome, "read": f.read,
                              "truth": f.truth, "confidence": f.confidence, "origin": o}
                             for f, _d, o in rows if f.outcome != CORRECT]}, default=str) + "\n")
        if self.gui is not None:
            self.gui.update(self.s, run, drawn if img is None else img, rows, cap, time.process_time() - c0)


# ------------------------------------------------------------------ report
def report(all_stats: List[ChannelStats], args, setup: Dict[str, str]) -> str:
    out = ["# Capture diagnostics", ""]
    out += [f"- {k}: {v}" for k, v in setup.items()]
    out.append("")
    for s in all_stats:
        out += [f"## Channel: {s.description or s.name}", ""]
        out.append(s.channel.table("Field (through the channel)"))
        out.append("")
        if s.refused["pictures"]:
            reasons = ", ".join(f"{k} {n}" for k, n in s.refused.most_common() if k != "pictures")
            a = s.accepted.total()
            na = max(1, sum(a.values()))
            out.append(f"Pictures refused by the channel: {s.refused['pictures']}/{s.channel.frames}"
                       + (f" ({reasons})" if reasons else "") + ". Above, each is an empty read (every field "
                       f"missing, except where the table shows nothing). Over the {s.accepted.frames} accepted "
                       f"pictures alone: {100 * a[CORRECT] / na:.2f}% correct, {a['incorrect']} incorrect, "
                       f"{a[MISSING]} missing; complete game states {s.accepted.complete}/{s.accepted.frames}.")
            out.append("")
        if s.quality:
            out.append("Camera frame quality (app/capture/normalize.py), median / p95 / max:")
            out.append("")
            out.append("| Measure | median / p95 / max |")
            out.append("| --- | --- |")
            for k in ("blur", "glare", "exposure", "residual", "sharpness"):
                v = np.array([q[k] for q in s.quality if k in q], dtype=float)
                if v.size:
                    out.append(f"| {k} | {np.median(v):.3f} / {np.percentile(v, 95):.3f} / {v.max():.3f} |")
            out.append("")
        if s.name != "direct":
            out.append("Same pictures read as drawn (the reader's baseline):")
            out.append("")
            out.append(s.drawn.table("Field (as drawn)"))
            out.append("")
            p = s.paired
            out.append(f"Paired, field by field against the read as drawn: {p['worse']} worse, {p['better']} better, "
                       f"{p['same']} the same.")
            if s.drawn_shared or s.drawn_reread:
                out.append(f"Reads as drawn shared with an earlier channel: {s.drawn_shared}; pictures that differed "
                           f"from the one shared and were read again: {s.drawn_reread}.")
            out.append("")
        if s.origins:
            out.append("Where the wrong and missing fields start:")
            out.append("")
            out.append("| Field | " + " | ".join(ORIGINS) + " |")
            out.append("| --- |" + " ---: |" * len(ORIGINS))
            names = [n for n in FIELDS if n in s.origins] + sorted(n for n in s.origins if n not in FIELDS)
            tot = Counter()
            for n in names:
                tot.update(s.origins[n])
                out.append(f"| {n} | " + " | ".join(str(s.origins[n][o]) for o in ORIGINS) + " |")
            out.append("| **all** | " + " | ".join(str(tot[o]) for o in ORIGINS) + " |")
            out.append("")
        out.append("Times in ms, median / p95 / p99:")
        out.append("")
        out.append("| Step | median / p95 / p99 | n |")
        out.append("| --- | --- | ---: |")
        if s.name.startswith("camera:"):
            out.append(f"| acquire (simulated camera, then the camera path) | {percentiles(s.acquire)} | "
                       f"{len(s.acquire)} |")
        elif s.name != "direct":
            out.append(f"| acquire (show, grab until fresh) | {percentiles(s.acquire)} | {len(s.acquire)} |")
            out.append(f"| shown to fresh grab | {percentiles(s.latency)} | {len(s.latency)} |")
            out.append(f"| one grab call | {percentiles(s.grab)} | {len(s.grab)} |")
        for k, v in sorted(s.camera_steps.items()):
            out.append(f"| camera path: {k} | {percentiles(v)} | {len(v)} |")
        for k, v in sorted(s.stage.items()):
            out.append(f"| reader: {k} | {percentiles(v)} | {len(v)} |")
        out.append(f"| read (whole, confirmations included) | {percentiles(s.read)} | {len(s.read)} |")
        out.append(f"| end to end (acquire + read) | {percentiles(s.end_to_end)} | {len(s.end_to_end)} |")
        out.append("")
        if s.name != "direct":
            if not s.name.startswith("camera:"):
                out.append(f"Freshness: {s.grabs} grabs, {s.stale} stale grabs rejected, {s.not_fresh} pictures with "
                           f"no fresh grab in time. Pixel scale (captured per drawn): "
                           + ", ".join(f"{k} ({n})" for k, n in s.scales.items()) + ".")
            if s.stability_reads:
                flips = sum(s.stability_flips.values())
                out.append(f"Stability: {s.stability_reads} extra reads, {flips} of {s.stability_fields} fields "
                           f"changed value against the first read" +
                           (" (" + ", ".join(f"{k} {v}" for k, v in s.stability_flips.most_common()) + ")" if flips else "")
                           + ".")
            out.append("")
        frames = max(1, s.channel.frames)
        out.append(f"CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all "
                   f"threads): {percentiles(s.cpu_frame)}.")
        out.append(f"Whole run (both reads of every picture, stability reads): CPU {s.cpu:.1f} s "
                   f"({1000 * s.cpu / frames:.0f} ms per picture), wall {s.wall:.1f} s, peak memory of the process "
                   f"so far {s.rss:.0f} MB.")
        out.append("")
        if s.examples:
            out.append("Examples (pictures as the channel delivered them):")
            out.append("")
            for k, ex in sorted(s.examples.items()):
                for e in ex:
                    out.append(f"- {k}: {e}")
            out.append("")
    return "\n".join(out)


# --------------------------------------------------------------------- GUI
class DiagWindow:
    def __init__(self, channels: List[str], x: int):
        from PySide6.QtWidgets import (QApplication, QHBoxLayout, QLabel, QTableWidget, QVBoxLayout, QWidget)

        from app.capture import list_screens

        self.app = QApplication.instance() or QApplication([])
        self.w = QWidget()
        self.w.setWindowTitle("PokerScribe capture diagnostics")
        lay = QVBoxLayout(self.w)
        screens = ", ".join(s.label for s in list_screens()) or "none found"
        self.head = QLabel(f"Capture channels: {', '.join(channels)}    Screens: {screens}")
        lay.addWidget(self.head)
        row = QHBoxLayout()
        self.pic = QLabel()
        self.pic.setMinimumSize(480, 320)
        row.addWidget(self.pic, 1)
        self.table = QTableWidget(0, 8)
        self.table.setHorizontalHeaderLabels(["field", "seat/card", "expected", "read as drawn", "read via channel",
                                              "confidence", "outcome", "starts in"])
        row.addWidget(self.table, 2)
        lay.addLayout(row)
        self.stats = QLabel()
        self.stats.setWordWrap(True)
        lay.addWidget(self.stats)
        self.w.resize(1300, 700)
        self.w.move(x, 40)
        self.w.show()

    def update(self, s: ChannelStats, run, img, rows, cap, _cpu) -> None:
        from PySide6.QtCore import Qt
        from PySide6.QtGui import QColor, QImage, QPixmap
        from PySide6.QtWidgets import QTableWidgetItem

        rgb = np.ascontiguousarray(img[:, :, ::-1])
        q = QImage(rgb.data, rgb.shape[1], rgb.shape[0], 3 * rgb.shape[1], QImage.Format.Format_RGB888)
        self.pic.setPixmap(QPixmap.fromImage(q).scaled(self.pic.width(), self.pic.height(),
                                                     aspectMode=Qt.AspectRatioMode.KeepAspectRatio,
                                                     mode=Qt.TransformationMode.SmoothTransformation))
        shown = [r for r in rows if r[0].outcome != CORRECT] + [r for r in rows if r[0].outcome == CORRECT]
        self.table.setRowCount(len(shown))
        colour = {CORRECT: QColor(220, 245, 220), MISSING: QColor(255, 240, 200)}
        for i, (f, d, org) in enumerate(shown):
            vals = [f.name, str(f.key[1]), str(f.truth), str(d.read) if d is not None else "",
                    str(f.read), "" if f.confidence is None else f"{f.confidence:.2f}", f.outcome, org]
            for j, v in enumerate(vals):
                it = QTableWidgetItem(v)
                it.setBackground(colour.get(f.outcome, QColor(255, 210, 210)))
                self.table.setItem(i, j, it)
        t = s.channel.total()
        n = max(1, sum(t.values()))
        last = f"acquire {1000 * cap.seconds:.1f} ms ({cap.stale} stale grabs)" if cap is not None else "no capture"
        self.stats.setText(
            f"{s.name}, layout {run.lay.name}: picture {s.channel.frames}. Last: {last}, read "
            f"{1000 * run.read_seconds:.0f} ms. So far: fields correct {100 * t['correct'] / n:.2f}%, incorrect "
            f"{100 * t['incorrect'] / n:.2f}%, missing {100 * t['missing'] / n:.2f}%; complete game states "
            f"{s.channel.complete}/{s.channel.frames}; as drawn {s.drawn.complete}/{s.drawn.frames}.")
        self.app.processEvents()


# --------------------------------------------------------------------- main
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--channels", default="direct,screen:mss")
    ap.add_argument("--layouts", default=",".join(layouts()))
    ap.add_argument("--hands", type=int, default=10)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--players", type=int, default=6)
    ap.add_argument("--ocr", default="auto", help="text reader: auto, rapidocr, apple_vision, tesseract")
    ap.add_argument("--camera-seed", type=int, default=None, help="camera channels' rig seed (default: --seed)")
    ap.add_argument("--stability", type=int, default=0)
    ap.add_argument("--gui", action="store_true")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    lays = layouts()
    names = args.layouts.split(",")
    all_stats = []
    ocr = FallbackOcr(args.ocr)
    gui = None
    setup = {"platform": f"{platform.platform()}, Python {platform.python_version()}",
             "text reader": ocr.name, "layouts": ", ".join(names), "hands per layout": str(args.hands),
             "seed": str(args.seed), "players": str(args.players),
             "hero": "plays the true table's instruction (same pictures on every channel)"}
    drawn_cache: Dict = {}  # the read as drawn, shared by every channel
    for ch_name in args.channels.split(","):
        ch = make_channel(ch_name, seed=args.seed if args.camera_seed is None else args.camera_seed)
        stats = ChannelStats(ch_name, ch.describe())
        if args.gui and gui is None:
            gui = DiagWindow(args.channels.split(","), 40 + 1700)
        diag = Diag(args, stats, ch, gui, drawn_cache)
        c0, w0 = time.process_time(), time.perf_counter()
        for name in names:
            lay = for_players(lays[name], args.players)
            if lay is None:
                continue
            run = Run(lay, args.seed, None, 0.0, args.players, channel=None if ch.name == "direct" else ch,
                      on_frame=diag, hero_follows_truth=True)
            run.scribe.rec.ocr = ocr
            diag.start(run)
            run.go(args.hands)
            print(f"{ch_name} {name}: {stats.channel.frames} pictures so far", file=sys.stderr)
        stats.cpu, stats.wall, stats.rss = time.process_time() - c0, time.perf_counter() - w0, rss_mb()
        ch.close()
        all_stats.append(stats)
    text = report(all_stats, args, setup)
    if len(all_stats) > 1:
        text += "\n## All channels, fields through the channel\n\n" + merge(s.channel for s in all_stats).table()
    print(text)
    if args.out:
        with open(os.path.join(args.out, "report.md"), "w") as fh:
            fh.write(text + "\n")


if __name__ == "__main__":
    main()
