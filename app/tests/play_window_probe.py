"""Plays at the table's window with its own buttons and keys, in a process of its own (app/tests/test_play_table.py):

    python app/tests/play_window_probe.py robot|layout|screen|no-engine|old-engine|no-file|rule4 [--hands 300] [--font FAMILY]
    python app/tests/play_window_probe.py robot --bot FILE     our bot with the council, from this strategy file

The engine refuses the table in a process that has loaded the app's screen reader, and pytest's has. Prints one line of
JSON at the end; any error ends it with another exit code."""
import argparse
import hashlib
import json
import os
import random
import sys
import tempfile
import time
import types
from pathlib import Path

# Without a screen Qt finds none of Windows' letters, so there the window is a real one.
if sys.platform.startswith("win"):
    os.environ["QT_QPA_PLATFORM"] = "windows"
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["POKERSCRIBE_HOME"] = tempfile.mkdtemp(prefix="pokerscribe-play-")
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

BOT = PICTURE = ""  # for the robot: a strategy file, and where to put a picture of its last hand
FONT = None  # the computer's own, unless --font names another
READERS = ("app.capture", "app.recognition", "app.vision", "app.interact", "app.ui")


def until(app, ready, seconds=30.0):
    end = time.monotonic() + seconds
    while not ready():
        app.processEvents()
        if time.monotonic() > end:
            raise TimeoutError("the window didn't get there")
        time.sleep(0.0005)


def window(lineup="learned", seed=5, strategy=None, file="", before=None, **prefs):
    from PySide6.QtGui import QFont, QFontInfo
    from PySide6.QtWidgets import QApplication

    from app.play import bots
    from app.play.prefs import Prefs
    from app.play.window import PlayWindow

    app = QApplication.instance() or QApplication([])
    if FONT:
        app.setFont(QFont(FONT))
        assert QFontInfo(app.font()).family() == FONT, f"the font {FONT} isn't here"
    if strategy:  # a test player of the engine's, which needs no file
        bots.find = lambda _="": (bots.Strategy(strategy, strategy, strategy), "")
    w = PlayWindow(Prefs(lineup=lineup, strategy=file, **{"speed": "at once", "by_itself": False, "look": "dark", **prefs}), seed=seed)
    problems = []
    if w.game:
        w.game.failed.connect(problems.append)
    if before:
        before(w)
    w.show()
    return app, w, problems


def waiting(w):
    """What the window waits for: "move", "next", "finish", or None."""
    if w.bar.pages.currentIndex() == 0:
        return "move" if w.bar.legal is not None else None
    return w.bar._big_does if w.bar.big.isEnabled() else None


def anything(w, dice):
    """Does something a person could do: a button, a quick size, the slider, the field, a key."""
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest

    bar, left = w.bar, Qt.MouseButton.LeftButton
    legal = bar.legal
    choice = dice.random()
    if legal["raise"] and choice < 0.45:
        low, high = legal["raise"]
        how = dice.choice(["half", "pot", "all", "slider", "typed", "least", "keys"])
        if how in bar.sizes:
            QTest.mouseClick(bar.sizes[how], left)
        elif how == "slider":
            bar.slider.setValue(dice.randint(low, high))
        elif how in ("typed", "keys"):
            amount = dice.randint(low, high)
            QTest.keyClick(w, Qt.Key.Key_R)
            QTest.keyClicks(bar.number.lineEdit(), str(amount))
            if how == "keys":
                QTest.keyClick(bar.number.lineEdit(), Qt.Key.Key_Return)
                return ("raise", amount)
        amount = bar.number.value()
        assert low <= amount <= high and f"{amount:,}" in bar.raise_.text(), bar.raise_.text()
        QTest.mouseClick(bar.raise_, left)
        return ("raise", amount)
    if legal["fold"] and choice > 0.85:
        QTest.mouseClick(bar.fold, left) if dice.random() < 0.5 else QTest.keyClick(w, Qt.Key.Key_F)
        return ("fold", None)
    QTest.mouseClick(bar.call, left) if dice.random() < 0.5 else QTest.keyClick(w, Qt.Key.Key_C)
    return ("check" if legal["check"] else "call", None)


def robot(hands):
    """Plays through the window's own buttons. The chips always add up, and nobody's cards are seen too early."""
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest

    from app.play import words

    app, w, problems = window("council", file=BOT) if BOT else window("mix", strategy="lbr-call-or-raise")
    assert not BOT or w.lineup.currentData() == "council", w.problem.text()
    dice, moves, pictures, asked = random.Random(1), 0, [], 0
    w.game.changed.connect(pictures.append)
    for hand in range(1, hands + 1):
        until(app, lambda: waiting(w) == "next")
        QTest.mouseClick(w.bar.big, Qt.MouseButton.LeftButton) if hand % 2 else QTest.keyClick(w, Qt.Key.Key_Return)
        while True:
            until(app, lambda: problems or waiting(w) or (w.game.seen.get("over") and w.game.seen["hand"] == hand and w.score.hands == hand))
            assert not problems, problems
            if w.game.seen["over"] and w.game.seen["hand"] == hand:
                break
            if waiting(w) == "finish":
                QTest.keyClick(w, Qt.Key.Key_Return)
                until(app, lambda: w.score.hands == hand)
                continue
            if hand % 10 == 0:
                QTest.mouseClick(w.advice_card.button, Qt.MouseButton.LeftButton)
                until(app, lambda: w.advice_card.bars.rows)
                assert abs(sum(p for _, p in w.advice_card.bars.rows) - 1) < 1e-9
            what = anything(w, dice)
            moves += 1
            until(app, lambda: w.game.seen["moves"] and any(m["place"] == 0 for m in w.game.seen["moves"]) and not w.bar.legal or waiting(w))
            mine = [m for m in w.game.seen["moves"] if m["place"] == 0]
            if waiting(w) != "move" or mine:
                until(app, lambda: not w.game.busy)
                mine = [m for m in w.game.seen["moves"] if m["place"] == 0]
                assert (mine[-1]["action"], mine[-1]["to"]) == what, (mine[-1], what)
        asked += hand % 10 == 0 and w.asked_now
    for seen in pictures:
        chips = sum(p["stack"] for p in seen["places"])
        if seen["over"]:
            assert sum(seen["result"]["stacks"]) == 60_000 and sum(seen["result"]["net"]) == 0
            assert words.ending(seen, w.who)
        else:
            assert chips + seen["pot"] == 60_000 and "all_cards" not in seen
            assert all(p["cards"] is None for p in seen["places"][1:])
    ends = [s for s in pictures if s["over"]]
    total = sum(s["result"]["net"][0] for s in ends) / 100
    assert len(ends) == hands and abs(total - w.score.total) < 1e-6
    if PICTURE:
        for _ in range(6):
            app.processEvents()
        w.grab().save(PICTURE)
    w.close()
    # A mark of the hands without their date: the same players with the same cards make the same one.
    played = "".join(x for x in w.hands.path.read_text(encoding="utf-8").splitlines(True) if not x.startswith(("year", "month", "day")))
    return {"hands": w.score.hands, "moves": moves, "asked": asked, "marked": w.score.asked, "file": str(w.hands.path),
            "hands' mark": hashlib.sha256(played.encode()).hexdigest()[:16]}


def painted(w):
    """Every text that the table and the advice paint by hand: what, where it may be, where it is, how large."""
    from PySide6.QtCore import QRectF, Qt
    from PySide6.QtGui import QFontInfo, QImage, QPainter

    texts = []

    class Watch(QPainter):
        def drawText(self, box, flags, text):
            flags = int(flags)
            texts.append((text, QRectF(box), self.boundingRect(box, flags, text), self.font().pixelSize(), flags & Qt.TextFlag.TextWordWrap.value))
            assert not FONT or QFontInfo(self.font()).family() == FONT
            super().drawText(box, flags, text)

    from app.play import panels, table_view
    found = []
    for module, widget in ((table_view, w.table), (panels, w.advice_card.bars)):
        module.QPainter, texts = Watch, []
        try:
            if widget.size().isEmpty():
                continue
            picture = QImage(widget.size(), QImage.Format.Format_ARGB32)
            widget.render(picture)
        finally:
            module.QPainter = QPainter
        found.append(texts)
    return found


def layout(_hands):
    """At 1280 x 800 and at the smallest size, light and dark: no text is cut off and nothing lies on anything else."""
    from PySide6.QtCore import QRect, QRectF, Qt
    from PySide6.QtGui import QFontInfo
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QAbstractButton, QComboBox, QLabel, QLineEdit

    from app.play.score import Score
    from app.play.window import SettingsDialog

    checked, smallest = 0, {}

    def check_painted(w):
        nonlocal checked
        for texts in painted(w):
            for text, box, ink, size, wrapped in texts:
                assert ink.left() >= box.left() - 1.5 and ink.right() <= box.right() + 1.5, f"{text!r} is wider than its place"
                assert not wrapped or (ink.top() >= box.top() - 1.5 and ink.bottom() <= box.bottom() + 1.5), f"{text!r} is higher than its place"
                smallest[text] = min(size, smallest.get(text, 99))
            for i, (a, _, one, *_) in enumerate(texts):
                for b, _, other, *_ in texts[i + 1:]:
                    both = one.intersected(other)
                    assert both.width() < 1 or both.height() < 6, f"{a!r} lies on {b!r}"  # lines of text stand close
            checked += len(texts)

    def check_fields(top):
        """The lists and the number field, and that the letters are really the font's."""
        for x in top.findChildren(QComboBox) + top.findChildren(QLineEdit):
            if not x.isVisible():
                continue
            text = x.currentText() if isinstance(x, QComboBox) else x.text()
            room = x.width() - 42 if isinstance(x, QComboBox) else x.contentsRect().width()
            assert x.fontMetrics().horizontalAdvance(text) <= room, f"{text!r} is cut off in its field"
            assert not FONT or QFontInfo(x.font()).family() == FONT

    def check(w):
        nonlocal checked
        for _ in range(6):  # a card in a column in a window: each layout tells the next one
            app.processEvents()
        place = lambda x: QRect(x.mapTo(w, x.rect().topLeft()), x.size())
        bars = w.advice_card.bars
        assert not bars.rows or bars.height() == bars.row * len(bars.rows)
        assert w.advice_card.rect().contains(QRect(bars.mapTo(w.advice_card, bars.rect().topLeft()), bars.size())), "the advice is cut off"
        for x in w.advice_card.findChildren(QLabel) + w.advice_card.findChildren(QAbstractButton):
            assert not (x.isVisible() and bars.rows and place(x).intersects(place(bars))), f"{x.text()!r} lies on the advice, {w.size()} card {w.advice_card.height()} score {w.score_card.height()} hand {w.hand_card.height()}"
        shown = [x for x in w.findChildren(QLabel) + w.findChildren(QAbstractButton) if x.isVisible() and x is not w.hand_card.text]
        for x in shown:
            text = x.text()
            assert w.rect().contains(place(x)), f"{text!r} is outside the window"
            need = x.heightForWidth(x.width()) if isinstance(x, QLabel) and x.wordWrap() else x.sizeHint().height()
            assert x.height() >= need - 1, f"{text!r} is cut off below"
            if not (isinstance(x, QLabel) and x.wordWrap()):
                assert x.width() >= x.sizeHint().width() - 1, f"{text!r} is cut off at the side"
        for i, a in enumerate(shown):
            for b in shown[i + 1:]:
                assert not place(a).intersects(place(b)), f"{a.text()!r} lies on {b.text()!r}"
        assert w.hand_card.height() >= 84
        hand, bar = w.hand_card.text, w.hand_card.area.verticalScrollBar()
        assert bar.value() == bar.maximum() and hand.height() >= hand.heightForWidth(hand.width()) - 1, "the hand's newest line isn't shown"
        checked += len(shown)
        check_fields(w)
        check_painted(w)
        for x in shown:
            smallest[x.text()] = min(x.fontInfo().pixelSize(), smallest.get(x.text(), 99))

    for strategy, look, size in ((None, "dark", (1280, 800)), ("lbr-random", "light", (1280, 800)), ("lbr-random", "dark", None)):
        app, w, _ = window("learned" if strategy is None else "mix", strategy=strategy, look=look)
        w.resize(*size) if size else w.resize(w.minimumSize())
        until(app, lambda: waiting(w) == "next")
        check(w)
        for _ in range(12):
            QTest.mouseClick(w.bar.big, Qt.MouseButton.LeftButton)
            until(app, lambda: waiting(w) and not w.game.busy)
            while waiting(w) == "move":
                if strategy:
                    QTest.mouseClick(w.advice_card.button, Qt.MouseButton.LeftButton)
                    until(app, lambda: w.advice_card.bars.rows)
                    check(w)
                    w.advice_card.show_advice([(f"raise to {k},000", 1 / 6) for k in range(1, 7)])  # as many as our files have
                w.bar.set_size("all")
                check(w)
                QTest.mouseClick(w.bar.call, Qt.MouseButton.LeftButton)
                until(app, lambda: waiting(w) and not w.game.busy)
            check(w)
        for total, hands in ((-100.0, 1), (-100.0, 2), (500.0, 2), (-1234.5, 40), (12345.6, 700), (-123456.7, 90_000)):
            results = [total] + [0.0] * (hands - 1)  # the first hands, and long evenings
            w.score_card.show_score(Score(results, results, hands))
            assert "big blinds" in w.score_card.total.text()
            check(w)
        w.score_card.show_score(w.score)
        check(w)
        assert w.score_card.total.font().pixelSize() >= 20  # the letters grow again
        for text in ("Raise to 10,000", "All in, 10,000", "Call 10,000\nall in"):
            w.bar.pages.setCurrentIndex(0)
            w.bar.raise_.setText(text)
            w.bar.call.setText(text)
            check(w)
        dialog = SettingsDialog(w.prefs, w)
        dialog.show()
        for _ in range(6):
            app.processEvents()
        check_fields(dialog)
        for x in dialog.findChildren(QLabel) + dialog.findChildren(QAbstractButton):
            assert x.width() >= (0 if isinstance(x, QLabel) and x.wordWrap() else x.sizeHint().width() - 1), f"{x.text()!r} is cut off"
            assert x.height() >= (x.heightForWidth(x.width()) if isinstance(x, QLabel) and x.wordWrap() else x.sizeHint().height()) - 1
        dialog.close()
        w.close()
    small = sorted((size, text) for text, size in smallest.items())
    return {"checked": checked, "font": QFontInfo(app.font()).family(), "smallest": small[:12]}


def on_screen(_hands):
    """As app/play/__main__.py opens it: where the window lies, and where it could."""
    from app.play import screen

    screen.before_qt()
    app, w, _ = window("learned", before=screen.fit)
    until(app, lambda: waiting(w) == "next")
    box = lambda r: [r.left(), r.top(), r.right(), r.bottom()]
    out = {"window": box(w.frameGeometry()), "room": box(w.screen().availableGeometry()), "size": [w.width(), w.height()],
           "scale": os.environ.get("QT_SCALE_FACTOR"), "dpi": w.screen().logicalDotsPerInch()}
    w.close()
    return out


def no_file(_hands):
    """Without a strategy file the window says what is missing and how to get one, and the weak players sit down."""
    app, w, problems = window("council")
    until(app, lambda: waiting(w) == "next")
    enabled = [w.lineup.model().item(k).isEnabled() for k in range(w.lineup.count())]
    out = {"lineup": w.lineup.currentData(), "says": w.problem.text(), "shown": w.problem.isVisible(), "enabled": enabled, "problems": problems}
    w.apply_settings("/nowhere/x.bps", "light", False)
    out["wrong file"] = w.problem.text()
    w.close()
    return out


def old_engine(hands):
    """With a module from before 26 December 2026, which has a table but doesn't know every word in our bots' names."""
    return no_engine(hands, types.SimpleNamespace(PlayTable=object))


def no_engine(_hands, module=None):
    """Without the engine's module the window opens and says so."""
    sys.modules["pokerscribe_engine"] = module
    app, w, _ = window("learned")
    app.processEvents()
    out = {"says": w.table.picture.message, "button": w.bar.big.isEnabled(), "game": w.game is None}
    w.next_hand()
    w.close()
    return out


def rule4(_hands):
    """The table's window loads nothing of the screen reader, and the engine refuses the table beside it."""
    app, w, _ = window("learned")
    until(app, lambda: waiting(w) == "next")
    w.close()
    loaded = [m for m in sys.modules if m.startswith(READERS)] + [m for m in sys.modules if m in ("cv2", "mss", "socket_server")]
    import pokerscribe_engine as pe

    refused = {}
    for name in READERS:
        sys.modules[name] = sys  # as if it had been loaded
        try:
            pe.PlayTable([None] + ["call"] * 5, 1)
        except ValueError as e:
            refused[name] = str(e)
        del sys.modules[name]
    pe.PlayTable([None] + ["call"] * 5, 1)
    return {"loaded": loaded, "refused": refused}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("what", choices=["robot", "layout", "screen", "no-file", "no-engine", "old-engine", "rule4"])
    parser.add_argument("--hands", type=int, default=300)
    parser.add_argument("--bot", default="", help="robot: a strategy file for the five others, with the council on top")
    parser.add_argument("--picture", default="", help="robot: where to put a picture of the window after the last hand")
    parser.add_argument("--font", help="a family of letters to draw with, instead of the computer's own")
    args = parser.parse_args()
    BOT, PICTURE, FONT = args.bot, args.picture, args.font
    started = time.monotonic()
    answer = globals()[{"screen": "on_screen"}.get(args.what, args.what.replace("-", "_"))](args.hands)
    answer["seconds"] = round(time.monotonic() - started, 1)
    print(json.dumps(answer))
    sys.stdout.flush()
    os._exit(0)
