"""The score of a session."""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Score:
    """Results in big blinds, hand by hand: as they were, and with the luck of the cards after an all-in taken out."""

    won: List[float] = field(default_factory=list)
    fair: List[float] = field(default_factory=list)
    asked: int = 0  # hands in which our bot was asked

    def add(self, won: float, fair: float, asked: bool) -> None:
        self.won.append(won)
        self.fair.append(fair)
        self.asked += asked

    @property
    def hands(self) -> int:
        return len(self.won)

    @property
    def total(self) -> float:
        return sum(self.won)


def per_100(hands: List[float]) -> float:
    return 100 * sum(hands) / len(hands) if hands else 0.0


def error(hands: List[float]) -> Optional[float]:
    """One standard error of the figure per 100 hands; None with fewer than two hands."""
    n = len(hands)
    if n < 2:
        return None
    mean = sum(hands) / n
    return 100 * math.sqrt(sum((x - mean) ** 2 for x in hands) / (n - 1) / n)


def signed(x: float, digits: int = 1) -> str:
    text = f"{x:+,.{digits}f}"
    return "0" if float(text.replace(",", "")) == 0 else text.replace("-", "\u2212")


def with_error(hands: List[float]) -> str:
    """"+41.7 ± 30.2", without decimals from a thousand on; a dash before there are two hands."""
    x, e = per_100(hands), error(hands)
    if e is None:
        return "\u2013"
    digits = 0 if max(abs(x), e) >= 1000 else 1
    return f"{signed(x, digits)} ± {e:,.{digits}f}"
