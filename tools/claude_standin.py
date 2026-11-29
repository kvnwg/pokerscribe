"""Stand-ins for Claude reading our demo table, to test the whole chain without the API.

TruthStandIn answers what a perfect Claude would for a demo picture: exactly what is drawn, in
the form app/ai/table_reader.py asks for (numbers as printed, null where nothing is printed).
NoisyStandIn makes mistakes a reader of pictures makes (a digit wrong, a digit lost, a bet
given to the next seat, a card's rank, the dealer button one seat off, a button's amount,
your turn missed), each value with the chance given, so tools/selftest.py can show what the
checks in app/recognition/relations.py and the local reader catch.

Both draw nothing and send nothing: the self-test tells them which picture it drew
(set_view) and they answer from that.
"""
from __future__ import annotations

import copy
import random
import re
from typing import Dict, List

from app.ai.table_reader import ClaudeRead, to_read
from app.state.model import Action
from app.tests.demo_table import Layout, TableView, _shown_name

def truth_answer(view: TableView, meta: dict, lay: Layout) -> dict:
    u = lay.unit
    header = lay.header or ""
    stakes = "{sb}" in header or "1/" in header
    bets = sum(s.bet for s in view.seats)
    seats = []
    plates = meta.get("plates") or []
    for i, s in enumerate(view.seats):
        at = [int(round(plates[i][0])), int(round(plates[i][1]))] if i < len(plates) else None
        name = None if (lay.action_tags and s.tag) else _shown_name(s.name, lay)  # the move hides the name
        status = "allin" if s.all_in else ("in" if s.has_cards else "folded")
        seats.append({
            "name": name, "stack": round(s.stack * u, 2),
            "bet": round(s.bet * u, 2) if lay.show_bets else (0.0 if s.bet == 0 else None),
            "status": status, "dealer": i == view.button, "you": i == 0, "turn": i == view.acting,
            "at": at})
    if lay.pot_mode == "total":
        pot, total = (view.collected + bets) * u, True
    elif lay.pot_mode == "all":
        pot, total = (view.collected + bets) * u, False
    else:
        pot, total = view.collected * u, False
    buttons = []
    for label in view.buttons:
        a = Action.parse(label)
        if a is not None:
            buttons.append({"do": a.kind, "amount": a.amount})
    return {
        "money": "play", "sb": 1.0 * u if stakes else None, "bb": 2.0 * u if stakes else None,
        "pot": round(pot, 2) if pot > 0 else None, "pot_total": total,
        "board": list(view.board), "mine": list(view.hero_cards),
        "seats": seats, "buttons": buttons, "your_turn": view.acting == 0,
        "hand": str(357_618_000 + view.hand_no) if lay.hand_id else None,
    }


class TruthStandIn:
    model = "stand-in (true)"

    def __init__(self, lay: Layout):
        self.lay = lay
        self.view = self.meta = None
        self.asked = 0

    def set_view(self, view: TableView, meta: dict) -> None:
        self.view, self.meta = view, meta

    def answer(self) -> dict:
        return truth_answer(self.view, self.meta, self.lay)

    def read(self, img) -> ClaudeRead:
        self.asked += 1
        h, w = img.shape[:2]
        return ClaudeRead(to_read(self.answer(), (w, h)), self.model, 0.0)


RANKS = "23456789TJQKA"


def _digit_slip(x: float, rng: random.Random) -> float:
    """A digit read wrong, lost or doubled: 1250 -> 1750, 125, 12250."""
    s = f"{x:g}"
    digits = [k for k, ch in enumerate(s) if ch.isdigit()]
    if not digits:
        return x
    k = rng.choice(digits)
    how = rng.choice(("wrong", "lost", "extra"))
    if how == "wrong":
        s = s[:k] + rng.choice([d for d in "0123456789" if d != s[k]]) + s[k + 1:]
    elif how == "lost" and len(digits) > 1:
        s = s[:k] + s[k + 1:]
    else:
        s = s[:k] + s[k] + s[k:]
    try:
        return float(re.sub(r"^\.", "0.", s))
    except ValueError:
        return x


class NoisyStandIn(TruthStandIn):
    def __init__(self, lay: Layout, rate: float = 0.05, seed: int = 7):
        super().__init__(lay)
        self.rate = rate
        self.rng = random.Random(seed)
        self.model = f"stand-in (mistakes {rate:.0%})"
        self.made: List[str] = []  # every mistake made, for the report

    def _slip(self) -> bool:
        return self.rng.random() < self.rate

    def answer(self) -> dict:
        a = copy.deepcopy(super().answer())
        rng = self.rng
        for key in ("pot",):
            if a[key] is not None and self._slip():
                a[key] = _digit_slip(a[key], rng)
                self.made.append("pot digit")
        seats = a["seats"]
        for i, s in enumerate(seats):
            for key in ("stack", "bet"):
                if s[key] and self._slip():
                    s[key] = _digit_slip(s[key], rng)
                    self.made.append(f"{key} digit")
            if s["bet"] and len(seats) > 1 and self._slip():
                j = (i + 1) % len(seats)
                s["bet"], seats[j]["bet"] = seats[j]["bet"], s["bet"]
                self.made.append("bet on the next seat")
        for key in ("board", "mine"):
            cards = a[key]
            for k, c in enumerate(cards):
                if c and self._slip():
                    cards[k] = rng.choice([r for r in RANKS if r != c[0]]) + c[1]
                    self.made.append(f"{key} card")
        dealer = [i for i, s in enumerate(seats) if s["dealer"]]
        if dealer and self._slip():
            seats[dealer[0]]["dealer"] = False
            seats[(dealer[0] + 1) % len(seats)]["dealer"] = True
            self.made.append("dealer one seat off")
        for b in a["buttons"]:
            if b["amount"] and self._slip():
                b["amount"] = _digit_slip(b["amount"], rng)
                self.made.append("button amount")
        if a["your_turn"] and self._slip():
            a["your_turn"] = False
            self.made.append("your turn missed")
        return a


class Recorder(TruthStandIn):
    """Answers like TruthStandIn and keeps each picture it was asked about with its true
    answer, to send to the real Claude afterwards (tools/claude_reader_bench.py)."""

    def __init__(self, lay: Layout):
        super().__init__(lay)
        self.pictures: List[tuple] = []  # (picture, true answer)

    def read(self, img) -> ClaudeRead:
        self.pictures.append((img.copy(), self.answer()))
        return super().read(img)


def _same(a, b) -> bool:
    if isinstance(a, float) or isinstance(b, float):
        return a is not None and b is not None and abs(float(a) - float(b)) <= max(0.01, 0.005 * abs(float(b)))
    return a == b


def mistakes(got, truth) -> Dict[str, List[int]]:
    """Per kind of value: [right, wrong, missed (not read), made up (read where there's
    nothing)], comparing a TableRead with the true one for the same picture."""
    from app.recognition.relations import match_seats

    out: Dict[str, List[int]] = {}

    def tally(kind: str, g, t) -> None:
        row = out.setdefault(kind, [0, 0, 0, 0])
        if t is None and g is None:
            return
        if t is None:
            row[3] += 1
        elif g is None:
            row[2] += 1
        else:
            row[0 if _same(g, t) else 1] += 1

    for key in ("money", "sb", "bb", "pot", "your_turn"):
        tally(key, got.get(key).value, truth.get(key).value)
    for kind, g, t in (("board", got.board, truth.board), ("your cards", got.mine, truth.mine)):
        for k in range(max(len(g), len(t))):
            tally(kind, g[k].value if k < len(g) else None, t[k].value if k < len(t) else None)
    tally("buttons", tuple((b.kind, b.amount) for b in got.buttons) or None,
          tuple((b.kind, b.amount) for b in truth.buttons) or None)
    pairs = match_seats(truth, got)
    for i, s in enumerate(truth.seats):
        j = pairs.get(i)
        o = got.seats[j] if j is not None else None
        for key in ("name", "stack", "bet", "status", "dealer", "turn", "you"):
            tally(f"seat {key}", getattr(o, key).value if o is not None else None, getattr(s, key).value)
    return out
