"""python -m app.play: the table where a person plays against our bots (docs/PLAY_TABLE.md)."""
from __future__ import annotations

import argparse
import logging
import sys


def main(argv=None) -> int:
    from . import bots, screen
    from .prefs import Prefs

    parser = argparse.ArgumentParser(prog=bots.START, description="Play against our bots, offline, with play chips.")
    parser.add_argument("--against", choices=[x.key for x in bots.LINEUPS],
                        help="; ".join(f"{x.key}: {x.title}" for x in bots.LINEUPS))
    parser.add_argument("--bot", metavar="FILE", help="the strategy file, or its name as the engine writes it: "
                        "FILE.bps?tables=FOLDER, plcp:FILE?tables=FOLDER, council:FILE?...")
    parser.add_argument("--speed", choices=["at-once", "normal", "slow"], help="how fast the bots move")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")

    from PySide6.QtWidgets import QApplication

    from .window import PlayWindow

    screen.before_qt()
    prefs = Prefs.load()
    if args.against:
        prefs.lineup = args.against
    if args.bot is not None:
        prefs.strategy = args.bot
    if args.speed:
        prefs.speed = args.speed.replace("-", " ")
    app = QApplication.instance() or QApplication(sys.argv[:1])
    app.setApplicationName("PokerScribe")
    window = PlayWindow(prefs)
    screen.fit(window)
    window.show()
    if args.against or args.bot is not None or args.speed:
        prefs.save()  # at once: somebody may end the Terminal instead of closing the window
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
