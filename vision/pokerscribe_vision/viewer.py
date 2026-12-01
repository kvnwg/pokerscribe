"""A standalone window for testing the reader: open a picture, or a frame of a recording, and see
at once what it recognized next to the picture, with each value's confidence and every error.

    python -m pokerscribe_vision view [picture-or-video] [--truth truth.json] [--backend classic]
    ./vision/viewer.sh [picture-or-video]

What it does
  * Left: the input frame with every detection boxed (green read, orange low confidence, grey
    unreadable, red failed a check). Click a box to select its row on the right.
  * Right: "Table" (round, pot, dealer, acting seat, your cards, the board, buttons, each with its
    confidence), "Seats" (name, position, stack, bet, state per seat), "Detections" (every one,
    with guess, status and errors), "Problems" (errors, warnings, failed checks, values that were
    not trusted, and with a truth: every mistake), "Score" (with a truth) and "JSON" (the frame).
  * Open a recording (mp4, mov, avi, mkv) and scrub through its frames; each frame is read when
    you stop. Open or drop a truth file (`truth.json` next to the picture is found by itself) to
    score the read: correct, incorrect, missed and false positives per category.

What it does not do: it captures no screen, sends no input, and has no strategy, coaching or
betting code. It reads files you give it, offline (the optional `vlm` backend, off unless you
pick it, sends the picture to Anthropic's API). Which pictures you may use is rule 4 in
docs/research/README.md.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

import cv2
import numpy as np
from PySide6.QtCore import QPoint, QRect, QSize, Qt, QThread, QTimer, Signal
from PySide6.QtGui import QAction, QColor, QFont, QImage, QKeySequence, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QCheckBox, QComboBox, QDoubleSpinBox, QFileDialog,
                               QHBoxLayout, QHeaderView, QInputDialog, QLabel, QListWidget, QListWidgetItem,
                               QMainWindow, QMessageBox, QPlainTextEdit, QPushButton, QSlider, QSplitter,
                               QTableWidget, QTableWidgetItem, QTabWidget, QVBoxLayout, QWidget)

from . import VisionConfig, __version__, backends, create_engine
from .evaluation import outcome_table, score_frame, truth_from_frame
from .fixtures import FIXTURE_ROOT, accuracy_report, save_fixture
from .profiles import PROFILE_DIR, InterfaceProfile
from .schema import Detection, ElementType, FrameResult, Status

VIDEO_SUFFIXES = {".mp4", ".mov", ".avi", ".mkv", ".m4v", ".webm"}
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}
STATUS_RGB = {Status.VALID: (60, 190, 90), Status.LOW_CONFIDENCE: (255, 150, 0),
              Status.UNREADABLE: (150, 150, 150), Status.INVALID: (225, 50, 50)}
SELECTED_RGB = (255, 230, 0)
# drawn in the tables only: the seat's own box already marks where these are
HIDDEN_ON_IMAGE = {ElementType.TEXT, ElementType.PLAYER_PICTURE, ElementType.POSITION, ElementType.BETTING_ROUND,
                   ElementType.SEAT_STATE}
SHORT = {"hero_card": "hero", "board_card": "board", "shown_card": "shown", "player_name": "name",
         "dealer_button": "dealer", "acting_seat": "acting", "action_button": "button", "seat_state": "state",
         "last_action": "action", "hero_to_act": "your turn", "betting_round": "round", "hand_id": "hand"}


def to_qimage(bgr: np.ndarray) -> QImage:
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    h, w = rgb.shape[:2]
    return QImage(rgb.data, w, h, 3 * w, QImage.Format_RGB888).copy()


def show_value(v: Any) -> str:
    if v is None:
        return "?"
    if isinstance(v, dict):
        a = v.get("amount")
        return f"{v.get('kind')}" + (f" {a:g}" if isinstance(a, (int, float)) else "")
    if isinstance(v, float):
        return f"{v:,.2f}".rstrip("0").rstrip(".") if not v.is_integer() else f"{int(v):,}"
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, list):
        return " / ".join(show_value(x) for x in v)
    return str(v)


def det_text(d: Detection) -> str:
    if d.value is not None:
        return show_value(d.value)
    return f"? (guess {show_value(d.guess)})" if d.guess is not None else "?"


# ---------------------------------------------------------------------------- the picture
class ImageView(QWidget):
    """The frame, scaled to fit, with the detections boxed. Clicking a box selects it."""

    clicked = Signal(str)

    def __init__(self):
        super().__init__()
        self.setMinimumSize(320, 240)
        self.setMouseTracking(False)
        self.image: Optional[QImage] = None
        self.dets: List[Detection] = []
        self.selected: Optional[str] = None
        self.labels = True
        self.setStyleSheet("background: #0b0e14;")

    def set_image(self, img: Optional[QImage]):
        self.image = img
        self.dets, self.selected = [], None
        self.update()

    def set_detections(self, dets: List[Detection]):
        self.dets = [d for d in dets if d.bbox is not None and d.type not in HIDDEN_ON_IMAGE]
        self.update()

    def select(self, det_id: Optional[str]):
        self.selected = det_id
        self.update()

    def _geometry(self):
        iw, ih = self.image.width(), self.image.height()
        s = min(self.width() / iw, self.height() / ih)
        w, h = iw * s, ih * s
        return s, (self.width() - w) / 2, (self.height() - h) / 2

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        if self.image is None:
            p.setPen(QColor(200, 200, 200))
            p.drawText(self.rect(), Qt.AlignCenter, "Open a picture or a recording (Ctrl+O), or drop one here")
            return
        s, ox, oy = self._geometry()
        p.drawImage(QRect(round(ox), round(oy), round(self.image.width() * s), round(self.image.height() * s)),
                    self.image)
        font = QFont(self.font())
        font.setPointSizeF(8.5)
        p.setFont(font)
        for d in sorted(self.dets, key=lambda d: d.id == self.selected):
            b = d.bbox
            r = QRect(round(ox + b.x * s), round(oy + b.y * s), max(2, round(b.w * s)), max(2, round(b.h * s)))
            sel = d.id == self.selected
            p.setPen(QPen(QColor(*(SELECTED_RGB if sel else STATUS_RGB[d.status])), 3 if sel else 2))
            p.drawRect(r)
            if d.type in (ElementType.SEAT,) and not sel:
                continue
            if self.labels or sel:
                label = f"{SHORT.get(d.type.value, d.type.value)} {det_text(d)} {d.confidence:.2f}"
                fm = p.fontMetrics()
                tw, th = fm.horizontalAdvance(label) + 6, fm.height() + 2
                y = r.top() - th if r.top() - th > 0 else r.bottom() + 1
                p.fillRect(QRect(r.left(), y, tw, th), QColor(0, 0, 0, 190))
                p.setPen(QColor(*(SELECTED_RGB if sel else STATUS_RGB[d.status])))
                p.drawText(QPoint(r.left() + 3, y + th - 4), label)

    def mousePressEvent(self, e):
        if self.image is None:
            return
        s, ox, oy = self._geometry()
        x, y = (e.position().x() - ox) / s, (e.position().y() - oy) / s
        hits = [d for d in self.dets if d.bbox.x <= x <= d.bbox.x + d.bbox.w and d.bbox.y <= y <= d.bbox.y + d.bbox.h]
        if hits:
            self.clicked.emit(min(hits, key=lambda d: d.bbox.w * d.bbox.h).id)


# ---------------------------------------------------------------------------- the reader runs off the UI thread
class ReadThread(QThread):
    done = Signal(int, object, float)

    def __init__(self, gen: int, engine, image: np.ndarray, frame_id: str, source: dict):
        super().__init__()
        self.gen, self.engine, self.image, self.frame_id, self.source = gen, engine, image, frame_id, source

    def run(self):
        t = time.perf_counter()
        frame = self.engine.recognize(self.image, frame_id=self.frame_id, source=self.source)
        self.done.emit(self.gen, frame, time.perf_counter() - t)


def table(headers: List[str], stretch: int = -1) -> QTableWidget:
    t = QTableWidget(0, len(headers))
    t.setHorizontalHeaderLabels(headers)
    t.setEditTriggers(QAbstractItemView.NoEditTriggers)
    t.setSelectionBehavior(QAbstractItemView.SelectRows)
    t.setSelectionMode(QAbstractItemView.SingleSelection)
    t.verticalHeader().setVisible(False)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
    if stretch >= 0:
        t.horizontalHeader().setSectionResizeMode(stretch, QHeaderView.Stretch)
    return t


def cell(text: str, det: Optional[Detection] = None, key: Optional[str] = None) -> QTableWidgetItem:
    it = QTableWidgetItem(text)
    if det is not None:
        r, g, b = STATUS_RGB[det.status]
        it.setBackground(QColor(r, g, b, 60))
        it.setData(Qt.UserRole, det.id)
        it.setToolTip(f"{det.type.value}: {det_text(det)}\nconfidence {det.confidence:.2f}, status {det.status.value}"
                      + (f"\nerrors: {'; '.join(det.errors)}" if det.errors else ""))
    if key is not None:
        it.setData(Qt.UserRole, key)
    return it


# ---------------------------------------------------------------------------- the window
class Viewer(QMainWindow):
    def __init__(self, backend: str = "classic", config: Optional[VisionConfig] = None,
                 profile: Optional[str] = None, fixture_root: Optional[str] = None):
        super().__init__()
        self.profile: Optional[InterfaceProfile] = InterfaceProfile.load(profile) if profile else None
        self.fixture_root = Path(fixture_root) if fixture_root else FIXTURE_ROOT
        self.folder_items: List[Path] = []
        self.setWindowTitle(f"PokerScribe reader test (vision {__version__})")
        self.resize(1500, 900)
        self.config = config or VisionConfig(include_text=True)
        self.engines: Dict[str, Any] = {}
        self.backend = backend
        self.image: Optional[np.ndarray] = None
        self.path: Optional[Path] = None
        self.frame: Optional[FrameResult] = None
        self.truth: Optional[dict] = None
        self.truth_path: Optional[Path] = None
        self.cap = None
        self.frame_count = 0
        self.fps = 0.0
        self.gen = 0
        self.threads: List[ReadThread] = []
        self.setAcceptDrops(True)
        self._build()
        self._read_timer = QTimer(self, singleShot=True, interval=250)
        self._read_timer.timeout.connect(self.read)

    # ---- layout
    def _build(self):
        bar = self.addToolBar("main")
        bar.setMovable(False)
        for text, key, fn in (("Open picture", "Ctrl+O", self.open_picture_dialog),
                              ("Open recording", "Ctrl+Shift+O", self.open_video_dialog),
                              ("Import folder", "Ctrl+I", self.open_folder_dialog),
                              ("Open truth", "Ctrl+T", self.open_truth_dialog),
                              ("Read again", "Ctrl+R", self.read),
                              ("Save JSON", "Ctrl+S", self.save_json),
                              ("Save as fixture", "Ctrl+Shift+S", self.save_fixture_dialog),
                              ("Accuracy report", "Ctrl+Shift+R", self.run_report),
                              ("Previous", "PgUp", lambda: self.step(-1)),
                              ("Next", "PgDown", lambda: self.step(1))):
            a = QAction(text, self)
            a.setShortcut(QKeySequence(key))
            a.triggered.connect(fn)
            bar.addAction(a)
        bar.addSeparator()
        bar.addWidget(QLabel(" Backend "))
        self.backend_box = QComboBox()
        self.backend_box.addItems([n for n in backends.names() if n != "mock"])
        self.backend_box.setCurrentText(self.backend)
        self.backend_box.currentTextChanged.connect(self._backend_changed)
        bar.addWidget(self.backend_box)
        bar.addWidget(QLabel("  Interface "))
        self.profile_box = QComboBox()
        self.profile_box.addItem("(none)")
        for pth in sorted(PROFILE_DIR.glob("*.json")):
            self.profile_box.addItem(pth.stem)
        if self.profile is not None:
            if self.profile_box.findText(self.profile.name) < 0:
                self.profile_box.addItem(self.profile.name)
            self.profile_box.setCurrentText(self.profile.name)
        self.profile_box.currentTextChanged.connect(self._profile_changed)
        bar.addWidget(self.profile_box)
        bar.addWidget(QLabel("  Min confidence "))
        self.conf_spin = QDoubleSpinBox()
        self.conf_spin.setRange(0.0, 1.0)
        self.conf_spin.setSingleStep(0.05)
        self.conf_spin.setValue(self.config.min_confidence)
        self.conf_spin.valueChanged.connect(self._conf_changed)
        bar.addWidget(self.conf_spin)
        self.labels_box = QCheckBox("Labels")
        self.labels_box.setChecked(True)
        self.labels_box.toggled.connect(lambda on: (setattr(self.view, "labels", on), self.view.update()))
        bar.addWidget(self.labels_box)

        self.files = QListWidget()
        self.files.setMaximumWidth(260)
        self.files.currentRowChanged.connect(self._file_chosen)
        self.files.setVisible(False)
        left = QWidget()
        lv = QVBoxLayout(left)
        lv.setContentsMargins(0, 0, 0, 0)
        self.view = ImageView()
        self.view.clicked.connect(self._box_clicked)
        lv.addWidget(self.view, 1)
        strip = QWidget()
        sh = QHBoxLayout(strip)
        sh.setContentsMargins(6, 0, 6, 4)
        self.slider = QSlider(Qt.Horizontal)
        self.slider.valueChanged.connect(self._slider_moved)
        self.frame_label = QLabel("")
        sh.addWidget(self.slider, 1)
        sh.addWidget(self.frame_label)
        lv.addWidget(strip)
        self.strip = strip
        strip.setVisible(False)

        self.tabs = QTabWidget()
        self.globals = table(["Item", "Value", "Confidence", "Status"], 1)
        self.seats = table(["Seat", "Name", "Position", "Stack", "Bet", "State", "Action"])
        self.dets = table(["Type", "Seat", "Value", "Confidence", "Status", "Errors"], 5)
        self.problems = table(["Where", "What"], 1)
        self.score_text = QPlainTextEdit(readOnly=True)
        self.score_text.setFont(QFont("Menlo", 11))
        self.json_text = QPlainTextEdit(readOnly=True)
        self.json_text.setFont(QFont("Menlo", 10))
        self.correct = self._build_correct()
        for w, name in ((self.globals, "Table"), (self.seats, "Seats"), (self.dets, "Detections"),
                        (self.problems, "Problems"), (self.score_text, "Score"), (self.json_text, "JSON"),
                        (self.correct, "Correct")):
            self.tabs.addTab(w, name)
        for t in (self.globals, self.seats, self.dets):
            t.itemSelectionChanged.connect(lambda t=t: self._row_selected(t))
        self.headline = QLabel("No picture yet")
        self.headline.setWordWrap(True)
        self.headline.setStyleSheet("padding: 10px 12px; font-size: 14px; background: #121722; border: 1px solid #1c2333; border-radius: 12px;")
        right = QWidget()
        right.setMinimumWidth(360)
        self.tabs.setMinimumWidth(360)
        rv = QVBoxLayout(right)
        rv.setContentsMargins(0, 0, 0, 0)
        rv.addWidget(self.headline)
        rv.addWidget(self.tabs, 1)

        split = QSplitter()
        split.addWidget(self.files)
        split.addWidget(left)
        split.addWidget(right)
        split.setStretchFactor(1, 3)
        split.setStretchFactor(2, 2)
        split.setSizes([200, 900, 600])
        self.split = split
        self.setCentralWidget(split)
        self.statusBar().showMessage("Open a picture or a recording. Reads happen on this machine; nothing is sent anywhere.")

    # ---- engines
    def engine(self):
        key = (self.backend, self.profile.name if self.profile else None)
        if key not in self.engines:
            self.engines[key] = create_engine(self.backend, self.config, profile=self.profile)
        return self.engines[key]

    def _profile_changed(self, name: str):
        self.profile = None if name == "(none)" else InterfaceProfile.load(PROFILE_DIR / f"{name}.json")
        self.engines.clear()
        self.read()

    def _backend_changed(self, name: str):
        self.backend = name
        if name == "vlm":
            QMessageBox.information(self, "Model reader", "The vlm backend sends the picture to Anthropic's API "
                                    "(needs ANTHROPIC_API_KEY, costs a few cents a picture). Use it only on pictures "
                                    "you are allowed to send.")
        self.read()

    def _conf_changed(self, v: float):
        self.config.min_confidence = float(v)
        self.engines.clear()  # a profile's engine holds its own copy of the config
        self._read_timer.start()

    # ---- opening things
    def open_picture_dialog(self):
        p, _ = QFileDialog.getOpenFileName(self, "Open a picture", "", "Pictures (*.png *.jpg *.jpeg *.webp *.bmp *.tif)")
        if p:
            self.open_path(p)

    def open_video_dialog(self):
        p, _ = QFileDialog.getOpenFileName(self, "Open a recording", "", "Recordings (*.mp4 *.mov *.avi *.mkv *.m4v *.webm)")
        if p:
            self.open_path(p)

    def open_folder_dialog(self):
        p = QFileDialog.getExistingDirectory(self, "Import a folder of pictures and recordings")
        if p:
            self.open_folder(p)

    def open_folder(self, folder: str):
        """List every picture and recording in the folder (not its subfolders) on the left; the
        first one opens. Previous / Next (PgUp, PgDown) step through them."""
        items = sorted(q for q in Path(folder).iterdir() if q.suffix.lower() in IMAGE_SUFFIXES | VIDEO_SUFFIXES)
        self.folder_items = items
        self.files.blockSignals(True)
        self.files.clear()
        for q in items:
            has_truth = q.with_suffix(".truth.json").exists()
            it = QListWidgetItem(("✓ " if has_truth else "   ") + q.name)
            it.setToolTip(str(q) + ("\nhas a truth file" if has_truth else ""))
            self.files.addItem(it)
        self.files.blockSignals(False)
        self.files.setVisible(bool(items))
        if items:
            total = sum(self.split.sizes())
            self.split.setSizes([200, int(0.58 * (total - 200)), int(0.42 * (total - 200))])
        if items:
            self.files.setCurrentRow(0)
        else:
            QMessageBox.information(self, "Import", f"No pictures or recordings in {folder}")

    def _file_chosen(self, row: int):
        if 0 <= row < len(self.folder_items):
            self.open_path(str(self.folder_items[row]))

    def step(self, k: int):
        if self.folder_items:
            self.files.setCurrentRow(max(0, min(len(self.folder_items) - 1, self.files.currentRow() + k)))
        elif self.cap is not None:
            self.slider.setValue(max(0, min(self.frame_count - 1, self.slider.value() + k)))

    def open_truth_dialog(self):
        p, _ = QFileDialog.getOpenFileName(self, "Open a truth file", "", "Truth (*.json)")
        if p:
            self.open_truth(p)

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls():
            e.acceptProposedAction()

    def dropEvent(self, e):
        for u in e.mimeData().urls():
            p = u.toLocalFile()
            if Path(p).is_dir():
                self.open_folder(p)
            else:
                self.open_path(p)

    def open_path(self, path: str):
        p = Path(path)
        suf = p.suffix.lower()
        if suf == ".json":
            return self.open_truth(path)
        self._close_video()
        self.truth, self.truth_path = None, None  # a truth belongs to one picture
        if suf in VIDEO_SUFFIXES:
            cap = cv2.VideoCapture(str(p))
            n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
            if not cap.isOpened() or n <= 0:
                QMessageBox.warning(self, "Recording", f"Could not open the recording {p}")
                return
            self.cap, self.frame_count, self.fps = cap, n, float(cap.get(cv2.CAP_PROP_FPS) or 0.0)
            self.slider.blockSignals(True)
            self.slider.setRange(0, n - 1)
            self.slider.setValue(0)
            self.slider.blockSignals(False)
            self.strip.setVisible(True)
            self.path = p
            self._show_video_frame(0)
        else:
            img = cv2.imread(str(p), cv2.IMREAD_COLOR)
            if img is None:
                QMessageBox.warning(self, "Picture", f"Could not read the picture {p}")
                return
            self.strip.setVisible(False)
            self.path = p
            self._set_image(img)
            for cand in (p.with_suffix(".truth.json"), p.parent / "truth.json"):
                if cand.exists():
                    self.open_truth(str(cand), read=False)
                    break
            self.read()

    def open_truth(self, path: str, read: bool = True):
        try:
            self.truth = json.loads(Path(path).read_text())
            self.truth_path = Path(path)
        except Exception as exc:
            QMessageBox.warning(self, "Truth", f"Could not read {path}: {exc}")
            return
        if read and self.image is not None:
            self._fill()

    def _close_video(self):
        if self.cap is not None:
            self.cap.release()
        self.cap, self.frame_count = None, 0

    def _show_video_frame(self, idx: int):
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, img = self.cap.read()
        if not ok:
            self.statusBar().showMessage(f"Could not decode frame {idx}")
            return
        t = f" ({idx / self.fps:.1f} s)" if self.fps else ""
        self.frame_label.setText(f"frame {idx + 1} / {self.frame_count}{t}")
        self._set_image(img)

    def _slider_moved(self, idx: int):
        if self.cap is not None:
            self._show_video_frame(idx)
            self._read_timer.start()  # read when the slider has been still for a moment

    def _set_image(self, img: np.ndarray):
        self.image = img
        self.view.set_image(to_qimage(img))
        self.frame = None

    # ---- reading
    def read(self):
        if self.image is None:
            return
        self.gen += 1
        src = {"kind": "recording" if self.cap is not None else "file", "path": str(self.path),
               **({"frame": int(self.slider.value())} if self.cap is not None else {})}
        self.headline.setText("Reading...")
        t = ReadThread(self.gen, self.engine(), self.image.copy(), self.path.name if self.path else "frame", src)
        t.done.connect(self._on_read)
        t.finished.connect(lambda t=t: self.threads.remove(t) if t in self.threads else None)
        self.threads.append(t)
        t.start()

    def wait_for_read(self, timeout_ms: int = 120000) -> bool:
        """For tests and scripts: process events until the current read has finished."""
        end = time.time() + timeout_ms / 1000
        while time.time() < end:
            QApplication.processEvents()
            if self.frame is not None and not self.threads:
                return True
            time.sleep(0.02)
        return False

    def _on_read(self, gen: int, frame: FrameResult, seconds: float):
        if gen != self.gen:  # an older read finished after a newer one began
            return
        self.frame = frame
        self.seconds = seconds
        self._fill()

    # ---- showing a read
    def _fill(self):
        f = self.frame
        if f is None:
            return
        self.view.set_detections(f.detections)
        s = f.summary()
        rnd = f.of_type(ElementType.BETTING_ROUND)
        self.headline.setText(
            f"<b>{s['betting_round'] or 'round unknown'}</b>"
            f" &nbsp; hero: <b>{show_value(s['hero_cards']) if s['hero_cards'] else '-'}</b>"
            f" &nbsp; board: <b>{show_value(s['board']) if s['board'] else '-'}</b>"
            f" &nbsp; pot: <b>{show_value(s['pot']['amount']) if s['pot'] else '-'}</b>"
            f"<br><span style='color:#888'>{len(f.seats)} seats, {len(f.detections)} detections, "
            f"{sum(1 for x in f.detections if x.value is None and x.type not in (ElementType.TEXT, ElementType.PLAYER_PICTURE))} unknown"
            f" &nbsp; checks {'passed' if f.valid else '<b style=\"color:#d33\">FAILED</b>'}"
            + (f" &nbsp; <b style='color:#d33'>{len(f.errors)} error(s)</b>" if f.errors else "")
            + "</span>")
        self.statusBar().showMessage(
            f"{self.backend} {f.backend_version}: read in {1000 * self.seconds:.0f} ms "
            f"({', '.join(f'{k} {1000 * v:.0f}' for k, v in f.timings.items() if k != 'total')}) "
            f"{'| truth: ' + self.truth_path.name if self.truth_path else '| no truth loaded'}")
        self._fill_globals(f)
        self._fill_seats(f)
        self._fill_dets(f)
        self._fill_problems(f)
        self._fill_score(f)
        self.json_text.setPlainText(json.dumps(f.to_dict(include_debug=False), indent=1))
        self._fill_correct(self.truth or truth_from_frame(f), drafted=self.truth is None)

    def _fill_globals(self, f: FrameResult):
        rows = []

        def add(label, dets):
            for k, d in enumerate(dets):
                rows.append((label if len(dets) == 1 else f"{label} {k + 1}", d))

        for t, label in ((ElementType.BETTING_ROUND, "Betting round"), (ElementType.POT, "Pot"),
                         (ElementType.BLINDS, "Blinds"), (ElementType.DEALER_BUTTON, "Dealer button (seat)"),
                         (ElementType.ACTING_SEAT, "Acting seat"), (ElementType.HERO_TO_ACT, "Your turn"),
                         (ElementType.HAND_ID, "Hand id"), (ElementType.HERO_CARD, "Hero card"),
                         (ElementType.BOARD_CARD, "Board card"), (ElementType.SHOWN_CARD, "Shown card"),
                         (ElementType.ACTION_BUTTON, "Action button")):
            add(label, f.of_type(t))
        self.globals.setRowCount(len(rows))
        for i, (label, d) in enumerate(rows):
            extra = " (includes bets)" if d.type == ElementType.POT and d.attributes.get("includes_bets") else ""
            self.globals.setItem(i, 0, cell(label, d))
            self.globals.setItem(i, 1, cell(det_text(d) + extra, d))
            self.globals.setItem(i, 2, cell(f"{d.confidence:.2f}", d))
            self.globals.setItem(i, 3, cell(d.status.value, d))

    def _fill_seats(self, f: FrameResult):
        order = (ElementType.PLAYER_NAME, ElementType.POSITION, ElementType.STACK, ElementType.BET,
                 ElementType.SEAT_STATE, ElementType.LAST_ACTION)
        self.seats.setRowCount(len(f.seats))
        for i, s in enumerate(f.seats):
            seat_d = next((d for d in f.of_type(ElementType.SEAT) if d.value == s), None)
            self.seats.setItem(i, 0, cell(f"{s}{' (you)' if seat_d and seat_d.attributes.get('is_hero') else ''}", seat_d))
            for j, t in enumerate(order, start=1):
                ds = f.for_seat(s, t)
                d = ds[0] if ds else None
                self.seats.setItem(i, j, cell("" if d is None else f"{det_text(d)}  ({d.confidence:.2f})", d))

    def _fill_dets(self, f: FrameResult):
        ds = [d for d in f.detections if d.type not in (ElementType.TEXT, ElementType.PLAYER_PICTURE)]
        self.dets.setRowCount(len(ds))
        for i, d in enumerate(ds):
            vals = [d.type.value, "" if d.seat is None else str(d.seat), det_text(d), f"{d.confidence:.2f}",
                    d.status.value, "; ".join(d.errors)]
            for j, v in enumerate(vals):
                self.dets.setItem(i, j, cell(v, d))

    def _fill_problems(self, f: FrameResult):
        rows: List[tuple] = [("error", e) for e in f.errors] + [("warning", w) for w in f.warnings]
        rows += [(f"check {c.name}", c.detail or "failed") for c in f.checks if not c.passed]
        for d in f.detections:
            if d.type in (ElementType.TEXT, ElementType.PLAYER_PICTURE):
                continue
            if d.status != Status.VALID or d.errors:
                why = d.status.value + (f" ({'; '.join(d.errors)})" if d.errors else "")
                rows.append((f"{d.type.value}{'' if d.seat is None else ' seat ' + str(d.seat)}",
                             f"{det_text(d)} at {d.confidence:.2f}: {why}"))
        if self.truth:
            sc = score_frame(f, self.truth)
            rows += [(f"MISTAKE {m.category}", f"{m.outcome}: {m.detail}") for m in sc.mistakes
                     if m.outcome in ("incorrect", "false_positive", "missed")]
        self.problems.setRowCount(len(rows))
        for i, (a, b) in enumerate(rows):
            self.problems.setItem(i, 0, cell(a))
            self.problems.setItem(i, 1, cell(b))
        self.tabs.setTabText(3, f"Problems ({len(rows)})")

    def _fill_score(self, f: FrameResult):
        if not self.truth:
            self.score_text.setPlainText("No truth file loaded.\n\nOpen one (Ctrl+T) or drop it on the window. "
                                         "A `truth.json` next to the picture is found by itself. The format is "
                                         "described in pokerscribe_vision/evaluation.py.")
            return
        sc = score_frame(f, self.truth)
        o = sc.overall()
        pct = lambda v: "n/a" if v is None else f"{100 * v:.1f}%"  # noqa: E731
        self.score_text.setPlainText(
            f"truth: {self.truth_path}\n\nprecision {pct(o.precision)}   recall {pct(o.recall)}   "
            f"correct {o.correct}  incorrect {o.incorrect}  missed {o.missed}  false positives {o.false_positive}\n\n"
            + outcome_table(sc))

    # ---- selection
    def _row_selected(self, t: QTableWidget):
        rows = t.selectedItems()
        if rows:
            self.view.select(rows[0].data(Qt.UserRole))

    def _box_clicked(self, det_id: str):
        self.view.select(det_id)
        for t in (self.dets, self.globals, self.seats):
            for r in range(t.rowCount()):
                for c in range(t.columnCount()):
                    it = t.item(r, c)
                    if it is not None and it.data(Qt.UserRole) == det_id:
                        t.blockSignals(True)
                        t.selectRow(r)
                        t.blockSignals(False)
                        self.tabs.setCurrentWidget(t)
                        return

    # ---- corrections: edit what the reader got wrong, save picture and truth as a fixture
    FIELDS = (("hero_cards", "Hero cards (As Kh)"), ("board", "Board (2c 7d Js)"), ("shown_cards", "Shown cards"),
              ("pot", "Pot amount"), ("pot_includes_bets", "Pot includes bets (yes/no)"), ("blinds", "Blinds (1/2)"),
              ("dealer_seat", "Dealer seat"), ("acting_seat", "Acting seat"), ("hero_to_act", "Your turn (yes/no)"),
              ("buttons", "Buttons (Fold, Call 4, Raise to 8)"), ("hand_id", "Hand id"))
    SEAT_COLS = ("Seat", "You", "Name", "Stack", "Bet", "State")

    def _build_correct(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        hint = QLabel("Fix anything the reader got wrong, then save the picture with this truth as a test "
                      "fixture. Seats: state is in_hand, folded, all_in or sitting_out; leave a cell empty "
                      "when the picture doesn't show it.")
        hint.setWordWrap(True)
        v.addWidget(hint)
        self.fix_fields = QTableWidget(len(self.FIELDS), 2)
        self.fix_fields.setHorizontalHeaderLabels(["Field", "Value"])
        self.fix_fields.verticalHeader().setVisible(False)
        self.fix_fields.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.fix_fields.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        for i, (_, label) in enumerate(self.FIELDS):
            it = QTableWidgetItem(label)
            it.setFlags(it.flags() & ~Qt.ItemIsEditable)
            self.fix_fields.setItem(i, 0, it)
        self.fix_seats = QTableWidget(0, len(self.SEAT_COLS))
        self.fix_seats.setHorizontalHeaderLabels(list(self.SEAT_COLS))
        self.fix_seats.verticalHeader().setVisible(False)
        self.fix_seats.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.fix_status = QLabel("")
        self.fix_status.setWordWrap(True)
        row = QHBoxLayout()
        for text, fn in (("Draft from read", self._draft), ("Add seat", self._add_seat),
                         ("Remove seat", self._remove_seat), ("Save as fixture", self.save_fixture_dialog)):
            b = QPushButton(text)
            b.clicked.connect(fn)
            row.addWidget(b)
        v.addWidget(self.fix_fields, 2)
        v.addWidget(self.fix_seats, 3)
        v.addWidget(self.fix_status)
        v.addLayout(row)
        self.fix_plates: Dict[int, Any] = {}
        return w

    def _fill_correct(self, truth: dict, drafted: bool):
        def txt(v):
            if v is None:
                return ""
            if isinstance(v, bool):
                return "yes" if v else "no"
            if isinstance(v, list):
                return (" / " if all(isinstance(x, (int, float)) for x in v) else " ").join(
                    f"{x:g}" if isinstance(x, float) else str(x) for x in v) if v else ""
            return f"{v:g}" if isinstance(v, float) else str(v)

        pot = truth.get("pot") or {}
        vals = dict(truth)
        mode = pot.get("mode")
        vals["pot"] = pot.get("total") if mode == "all" else pot.get("collected") if pot else None
        vals["pot_includes_bets"] = (mode == "all") if pot else None
        vals["buttons"] = ", ".join(truth.get("buttons") or [])
        for i, (k, _) in enumerate(self.FIELDS):
            self.fix_fields.setItem(i, 1, QTableWidgetItem(txt(vals.get(k))))
        seats = truth.get("seats", [])
        self.fix_seats.setRowCount(len(seats))
        self.fix_plates = {}
        for r, st in enumerate(seats):
            self.fix_plates[r] = st.get("plate")
            for c, v in enumerate((st.get("index", r), st.get("is_hero", False), st.get("name"), st.get("stack"),
                                   st.get("bet"), st.get("state"))):
                self.fix_seats.setItem(r, c, QTableWidgetItem(txt(v)))
        self.fix_status.setText("Drafted from the read: check every value before saving." if drafted
                                else f"Truth from {self.truth_path.name if self.truth_path else 'file'}.")

    def _draft(self):
        if self.frame is not None:
            self._fill_correct(truth_from_frame(self.frame), drafted=True)

    def _add_seat(self):
        r = self.fix_seats.rowCount()
        self.fix_seats.insertRow(r)
        self.fix_seats.setItem(r, 0, QTableWidgetItem(str(r)))
        self.fix_seats.setItem(r, 1, QTableWidgetItem("no"))

    def _remove_seat(self):
        r = self.fix_seats.currentRow()
        if r >= 0:
            self.fix_seats.removeRow(r)

    def edited_truth(self) -> dict:
        """The truth as edited on the Correct tab. Raises ValueError with what is wrong."""
        import re as _re

        def get(t, r, c):
            it = t.item(r, c)
            return it.text().strip() if it is not None else ""

        def num(x, what):
            if x == "":
                return None
            try:
                return float(x.replace(",", "").replace("$", "").replace("€", "").replace("£", ""))
            except ValueError:
                raise ValueError(f"{what}: not a number: {x!r}") from None

        def yes(x):
            return None if x == "" else x.lower() in ("yes", "y", "true", "1")

        def cards(x, what):
            cs = x.replace(",", " ").split()
            bad = [c for c in cs if not _re.fullmatch(r"(10|[2-9TJQKA])[shdc]", c, _re.I)]
            if bad:
                raise ValueError(f"{what}: not cards: {', '.join(bad)} (write As, Td, 9c)")
            return [("T" if c[:-1] == "10" else c[:-1].upper()) + c[-1].lower() for c in cs]

        f = {k: get(self.fix_fields, i, 1) for i, (k, _) in enumerate(self.FIELDS)}
        seats = []
        for r in range(self.fix_seats.rowCount()):
            state = get(self.fix_seats, r, 5) or None
            if state not in (None, "in_hand", "folded", "all_in", "sitting_out"):
                raise ValueError(f"seat row {r + 1}: state {state!r} (in_hand, folded, all_in or sitting_out)")
            idx = num(get(self.fix_seats, r, 0), f"seat row {r + 1}")
            seats.append({"index": int(idx) if idx is not None else r, "is_hero": bool(yes(get(self.fix_seats, r, 1))),
                          "plate": self.fix_plates.get(r), "name": get(self.fix_seats, r, 2) or None,
                          "stack": num(get(self.fix_seats, r, 3), f"seat row {r + 1} stack"),
                          "bet": num(get(self.fix_seats, r, 4), f"seat row {r + 1} bet") or 0.0, "state": state})
        missing = [s["index"] for s in seats if s["plate"] is None]
        if missing:
            raise ValueError(f"seats {missing} have no place on the picture: only seats the reader found can be "
                             "saved for now (add the rest later in the truth file)")
        pot = num(f["pot"], "pot")
        bets = sum(s["bet"] for s in seats)
        pot_t = None
        if pot is not None:
            pot_t = ({"collected": max(0.0, pot - bets), "total": pot, "mode": "all"} if yes(f["pot_includes_bets"])
                     else {"collected": pot, "total": pot + bets, "mode": "pot"})
        blinds = None
        if f["blinds"]:
            parts = [p for p in _re.split(r"[/ ]+", f["blinds"]) if p]
            if len(parts) != 2:
                raise ValueError(f"blinds: write small/big, e.g. 1/2, got {f['blinds']!r}")
            blinds = [num(parts[0], "blinds"), num(parts[1], "blinds")]
        seat_ids = {s["index"] for s in seats}
        for k in ("dealer_seat", "acting_seat"):
            v = num(f[k], k)
            if v is not None and int(v) not in seat_ids:
                raise ValueError(f"{k}: seat {int(v)} is not in the seats table")
        dealer, acting = num(f["dealer_seat"], "dealer"), num(f["acting_seat"], "acting")
        board = cards(f["board"], "board")
        if len(board) not in (0, 3, 4, 5):
            raise ValueError(f"board: {len(board)} cards (0, 3, 4 or 5)")
        return {"seats": seats, "hero_cards": cards(f["hero_cards"], "hero cards"), "board": board,
                "shown_cards": cards(f["shown_cards"], "shown cards"), "pot": pot_t,
                "dealer_seat": None if dealer is None else int(dealer),
                "acting_seat": None if acting is None else int(acting),
                "hero_to_act": bool(yes(f["hero_to_act"])),
                "buttons": [b.strip() for b in f["buttons"].split(",") if b.strip()],
                "hand_id": f["hand_id"] or None, "blinds": blinds}

    def save_fixture_dialog(self):
        if self.image is None:
            return
        try:
            truth = self.edited_truth()
        except ValueError as exc:
            self.tabs.setCurrentWidget(self.correct)
            QMessageBox.warning(self, "Correct", str(exc))
            return
        default = self.profile.name if self.profile else (self.path.parent.name if self.path else "interface")
        name, ok = QInputDialog.getText(self, "Save as fixture", f"Interface (folder under {self.fixture_root}):",
                                        text=default)
        if not ok or not name.strip():
            return
        stem = self.path.stem if self.path else "frame"
        if self.cap is not None:
            stem += f"-f{self.slider.value()}"
        src = {"file": str(self.path) if self.path else None,
               **({"frame": int(self.slider.value())} if self.cap is not None else {})}
        out = save_fixture(self.image, truth, name.strip(), stem, self.fixture_root, src)
        self.truth, self.truth_path = truth, out
        self._fill()
        self.statusBar().showMessage(f"Saved {out}")

    def run_report(self):
        try:
            out = accuracy_report(self.fixture_root, backend=self.backend, log=lambda m: self.statusBar().showMessage(m))
        except Exception as exc:
            QMessageBox.warning(self, "Accuracy report", f"{type(exc).__name__}: {exc}")
            return
        self.score_text.setPlainText(out.read_text())
        self.tabs.setCurrentWidget(self.score_text)
        self.statusBar().showMessage(f"Wrote {out}")

    def save_json(self):
        if self.frame is None:
            return
        default = str((self.path or Path("frame")).with_suffix(".frame.json"))
        p, _ = QFileDialog.getSaveFileName(self, "Save the read as JSON", default, "JSON (*.json)")
        if p:
            Path(p).write_text(json.dumps(self.frame.to_dict(), indent=1) + "\n")

    def closeEvent(self, e):
        self._close_video()
        for t in list(self.threads):
            t.wait(5000)
        super().closeEvent(e)


def main(argv: Optional[List[str]] = None, backend: str = "classic", path: Optional[str] = None,
         truth: Optional[str] = None, profile: Optional[str] = None) -> int:
    app = QApplication.instance() or QApplication(sys.argv[:1])
    if not app.styleSheet():
        from .style import apply_theme
        apply_theme(app)
    win = Viewer(backend, profile=profile)
    win.show()
    if truth:
        win.open_truth(truth, read=False)
    if path and Path(path).is_dir():
        win.open_folder(path)
    elif path:
        win.open_path(path)
    return app.exec()
