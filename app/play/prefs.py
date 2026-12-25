"""What the person chose for the table's window. Kept beside the app's own settings, in a file of its own."""
from __future__ import annotations

import json
import logging
from dataclasses import asdict, dataclass, fields
from pathlib import Path

from app.config.settings import app_data_dir

log = logging.getLogger(__name__)


@dataclass
class Prefs:
    lineup: str = "council"      # bots.LINEUPS
    strategy: str = ""           # a file or a name; empty: the bot made by make_bot.sh
    speed: str = "normal"        # game.SPEEDS
    by_itself: bool = True       # the next hand comes by itself
    all_cards: bool = False      # show everybody's cards after a hand
    look: str = "system"         # system, light, dark

    @staticmethod
    def path() -> Path:
        return app_data_dir() / "play_table.json"

    @classmethod
    def load(cls) -> "Prefs":
        prefs = cls()
        try:
            raw = json.loads(cls.path().read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return prefs
        for f in fields(cls):
            if isinstance(raw, dict) and isinstance(raw.get(f.name), type(getattr(prefs, f.name))):
                setattr(prefs, f.name, raw[f.name])
        return prefs

    def save(self) -> None:
        try:
            self.path().write_text(json.dumps(asdict(self), indent=1), encoding="utf-8")
        except OSError:
            log.warning("the table's settings could not be saved")
