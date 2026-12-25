"""On Windows: the window fits the screen. Laptops there often draw everything at 125 or 150%, and then the smallest table is
higher than the screen: its buttons would lie below the edge. Elsewhere nothing here does anything."""
from __future__ import annotations

import os
import sys
from typing import Optional

LEAST = (1060, 720)  # the window's smallest size
TITLE = 40           # the title bar above it, with a little air
WINDOWS = sys.platform.startswith("win")


def smaller(width: int, height: int, dpi: int) -> Optional[float]:
    """How large everything must be drawn for the smallest window to fit: None as usual, else less than 1. The room is the
    screen without the task bar, in the screen's own points; 96 dpi are Windows' 100%."""
    share = min(width * 96 / dpi / LEAST[0], (height * 96 / dpi - TITLE) / LEAST[1])
    return None if share >= 1 else max(0.5, int(share * 100) / 100)


def before_qt() -> None:
    """Qt asks for its scale once, when it starts."""
    if not WINDOWS or "QT_SCALE_FACTOR" in os.environ:
        return
    import ctypes
    from ctypes import wintypes

    user = ctypes.windll.user32
    user.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))  # as Qt itself does: else Windows tells made-up sizes
    room = wintypes.RECT()
    if user.SystemParametersInfoW(0x30, 0, ctypes.byref(room), 0):  # the first screen without the task bar
        share = smaller(room.right - room.left, room.bottom - room.top, user.GetDpiForSystem() or 96)
        if share:
            os.environ["QT_SCALE_FACTOR"] = str(share)


def fit(window) -> None:
    """Not larger than the room there is, and in the middle of it."""
    if not WINDOWS:
        return
    room = window.screen().availableGeometry()
    window.resize(min(window.width(), room.width()), min(window.height(), room.height() - TITLE))
    window.move(room.x() + (room.width() - window.width()) // 2, room.y() + max(0, room.height() - TITLE - window.height()) // 2)
