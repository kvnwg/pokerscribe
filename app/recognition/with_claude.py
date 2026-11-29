"""The local read and Claude's read of the same picture, put together and checked.

The reader is passed in (app/ai/table_reader.py's ClaudeTableReader, or a stand-in in the
tests), so nothing here sends anything by itself.
"""
from __future__ import annotations

import copy
from dataclasses import dataclass

import numpy as np

from .recognizer import RecognitionResult
from .relations import Settled, settle
from .table_model import from_local, to_state

REAL_MONEY = ("This looks like a real-money table. PokerScribe gives no instructions there: it is for "
              "play-money tables only (rule 4).")


@dataclass
class WithClaude:
    result: RecognitionResult  # the local result, its state replaced by the settled one
    settled: Settled
    seconds: float
    model: str

    @property
    def real_money(self) -> bool:
        return self.settled.real_money


def wants_claude(local: RecognitionResult, every_read: bool = False) -> bool:
    """Claude is asked when it matters: on your turn, or when the local read can't tell
    whether it is your turn while you have cards."""
    if every_read:
        return True
    st = local.state
    if st.hero_to_act.known:
        return bool(st.hero_to_act.value)
    return any(f.known or f.guess is not None for f in st.hero_cards)


def combine(local: RecognitionResult, claude_read, threshold: float = 0.70, seconds: float = 0.0,
            model: str = "") -> WithClaude:
    """claude_read: a TableRead from Claude for the same picture."""
    settled = settle(claude_read, from_local(local))
    out = copy.copy(local)
    out.state = to_state(settled.read, threshold)
    out.warnings = list(local.warnings) + [f"Check: {p.text}." for p in settled.problems]
    if settled.real_money:
        out.warnings.insert(0, REAL_MONEY)
    return WithClaude(out, settled, seconds, model)


def read_with_claude(img: np.ndarray, local: RecognitionResult, reader, threshold: float = 0.70) -> WithClaude:
    got = reader.read(img)
    return combine(local, got.read, threshold, got.seconds, got.model)
