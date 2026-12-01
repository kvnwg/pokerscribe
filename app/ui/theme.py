"""The look: palette, stylesheet and confidence colours.

A deep blue-black base with raised surfaces, one violet brand colour for the controls you
press, and the action colours (red fold, green call, amber bet, blue check) kept for what
was read and what to do. The test viewer (vision/pokerscribe_vision/style.py) uses the same
palette; app/tests/test_theme.py checks the two stay alike.
"""
from __future__ import annotations

from PySide6.QtGui import QColor, QFont, QPalette
from PySide6.QtWidgets import QApplication

BG = "#0b0e14"  # window
PANEL = "#121722"  # raised surface
PANEL_2 = "#1a2130"  # controls, raised twice
BORDER = "#252e40"
BORDER_SOFT = "#1c2333"
TEXT = "#eef1f6"
MUTED = "#8b95a8"
BRAND = "#7c6cff"  # violet: the buttons you press
BRAND_HI = "#9488ff"
BRAND_DIM = "#3b3480"
ACCENT = "#2ec27e"  # green: good, read, call
ACCENT_DIM = "#1d7f53"
WARN = "#f2b33d"
BAD = "#ef5350"
INFO = "#5aa9e6"
UNKNOWN_GREY = "#6b7280"
FONT_FAMILIES = ["Inter", "SF Pro Text", "Helvetica Neue", "Segoe UI", "Arial"]

SUIT_COLORS = {"s": "#111111", "c": "#111111", "h": "#d32f2f", "d": "#d32f2f"}


def confidence_color(confidence: float, known: bool, threshold: float) -> str:
    if not known:
        return UNKNOWN_GREY
    if confidence >= 0.995:
        return INFO  # manual / exact
    if confidence >= 0.9:
        return ACCENT
    if confidence >= threshold:
        return WARN
    return BAD


STYLESHEET = f"""
QWidget {{ background-color: {BG}; color: {TEXT}; font-size: 13px; }}
QMainWindow::separator {{ background: {BORDER_SOFT}; width: 1px; height: 1px; }}
QToolBar {{ background: {PANEL}; border: none; border-bottom: 1px solid {BORDER_SOFT}; spacing: 8px; padding: 8px 10px; }}
QToolBar QLabel {{ background: transparent; color: {MUTED}; }}
QToolBar::separator {{ background: {BORDER}; width: 1px; margin: 4px 6px; }}
QStatusBar {{ background: {PANEL}; border-top: 1px solid {BORDER_SOFT}; color: {MUTED}; padding: 2px 8px; }}
QStatusBar QLabel {{ background: transparent; }}
QPushButton, QToolButton {{
    background: {PANEL_2}; border: 1px solid {BORDER}; border-radius: 10px;
    padding: 8px 16px; color: {TEXT}; font-weight: 500;
}}
QPushButton:hover, QToolButton:hover {{ background: #212a3c; border-color: {BRAND}; }}
QPushButton:pressed, QToolButton:pressed {{ background: {BORDER}; }}
QPushButton:disabled, QToolButton:disabled {{ color: #4d5668; border-color: {BORDER_SOFT}; background: {PANEL}; }}
QPushButton#primary {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {BRAND_HI}, stop:1 #6457e6);
    border: 1px solid {BRAND_HI}; color: white; font-weight: 700;
}}
QPushButton#primary:hover {{ background: {BRAND_HI}; }}
QPushButton#primary:disabled {{ background: #262347; color: #8c87b8; border-color: #2f2b57; }}
QPushButton#primary:checked {{ background: #3a1820; border-color: {BAD}; color: #ffb3b0; }}
QPushButton#ghost {{ background: transparent; border-color: transparent; color: {MUTED}; }}
QPushButton#ghost:hover {{ color: {TEXT}; background: {PANEL_2}; }}
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox, QPlainTextEdit, QTextBrowser, QTextEdit {{
    background: {PANEL}; border: 1px solid {BORDER}; border-radius: 8px; padding: 5px 8px;
    selection-background-color: {BRAND_DIM};
}}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus, QPlainTextEdit:focus {{ border-color: {BRAND}; }}
QComboBox QAbstractItemView {{ background: {PANEL_2}; border: 1px solid {BORDER}; selection-background-color: {BRAND_DIM};
    border-radius: 8px; padding: 4px; }}
QComboBox::drop-down {{ border: none; width: 20px; }}
QTabWidget::pane {{ border: 1px solid {BORDER_SOFT}; border-radius: 12px; top: -1px; background: {PANEL}; }}
QTabBar::tab {{ background: transparent; color: {MUTED}; padding: 8px 14px; border: none;
    border-bottom: 2px solid transparent; margin-right: 4px; font-weight: 500; }}
QTabBar::tab:hover {{ color: {TEXT}; }}
QTabBar::tab:selected {{ color: {TEXT}; border-bottom: 2px solid {BRAND}; }}
QGroupBox {{ border: 1px solid {BORDER_SOFT}; border-radius: 12px; margin-top: 18px; padding: 12px 10px 10px 10px;
    background: {PANEL}; }}
QGroupBox::title {{ subcontrol-origin: margin; left: 12px; padding: 0 4px; color: {MUTED}; background: transparent;
    font-size: 11px; font-weight: 700; }}
QGroupBox QWidget {{ background: transparent; }}
QGroupBox QLineEdit, QGroupBox QComboBox, QGroupBox QSpinBox, QGroupBox QDoubleSpinBox, QGroupBox QPlainTextEdit
    {{ background: {BG}; }}
QTableWidget, QTableView, QListWidget {{ background: {PANEL}; alternate-background-color: #151b28; gridline-color: {BORDER_SOFT};
    border: 1px solid {BORDER_SOFT}; border-radius: 10px; }}
QHeaderView::section {{ background: {PANEL}; color: {MUTED}; border: none; border-bottom: 1px solid {BORDER};
    padding: 6px 8px; font-size: 11px; font-weight: 700; }}
QTableWidget::item, QListWidget::item {{ padding: 4px; }}
QTableWidget::item:selected, QListWidget::item:selected {{ background: {BRAND_DIM}; color: white; }}
QListWidget::item:hover {{ background: {PANEL_2}; }}
QCheckBox {{ background: transparent; spacing: 8px; }}
QCheckBox::indicator {{ width: 16px; height: 16px; border: 1px solid #3d4759; border-radius: 5px; background: {PANEL_2}; }}
QCheckBox::indicator:hover {{ border-color: {BRAND}; }}
QCheckBox::indicator:checked {{ background: {BRAND}; border-color: {BRAND}; }}
QSplitter::handle {{ background: {BG}; }}
QSplitter::handle:hover {{ background: {BRAND_DIM}; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {BORDER}; border-radius: 4px; min-height: 28px; }}
QScrollBar::handle:vertical:hover {{ background: #36415a; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: {BORDER}; border-radius: 4px; min-width: 28px; }}
QScrollBar::add-line, QScrollBar::sub-line, QScrollBar::add-page, QScrollBar::sub-page {{ width: 0; height: 0; background: none; }}
QProgressBar {{ background: {PANEL_2}; border: none; border-radius: 4px; height: 8px; }}
QProgressBar::chunk {{ background: {BRAND}; border-radius: 4px; }}
QLabel#muted {{ color: {MUTED}; background: transparent; }}
QLabel#heading {{ color: {TEXT}; font-weight: 700; font-size: 15px; background: transparent; }}
QLabel#brand {{ color: {TEXT}; font-weight: 800; font-size: 15px; background: transparent; letter-spacing: 0.5px; }}
QLabel#kicker {{ color: {MUTED}; background: transparent; font-size: 11px; font-weight: 700; letter-spacing: 2px; }}
QLabel#chip {{ background: {PANEL_2}; color: {MUTED}; border: 1px solid {BORDER}; border-radius: 11px; padding: 3px 10px; }}
QFrame#panel {{ background: {PANEL}; border: 1px solid {BORDER_SOFT}; border-radius: 14px; }}
QFrame#panel QLabel {{ background: transparent; }}
QMenu {{ background: {PANEL_2}; border: 1px solid {BORDER}; border-radius: 10px; padding: 6px; }}
QMenu::item {{ padding: 6px 14px; border-radius: 6px; }}
QMenu::item:selected {{ background: {BRAND_DIM}; }}
QToolTip {{ background: {PANEL_2}; color: {TEXT}; border: 1px solid {BORDER}; border-radius: 6px; padding: 4px 6px; }}
QDialog {{ background: {BG}; }}
"""


def palette() -> QPalette:
    pal = QPalette()
    for role, color in ((QPalette.ColorRole.Window, BG), (QPalette.ColorRole.WindowText, TEXT),
                        (QPalette.ColorRole.Base, PANEL), (QPalette.ColorRole.AlternateBase, PANEL_2),
                        (QPalette.ColorRole.Text, TEXT), (QPalette.ColorRole.Button, PANEL_2),
                        (QPalette.ColorRole.ButtonText, TEXT), (QPalette.ColorRole.Highlight, BRAND_DIM),
                        (QPalette.ColorRole.HighlightedText, "white"), (QPalette.ColorRole.ToolTipBase, PANEL_2),
                        (QPalette.ColorRole.ToolTipText, TEXT), (QPalette.ColorRole.PlaceholderText, MUTED),
                        (QPalette.ColorRole.Link, BRAND_HI)):
        pal.setColor(role, QColor(color))
    return pal


def apply_theme(app: QApplication) -> None:
    app.setStyle("Fusion")
    font = QFont()
    font.setFamilies(FONT_FAMILIES)
    font.setPixelSize(13)
    app.setFont(font)
    app.setPalette(palette())
    app.setStyleSheet(STYLESHEET)
