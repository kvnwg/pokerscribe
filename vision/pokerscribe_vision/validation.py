"""Consistency checks over one frame. A failed check marks the detections it concerns INVALID
(their value is kept, so a person can see what was read) and lists the reason in `errors`.

Only checks that hold on any table are here; nothing about whose turn it is next or what a
player should do (that is game logic, outside this package).
"""
from __future__ import annotations

import math
from collections import Counter
from typing import Dict, Iterable, List

from .schema import Check, Detection, ElementType, FrameResult, SEAT_ELEMENTS, Status, is_card_code

CARD_TYPES = (ElementType.HERO_CARD, ElementType.BOARD_CARD, ElementType.SHOWN_CARD)
AMOUNT_TYPES = (ElementType.STACK, ElementType.BET, ElementType.POT)


def _fail(frame: FrameResult, name: str, detail: str, bad: Iterable[Detection]) -> Check:
    bad = list(bad)
    for d in bad:
        if d.status == Status.VALID:
            d.status = Status.INVALID
        d.errors.append(f"{name}: {detail}")
    return Check(name, False, detail, [d.id for d in bad])


def validate(frame: FrameResult) -> List[Check]:
    checks: List[Check] = []
    known = [d for d in frame.detections if d.value is not None and d.status == Status.VALID]
    by_type: Dict[ElementType, List[Detection]] = {}
    for d in known:
        by_type.setdefault(d.type, []).append(d)

    # cards are real card codes, and no card is on the table twice
    cards = [d for t in CARD_TYPES for d in by_type.get(t, [])]
    malformed = [d for d in cards if not is_card_code(d.value)]
    checks.append(_fail(frame, "card_codes", f"{len(malformed)} malformed", malformed) if malformed
                  else Check("card_codes", True))
    counts = Counter(d.value for d in cards if is_card_code(d.value))
    dup = [d for d in cards if counts.get(d.value, 0) > 1]
    checks.append(_fail(frame, "unique_cards", "same card read twice: " + ", ".join(sorted({d.value for d in dup})), dup)
                  if dup else Check("unique_cards", True))

    hero = [d for d in frame.of_type(ElementType.HERO_CARD)]
    checks.append(_fail(frame, "hero_card_count", f"{len(hero)} cards", hero) if len(hero) > 2
                  else Check("hero_card_count", True))
    board = [d for d in frame.of_type(ElementType.BOARD_CARD)]
    if len(board) > 5:
        checks.append(_fail(frame, "board_count", f"{len(board)} cards", board))
    elif len(board) in (1, 2):  # dealing animation: not wrong, but no street
        checks.append(Check("board_count", True, f"{len(board)} cards (mid-deal?)"))
    else:
        checks.append(Check("board_count", True))

    # amounts are finite and not negative
    bad_amounts = [d for t in AMOUNT_TYPES for d in by_type.get(t, [])
                   if not isinstance(d.value, (int, float)) or isinstance(d.value, bool)
                   or not math.isfinite(d.value) or d.value < 0]
    checks.append(_fail(frame, "amounts", "negative or not a number", bad_amounts) if bad_amounts
                  else Check("amounts", True))

    # one value per seat for each seat element, and seat references point at a seat
    seats = {d.value for d in by_type.get(ElementType.SEAT, [])}
    orphan = [d for d in known if d.type in SEAT_ELEMENTS and d.type != ElementType.SEAT and d.seat not in seats]
    for t in (ElementType.DEALER_BUTTON, ElementType.ACTING_SEAT):
        orphan += [d for d in by_type.get(t, []) if d.value not in seats]
    checks.append(_fail(frame, "seat_refs", "refers to no seat read", orphan) if orphan else Check("seat_refs", True))
    per_seat = Counter((d.type, d.seat) for d in known if d.type in SEAT_ELEMENTS)
    twice = [d for d in known if d.type in SEAT_ELEMENTS and per_seat[(d.type, d.seat)] > 1]
    checks.append(_fail(frame, "one_per_seat", "two values for one seat", twice) if twice
                  else Check("one_per_seat", True))

    # at most one of each table-wide element
    for t in (ElementType.POT, ElementType.DEALER_BUTTON, ElementType.ACTING_SEAT, ElementType.HERO_TO_ACT,
              ElementType.HAND_ID, ElementType.BLINDS):
        ds = by_type.get(t, [])
        checks.append(_fail(frame, f"single_{t.value}", f"{len(ds)} read", ds) if len(ds) > 1
                      else Check(f"single_{t.value}", True))

    # "your turn" and the buttons say the same
    turn = by_type.get(ElementType.HERO_TO_ACT, [])
    buttons = by_type.get(ElementType.ACTION_BUTTON, [])
    if turn and turn[0].value is True and not buttons:
        checks.append(_fail(frame, "turn_buttons", "your turn with no action buttons", turn))
    elif turn and turn[0].value is False and buttons:
        checks.append(_fail(frame, "turn_buttons", "action buttons when it isn't your turn", turn + buttons))
    else:
        checks.append(Check("turn_buttons", True))

    # a total pot (with the bets in it) is at least the bets in front of the players
    pots = by_type.get(ElementType.POT, [])
    if len(pots) == 1 and pots[0].attributes.get("includes_bets"):
        bets = sum(float(d.value) for d in by_type.get(ElementType.BET, []) if isinstance(d.value, (int, float)))
        if pots[0].value + 1e-6 < bets:
            checks.append(_fail(frame, "total_pot", f"total pot {pots[0].value:g} below the bets {bets:g}", pots))
        else:
            checks.append(Check("total_pot", True))
    return checks
