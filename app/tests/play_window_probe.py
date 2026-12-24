"""Plays at the table's window with its own buttons and keys, in a process of its own (app/tests/test_play_table.py):

    python app/tests/play_window_probe.py robot|layout|no-engine|no-file|rule4 [--hands 300]

The engine refuses the table in a process that has loaded the app's screen reader, and pytest's has. Prints one line of
JSON at the end; any error ends it with another exit code."""
import argparse
import json
import os
import random
import sys
import tempfile
import time
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["POKERSCRIBE_HOME"] = tempfile.mkdtemp(prefix="pokerscribe-play-")
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

READERS = ("app.capture", "app.recognition", "app.vision", "app.interact", "app.ui")


def until(app, ready, seconds=30.0):
    end = time.monotonic() + seconds
    while not ready():
        app.processEvents()
        if time.monotonic() > end:
            raise TimeoutError("the window didn't get there")
        time.sleep(0.0005)


def window(lineup="learned", seed=5, strategy=None, **prefs):
    from PySide6.QtWidgets import QApplication

    from app.play import bots
    from app.play.prefs import Prefs
    from app.play.window import PlayWindow

    app = QApplication.instance() or QApplication([])
    if strategy:  # a test player of the engine's, which needs no file
        bots.find = lambda _="": (bots.Strategy(strategy, strategy, strategy), "")
    w = PlayWindow(Prefs(lineup=lineup, **{"speed": "at once", "by_itself": False, "look": "dark", **prefs}), seed=seed)
    problems = []
    if w.game:
        w.game.failed.connect(problems.append)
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

    app, w, problems = window("mix", strategy="lbr-call-or-raise")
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
    w.close()
    return {"hands": w.score.hands, "moves": moves, "asked": asked, "marked": w.score.asked, "file": str(w.hands.path)}


def layout(_hands):
    """At 1280 x 800 and at the smallest size, light and dark: no text is cut off and nothing lies on anything else."""
    from PySide6.QtCore import QRect, Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QAbstractButton, QLabel

    checked = 0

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
        checked += len(shown)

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
        w.close()
    return {"checked": checked}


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


def no_engine(_hands):
    """Without the engine's module the window opens and says so."""
    sys.modules["pokerscribe_engine"] = None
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
    parser.add_argument("what", choices=["robot", "layout", "no-file", "no-engine", "rule4"])
    parser.add_argument("--hands", type=int, default=300)
    args = parser.parse_args()
    started = time.monotonic()
    answer = globals()[args.what.replace("-", "_")](args.hands)
    answer["seconds"] = round(time.monotonic() - started, 1)
    print(json.dumps(answer))
    sys.stdout.flush()
    os._exit(0)
