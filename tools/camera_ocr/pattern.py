"""The test display: randomized text and numbers with a known truth, drawn in memory.

Each pattern has an ID token ("#4821") so a camera frame can be matched to the pattern it shows;
a frame whose ID isn't read is not scored (never guessed).
"""
from __future__ import annotations

import os
import random
import string
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SIZES = (16, 24, 36, 56)  # text heights in pixels of the drawn pattern: small to large
FONT_CANDIDATES = (
    "/System/Library/Fonts/Helvetica.ttc",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
)


@dataclass(frozen=True)
class Token:
    text: str
    kind: str  # "id", "number" or "text"
    size: int


@dataclass
class Pattern:
    pid: int
    tokens: List[Token] = field(default_factory=list)

    @property
    def id_text(self) -> str:
        return f"#{self.pid:04d}"


def _number(rng: random.Random) -> str:
    form = rng.randrange(5)
    if form == 0:
        return str(rng.randint(0, 999))
    if form == 1:
        return f"{rng.randint(1000, 999999):,}"
    if form == 2:
        return f"{rng.uniform(0, 1000):.2f}"
    if form == 3:
        return f"${rng.randint(1, 99999):,}"
    return f"{rng.randint(1, 99)}.{rng.randint(0, 9)}"


def _word(rng: random.Random) -> str:
    n = rng.randint(4, 8)
    # I and l are the same glyph in most sans-serif fonts (Helvetica, Arial, DejaVu Sans): no reader
    # can tell them apart, so they are left out; every other letter is kept
    letters = "".join(c for c in string.ascii_letters if c not in "Il")
    return "".join(rng.choice(letters) for _ in range(n))


def make_pattern(rng: random.Random, pid: int, n_tokens: int = 10, number_share: float = 0.6) -> Pattern:
    p = Pattern(pid % 10000)
    p.tokens.append(Token(p.id_text, "id", SIZES[-1]))
    texts = {p.id_text}
    while len(p.tokens) < n_tokens + 1:
        kind = "number" if rng.random() < number_share else "text"
        text = _number(rng) if kind == "number" else _word(rng)
        if text in texts:
            continue
        texts.add(text)
        p.tokens.append(Token(text, kind, rng.choice(SIZES)))
    return p


_font_cache: dict = {}


def font(size: int, path: Optional[str] = None) -> ImageFont.ImageFont:
    key = (size, path)
    if key not in _font_cache:
        for cand in ([path] if path else []) + list(FONT_CANDIDATES):
            if cand and os.path.exists(cand):
                _font_cache[key] = ImageFont.truetype(cand, size)
                break
        else:
            _font_cache[key] = ImageFont.load_default(size)
    return _font_cache[key]


def render(p: Pattern, width: int, height: int, font_path: Optional[str] = None) -> np.ndarray:
    """The pattern as a BGR picture: dark text on white, laid out in rows, nothing overlapping."""
    img = Image.new("RGB", (width, height), (255, 255, 255))
    d = ImageDraw.Draw(img)
    margin = max(20, width // 40)
    x, y, row_h = margin, margin, 0
    for t in p.tokens:
        f = font(t.size, font_path)
        x0, y0, x1, y1 = d.textbbox((0, 0), t.text, font=f)
        w, h = x1 - x0, y1 - y0
        gap = max(t.size, 24)
        if x + w > width - margin and x > margin:
            x, y, row_h = margin, y + row_h + gap, 0
        if y + h > height - margin:
            raise ValueError("the test display is too small for this many tokens")
        d.text((x - x0, y - y0), t.text, font=f, fill=(15, 15, 15))
        x += w + gap * 2
        row_h = max(row_h, h)
    return np.ascontiguousarray(np.asarray(img)[:, :, ::-1])


def pattern_size_ok(p: Pattern, size: Tuple[int, int]) -> bool:
    try:
        render(p, *size)
        return True
    except ValueError:
        return False
