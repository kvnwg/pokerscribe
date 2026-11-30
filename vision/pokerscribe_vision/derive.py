"""Derived elements: the betting round and each seat's position.

Neither is drawn the same way (or at all) by different clients, so neither is read from the
picture. Both are worked out from what was read, and say so (`source` "derived", `attributes`
naming the inputs). Their confidence is that of the weakest input, and a derived value is
unknown (None) whenever an input is. This is table geometry, not strategy: nothing here
decides a move.

  betting_round  from the number of board cards: 0 preflop, 3 flop, 4 turn, 5 river. Any other
                 number, or a board card that could not be read, is unknown.
  position       from the dealer button and the occupied seats: seat indices run clockwise from
                 your seat, so the seats after the button are SB, BB, then first to act onwards,
                 ending with the button. Heads-up the button is also the small blind.
"""
from __future__ import annotations

from typing import Dict, List, Optional

from .schema import BETTING_ROUNDS, Detection, ElementType, FrameResult, Status

# names for the seats between the big blind and the button, by how many there are
_MIDDLE = {
    0: [], 1: ["CO"], 2: ["HJ", "CO"], 3: ["UTG", "HJ", "CO"], 4: ["UTG", "LJ", "HJ", "CO"],
    5: ["UTG", "UTG+1", "LJ", "HJ", "CO"], 6: ["UTG", "UTG+1", "MP", "LJ", "HJ", "CO"],
    7: ["UTG", "UTG+1", "UTG+2", "MP", "LJ", "HJ", "CO"],
}
ROUND_BY_CARDS = {0: "preflop", 3: "flop", 4: "turn", 5: "river"}
assert set(ROUND_BY_CARDS.values()) == set(BETTING_ROUNDS)


def round_of(board_cards: int) -> Optional[str]:
    return ROUND_BY_CARDS.get(board_cards)


def positions(seats: List[int], dealer: int) -> Dict[int, str]:
    """Seat -> position for these occupied seats (any order, clockwise by index) and the seat
    holding the dealer button. Empty when the button is not on one of the seats."""
    ring = sorted(set(seats))
    if dealer not in ring or len(ring) < 2:
        return {}
    k = ring.index(dealer)
    after = ring[k + 1:] + ring[:k]  # the seats after the button, round to the one before it
    if len(ring) == 2:
        return {dealer: "BTN", after[0]: "BB"}
    out = {dealer: "BTN", after[0]: "SB", after[1]: "BB"}
    middle = after[2:]
    m = len(middle)  # 11 seats and up (phone and club tables): more UTG+k before MP, LJ, HJ, CO
    names = _MIDDLE.get(m) or ["UTG"] + [f"UTG+{i}" for i in range(1, m - 4)] + ["MP", "LJ", "HJ", "CO"]
    for seat, name in zip(middle, names):
        out[seat] = name
    return out


def _int(v) -> Optional[int]:
    return v if isinstance(v, int) and not isinstance(v, bool) and v >= 0 else None


def derive(frame: FrameResult) -> List[Detection]:
    """The derived detections for a frame (not yet added to it)."""
    out: List[Detection] = []
    board = frame.of_type(ElementType.BOARD_CARD)
    known = [d for d in board if d.known]
    if len(known) == len(board) and len(known) in ROUND_BY_CARDS and (known or frame.of_type(ElementType.HERO_CARD)
                                                                      or frame.of_type(ElementType.SEAT)):
        conf = min([d.confidence for d in known] or [0.8])
        out.append(Detection(ElementType.BETTING_ROUND, value=ROUND_BY_CARDS[len(known)], confidence=conf,
                             source="derived", attributes={"board_cards": len(known),
                                                           "inferred_from_no_board": not known}))
    elif board or frame.of_type(ElementType.HERO_CARD):
        why = ("a board card could not be read" if len(known) < len(board)
               else f"{len(known)} board cards is not a street")
        out.append(Detection(ElementType.BETTING_ROUND, value=None, confidence=0.0, source="derived",
                             status=Status.UNREADABLE, errors=[why], attributes={"board_cards": len(known)}))

    dealer = next((d for d in frame.of_type(ElementType.DEALER_BUTTON) if d.known and _int(d.value) is not None), None)
    if dealer is not None:
        state = {d.seat: d.value for d in frame.of_type(ElementType.SEAT_STATE) if d.known}
        seats = [d for d in frame.of_type(ElementType.SEAT) if _int(d.value) is not None
                 and state.get(d.value) != "sitting_out"]
        names = positions([int(d.value) for d in seats], int(dealer.value))
        conf = min([dealer.confidence] + [d.confidence for d in seats])
        for d in seats:
            pos = names.get(int(d.value))
            out.append(Detection(ElementType.POSITION, value=pos, seat=int(d.value), confidence=conf if pos else 0.0,
                                 bbox=d.bbox, source="derived", status=Status.VALID if pos else Status.UNREADABLE,
                                 attributes={"from": ["dealer_button", "seat"], "occupied_seats": len(seats),
                                             **({"also": "SB"} if pos == "BTN" and len(seats) == 2 else {})}))
    return out
