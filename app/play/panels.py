"""The side of the window: the score, our bot's advice, and what happened in the hand."""
from __future__ import annotations

from typing import Dict, List, Sequence, Tuple

from PySide6.QtCore import QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QFrame, QGridLayout, QLabel, QScrollArea, QSizePolicy, QVBoxLayout, QWidget

from . import score, words
from .look import Look
from .small import FitButton, FitLabel, fitted


class Card(QFrame):
    def __init__(self, title: str):
        super().__init__()
        self.setObjectName("card")
        self.box = QVBoxLayout(self)
        self.box.setContentsMargins(14, 10, 14, 12)
        self.box.setSpacing(6)
        head = QLabel(title)
        head.setObjectName("head")
        self.box.addWidget(head)


def _muted(text: str = "") -> QLabel:
    label = QLabel(text)
    label.setObjectName("muted")
    label.setWordWrap(True)
    return label


class ScoreCard(Card):
    def __init__(self):
        super().__init__("Your score")
        self.total = FitLabel()
        self.total.setObjectName("big")
        self.box.addWidget(self.total)
        grid = QGridLayout()
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(3)
        self.rows = {}
        for k, (key, name, tip) in enumerate((
                ("hands", "Hands", ""),
                ("per100", "Per 100 hands", "Big blinds won per 100 hands, and one standard error: how much of it can be luck."),
                ("fair", "Without all-in luck", "The same, but when players were all in before the last card, what they would win on average counts."),
        )):
            left, right = _muted(name), FitLabel()
            left.setWordWrap(False)
            left.setToolTip(tip)
            right.setToolTip(tip)
            right.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            grid.addWidget(left, k, 0)
            grid.addWidget(right, k, 1)
            self.rows[key] = right
        grid.setColumnStretch(1, 1)
        self.box.addLayout(grid)
        self.note = _muted()
        self.box.addWidget(self.note)

    def show_score(self, s: score.Score) -> None:
        self.total.setText(f"{score.signed(s.total)} big blinds")
        self.rows["hands"].setText(f"{s.hands:,}")
        self.rows["per100"].setText(score.with_error(s.won))
        self.rows["fair"].setText(score.with_error(s.fair))
        self.note.setText(f"You asked our bot in {s.asked} of them." if s.asked else "")
        self.note.setVisible(bool(s.asked))


class Bars(QWidget):
    """Each move with a bar as long as its chance."""

    def __init__(self, colours: Look):
        super().__init__()
        self.colours = colours
        self.rows: List[Tuple[str, float]] = []
        self.row = 34
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setFixedHeight(0)

    def show_rows(self, rows: Sequence[Tuple[str, float]]) -> None:
        self.rows = list(rows)
        self.row = 34 if len(self.rows) <= 4 else 27  # many moves stand closer, so that the hand below keeps its room
        self.setFixedHeight(self.row * len(self.rows))
        self.update()

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        for k, (what, chance) in enumerate(self.rows):
            y, w = k * self.row, self.width()
            p.setPen(QColor(self.colours.text))
            row = QRectF(0, y, w, self.row - (12 if self.row > 30 else 8))
            left, right = what[:1].upper() + what[1:], words.percent(chance)
            p.setFont(fitted(self.font(), f"{left}  {right}", w))
            p.drawText(row, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter | Qt.TextFlag.TextDontClip, left)
            p.drawText(row, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter | Qt.TextFlag.TextDontClip, right)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(self.colours.border))
            p.drawRoundedRect(QRectF(0, y + self.row - (11 if self.row > 30 else 7), w, 5), 2.5, 2.5)
            p.setBrush(QColor(self.colours.accent))
            p.drawRoundedRect(QRectF(0, y + self.row - (11 if self.row > 30 else 7), max(5.0, w * chance), 5), 2.5, 2.5)


class AdviceCard(Card):
    asked = Signal()

    def __init__(self, colours: Look):
        super().__init__("Our bot")
        self.button = FitButton("What would our bot do here?")
        self.button.clicked.connect(self.asked)
        self.box.addWidget(self.button)
        self.bars = Bars(colours)
        self.box.addWidget(self.bars)
        self.note = _muted()
        self.box.addWidget(self.note)
        self.say("")

    def say(self, text: str) -> None:
        self.bars.show_rows([])
        self.button.show()
        self.note.setText(text)
        self.note.setVisible(bool(text))

    def show_advice(self, rows: Sequence[Tuple[str, float]]) -> None:
        self.button.hide()  # the answer stands where the question was
        self.bars.show_rows(rows)
        self.bars.setAccessibleName(words.sentence(rows))
        self.note.setText("The hand is marked: you asked.")
        self.note.setVisible(True)


class HandCard(Card):
    """The hand so far, in words, the newest at the bottom."""

    def __init__(self):
        super().__init__("This hand")
        self.text = QLabel()
        self.text.setWordWrap(True)
        self.text.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self.text.setTextFormat(Qt.TextFormat.RichText)
        self.area = QScrollArea()
        self.area.setWidgetResizable(True)
        self.area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.area.setWidget(self.text)
        self.area.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.area.verticalScrollBar().rangeChanged.connect(lambda *_: self._to_the_end())
        self.setMinimumHeight(84)
        self.box.addWidget(self.area, 1)

    def show_hand(self, seen: Dict, who: Sequence[str], muted: str) -> None:
        head = lambda text: f"<div style='color:{muted}; margin-top:6px'>{text}</div>"
        small, big = seen["blinds"]
        lines = [head(words.STREETS["preflop"]),
                 f"<div>{who[seen['small_blind']]}: small blind {small}</div>",
                 f"<div>{who[seen['big_blind']]}: big blind {big}</div>"]
        shown = {"flop": 3, "turn": 4, "river": 5}
        street, bet = "preflop", big

        def turn_up(to: str) -> None:
            nonlocal street, bet
            for name in ("flop", "turn", "river"):
                if shown[name] > shown.get(street, 0) and shown[name] <= shown[to]:
                    lines.append(head(f"{words.STREETS[name]}: {words.cards(seen['board'][:shown[name]])}"))
                    street, bet = name, 0

        for m in seen["moves"]:
            if m["street"] != street:
                turn_up(m["street"])
            lines.append(f"<div>{who[m['place']]}: {words.move(m, bet)[0].lower() + words.move(m, bet)[1:]}</div>")
            if m["action"] == "raise":
                bet = m["to"]
        if len(seen["board"]) >= 3:
            turn_up({3: "flop", 4: "turn", 5: "river"}[len(seen["board"])])
        if seen["over"]:
            lines.append(head("Result"))
            lines += [f"<div><b>{line}</b></div>" for line in words.ending(seen, who)]
            winners = {w for pot in seen["result"]["pots"] for w in pot["winners"]}
            for place, category in enumerate(seen["result"]["made"]):
                if category and place not in winners:
                    held = words.made(category, seen["places"][place]["cards"] + seen["board"])
                    lines.append(f"<div>{who[place]} had {held}</div>")
        self.text.setText("".join(lines))
        QTimer.singleShot(0, self._to_the_end)

    def _to_the_end(self) -> None:
        bar = self.area.verticalScrollBar()
        bar.setValue(bar.maximum())
