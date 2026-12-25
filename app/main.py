"""Entry point: python -m app.main [--image screenshot.png], or --play for the table against our bots."""
from __future__ import annotations

import argparse
import logging
import sys


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else list(argv)
    if "--play" in argv:
        # A window of its own, in a process that never loads the screen reader (app/play/__init__.py).
        from app.play.__main__ import main as play

        return play([a for a in argv if a != "--play"])
    parser = argparse.ArgumentParser(description="PokerScribe: local poker table recognition")
    parser.add_argument("--image", help="open this screenshot on start")
    parser.add_argument("--play", action="store_true", help="play against our own bots, offline (--play --help says more)")
    parser.add_argument("--debug", action="store_true", help="verbose logging")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if args.debug else logging.WARNING, format="%(levelname)s %(name)s: %(message)s")

    from PySide6.QtWidgets import QApplication

    from app import APP_NAME
    from app.ui.main_window import MainWindow
    from app.ui.theme import apply_theme

    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    apply_theme(app)
    window = MainWindow()
    window.show()
    if args.image:
        window.open_image(args.image)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
