"""The window with the table."""
from __future__ import annotations

import random
import secrets
from pathlib import Path
from typing import List, Optional

from PySide6.QtCore import Qt, QTimer, QUrl
from PySide6.QtGui import QDesktopServices, QGuiApplication
from PySide6.QtWidgets import (QApplication, QDialog, QDialogButtonBox, QFileDialog, QFormLayout, QFrame,
                               QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox, QPushButton, QVBoxLayout, QWidget)

from . import bots, look, screen, words
from .bar import ActionBar
from .game import BIG, SPEEDS, STACK, YOU, Game, engine
from .hands import HandFile
from .panels import AdviceCard, HandCard, ScoreCard
from .prefs import Prefs
from .score import Score
from .small import Choice, FitLabel, Tick
from .table_view import Picture, TableView

NEXT_HAND_MS = {"at once": 1500, "normal": 4000, "slow": 7000}
NO_ENGINE = (f"The table needs the engine part of PokerScribe. It isn't built yet, or it is older than the table.\n"
             f"In {bots.TERMINAL}, in PokerScribe's folder:  {bots.ENGINE}")


class SettingsDialog(QDialog):
    def __init__(self, prefs: Prefs, parent: QWidget):
        super().__init__(parent)
        self.setWindowTitle("Settings of the table")
        self.setMinimumWidth(560)
        form = QFormLayout()
        form.setVerticalSpacing(12)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)
        self.strategy = QLineEdit(prefs.strategy)
        self.strategy.setPlaceholderText("the bot made on this computer")
        choose = QPushButton("Choose…")
        choose.clicked.connect(self._choose)
        row = QHBoxLayout()
        row.setSpacing(8)
        row.addWidget(self.strategy, 1)
        row.addWidget(choose)
        form.addRow("Strategy file", row)
        help_ = QLabel("A file, or a name as the engine writes it: FILE.bps?tables=FOLDER, plcp:FILE?tables=FOLDER, or a whole "
                       "council:… name. It is read from the disk, never loaded whole.")
        help_.setObjectName("muted")
        help_.setWordWrap(True)
        form.addRow("", help_)
        self.look = Choice()
        for key, text in (("system", "As the computer"), ("light", "Light"), ("dark", "Dark")):
            self.look.addItem(text, key)
        self.look.setCurrentIndex(self.look.findData(prefs.look))
        form.addRow("Colours", self.look)
        self.by_itself = Tick("The next hand comes by itself")
        self.by_itself.setChecked(prefs.by_itself)
        form.addRow("", self.by_itself)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(20, 18, 20, 16)
        outer.setSpacing(16)
        outer.addLayout(form)
        outer.addWidget(buttons)

    def _choose(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Choose a strategy file", str(Path.home()), "Strategy files (*.bps *.plcp);;All files (*)")
        if path:
            self.strategy.setText(("plcp:" if path.endswith(".plcp") else "") + path)


class PlayWindow(QMainWindow):
    def __init__(self, prefs: Optional[Prefs] = None, seed: Optional[int] = None, hands_folder: Optional[Path] = None):
        super().__init__()
        self.prefs = prefs or Prefs.load()
        self.seed = seed  # only for tests and pictures: otherwise every session is dealt from fresh numbers
        self.hands_folder = hands_folder
        self.colours = look.look(self.prefs.look)
        self.game: Optional[Game] = None
        self.score = Score()
        self.asked_now = False
        self.who = ["You"] + [f"Bot {k}" for k in range(1, 6)]
        self.labels = [""] * 6
        self.setWindowTitle("PokerScribe: play against our bots")
        self._build()
        self.resize(1280, 800)
        self.setMinimumSize(*screen.LEAST)
        self._next = QTimer(self)
        self._next.setSingleShot(True)
        self._next.timeout.connect(self.next_hand)
        QGuiApplication.styleHints().colorSchemeChanged.connect(lambda _: self._recolour())
        self._recolour()
        self.new_session()

    # ----- the window -----

    def _build(self) -> None:
        top = QFrame()
        top.setObjectName("top")
        row = QHBoxLayout(top)
        row.setContentsMargins(16, 8, 16, 8)
        row.setSpacing(10)
        self.lineup = Choice()
        for x in bots.LINEUPS:
            self.lineup.addItem(x.title, x.key)
            self.lineup.setItemData(self.lineup.count() - 1, x.about, Qt.ItemDataRole.ToolTipRole)
        self.lineup.setMinimumWidth(250)
        self.lineup.activated.connect(lambda _: self._choose_lineup(self.lineup.currentData()))
        self.about = FitLabel()
        self.about.setObjectName("muted")
        self.speed = Choice()
        for key, text in (("at once", "Bots: at once"), ("normal", "Bots: normal"), ("slow", "Bots: slow")):
            self.speed.addItem(text, key)
        self.speed.setCurrentIndex(self.speed.findData(self.prefs.speed))
        self.speed.activated.connect(lambda _: self.set_speed(self.speed.currentData()))
        settings = QPushButton("Settings")
        settings.clicked.connect(self.open_settings)
        row.addWidget(QLabel("Against"))
        row.addWidget(self.lineup)
        row.addWidget(self.about, 1)
        row.addWidget(self.speed)
        row.addWidget(settings)

        self.table = TableView(self.colours)
        self.problem = QLabel()
        self.problem.setObjectName("problem")
        self.problem.setWordWrap(True)
        self.problem.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.problem.hide()
        self.score_card, self.advice_card, self.hand_card = ScoreCard(), AdviceCard(self.colours), HandCard()
        self.advice_card.asked.connect(self.ask)
        self.all_cards = Tick("Show all cards afterwards")
        self.all_cards.setChecked(self.prefs.all_cards)
        self.all_cards.toggled.connect(self._set_all_cards)
        side = QWidget()
        side.setFixedWidth(296)
        col = QVBoxLayout(side)
        col.setContentsMargins(0, 8, 14, 8)
        col.setSpacing(8)
        col.addWidget(self.problem)
        col.addWidget(self.score_card)
        col.addWidget(self.advice_card)
        col.addWidget(self.hand_card, 1)
        col.addWidget(self.all_cards)

        middle = QHBoxLayout()
        middle.setContentsMargins(10, 0, 0, 0)
        middle.setSpacing(6)
        middle.addWidget(self.table, 1)
        middle.addWidget(side)
        self.bar = ActionBar()
        self.bar.moved.connect(self._move)
        self.bar.next_hand.connect(self.next_hand)
        self.bar.finish.connect(self._finish)
        whole = QWidget()
        outer = QVBoxLayout(whole)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        outer.addWidget(top)
        outer.addLayout(middle, 1)
        outer.addWidget(self.bar)
        self.setCentralWidget(whole)
        for w in (self.lineup, self.speed, settings, self.all_cards, self.advice_card.button):
            w.setFocusPolicy(Qt.FocusPolicy.TabFocus)

    def _recolour(self) -> None:
        self.colours = look.look(self.prefs.look)
        look.apply(QApplication.instance(), self.colours)
        self.table.set_colours(self.colours)
        self.advice_card.bars.colours = self.colours
        if self.game and self.game.seen:
            self.hand_card.show_hand(self.game.seen, self.who, self.colours.muted)

    def keyPressEvent(self, event) -> None:
        plain = not event.modifiers() & (Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.MetaModifier | Qt.KeyboardModifier.AltModifier)
        if plain and not event.isAutoRepeat() and self.bar.key(event.key()):
            event.accept()
        else:
            super().keyPressEvent(event)

    def closeEvent(self, event) -> None:
        self._next.stop()
        if self.game:
            self.game.close()
        self.prefs.save()
        super().closeEvent(event)

    # ----- the session -----

    def new_session(self) -> None:
        """New players, a new score, a new file for the hands."""
        self._next.stop()
        if self.game:
            self.game.close()
            self.game = None
        self.score, self.asked_now = Score(), False
        self.score_card.show_score(self.score)
        self.advice_card.say("")
        self.hand_card.text.setText("")
        self.hands = HandFile(self.hands_folder)
        if engine() is None:
            self.lineup.setEnabled(False)
            self.advice_card.button.setEnabled(False)
            self.table.show_picture(Picture(message=NO_ENGINE))
            self.bar.shut("No table yet")
            return
        strategy, problem = bots.find(self.prefs.strategy)
        key = self.prefs.lineup if self.prefs.lineup in bots.BY_KEY else "council"
        if strategy is None:
            if bots.BY_KEY[key].needs_file:
                key = "learned"
            self.problem.setText(f"{problem}\n\nTo make a small one, type this in {bots.TERMINAL}, in PokerScribe's folder:\n{bots.MAKE}\n\n"
                                 "Or choose a file in the settings. The weak players need none.")
        elif not bots.can_sit(key, strategy):
            key = "council"
        self.problem.setVisible(strategy is None)
        self.advice_card.setVisible(strategy is not None)
        for k, x in enumerate(bots.LINEUPS):
            self.lineup.model().item(k).setEnabled(bots.can_sit(x.key, strategy))
        self.lineup.setCurrentIndex(self.lineup.findData(key))
        about = bots.BY_KEY[key].about
        if bots.BY_KEY[key].needs_file and strategy.mend:
            about += " Its mend for very big raises is in."
        self.about.setText(about)
        dice = random.Random(self.seed) if self.seed is not None else random.SystemRandom()
        chairs = bots.table(key, strategy, dice)
        self.labels = ["", *(c.label for c in chairs)] if key == "mix" else [""] * 6
        self.adviser = bots.adviser(key, strategy)
        self.advice_card.button.setEnabled(False)
        seed = self.seed if self.seed is not None else secrets.randbits(63)
        self.table.show_picture(Picture(message="The players sit down…"))
        self.bar.shut("One moment…")
        self.game = Game([None, *(c.name for c in chairs)], seed, self.adviser, dice.randrange(6), self.prefs.speed, self)
        self.game.opened.connect(self._opened)
        self.game.changed.connect(self._changed)
        self.game.your_turn.connect(self._your_turn)
        self.game.advised.connect(self._advised)
        self.game.finished.connect(self._finished)
        self.game.failed.connect(self._failed)

    def _opened(self) -> None:
        self.table.show_picture(Picture(message=f"Play chips, {words.chips(STACK)} each, full again every hand.\nBlinds 50 and 100."))
        self.bar.between_hands(first=True, by_itself=self.prefs.by_itself)

    def _failed(self, why: str) -> None:
        self._next.stop()
        self.table.show_picture(Picture(message="This table can't go on. The reason is on the right."))
        self.problem.setText(f"{why}\n\nChoose other players above, or another file in the settings.")
        self.problem.show()
        self.bar.shut("No hand")

    def next_hand(self) -> None:
        self._next.stop()
        if self.game and not self.game.busy and (not self.game.seen or self.game.seen["over"]):
            self.asked_now = False
            self.bar.shut("Dealing…")
            self.game.deal()

    def _picture(self, seen: dict) -> Picture:
        show = seen["over"] and self.prefs.all_cards
        return Picture(seen, self.who, self.labels, seen.get("all_cards") if show else None)

    def _changed(self, seen: dict) -> None:
        self.table.show_picture(self._picture(seen))
        self.hand_card.show_hand(seen, self.who, self.colours.muted)
        self.advice_card.button.setEnabled(False)
        if self.adviser:
            self.advice_card.say("")
        if not seen["over"] and seen["to_act"] != YOU:
            self.bar.wait(folded=seen["places"][YOU]["folded"])

    def _your_turn(self, seen: dict) -> None:
        self.bar.your_turn(seen)
        self.advice_card.button.setEnabled(self.adviser is not None)

    def _move(self, action: str, amount) -> None:
        self.advice_card.button.setEnabled(False)
        self.setFocus()
        self.game.move(action, amount)
        self.bar.wait(folded=False)

    def _finish(self) -> None:
        self.bar.shut("Finishing the hand…")
        self.game.finish_quickly()

    def ask(self) -> None:
        if self.game and self.game.ask():
            self.asked_now = True
            self.advice_card.button.setEnabled(False)
            self.advice_card.say("Thinking…")

    def _advised(self, rows: List) -> None:
        self.advice_card.show_advice(words.advice(rows, self.bar.bet, self.bar.most))

    def _finished(self, seen: dict, all_cards: List) -> None:
        result = seen["result"]
        self.score.add(result["net"][YOU] / BIG, result["fair"][YOU] / BIG, self.asked_now)
        self.score_card.show_score(self.score)
        try:
            self.hands.add(seen, all_cards, STACK, self.asked_now, self.who)
        except OSError as e:
            self.problem.setText(f"This hand could not be saved: {e}")
            self.problem.show()
        self.bar.between_hands(first=False, by_itself=self.prefs.by_itself)
        if self.prefs.by_itself:
            self._next.start(NEXT_HAND_MS[self.prefs.speed])

    # ----- choices -----

    def _choose_lineup(self, key: str) -> None:
        if key == self.prefs.lineup and self.game:
            return
        self.prefs.lineup = key
        self.prefs.save()
        self.new_session()

    def set_speed(self, speed: str) -> None:
        self.prefs.speed = speed
        self.prefs.save()
        if self.game:
            self.game.speed = speed

    def _set_all_cards(self, on: bool) -> None:
        self.prefs.all_cards = on
        self.prefs.save()
        if self.game and self.game.seen:
            self.table.show_picture(self._picture(self.game.seen))

    def open_settings(self) -> None:
        self._next.stop()
        dialog = SettingsDialog(self.prefs, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.apply_settings(dialog.strategy.text().strip(), dialog.look.currentData(), dialog.by_itself.isChecked())
        elif self.prefs.by_itself and self.game and self.game.seen and self.game.seen["over"]:
            self._next.start(NEXT_HAND_MS[self.prefs.speed])

    def apply_settings(self, strategy: str, colours: str, by_itself: bool) -> None:
        new = strategy != self.prefs.strategy
        self.prefs.strategy, self.prefs.look, self.prefs.by_itself = strategy, colours, by_itself
        self.prefs.save()
        self._recolour()
        if new:
            self.new_session()
        elif self.game and self.game.seen and self.game.seen["over"]:
            self.bar.between_hands(first=False, by_itself=by_itself)
            if by_itself:
                self._next.start(NEXT_HAND_MS[self.prefs.speed])
