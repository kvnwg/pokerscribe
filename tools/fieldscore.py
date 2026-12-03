"""Score one read of a demo-table picture field by field: correct, incorrect or missing.

    incorrect: a value was read and it is not the truth (the worst outcome: shown as known)
    missing:   the truth is on the table and nothing was read for it
    correct:   the value read is the truth (or nothing is on the table and nothing was read)

Used by tools/selftest.py (its summary) and tools/capture_diag.py (per capture channel). The
fields are keyed by what they are on the true table (seat index, card position), so two reads of
the same picture (say, the picture as drawn and the picture as captured from the screen) can be
compared field by field. Nothing here reads pictures or decides anything: it only compares.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

CORRECT, INCORRECT, MISSING = "correct", "incorrect", "missing"
OUTCOMES = (CORRECT, INCORRECT, MISSING)
# reports split an incorrect field in two: a misread (a value read that isn't the truth) and a
# false positive (something read where the table shows nothing); see outcome4
FALSE_POSITIVE = "false positive"
OUTCOMES4 = (CORRECT, INCORRECT, MISSING, FALSE_POSITIVE)

# the order fields are reported in
FIELDS = ["seat", "stack", "bet", "in hand", "position", "hero rank", "hero suit", "board rank", "board suit",
          "board count", "pot", "acting seat", "to call", "hero to act"]


def close(a: float, b: float) -> bool:
    return abs(a - b) <= max(0.51, 0.01 * abs(b))


def match_seats(st, plates) -> Dict[int, int]:
    """Index in state.players -> screen seat, by where the seat was read."""
    out = {}
    for k, p in enumerate(st.players):
        if p.is_hero:
            out[k] = 0
            continue
        if not p.anchor or not plates:
            continue
        best = min(range(len(plates)), key=lambda i: (plates[i][0] - p.anchor[0]) ** 2 + (plates[i][1] - p.anchor[1]) ** 2)
        x, y, w, hgt = plates[best]
        if abs(plates[best][0] - p.anchor[0]) < w and abs(plates[best][1] - p.anchor[1]) < 1.5 * hgt:
            out[k] = best
    return out


@dataclass
class FieldResult:
    name: str  # one of FIELDS
    key: Tuple  # (name, index on the true table)
    outcome: str
    read: object = None
    truth: object = None
    confidence: Optional[float] = None


@dataclass
class FrameScore:
    fields: List[FieldResult] = field(default_factory=list)

    def add(self, name: str, index, outcome: str, read=None, truth=None, confidence=None) -> None:
        self.fields.append(FieldResult(name, (name, index), outcome, read, truth, confidence))

    @property
    def complete(self) -> bool:
        """Every field on this picture correct: the whole game state was read."""
        return all(f.outcome == CORRECT for f in self.fields)

    def by_key(self) -> Dict[Tuple, FieldResult]:
        return {f.key: f for f in self.fields}

    def problems(self) -> List[FieldResult]:
        return [f for f in self.fields if f.outcome != CORRECT]


def _amount(f, unit: float) -> Optional[float]:
    return float(f.value) / unit if f.known else None


def _cards(score: FrameScore, kind: str, fields: Sequence, truth: Sequence[str]) -> None:
    """Rank and suit scored apart, card by card in table order (left to right)."""
    for i, code in enumerate(truth):
        f = fields[i] if i < len(fields) else None
        conf = f.confidence if f is not None else None
        if f is None or not f.known:
            # a card not yet learned waits for "Are these cards right?": its guess is shown, not counted
            g = str(f.guess) if f is not None and f.guess else None
            score.add(f"{kind} rank", i, MISSING, f"guess {g[:1]}" if g else None, code[0], conf)
            score.add(f"{kind} suit", i, MISSING, f"guess {g[1:2]}" if g else None, code[1], conf)
            continue
        v = str(f.value)
        score.add(f"{kind} rank", i, CORRECT if v[:1] == code[0] else INCORRECT, v[:1], code[0], conf)
        score.add(f"{kind} suit", i, CORRECT if v[1:2] == code[1] else INCORRECT, v[1:2], code[1], conf)
    for i in range(len(truth), len(fields)):  # a card read where there is none
        f = fields[i]
        if f.known:
            score.add(f"{kind} rank", i, INCORRECT, str(f.value)[:1], None, f.confidence)
            score.add(f"{kind} suit", i, INCORRECT, str(f.value)[1:2], None, f.confidence)


def score_frame(st, layout, plates, h, view, unit: float, hero_turn: bool, show_bets: bool,
                pot_for_odds) -> FrameScore:
    """Compare a read GameState (`st`, with the recognizer's `layout`) against the true hand `h`
    and what the table showed (`view`). `plates` are the seat plates as (cx, cy, w, h) in the
    pixels of the picture that was read. Amounts on screen are the game's times `unit`."""
    score = FrameScore()
    play = bool(getattr(view, "phase_play", True))
    seat_of = match_seats(st, plates)
    player_at = {i: k for k, i in seat_of.items()}
    for i, s in enumerate(h.seats):
        k = player_at.get(i)
        p = st.players[k] if k is not None else None
        score.add("seat", i, CORRECT if p is not None else MISSING, p.name if p is not None else None, s.name)
        # stack
        if p is None or not p.stack.known:
            score.add("stack", i, MISSING, None, s.stack, p.stack.confidence if p is not None else None)
        else:
            v = _amount(p.stack, unit)
            score.add("stack", i, CORRECT if close(v, s.stack) else INCORRECT, v, s.stack, p.stack.confidence)
        if not play:
            continue
        # bet: nothing on the table and nothing read is right
        drawn = show_bets and s.bet > 0
        if p is not None and p.bet.known:
            v = _amount(p.bet, unit)
            score.add("bet", i, CORRECT if close(v, s.bet) else INCORRECT, v, s.bet, p.bet.confidence)
        elif drawn:
            score.add("bet", i, MISSING, None, s.bet, p.bet.confidence if p is not None else None)
        elif s.bet == 0:
            score.add("bet", i, CORRECT, None, 0.0)
        if i != 0:
            if p is None or not p.in_hand.known:
                score.add("in hand", i, MISSING, None, not s.folded)
            else:
                score.add("in hand", i, CORRECT if bool(p.in_hand.value) != s.folded else INCORRECT,
                          bool(p.in_hand.value), not s.folded, p.in_hand.confidence)
        true_pos = h.position(i)
        if p is None or not p.position.known:
            score.add("position", i, MISSING, None, true_pos)
        else:
            score.add("position", i, CORRECT if p.position.value == true_pos else INCORRECT, p.position.value,
                      true_pos, p.position.confidence)
    # extra seats: players read that match no seat on the table
    for k, p in enumerate(st.players):
        if k not in seat_of:
            score.add("seat", ("extra", k), INCORRECT, p.name, None)
    if play and not h.seats[0].folded:
        _cards(score, "hero", st.hero_cards, list(view.hero_cards))
        _cards(score, "board", st.board, list(view.board))
        score.add("board count", 0, CORRECT if len(st.board) == len(view.board) else INCORRECT, len(st.board),
                  len(view.board))
        pot = pot_for_odds(st)
        if pot is None:
            score.add("pot", 0, MISSING, None, h.pot)
        else:
            score.add("pot", 0, CORRECT if close(pot / unit, h.pot) else INCORRECT, pot / unit, h.pot,
                      st.pot.confidence)
    # whose turn
    acting_read = None
    if layout is not None and layout.acting_seat is not None and plates:
        cx, cy = layout.seats[layout.acting_seat].center
        acting_read = min(range(len(plates)), key=lambda i: (plates[i][0] - cx) ** 2 + (plates[i][1] - cy) ** 2)
    if play and view.acting is not None:
        if acting_read is None:
            score.add("acting seat", 0, MISSING, None, view.acting)
        else:
            score.add("acting seat", 0, CORRECT if acting_read == view.acting else INCORRECT, acting_read, view.acting)
    elif acting_read is not None:
        score.add("acting seat", 0, INCORRECT, acting_read, None)
    if hero_turn:
        true_call = min(max(0.0, h.current - h.seats[0].bet), h.seats[0].stack)
        if not st.to_call.known:
            score.add("to call", 0, MISSING, None, true_call)
        else:
            v = _amount(st.to_call, unit)
            score.add("to call", 0, CORRECT if close(v, true_call) else INCORRECT, v, true_call, st.to_call.confidence)
        if not st.hero_to_act.known:
            score.add("hero to act", 0, MISSING, None, True)
        else:
            score.add("hero to act", 0, CORRECT if st.hero_to_act.value else INCORRECT, bool(st.hero_to_act.value),
                      True, st.hero_to_act.confidence)
    elif play and view.acting is not None and h.seats[0].cards and not h.seats[0].folded:
        if st.hero_to_act.known and st.hero_to_act.value:
            score.add("hero to act", 0, INCORRECT, True, False, st.hero_to_act.confidence)
        else:
            score.add("hero to act", 0, CORRECT, False, False)
    return score


def outcome4(f: FieldResult) -> str:
    """The field's outcome, with a false positive (read where the table shows nothing: an extra
    seat or card, a bet where none is, an acting seat or "your turn" when there is none) apart
    from a misread."""
    if f.outcome == INCORRECT and (f.truth is None or (f.name == "bet" and f.truth == 0)
                                   or (f.name == "hero to act" and f.truth is False)):
        return FALSE_POSITIVE
    return f.outcome


def is_button(f: FieldResult) -> bool:
    """The position field of the seat that truly has the button: the button's own score, with no
    field of its own (so the field counts don't change)."""
    return f.name == "position" and f.truth == "BTN"


def unread_frame(h, view, plates, unit: float, hero_turn: bool, show_bets: bool, pot_for_odds) -> FrameScore:
    """The score of a picture the reader never saw (the capture refused it, or no usable camera
    image exists): an empty read. Each field is missing, except where the table shows nothing,
    which an empty read gets right. Nothing is incorrect: nothing was read. Accuracy is then over
    every picture submitted, so a capture path can't pass by refusing pictures."""
    from app.state.model import GameState

    score = score_frame(GameState(), None, plates, h, view, unit, hero_turn, show_bets, pot_for_odds)
    for f in score.fields:
        if f.outcome == INCORRECT:  # the board count: 0 read where cards are out
            f.outcome = MISSING
            f.read = None
    return score


def truth_keys(h, view, plates, unit: float, hero_turn: bool, show_bets: bool, pot_for_odds) -> set:
    """The fields the truth alone fixes: those an empty read is scored on. Every other field of a
    score exists only because something was read (a false positive: an extra seat or card, an
    acting seat where none is; or a bet read on a layout that doesn't draw bets). Rates per truth
    field have the same base on every channel, so channels pair picture by picture."""
    return {f.key for f in unread_frame(h, view, plates, unit, hero_turn, show_bets, pot_for_odds).fields}


class Tally:
    """Field outcomes summed over many pictures."""

    def __init__(self) -> None:
        self.counts: Dict[str, Counter] = defaultdict(Counter)
        self.confidence: Dict[Tuple[str, str], List[float]] = defaultdict(list)
        self.frames = 0
        self.complete = 0
        self.button: Counter = Counter()  # the true button seat's position field (already in "position")

    def add(self, score: FrameScore) -> None:
        self.frames += 1
        self.complete += score.complete
        for f in score.fields:
            self.counts[f.name][f.outcome] += 1
            if is_button(f):
                self.button[f.outcome] += 1
            if f.confidence is not None:
                self.confidence[(f.name, f.outcome)].append(f.confidence)

    def total(self) -> Counter:
        out: Counter = Counter()
        for c in self.counts.values():
            out.update(c)
        return out

    def names(self) -> List[str]:
        return [n for n in FIELDS if n in self.counts] + sorted(n for n in self.counts if n not in FIELDS)

    def table(self, title: str = "Field") -> str:
        """A markdown table: per field, correct / incorrect / missing and the mean confidence of
        correct and of incorrect reads."""
        lines = [f"| {title} | checked | correct | incorrect | missing | conf. correct | conf. incorrect |",
                 "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]

        def conf(name, outcome):
            v = self.confidence.get((name, outcome))
            return f"{sum(v) / len(v):.2f}" if v else "-"

        def row(name, c, cc, ci):
            n = sum(c.values())
            pct = lambda k: f"{c[k]} ({100 * c[k] / n:.2f}%)" if n else "0"  # noqa: E731
            return f"| {name} | {n} | {pct(CORRECT)} | {pct(INCORRECT)} | {pct(MISSING)} | {cc} | {ci} |"

        for name in self.names():
            lines.append(row(name, self.counts[name], conf(name, CORRECT), conf(name, INCORRECT)))
        lines.append(row("**all fields**", self.total(), "", ""))
        if self.button:
            lines.append(row("button (the button seat's position, counted above)", self.button, "", ""))
        if self.frames:
            lines.append(f"\nComplete game states (every field correct): {self.complete}/{self.frames} "
                         f"({100 * self.complete / self.frames:.2f}%)")
        return "\n".join(lines)


def merge(tallies: Iterable[Tally]) -> Tally:
    out = Tally()
    for t in tallies:
        out.frames += t.frames
        out.complete += t.complete
        out.button.update(t.button)
        for name, c in t.counts.items():
            out.counts[name].update(c)
        for k, v in t.confidence.items():
            out.confidence[k].extend(v)
    return out
