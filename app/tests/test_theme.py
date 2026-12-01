"""The app and the test viewer share one look (app/ui/theme.py, vision/pokerscribe_vision/style.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "vision"))

from app.ui import theme  # noqa: E402
from pokerscribe_vision import style  # noqa: E402


def test_viewer_style_is_the_app_theme():
    assert style.STYLESHEET == theme.STYLESHEET
    for name in ("BG", "PANEL", "PANEL_2", "BORDER", "TEXT", "MUTED", "BRAND", "ACCENT", "WARN", "BAD", "INFO"):
        assert getattr(style, name) == getattr(theme, name), name


def test_action_colours_are_kept_apart_from_the_brand():
    # violet is for buttons; green, amber and red still mean read well, unsure and bad
    assert theme.BRAND not in (theme.ACCENT, theme.WARN, theme.BAD, theme.INFO)
    assert theme.confidence_color(0.95, True, 0.8) == theme.ACCENT
    assert theme.confidence_color(0.5, True, 0.8) == theme.BAD
