"""Seeing what the engine read: an annotated picture and a self-contained HTML report.

    python -m pokerscribe_vision diagnose table.png --out report/ [--truth truth.json]

The report folder holds original.png, annotated.png, stages.png (intermediate results:
card candidates, every OCR box, round pictures), frame.json (the FrameResult, which can be
replayed through MockBackend.from_frame) and, with a truth file, score.json. report.html shows
it all on one page (pictures embedded) and needs nothing but a browser. Nothing here calls the
strategy engine.
"""
from __future__ import annotations

import base64
import html
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import cv2
import numpy as np

from .evaluation import Score, outcome_table, score_frame
from .schema import Detection, ElementType, FrameResult, Status

# BGR
COLORS = {
    Status.VALID: (80, 200, 80),
    Status.LOW_CONFIDENCE: (0, 165, 255),
    Status.UNREADABLE: (160, 160, 160),
    Status.INVALID: (40, 40, 230),
}
MISSED = (220, 60, 220)


def _label(d: Detection) -> str:
    v = d.value if d.value is not None else (f"?{d.guess}" if d.guess is not None else "?")
    if isinstance(v, dict):
        v = f"{v.get('kind')} {v.get('amount') if v.get('amount') is not None else ''}".strip()
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    seat = f"s{d.seat} " if d.seat is not None and d.type != ElementType.SEAT else ""
    return f"{seat}{d.type.value}={v} {d.confidence:.2f}"


def annotate(image: np.ndarray, frame: FrameResult, score: Optional[Score] = None, truth: Optional[dict] = None,
             text: bool = False) -> np.ndarray:
    """The picture with every detection boxed (colour = status) and, with a truth, every seat
    the engine missed outlined in magenta."""
    out = image.copy()
    scale = max(0.35, min(0.6, image.shape[1] / 2600))
    for d in frame.detections:
        if d.bbox is None or (d.type == ElementType.TEXT and not text):
            continue
        b = d.bbox
        color = COLORS[d.status]
        cv2.rectangle(out, (b.x, b.y), (b.x + b.w, b.y + b.h), color, 2 if d.type != ElementType.TEXT else 1)
        if d.type in (ElementType.SEAT, ElementType.PLAYER_PICTURE, ElementType.TEXT):
            continue
        label = _label(d)
        (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, scale, 1)
        y = max(th + 2, b.y - 3)
        cv2.rectangle(out, (b.x, y - th - 2), (b.x + tw + 2, y + 2), (20, 20, 20), -1)
        cv2.putText(out, label, (b.x + 1, y), cv2.FONT_HERSHEY_SIMPLEX, scale, color, 1, cv2.LINE_AA)
    if truth is not None and score is not None:
        missed_seats = {m.seat for m in score.mistakes if m.category == "seat" and m.outcome == "missed"}
        for t in truth.get("seats", []):
            if t["index"] in missed_seats:
                cx, cy, w, h = t["plate"]
                p0, p1 = (int(cx - w / 2), int(cy - h / 2)), (int(cx + w / 2), int(cy + h / 2))
                cv2.rectangle(out, p0, p1, MISSED, 2)
                cv2.putText(out, f"missed seat {t['index']}", (p0[0], p1[1] + 14), cv2.FONT_HERSHEY_SIMPLEX, scale,
                            MISSED, 1, cv2.LINE_AA)
    return out


def stages_image(image: np.ndarray, frame: FrameResult) -> Optional[np.ndarray]:
    """Intermediate results (FrameResult.debug, when the engine ran with debug=True)."""
    dbg = frame.debug or {}
    if not dbg:
        return None
    out = (image.astype(np.float32) * 0.45).astype(np.uint8)
    for b in dbg.get("ocr_boxes", []):
        x, y, w, h = b["bbox"]
        cv2.rectangle(out, (x, y), (x + w, y + h), (255, 200, 0), 1)
        cv2.putText(out, str(b["text"])[:24], (x, y - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 220, 120), 1,
                    cv2.LINE_AA)
    for c in dbg.get("card_candidates", []):
        x, y, w, h = c["bbox"]
        cv2.rectangle(out, (x, y), (x + w, y + h), (0, 255, 255), 1)
        cv2.putText(out, f"{c.get('guess')} {c['confidence']:.2f}", (x, y + h + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4,
                    (0, 255, 255), 1, cv2.LINE_AA)
    for x, y, r in dbg.get("pictures", []):
        cv2.circle(out, (int(x), int(y)), int(r), (255, 0, 255), 1)
    if dbg.get("table_center"):
        cx, cy = dbg["table_center"]
        cv2.drawMarker(out, (int(cx), int(cy)), (255, 255, 255), cv2.MARKER_CROSS, 18, 1)
    return out


def _png_b64(img: np.ndarray) -> str:
    ok, enc = cv2.imencode(".png", img)
    return base64.b64encode(enc.tobytes()).decode("ascii") if ok else ""


def _rows(items: List[List[Any]]) -> str:
    return "".join("<tr>" + "".join(f"<td>{html.escape(str(c))}</td>" for c in r) + "</tr>" for r in items)


def write_report(out_dir: "str | Path", image: np.ndarray, frame: FrameResult, truth: Optional[dict] = None) -> Path:
    """Writes the report folder and returns the path of report.html."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    score = score_frame(frame, truth) if truth is not None else None
    ann = annotate(image, frame, score, truth)
    stages = stages_image(image, frame)
    cv2.imwrite(str(out / "original.png"), image)
    cv2.imwrite(str(out / "annotated.png"), ann)
    if stages is not None:
        cv2.imwrite(str(out / "stages.png"), stages)
    (out / "frame.json").write_text(json.dumps(frame.to_dict(), indent=1) + "\n")
    if truth is not None:
        (out / "truth.json").write_text(json.dumps(truth, indent=1) + "\n")
        (out / "score.json").write_text(json.dumps(score.to_dict(mistakes=500), indent=1) + "\n")

    dets = [d for d in frame.detections if d.type != ElementType.TEXT]
    det_rows = [[d.id, d.type.value, "" if d.seat is None else d.seat,
                 json.dumps(d.value) if d.value is not None else "", json.dumps(d.guess) if d.guess is not None else "",
                 f"{d.confidence:.3f}", d.status.value, d.bbox.to_list() if d.bbox else "", "; ".join(d.errors)]
                for d in dets]
    check_rows = [[c.name, "pass" if c.passed else "FAIL", c.detail, ", ".join(c.detections)] for c in frame.checks]
    timing_rows = [[k, f"{1000 * v:.1f} ms"] for k, v in sorted(frame.timings.items(), key=lambda kv: -kv[1])]
    text_rows = [[d.value if d.value is not None else d.guess, f"{d.confidence:.2f}", d.bbox.to_list() if d.bbox else ""]
                 for d in frame.of_type(ElementType.TEXT)]
    parts = [
        "<!doctype html><html><head><meta charset='utf-8'><title>Vision report</title>",
        "<meta name='viewport' content='width=device-width,initial-scale=1'>",
        "<style>:root{--bg:#fafaf8;--fg:#1d1d1b;--mut:#6b6b66;--line:#ddd;--bad:#c0392b}"
        "@media (prefers-color-scheme:dark){:root{--bg:#161615;--fg:#e8e8e3;--mut:#9a9a94;--line:#333;--bad:#ff7b6b}}"
        "body{background:var(--bg);color:var(--fg);font:14px/1.45 system-ui,sans-serif;margin:16px;max-width:1400px}"
        "table{border-collapse:collapse;margin:8px 0 20px;font-size:13px}td,th{border-bottom:1px solid var(--line);"
        "padding:3px 8px;text-align:left;vertical-align:top}img{max-width:100%;height:auto;border:1px solid var(--line)}"
        ".mut{color:var(--mut)}.bad{color:var(--bad)}h2{margin-top:28px}</style></head><body>",
        f"<h1>Vision report: {html.escape(frame.frame_id)}</h1>",
        f"<p class='mut'>backend {html.escape(frame.backend)} {html.escape(frame.backend_version)} · engine "
        f"{html.escape(frame.engine_version)} · {frame.image_size[0]}×{frame.image_size[1]} · "
        f"total {1000 * frame.timings.get('total', 0):.0f} ms · "
        f"{'valid' if frame.valid else '<span class=bad>checks failed</span>'}</p>",
    ]
    if frame.errors:
        parts.append("<p class='bad'>" + "<br>".join(html.escape(e) for e in frame.errors) + "</p>")
    if frame.warnings:
        parts.append("<p class='mut'>Warnings: " + "; ".join(html.escape(w) for w in frame.warnings) + "</p>")
    parts.append("<h2>Detections</h2><p class='mut'>green valid · orange low confidence · grey unreadable · "
                 "red invalid · magenta missed (with a truth file)</p>")
    parts.append(f"<img alt='annotated' src='data:image/png;base64,{_png_b64(ann)}'>")
    if score is not None:
        parts.append("<h2>Against the truth</h2>")
        parts.append("<pre>" + html.escape(outcome_table(score)) + "</pre>")
        mrows = [[m.category, m.outcome, "" if m.seat is None else m.seat, m.detail, m.detection or ""]
                 for m in score.mistakes]
        parts.append("<h3>Missed, incorrect and false positives</h3><table><tr><th>category</th><th>outcome</th>"
                     "<th>seat</th><th>detail</th><th>detection</th></tr>" + _rows(mrows) + "</table>")
    parts.append("<h2>Checks</h2><table><tr><th>check</th><th></th><th>detail</th><th>detections</th></tr>"
                 + _rows(check_rows) + "</table>")
    parts.append("<h2>Values</h2><table><tr><th>id</th><th>type</th><th>seat</th><th>value</th><th>guess</th>"
                 "<th>confidence</th><th>status</th><th>bbox</th><th>errors</th></tr>" + _rows(det_rows) + "</table>")
    parts.append("<h2>Latency</h2><table>" + _rows(timing_rows) + "</table>")
    if stages is not None:
        parts.append("<h2>Intermediate results</h2><p class='mut'>yellow card candidates · blue OCR boxes · "
                     "magenta round pictures · cross table centre</p>")
        parts.append(f"<img alt='stages' src='data:image/png;base64,{_png_b64(stages)}'>")
    if text_rows:
        parts.append("<h2>OCR lines</h2><table><tr><th>text</th><th>confidence</th><th>bbox</th></tr>"
                     + _rows(text_rows) + "</table>")
    parts.append("</body></html>")
    path = out / "report.html"
    path.write_text("\n".join(parts))
    return path
