"""The table: painted, not built from widgets, so it scales with the window and nothing is ever cut off."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from PySide6.QtCore import QPointF, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QPainter, QPainterPath, QPen, QTransform
from PySide6.QtWidgets import QSizePolicy, QWidget

from . import words
from .look import Look
from .small import LEAST, fitted

W, H = 980.0, 640.0  # the drawing's own size; it is scaled to the window


@dataclass(frozen=True)
class Spot:
    """Where a chair's things are, all by their middle."""
    pod: QPointF
    cards: QPointF
    bet: QPointF
    button: QPointF


# Clockwise from the person, who sits at the bottom.
SPOTS = [
    Spot(QPointF(490, 598), QPointF(490, 500), QPointF(330, 484), QPointF(612, 484)),
    Spot(QPointF(118, 476), QPointF(118, 404), QPointF(282, 416), QPointF(224, 440)),
    Spot(QPointF(118, 206), QPointF(118, 134), QPointF(282, 226), QPointF(224, 196)),
    Spot(QPointF(490, 116), QPointF(490, 44), QPointF(620, 170), QPointF(396, 170)),
    Spot(QPointF(862, 206), QPointF(862, 134), QPointF(698, 226), QPointF(756, 196)),
    Spot(QPointF(862, 476), QPointF(862, 404), QPointF(698, 416), QPointF(756, 440)),
]
POD, MY_POD = (188.0, 52.0), (236.0, 52.0)
CARD, MY_CARD, BOARD_CARD = (54.0, 76.0), (86.0, 122.0), (80.0, 113.0)
BOARD_Y = 306.0


def suit_path(suit: str, box: QRectF) -> QPainterPath:
    """A suit's shape, drawn by us: as letters some computers show them as coloured pictures."""
    p = QPainterPath()
    if suit == "d":
        p.moveTo(0.5, 0.0)
        p.quadTo(0.66, 0.27, 0.88, 0.5)
        p.quadTo(0.66, 0.73, 0.5, 1.0)
        p.quadTo(0.34, 0.73, 0.12, 0.5)
        p.quadTo(0.34, 0.27, 0.5, 0.0)
    elif suit == "h":
        p.moveTo(0.5, 0.97)
        p.cubicTo(0.36, 0.78, 0.02, 0.58, 0.02, 0.30)
        p.cubicTo(0.02, 0.02, 0.38, -0.04, 0.5, 0.24)
        p.cubicTo(0.62, -0.04, 0.98, 0.02, 0.98, 0.30)
        p.cubicTo(0.98, 0.58, 0.64, 0.78, 0.5, 0.97)
    else:
        p.setFillRule(Qt.FillRule.WindingFill)
        if suit == "s":
            p.moveTo(0.5, 0.02)
            p.cubicTo(0.60, 0.22, 0.98, 0.38, 0.98, 0.62)
            p.cubicTo(0.98, 0.86, 0.66, 0.88, 0.53, 0.68)
            p.lineTo(0.47, 0.68)
            p.cubicTo(0.34, 0.88, 0.02, 0.86, 0.02, 0.62)
            p.cubicTo(0.02, 0.38, 0.40, 0.22, 0.5, 0.02)
        else:
            for x, y in ((0.5, 0.25), (0.25, 0.58), (0.75, 0.58)):
                p.addEllipse(QPointF(x, y), 0.235, 0.235)
            p.addRect(QRectF(0.42, 0.36, 0.16, 0.30))
        stem = QPainterPath()
        stem.moveTo(0.46, 0.55)
        stem.quadTo(0.47, 0.90, 0.30, 0.98)
        stem.lineTo(0.70, 0.98)
        stem.quadTo(0.53, 0.90, 0.54, 0.55)
        stem.closeSubpath()
        p.addPath(stem)
    p.closeSubpath()
    return QTransform().translate(box.x(), box.y()).scale(box.width(), box.height()).map(p)


@dataclass
class Picture:
    """What is on the table now."""
    seen: Dict = field(default_factory=dict)
    who: List[str] = field(default_factory=lambda: ["You"] + [f"Bot {k}" for k in range(1, 6)])
    labels: List[str] = field(default_factory=lambda: [""] * 6)
    all_cards: Optional[List[List[str]]] = None  # after a hand, if the person wants to see them
    message: str = ""                            # in the middle, when there is no board to show


class TableView(QWidget):
    def __init__(self, colours: Look, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.colours = colours
        self.picture = Picture()
        self.setMinimumSize(620, 405)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setAccessibleName("The table")

    def sizeHint(self) -> QSize:
        return QSize(int(W), int(H))

    def set_colours(self, colours: Look) -> None:
        self.colours = colours
        self.update()

    def show_picture(self, picture: Picture) -> None:
        self.picture = picture
        self.setAccessibleDescription(self.in_words())
        self.update()

    def in_words(self) -> str:
        """The table for somebody who can't see it, and for tests."""
        seen = self.picture.seen
        if not seen.get("places"):
            return self.picture.message
        mine = seen["places"][0]["cards"]
        parts = [f"Your cards: {words.cards(mine)}", f"board: {words.cards(seen['board']) or 'none'}", f"pot {words.chips(seen['pot'])}"]
        return ", ".join(parts)

    # ----- painting -----

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing)
        p.fillRect(self.rect(), QColor(self.colours.bg))
        scale = min(self.width() / W, self.height() / H)
        p.translate((self.width() - W * scale) / 2, (self.height() - H * scale) / 2)
        p.scale(scale, scale)
        self._felt(p)
        seen = self.picture.seen
        if not seen.get("places"):
            self._text(p, QRectF(240, 250, 500, 110), self.picture.message, 19, self.colours.on_felt, wrap=True)
            return
        self._middle(p, seen)
        for place in range(len(seen["places"])):
            self._chair(p, seen, place)

    def _font(self, size: float, weight=QFont.Weight.DemiBold) -> QFont:
        f = QFont(self.font())
        f.setPixelSize(round(size))
        f.setWeight(weight)
        return f

    def _text(self, p: QPainter, box: QRectF, text: str, size: float, colour: str, align=Qt.AlignmentFlag.AlignCenter,
              weight=QFont.Weight.DemiBold, wrap: bool = False) -> None:
        """Never cuts a text off: its letters get smaller until it fits."""
        font, flags = self._font(size, weight), int(align) | Qt.TextFlag.TextDontClip
        if wrap:
            flags |= Qt.TextFlag.TextWordWrap
            while font.pixelSize() > LEAST and not box.contains(QFontMetricsF(font).boundingRect(box, flags, text)):
                font.setPixelSize(font.pixelSize() - 1)
        else:
            font = fitted(font, text, box.width())
        p.setFont(font)
        p.setPen(QColor(colour))
        p.drawText(box, flags, text)

    def _felt(self, p: QPainter) -> None:
        c, box = self.colours, QRectF(66, 62, 848, 500)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(c.felt_edge))
        p.drawRoundedRect(box, 250, 250)
        p.setBrush(QColor(c.felt))
        p.drawRoundedRect(box.adjusted(10, 10, -10, -10), 240, 240)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor(c.felt_line), 2))
        p.drawRoundedRect(box.adjusted(30, 30, -30, -30), 220, 220)

    def _card(self, p: QPainter, box: QRectF, code: Optional[str]) -> None:
        """A card, or its back."""
        c, r = self.colours, box.width() * 0.10
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(0, 0, 0, 45))
        p.drawRoundedRect(box.translated(0, 2), r, r)
        p.setPen(QPen(QColor(c.card_edge), 1))
        p.setBrush(QColor(c.card))
        p.drawRoundedRect(box, r, r)
        if code is None:
            inner = box.adjusted(4, 4, -4, -4)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(c.back))
            p.drawRoundedRect(inner, r * 0.6, r * 0.6)
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(QColor(c.back_line), 1.5))
            p.drawRoundedRect(inner.adjusted(5, 5, -5, -5), r * 0.4, r * 0.4)
            return
        rank, suit = ("10" if code[0] == "T" else code[0]), code[1]
        colour, w, h = (c.red if suit in "hd" else c.black), box.width(), box.height()
        self._text(p, QRectF(box.x() + w * 0.04, box.y() + h * 0.02, w * 0.60, h * 0.46), rank, h * 0.42, colour, weight=QFont.Weight.Bold)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(colour))
        big = w * 0.50
        p.drawPath(suit_path(suit, QRectF(box.right() - big - w * 0.10, box.bottom() - big - h * 0.07, big, big)))

    def _cards(self, p: QPainter, middle: QPointF, size, codes: List[Optional[str]], gap: float, veil: float = 0.0) -> None:
        """A row of cards. Those out of the hand lie under a veil, so that nothing behind them shines through."""
        w, h = size
        x = middle.x() - (len(codes) * w + (len(codes) - 1) * gap) / 2
        for k, code in enumerate(codes):
            box = QRectF(x + k * (w + gap), middle.y() - h / 2, w, h)
            self._card(p, box, code)
            if veil:
                colour = QColor(self.colours.bg)
                colour.setAlphaF(veil)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(colour)
                p.drawRoundedRect(box, w * 0.10, w * 0.10)

    def _pill(self, p: QPainter, middle: QPointF, text: str, size: float, back: str, front: str, height: float) -> None:
        w = QFontMetricsF(self._font(size)).horizontalAdvance(text) + height
        box = QRectF(middle.x() - w / 2, middle.y() - height / 2, w, height)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(back))
        p.drawRoundedRect(box, height / 2, height / 2)
        self._text(p, box, text, size, front)

    def _middle(self, p: QPainter, seen: Dict) -> None:
        c = self.colours
        bets = sum(x["bet"] for x in seen["places"])
        pot = seen["pot"]
        self._text(p, QRectF(390, 206, 200, 30), f"Pot {words.chips(pot)}", 20, c.on_felt)
        w, h = BOARD_CARD
        x = 490 - (5 * w + 4 * 9) / 2
        for k in range(5):
            box = QRectF(x + k * (w + 9), BOARD_Y - h / 2, w, h)
            if k < len(seen["board"]):
                self._card(p, box, seen["board"][k])
            else:
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.setPen(QPen(QColor(c.felt_line), 1.5))
                p.drawRoundedRect(box, 8, 8)
        if seen["over"]:
            lines = words.ending(seen, self.picture.who)
            size = 19 if len(lines) == 1 else 16
            for k, line in enumerate(lines[:3]):
                y = 376 + k * 21 if len(lines) > 1 else 384
                self._text(p, QRectF(220, y, 540, 24), line, size if len(lines) < 3 else 15, c.on_felt)
        elif bets and bets != pot:
            self._text(p, QRectF(340, 368, 300, 24), f"{words.chips(pot - bets)} from earlier rounds", 13, c.on_felt_muted, weight=QFont.Weight.Normal)

    def _last_move(self, seen: Dict, place: int) -> str:
        """What this player did last on this street, or that they folded."""
        bet, last = (seen["blinds"][1] if seen["street"] == "preflop" else 0), ""
        for m in seen["moves"]:
            here = m["street"] == seen["street"]
            if m["place"] == place and (here or m["action"] == "fold"):
                last = "Fold" if m["action"] == "fold" else words.move(m, bet)
            if here and m["action"] == "raise":
                bet = m["to"]
        return last

    def _chair(self, p: QPainter, seen: Dict, place: int) -> None:
        c, spot, chair, me = self.colours, SPOTS[place], seen["places"][place], place == 0
        over, result = seen["over"], seen["result"]
        w, h = MY_POD if me else POD
        turn = seen["to_act"] == place
        won = over and any(place in pot["winners"] for pot in result["pots"])
        everybody = self.picture.all_cards if over else None
        codes = chair["cards"] or (everybody[place] if everybody else None)
        if codes:  # the higher card first, as people hold them
            codes = sorted(codes, key=lambda x: words.RANKS.index(x[0]), reverse=True)
        faded = chair["folded"]

        veil = 0.0 if not faded else 0.25 if me and not over else 0.55
        if codes or not faded:
            size = MY_CARD if me else CARD
            self._cards(p, spot.cards, size, codes or [None, None], 8 if me else 4, veil)

        box = QRectF(spot.pod.x() - w / 2, spot.pod.y() - h / 2, w, h)
        ring = c.gold if won else c.accent if turn else c.pod_border
        p.setBrush(QColor(c.pod))
        p.setPen(QPen(QColor(ring), 3 if won or turn else 1))
        p.drawRoundedRect(box, 12, 12)
        p.setOpacity(0.65 if faded else 1.0)
        label = self.picture.labels[place]
        left, right = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        inner = box.adjusted(13, 5, -13, -5)
        upper, lower = QRectF(inner.x(), inner.y(), inner.width(), 22), QRectF(inner.x(), inner.y() + 21, inner.width(), 20)
        stack = result["stacks"][place] if over else chair["stack"]
        name = self.picture.who[place]
        used = min(QFontMetricsF(self._font(15)).horizontalAdvance(name) + 1, upper.width() * 0.5)
        self._text(p, QRectF(upper.x(), upper.y(), used, upper.height()), name, 15, c.text, left)
        self._text(p, QRectF(upper.x() + used + 8, upper.y(), upper.width() - used - 8, upper.height()),
                   words.chips(stack) if stack or not chair["all_in"] else "All in", 15, c.text, right)
        status, colour = label, c.muted
        if over:
            net = result["net"][place]
            status = f"{'+' if net > 0 else ''}{words.chips(net)}".replace("-", "\u2212") if net else "\u00b1 0"
            colour = c.good if net > 0 else c.bad if net < 0 else c.muted
        elif turn:
            status, colour = ("Your turn" if me else "thinking \u2026"), c.turn
        else:
            status = self._last_move(seen, place) or label
        self._text(p, lower, status, 13, colour, left, weight=QFont.Weight.Medium)
        if status != label and label and not me:
            room = lower.width() - QFontMetricsF(self._font(13, QFont.Weight.Medium)).horizontalAdvance(status) - 8
            least = self._font(LEAST, QFont.Weight.Normal)
            if room > 40 and QFontMetricsF(least).horizontalAdvance(label) <= room:  # else the move alone: it says more
                self._text(p, QRectF(lower.right() - room, lower.y(), room, lower.height()), label, 11, c.muted, right, weight=QFont.Weight.Normal)
        p.setOpacity(1.0)
        if seen["button"] == place:
            p.setPen(QPen(QColor(c.card_edge), 1))
            p.setBrush(QColor(c.card))
            p.drawEllipse(spot.button, 14, 14)
            self._text(p, QRectF(spot.button.x() - 14, spot.button.y() - 14, 28, 28), "D", 14, c.black, weight=QFont.Weight.Bold)
        if chair["bet"] and not over:
            self._pill(p, spot.bet, words.chips(chair["bet"]), 15, c.gold, c.on_gold, 26)
