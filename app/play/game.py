"""Runs the engine's table beside the window: the bots think on a thread of their own, so the window never freezes."""
from __future__ import annotations

import logging
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Callable, Dict, List, Optional

from PySide6.QtCore import QObject, QTimer, Signal

log = logging.getLogger(__name__)

YOU = 0           # the person's chair
STACK, BIG = 10_000, 100
SPEEDS = {"at once": 0, "normal": 900, "slow": 2000}  # milliseconds a bot's move takes at least


# What the module has to count itself at least (PLAY_TABLE in engine/crates/py/src/lib.rs): an older one doesn't know every word
# in our bots' names. The scripts that build it ask for the same (tools/play).
ENGINE = 2


def engine():
    """The engine's module, or None if it isn't there or too old: then there is no table, and the window says so."""
    try:
        import pokerscribe_engine
    except ImportError:
        return None
    return pokerscribe_engine if getattr(pokerscribe_engine, "PLAY_TABLE", 0) >= ENGINE else None


class Game(QObject):
    """One session. Its signals come on the window's thread."""

    opened = Signal()
    changed = Signal(dict)        # what the person sees, after every move
    your_turn = Signal(dict)
    advised = Signal(list)        # [(action, amount, chance)]
    finished = Signal(dict, list)  # the last picture of a hand, and everybody's cards
    failed = Signal(str)
    _done = Signal(object, object, object)

    def __init__(self, names: List[Optional[str]], seed: int, adviser: Optional[str], first_button: int = 0,
                 speed: str = "normal", parent: Optional[QObject] = None):
        super().__init__(parent)
        self.speed = speed
        self.adviser = adviser
        self.seen: Dict = {}
        self.busy = False      # the engine works on something the hand waits for
        self.hurry = False     # the rest of this hand without pauses
        self._table = None
        self._closed = False
        self._asked = False
        self._shown_at = 0.0
        self._worker = ThreadPoolExecutor(1, thread_name_prefix="table")
        self._done.connect(self._arrived)
        self._pause = QTimer(self)
        self._pause.setSingleShot(True)
        self._pause.timeout.connect(self._show_waiting)
        self._waiting: Optional[Dict] = None

        def sit():
            self._table = engine().PlayTable(names, seed, adviser=adviser, first_button=first_button)

        self._do(sit, lambda _: self.opened.emit())

    # ----- the worker -----

    def _do(self, work: Callable, then: Callable) -> None:
        """Runs `work` on the table's thread and `then(answer)` here."""
        def run():
            try:
                answer, error = work(), None
            except Exception as e:  # shown in the window, which can still be closed or start again
                log.exception("the play table")
                answer, error = None, e
            try:
                self._done.emit(then, answer, error)
            except RuntimeError:  # the window is gone
                pass
        self._worker.submit(run)

    def _arrived(self, then: Callable, answer, error) -> None:
        if self._closed:
            return
        if error is not None:
            self.busy = False
            self.failed.emit(str(error))
        else:
            then(answer)

    def close(self) -> None:
        self._closed = True
        self._pause.stop()
        self._worker.shutdown(wait=False, cancel_futures=True)

    # ----- a hand -----

    def _look(self) -> Dict:
        seen = self._table.seen()
        if seen["over"] and seen["hand"]:
            seen["all_cards"] = self._table.all_cards()
        return seen

    def deal(self) -> None:
        if self.busy or (self.seen and not self.seen["over"]):
            return
        self.busy, self.hurry, self._shown_at = True, False, 0.0

        def work():
            self._table.deal()
            return self._look()
        self._do(work, self._show)

    def move(self, action: str, amount: Optional[int] = None) -> bool:
        """The person's move. False if it isn't their turn."""
        if self.busy or self.seen.get("to_act") != YOU:
            return False
        self.busy, self._asked = True, False

        def work():
            self._table.person_moves(action, amount)
            return self._look()
        self._do(work, self._show)
        return True

    def _bots(self) -> None:
        self.busy = True
        at_once = self._delay() == 0

        def work():
            self._table.bot_moves()
            # Without pauses nobody needs a picture of every move.
            while at_once and self._table.to_act not in (YOU, None):
                self._table.bot_moves()
            return self._look()
        self._do(work, self._show)

    def _delay(self) -> int:
        return 0 if self.hurry else SPEEDS[self.speed]

    def finish_quickly(self) -> None:
        """The rest of the hand without pauses, once the person is out of it."""
        self.hurry = True
        if self._pause.isActive():
            self._pause.stop()
            self._show_waiting()

    def _show(self, seen: Dict) -> None:
        """Shows the new picture, but not before the last one has been there for a while."""
        self._waiting = seen
        mine = seen["moves"] and seen["moves"][-1]["place"] == YOU
        left = self._delay() - 1000 * (time.monotonic() - self._shown_at)
        if left <= 0 or mine or not self.seen or self.seen["over"]:
            self._show_waiting()
        else:
            self._pause.start(int(left))

    def _show_waiting(self) -> None:
        seen, self._waiting = self._waiting, None
        if seen is None:
            return
        self.seen, self._shown_at, self.busy = seen, time.monotonic(), False
        self.changed.emit(seen)
        if seen["over"]:
            self.finished.emit(seen, seen["all_cards"])
        elif seen["to_act"] == YOU:
            self.your_turn.emit(seen)
            if self.adviser and not self.adviser.startswith("both:"):  # (that one thinks for seconds, so only if it's asked)
                # The council in this chair is asked at every decision, so that it knows the session as one that sat
                # there (engine/crates/play). While the person thinks is the best time. It's shown only if asked for.
                self._do(lambda: self._table.advice(), self._advice_ready)
        else:
            self._bots()

    # ----- the adviser -----

    def ask(self) -> bool:
        """What would our bot do here? The answer comes with `advised`."""
        if not self.adviser or self.busy or self.seen.get("to_act") != YOU:
            return False
        self._asked = True
        self._do(lambda: self._table.advice(), self._advice_ready)
        return True

    def _advice_ready(self, rows: List) -> None:
        if self._asked and not self.busy:
            self._asked = False
            self.advised.emit(rows)
