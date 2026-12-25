"""Small widgets: two that draw their own marks, so they look the same in light and dark on every computer, and two whose
letters get smaller when their text would not fit, because every computer has other letters."""
from __future__ import annotations

from PySide6.QtCore import QPointF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QPainter, QPalette, QPen, QPolygonF
from PySide6.QtWidgets import QCheckBox, QComboBox, QLabel, QPushButton, QStyle, QStyleOptionButton

LEAST = 8  # pixels: letters never get smaller than this


def fitted(font: QFont, text: str, width: float) -> QFont:
    """The font, with letters small enough for the widest line of the text to fit into the width."""
    font = QFont(font)
    while font.pixelSize() > LEAST and max(map(QFontMetricsF(font).horizontalAdvance, text.split("\n"))) > width:
        font.setPixelSize(font.pixelSize() - 1)
    return font


def _pen(colour: QColor) -> QPen:
    return QPen(colour, 2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)


class Choice(QComboBox):
    """A drop-down list with an arrow."""

    def paintEvent(self, event) -> None:
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(_pen(self.palette().color(QPalette.ColorRole.PlaceholderText)))
        x, y = self.width() - 16, self.height() / 2
        p.drawPolyline(QPolygonF([QPointF(x - 4.5, y - 2), QPointF(x, y + 2.5), QPointF(x + 4.5, y - 2)]))


class Tick(QCheckBox):
    """A box with a tick."""

    def paintEvent(self, event) -> None:
        super().paintEvent(event)
        if not self.isChecked():
            return
        option = QStyleOptionButton()
        self.initStyleOption(option)
        box = self.style().subElementRect(QStyle.SubElement.SE_CheckBoxIndicator, option, self)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(_pen(QColor("white")))
        x, y, s = box.x(), box.y(), box.width()
        p.drawPolyline(QPolygonF([QPointF(x + s * 0.25, y + s * 0.52), QPointF(x + s * 0.43, y + s * 0.70), QPointF(x + s * 0.76, y + s * 0.32)]))


class _Fits:
    """Keeps the width that the window gives it, and chooses the size of its letters by that width."""

    _usual = None  # the font as the style sheet has it
    _now = 0       # the letters' size now, in pixels

    def _fit(self) -> None:
        if not self.isVisible():
            return  # it is done when it is shown: only then the style sheet and the width are known
        if self._usual is None:
            self.ensurePolished()
            self._usual = QFont(self.font())
            self._now = self._usual.pixelSize()
        metrics = QFontMetricsF(self.font())
        around = super().sizeHint().width() - max(map(metrics.horizontalAdvance, self.text().split("\n")))
        size = fitted(self._usual, self.text(), self.width() - around + 0.5).pixelSize()
        if size != self._now:
            self._now = size
            self.setStyleSheet(f"font-size: {size}px;")

    def setText(self, text: str) -> None:
        super().setText(text)
        self._fit()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._fit()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self._fit()

    def minimumSizeHint(self) -> QSize:
        return QSize(0, super().minimumSizeHint().height())


class FitLabel(_Fits, QLabel):
    """One line of text."""


class FitButton(_Fits, QPushButton):
    """A button."""
