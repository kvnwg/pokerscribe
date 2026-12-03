"""Score what the OCR read in one frame against the pattern on the test display.

Per truth token:
    correct    read exactly (after Unicode normalization and trimming punctuation the OCR adds)
    incorrect  not read exactly, but a read token is within 2 edits of it (a misread)
    missing    nothing close was read
Read tokens that match nothing on the pattern are counted as extra (false readings).
A frame is scored only if the pattern's ID token is read; otherwise it is "unidentified".
"""
from __future__ import annotations

import re
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Tuple

from .pattern import Pattern

CORRECT, INCORRECT, MISSING = "correct", "incorrect", "missing"


def normalize(text: str) -> str:
    t = unicodedata.normalize("NFKC", text).strip()
    return t.strip(".,;:'\"`()[]{}|")


def tokens_of(texts: Iterable[str]) -> List[str]:
    out = []
    for t in texts:
        for part in t.split():
            n = normalize(part)
            if n:
                out.append(n)
    return out


def edits(a: str, b: str, limit: int = 3) -> int:
    """Levenshtein distance, stopping early past `limit`."""
    if abs(len(a) - len(b)) > limit:
        return limit + 1
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        if min(cur) > limit:
            return limit + 1
        prev = cur
    return prev[-1]


@dataclass
class TokenResult:
    text: str
    kind: str
    size: int
    outcome: str
    read: Optional[str] = None
    confidence: Optional[float] = None


@dataclass
class FrameResult:
    pid: Optional[int]  # the pattern the frame showed, None if its ID wasn't read
    tokens: List[TokenResult] = field(default_factory=list)
    extra: List[str] = field(default_factory=list)

    @property
    def identified(self) -> bool:
        return self.pid is not None

    def accuracy(self) -> float:
        n = len(self.tokens)
        return sum(t.outcome == CORRECT for t in self.tokens) / n if n else 0.0


ID_RE = re.compile(r"^#(\d{4})$")


def identify(read: List[str], patterns: Dict[int, Pattern]) -> Optional[int]:
    """The pattern whose ID is read in this frame (only patterns that were shown count)."""
    for t in read:
        m = ID_RE.match(t)
        if m and int(m.group(1)) in patterns:
            return int(m.group(1))
    return None


def score(boxes: List[Tuple[str, float]], patterns: Dict[int, Pattern]) -> FrameResult:
    """`boxes`: (text, confidence) as the OCR returned them. `patterns`: the patterns recently on the
    display, by ID (the frame may still show the previous one)."""
    conf_of: Dict[str, float] = {}
    read: List[str] = []
    for text, conf in boxes:
        for t in tokens_of([text]):
            read.append(t)
            conf_of[t] = max(conf, conf_of.get(t, 0.0))
    pid = identify(read, patterns)
    if pid is None:
        return FrameResult(None, extra=read)
    pat = patterns[pid]
    left = Counter(read)
    res = FrameResult(pid)
    pending = []
    for tok in pat.tokens:
        if left[tok.text] > 0:
            left[tok.text] -= 1
            res.tokens.append(TokenResult(tok.text, tok.kind, tok.size, CORRECT, tok.text, conf_of.get(tok.text)))
        else:
            pending.append(tok)
    for tok in pending:
        near = min((r for r in left.elements()), key=lambda r: edits(r, tok.text), default=None)
        if near is not None and edits(near, tok.text) <= 2:
            left[near] -= 1
            res.tokens.append(TokenResult(tok.text, tok.kind, tok.size, INCORRECT, near, conf_of.get(near)))
        else:
            res.tokens.append(TokenResult(tok.text, tok.kind, tok.size, MISSING))
    res.extra = list(left.elements())
    return res


class Totals:
    """Token outcomes summed over frames, by kind and by text size."""

    def __init__(self) -> None:
        self.by_kind: Dict[str, Counter] = defaultdict(Counter)
        self.by_size: Dict[int, Counter] = defaultdict(Counter)
        self.frames = 0
        self.unidentified = 0
        self.extra = 0
        self.perfect = 0
        self.conf: Dict[str, List[float]] = defaultdict(list)

    def add(self, fr: FrameResult) -> None:
        self.frames += 1
        if not fr.identified:
            self.unidentified += 1
            return
        self.extra += len(fr.extra)
        self.perfect += all(t.outcome == CORRECT for t in fr.tokens)
        for t in fr.tokens:
            self.by_kind[t.kind][t.outcome] += 1
            self.by_size[t.size][t.outcome] += 1
            if t.confidence is not None:
                self.conf[t.outcome].append(t.confidence)

    def all(self) -> Counter:
        c: Counter = Counter()
        for v in self.by_kind.values():
            c.update(v)
        return c

    def lines(self) -> List[str]:
        def row(name, c):
            n = sum(c.values())
            if not n:
                return f"{name}: none"
            return (f"{name}: {n} tokens, correct {100 * c[CORRECT] / n:.1f}%, incorrect "
                    f"{100 * c[INCORRECT] / n:.1f}%, missing {100 * c[MISSING] / n:.1f}%")

        out = [f"frames scored {self.frames - self.unidentified}, unidentified (ID not read, not scored) "
               f"{self.unidentified}, every token right {self.perfect}, extra readings {self.extra}",
               row("all", self.all())]
        out += [row(k, self.by_kind[k]) for k in ("number", "text", "id") if k in self.by_kind]
        out += [row(f"{s} px", self.by_size[s]) for s in sorted(self.by_size)]
        for k in (CORRECT, INCORRECT):
            v = self.conf.get(k)
            if v:
                out.append(f"mean confidence, {k}: {sum(v) / len(v):.3f}")
        return out
