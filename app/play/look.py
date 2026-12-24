"""Colours of the table's window, light and dark."""
from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QGuiApplication, QPalette
from PySide6.QtWidgets import QApplication


@dataclass(frozen=True)
class Look:
    bg: str
    panel: str
    raised: str
    border: str
    text: str
    muted: str
    accent: str       # the one button that matters, whose turn it is
    accent_hover: str
    on_accent: str
    accent_soft: str
    felt: str
    felt_edge: str
    felt_line: str
    on_felt: str
    on_felt_muted: str
    pod: str
    pod_border: str
    gold: str
    on_gold: str
    good: str
    bad: str
    turn: str         # words that say whose turn it is
    card: str
    card_edge: str
    black: str
    red: str
    back: str
    back_line: str


DARK = Look(
    bg="#111418", panel="#171b21", raised="#212730", border="#2d3540", text="#e9ebee", muted="#98a2b0",
    accent="#23a56b", accent_hover="#2ab979", on_accent="#ffffff", accent_soft="#1a3b2d",
    felt="#1d4a3a", felt_edge="#12302a", felt_line="#2a5e4b", on_felt="#eef5f1", on_felt_muted="#a9c8bb",
    pod="#1a1f26", pod_border="#343d49", gold="#e8b94a", on_gold="#231a04", good="#48c78e", bad="#f07f7c", turn="#48c78e",
    card="#fbfaf7", card_edge="#c9c7c0", black="#1b1e23", red="#cf2e2e", back="#345a86", back_line="#5a80ad")

LIGHT = Look(
    bg="#f1f2f0", panel="#ffffff", raised="#f5f6f4", border="#d6d9d5", text="#1d2126", muted="#5f6873",
    accent="#16794c", accent_hover="#126740", on_accent="#ffffff", accent_soft="#dcefe5",
    felt="#3d8468", felt_edge="#2c6650", felt_line="#5a9b81", on_felt="#ffffff", on_felt_muted="#d9ebe3",
    pod="#ffffff", pod_border="#c5cac6", gold="#f0c04e", on_gold="#2c2105", good="#16794c", bad="#b8332f", turn="#16794c",
    card="#ffffff", card_edge="#b9bcb6", black="#1b1e23", red="#cb2626", back="#3f6796", back_line="#7f9fc4")


def look(choice: str) -> Look:
    """"light", "dark", or "system": as the computer is set."""
    if choice == "system":
        choice = "light" if QGuiApplication.styleHints().colorScheme() == Qt.ColorScheme.Light else "dark"
    return LIGHT if choice == "light" else DARK


def sheet(c: Look) -> str:
    return f"""
QWidget {{ background: {c.bg}; color: {c.text}; font-size: 14px; }}
QLabel {{ background: transparent; }}
QLabel#muted {{ color: {c.muted}; font-size: 13px; }}
QLabel#title {{ font-size: 15px; font-weight: 600; }}
QLabel#big {{ font-size: 26px; font-weight: 600; }}
QLabel#head {{ font-size: 13px; font-weight: 600; color: {c.muted}; }}
QLabel#problem {{ color: {c.text}; background: {c.raised}; border: 1px solid {c.gold}; border-radius: 8px; padding: 10px; }}
QFrame#card {{ background: {c.panel}; border: 1px solid {c.border}; border-radius: 10px; }}
QFrame#card QWidget {{ background: transparent; }}
QFrame#bar {{ background: {c.panel}; border: none; border-top: 1px solid {c.border}; }}
QFrame#top {{ background: {c.panel}; border: none; border-bottom: 1px solid {c.border}; }}
QFrame#bar QWidget, QFrame#top QWidget {{ background: transparent; }}
QPushButton, QFrame#bar QPushButton, QFrame#top QPushButton, QFrame#card QPushButton {{
    background: {c.raised}; border: 1px solid {c.border}; border-radius: 8px; padding: 7px 14px; color: {c.text}; }}
QPushButton:hover, QFrame#bar QPushButton:hover, QFrame#top QPushButton:hover, QFrame#card QPushButton:hover {{ border-color: {c.accent}; }}
QPushButton:focus, QFrame#bar QPushButton:focus, QFrame#card QPushButton:focus {{ border: 2px solid {c.accent}; padding: 6px 13px; }}
QPushButton:disabled, QFrame#bar QPushButton:disabled, QFrame#card QPushButton:disabled {{ color: {c.muted}; background: {c.bg}; border-color: {c.border}; }}
QFrame#bar QPushButton#move {{ font-size: 17px; font-weight: 600; border-radius: 10px; }}
QPushButton#main, QFrame#bar QPushButton#main, QFrame#card QPushButton#main {{ background: {c.accent}; border-color: {c.accent}; color: {c.on_accent};
    font-size: 17px; font-weight: 600; border-radius: 10px; }}
QPushButton#main:hover, QFrame#bar QPushButton#main:hover {{ background: {c.accent_hover}; }}
QPushButton#main:disabled, QFrame#bar QPushButton#main:disabled {{ background: {c.bg}; color: {c.muted}; border-color: {c.border}; }}
QSpinBox, QLineEdit, QComboBox, QFrame#bar QSpinBox, QFrame#top QComboBox {{
    background: {c.raised}; border: 1px solid {c.border}; border-radius: 8px; padding: 6px 10px; color: {c.text};
    selection-background-color: {c.accent}; selection-color: {c.on_accent}; }}
QFrame#bar QSpinBox {{ font-size: 18px; font-weight: 600; }}
QSpinBox:focus, QLineEdit:focus, QComboBox:focus, QFrame#bar QSpinBox:focus {{ border: 2px solid {c.accent}; padding: 5px 9px; }}
QSpinBox:disabled, QFrame#bar QSpinBox:disabled {{ color: {c.muted}; background: {c.bg}; }}
QComboBox::drop-down {{ border: none; width: 22px; }}
QComboBox QAbstractItemView {{ background: {c.panel}; color: {c.text}; border: 1px solid {c.border};
    selection-background-color: {c.accent_soft}; selection-color: {c.text}; outline: none; }}
QComboBox QAbstractItemView::item:disabled {{ color: {c.muted}; }}
QSlider {{ background: transparent; }}
QSlider::groove:horizontal {{ height: 6px; border-radius: 3px; background: {c.border}; }}
QSlider::sub-page:horizontal {{ height: 6px; border-radius: 3px; background: {c.accent}; }}
QSlider::sub-page:horizontal:disabled {{ background: {c.border}; }}
QSlider::handle:horizontal {{ width: 20px; height: 20px; margin: -8px 0; border-radius: 10px; background: {c.panel}; border: 2px solid {c.accent}; }}
QSlider::handle:horizontal:disabled {{ border-color: {c.border}; }}
QCheckBox {{ background: transparent; spacing: 8px; }}
QCheckBox::indicator {{ width: 17px; height: 17px; border: 1px solid {c.muted}; border-radius: 5px; background: {c.raised}; }}
QCheckBox::indicator:hover {{ border-color: {c.accent}; }}
QCheckBox::indicator:checked {{ background: {c.accent}; border-color: {c.accent}; }}
QScrollArea {{ border: none; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 0; }}
QScrollBar::handle:vertical {{ background: {c.border}; border-radius: 4px; min-height: 24px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QToolTip {{ background: {c.panel}; color: {c.text}; border: 1px solid {c.border}; padding: 4px; }}
"""


def apply(app: QApplication, c: Look) -> None:
    app.setStyle("Fusion")
    palette = QPalette()
    role = QPalette.ColorRole
    for r, colour in ((role.Window, c.bg), (role.WindowText, c.text), (role.Base, c.panel), (role.AlternateBase, c.raised),
                      (role.Text, c.text), (role.Button, c.raised), (role.ButtonText, c.text), (role.Highlight, c.accent),
                      (role.HighlightedText, c.on_accent), (role.ToolTipBase, c.panel), (role.ToolTipText, c.text),
                      (role.PlaceholderText, c.muted)):
        palette.setColor(r, QColor(colour))
    app.setPalette(palette)
    app.setStyleSheet(sheet(c))
