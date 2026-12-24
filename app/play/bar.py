"""The person's buttons. Every button says what it will do, with the amount."""
from __future__ import annotations

from typing import Dict, Optional

from PySide6.QtCore import QEvent, Qt, Signal
from PySide6.QtWidgets import QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QSlider, QSpinBox, QStackedWidget, QVBoxLayout, QWidget

from . import words


class ActionBar(QFrame):
    moved = Signal(str, object)  # action, amount
    next_hand = Signal()
    finish = Signal()

    def __init__(self):
        super().__init__()
        self.setObjectName("bar")
        self.setFixedHeight(118)
        self.legal: Optional[Dict] = None
        self.pot = self.bet = self.owed = 0
        self.pages = QStackedWidget()
        outer = QVBoxLayout(self)
        outer.setContentsMargins(16, 10, 16, 12)
        outer.addWidget(self.pages)
        self.pages.addWidget(self._moves())
        self.pages.addWidget(self._one_button())

    def _moves(self) -> QWidget:
        page = QWidget()
        row = QHBoxLayout(page)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(10)
        self.fold, self.call, self.raise_ = QPushButton("Fold"), QPushButton("Check"), QPushButton("Raise")
        for b, name, width, tip in ((self.fold, "move", 130, "Key F"), (self.call, "move", 190, "Key C")):
            b.setObjectName(name)
            b.setFixedSize(width, 62)
            b.setToolTip(tip)
        self.raise_.setObjectName("main")
        self.raise_.setMinimumWidth(220)
        self.raise_.setFixedHeight(62)
        self.raise_.setToolTip("Key R, then Enter")
        keys = lambda text: self._hint(text)
        for b, hint in ((self.fold, "F"), (self.call, "C")):
            col = QVBoxLayout()
            col.setSpacing(4)
            col.addWidget(b)
            col.addWidget(keys(hint))
            row.addLayout(col)
        row.addStretch(1)

        middle = QGridLayout()
        middle.setHorizontalSpacing(8)
        middle.setVerticalSpacing(6)
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setMinimumWidth(280)
        self.slider.setFixedHeight(26)
        self.slider.setAccessibleName("Size of the raise")
        self.number = QSpinBox()
        self.number.setButtonSymbols(QSpinBox.ButtonSymbols.NoButtons)
        self.number.setGroupSeparatorShown(True)
        self.number.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.number.setFixedSize(120, 40)
        self.number.setAccessibleName("Raise to")
        # Letters are keys of the window, not text for this field.
        self.number.installEventFilter(self)
        self.number.lineEdit().installEventFilter(self)
        self.sizes = {}
        quick = QHBoxLayout()
        quick.setSpacing(8)
        for key, text in (("half", "Half pot"), ("pot", "Pot"), ("all", "All in")):
            b = QPushButton(text)
            b.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            b.clicked.connect(lambda _=False, k=key: self.set_size(k))
            self.sizes[key] = b
            quick.addWidget(b)
        middle.addLayout(quick, 0, 0)
        middle.addWidget(self.number, 0, 1)
        middle.addWidget(self.slider, 1, 0, 1, 2)
        row.addLayout(middle)
        row.addSpacing(6)
        col = QVBoxLayout()
        col.setSpacing(4)
        col.addWidget(self.raise_)
        col.addWidget(keys("R, then Enter"))
        row.addLayout(col)

        self.fold.clicked.connect(lambda: self.play("fold"))
        self.call.clicked.connect(lambda: self.play("call"))
        self.raise_.clicked.connect(lambda: self.play("raise"))
        self.slider.valueChanged.connect(self.number.setValue)
        self.number.valueChanged.connect(self._sized)
        for b in (self.fold, self.call, self.raise_, self.slider):
            b.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        return page

    @staticmethod
    def _hint(text: str) -> QLabel:
        label = QLabel(text)
        label.setObjectName("muted")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        return label

    def _one_button(self) -> QWidget:
        page = QWidget()
        col = QVBoxLayout(page)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(4)
        self.big = QPushButton()
        self.big.setObjectName("main")
        self.big.setFixedSize(320, 62)
        self.big.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.big.clicked.connect(self._big_clicked)
        self.under = self._hint("Enter")
        col.addWidget(self.big, 0, Qt.AlignmentFlag.AlignHCenter)
        col.addWidget(self.under)
        self._big_does = "next"
        return page

    # ----- what it shows -----

    def your_turn(self, seen: Dict) -> None:
        legal, me = seen["legal"], seen["places"][0]
        self.legal = legal
        self.pot, self.bet = seen["pot"], max(p["bet"] for p in seen["places"])
        self.owed = legal["call"] or 0
        self.most = me["bet"] + me["stack"]
        self.pages.setCurrentIndex(0)
        self.fold.setEnabled(legal["fold"])
        self.fold.setToolTip("Key F" if legal["fold"] else "Checking is free, so there is nothing to fold to")
        self.call.setEnabled(True)
        if legal["check"]:
            self.call.setText("Check")
        else:
            self.call.setText(f"Call {words.chips(self.owed)}" + ("\nall in" if self.owed == me["stack"] else ""))
        can = legal["raise"] is not None
        for w in (self.raise_, self.slider, self.number, *self.sizes.values()):
            w.setEnabled(can)
        if can:
            low, high = legal["raise"]
            for w in (self.slider, self.number):
                w.blockSignals(True)
                w.setRange(low, high)
                w.setValue(low)
                w.blockSignals(False)
            self.slider.setPageStep(max(1, (high - low) // 10))
            self.slider.setSingleStep(100)
            self._sized(low)
        else:
            self.raise_.setText("No raise possible")

    def wait(self, folded: bool) -> None:
        """Somebody else's turn."""
        self.legal = None
        if folded:
            self._one("finish", "Finish the hand", "Enter. You folded; the others play on.")
            return
        self.pages.setCurrentIndex(0)
        for w in (self.fold, self.call, self.raise_, self.slider, self.number, *self.sizes.values()):
            w.setEnabled(False)
        self.call.setText("Check or call")
        self.raise_.setText("Raise")

    def _one(self, does: str, text: str, under: str, enabled: bool = True) -> None:
        self.legal = None
        self._big_does = does
        self.big.setText(text)
        self.big.setEnabled(enabled)
        self.under.setText(under)
        self.pages.setCurrentIndex(1)

    def between_hands(self, first: bool, by_itself: bool) -> None:
        self._one("next", "Deal the first hand" if first else "Next hand",
                  "Enter" + (". It also comes by itself." if by_itself and not first else ""))

    def shut(self, text: str) -> None:
        self._one("none", text, "", enabled=False)

    # ----- what it does -----

    def size_of(self, key: str) -> int:
        """A quick size as the total bet, within what the rules allow. Pot: the pot after calling, on top of the bet."""
        low, high = self.legal["raise"]
        if key == "all":
            return high
        extra = (self.pot + self.owed) * (0.5 if key == "half" else 1.0)
        return min(max(round(self.bet + extra), low), high)

    def set_size(self, key: str) -> None:
        if self.legal and self.legal["raise"]:
            self.number.setValue(self.size_of(key))

    def _sized(self, value: int) -> None:
        self.slider.blockSignals(True)
        self.slider.setValue(value)
        self.slider.blockSignals(False)
        if self.legal and self.legal["raise"]:
            text = words.option("raise", value, self.bet, self.most)
            self.raise_.setText(text[0].upper() + text[1:])

    def play(self, what: str) -> None:
        """A button or its key. Nothing happens if the rules don't allow it."""
        legal = self.legal
        if legal is None:
            return
        if what == "fold" and legal["fold"]:
            move = ("fold", None)
        elif what == "call":
            move = ("check" if legal["check"] else "call", None)
        elif what == "raise" and legal["raise"]:
            self.number.interpretText()
            move = ("raise", self.number.value())
        else:
            return
        self.legal = None  # one move a turn, however fast somebody clicks
        self.moved.emit(*move)

    def _big_clicked(self) -> None:
        {"next": self.next_hand.emit, "finish": self.finish.emit}.get(self._big_does, lambda: None)()

    def key(self, key: int) -> bool:
        """F, C, R and Enter. True if the key was one of ours."""
        enter = key in (Qt.Key.Key_Return, Qt.Key.Key_Enter)
        if self.pages.currentIndex() == 1:
            if enter and self.big.isEnabled():
                self._big_clicked()
            return enter
        if key == Qt.Key.Key_F:
            self.play("fold")
        elif key == Qt.Key.Key_C:
            self.play("call")
        elif key == Qt.Key.Key_R:
            if self.number.isEnabled():
                self.number.setFocus(Qt.FocusReason.ShortcutFocusReason)
                self.number.selectAll()
        elif enter:
            # Only when the raise is being typed, so that a stray Enter never puts chips in.
            if self.number.hasFocus() or self.number.lineEdit().hasFocus():
                self.play("raise")
        else:
            return False
        return True

    def eventFilter(self, watched, event) -> bool:
        if event.type() in (QEvent.Type.KeyPress, QEvent.Type.ShortcutOverride):
            ours = event.key() in (Qt.Key.Key_F, Qt.Key.Key_C, Qt.Key.Key_R, Qt.Key.Key_Return, Qt.Key.Key_Enter)
            if ours and not event.modifiers() & (Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.MetaModifier):
                if event.type() == QEvent.Type.KeyPress and not event.isAutoRepeat():
                    self.key(event.key())
                event.accept()
                return True
        return super().eventFilter(watched, event)
