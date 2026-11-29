"""One model of the table that every reader fills in: what is on it, and where.

The local reader (OCR, card templates, layout) and Claude (app/ai/table_reader.py) both turn a
picture into a TableRead: seats with their name, stack, bet and flags, the board, your cards,
the pot, the blinds, the buttons, each with how sure the reader is and the point in the
picture it was read at. The checks in relations.py work on this one model, so they judge both
readers the same way and can settle where they disagree; to_state() turns the result into the
GameState the advice reads.

Points are picture pixels (x, y). A Val's value None means not read.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, List, Optional, Tuple

from app.state.model import Action, Field, GameState, Player
from app.state.positions import assign_positions

Point = Tuple[float, float]
STATUSES = ("in", "folded", "allin", "out", "empty")  # in the hand, folded, all in, sitting out, empty seat
DID = ("fold", "check", "call", "bet", "raise", "all-in")  # the last move shown on a seat
BUTTONS = ("fold", "check", "call", "bet", "raise", "all-in")


@dataclass
class Val:
    value: Any = None
    conf: float = 0.0

    @property
    def known(self) -> bool:
        return self.value is not None


def _v() -> Val:
    return Val()


@dataclass
class SeatRead:
    name: Val = field(default_factory=_v)
    stack: Val = field(default_factory=_v)
    bet: Val = field(default_factory=_v)  # chips in front of the seat this betting round (0: none)
    status: Val = field(default_factory=_v)  # one of STATUSES
    dealer: Val = field(default_factory=_v)  # the dealer button is at this seat
    you: Val = field(default_factory=_v)
    turn: Val = field(default_factory=_v)  # it is this seat's turn (timer, glow)
    did: Val = field(default_factory=_v)  # one of DID, or None
    shows: List[Val] = field(default_factory=list)  # cards turned face up at this seat
    at: Optional[Point] = None  # the nameplate
    bet_at: Optional[Point] = None  # the chips' number


@dataclass
class ButtonRead:
    kind: str  # one of BUTTONS
    amount: Optional[float] = None
    at: Optional[Point] = None
    label: str = ""

    def action(self) -> Action:
        return Action(self.kind, self.amount if self.kind not in ("fold", "check") else None)


@dataclass
class TableRead:
    source: str  # "claude", "local", or "settled"
    size: Tuple[int, int] = (0, 0)  # picture width, height
    money: Val = field(default_factory=_v)  # "play", "real" or "unclear"
    sb: Val = field(default_factory=_v)
    bb: Val = field(default_factory=_v)
    ante: Val = field(default_factory=_v)
    pot: Val = field(default_factory=_v)
    pot_total: Optional[bool] = None  # the pot shown already holds this round's bets
    board: List[Val] = field(default_factory=list)  # left to right
    board_at: Optional[Point] = None
    mine: List[Val] = field(default_factory=list)  # your cards, left to right
    mine_at: Optional[Point] = None
    seats: List[SeatRead] = field(default_factory=list)  # any order
    dealer_at: Optional[Point] = None
    buttons: List[ButtonRead] = field(default_factory=list)
    buttons_conf: float = 0.0
    your_turn: Val = field(default_factory=_v)
    hand: Optional[str] = None  # the hand number the client shows

    # ------------------------------------------------------------ paths
    ONE_SEAT = ("dealer", "you", "turn")  # each is at one seat: read as which seat, a single value

    def get(self, path: str) -> Val:
        """'pot', 'board.2', 'seats.3.bet', 'seats.1.shows.0', 'buttons' (all of them, as
        (kind, amount) pairs), and 'dealer', 'you', 'turn': the index of the one seat marked so
        (None unless exactly one is)."""
        if path == "buttons":
            return Val(tuple((b.kind, b.amount) for b in self.buttons), self.buttons_conf)
        if path in self.ONE_SEAT:
            marked = [(i, getattr(s, path)) for i, s in enumerate(self.seats) if getattr(s, path).value]
            return Val(marked[0][0], marked[0][1].conf) if len(marked) == 1 else Val()
        obj: Any = self
        for part in path.split("."):
            obj = obj[int(part)] if part.isdigit() else getattr(obj, part)
        return obj

    def put(self, path: str, val: Val) -> None:
        if path == "buttons":
            old = {(b.kind, b.amount): b for b in self.buttons}
            self.buttons = [old.get((k, a)) or ButtonRead(k, a) for k, a in (val.value or ())]
            self.buttons_conf = val.conf
            return
        if path in self.ONE_SEAT:
            for i, seat in enumerate(self.seats):
                setattr(seat, path, Val(i == val.value if val.value is not None else None, val.conf))
            return
        head, _, last = path.rpartition(".")
        obj = self.get(head) if head else self
        if last.isdigit():
            obj[int(last)] = val
        else:
            setattr(obj, last, val)

    def paths(self) -> List[str]:
        """Every value in the read, by path."""
        out = ["money", "sb", "bb", "ante", "pot", "your_turn", "buttons", "dealer", "you", "turn"]
        out += [f"board.{i}" for i in range(len(self.board))]
        out += [f"mine.{i}" for i in range(len(self.mine))]
        for i, s in enumerate(self.seats):
            out += [f"seats.{i}.{k}" for k in ("name", "stack", "bet", "status", "did")]
            out += [f"seats.{i}.shows.{j}" for j in range(len(s.shows))]
        return out

    # ---------------------------------------------------------- geometry
    def center(self) -> Point:
        """The middle of the table: the board, else the middle of the seats, else of the picture."""
        if self.board_at is not None:
            return self.board_at
        pts = [s.at for s in self.seated() if s.at is not None]
        if len(pts) >= 3:
            return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
        return (self.size[0] / 2.0, self.size[1] / 2.0)

    def seated(self) -> List[SeatRead]:
        return [s for s in self.seats if s.status.value != "empty"]

    def you(self) -> Optional[SeatRead]:
        mine = [s for s in self.seated() if s.you.value]
        return max(mine, key=lambda s: s.you.conf) if mine else None

    def clockwise(self) -> List[SeatRead]:
        """The seats with someone in them, yours first, then clockwise (y grows downwards,
        so clockwise on screen is a growing angle)."""
        cx, cy = self.center()
        seats = [s for s in self.seated() if s.at is not None]

        def angle(s: SeatRead) -> float:
            return math.degrees(math.atan2(s.at[1] - cy, s.at[0] - cx)) % 360.0

        hero = self.you()
        if hero is None or hero.at is None:
            # nobody marked as you: the seat nearest the bottom middle, as clients put yours there
            W, H = self.size
            hero = min(seats, key=lambda s: abs(s.at[0] - W / 2) + 0.5 * (H - s.at[1])) if seats else None
        if hero is None:
            return seats
        ref = angle(hero)
        return sorted(seats, key=lambda s: (angle(s) - ref) % 360.0)


def dist(a: Optional[Point], b: Optional[Point]) -> float:
    if a is None or b is None:
        return float("inf")
    return math.hypot(a[0] - b[0], a[1] - b[1])


# ------------------------------------------------------------------ from the local reader
def from_local(result) -> TableRead:
    """The local reader's RecognitionResult as a TableRead, with its own confidences."""
    lay, st = result.layout, result.state
    H, W = result.image_size
    read = TableRead("local", (int(W), int(H)))
    read.pot = Val(st.pot.value, st.pot.confidence)
    read.pot_total = bool(st.pot_includes_bets)
    if st.blinds.known:
        read.sb = Val(float(st.blinds.value[0]), st.blinds.confidence)
        read.bb = Val(float(st.blinds.value[1]), st.blinds.confidence)
    # a card it isn't sure of keeps its best guess, with its low confidence: a second opinion
    # on a card is worth having however unsure (relations.settle)
    read.board = [Val(f.value if f.known else f.guess, f.confidence) for f in st.board]
    read.mine = [Val(f.value if f.known else f.guess, f.confidence) for f in st.hero_cards
                 if f.known or f.guess is not None]
    if lay.board:
        read.board_at = (sum(r.center[0] for r in lay.board) / len(lay.board),
                         sum(r.center[1] for r in lay.board) / len(lay.board))
    elif lay.center != (0.0, 0.0):
        read.board_at = tuple(lay.center)
    if lay.hero_cards:
        read.mine_at = (sum(r.center[0] for r in lay.hero_cards) / len(lay.hero_cards),
                        sum(r.center[1] for r in lay.hero_cards) / len(lay.hero_cards))
    players = [p for p in st.players if p.seat >= 0]
    for i, s in enumerate(lay.seats):
        p = players[i] if i < len(players) else None
        seat = SeatRead(at=s.center)
        if s.bet_box is not None:
            seat.bet_at = (s.bet_box.x + s.bet_box.w / 2.0, s.bet_box.y + s.bet_box.h / 2.0)
        seat.name = Val(s.name or None, 0.8 if s.name else 0.0)
        seat.you = Val(bool(s.is_hero), 0.9)
        seat.dealer = Val(lay.button_seat == i, lay.button_conf if lay.button_seat is not None else 0.5)
        seat.turn = Val(lay.acting_seat == i, lay.acting_conf if lay.acting_seat is not None else 0.5)
        if p is not None:
            seat.stack = Val(p.stack.value, p.stack.confidence)
            seat.bet = Val(p.bet.value, p.bet.confidence)
            if p.last_action.known:
                seat.did = Val(p.last_action.value.kind, p.last_action.confidence)
            status = None
            if s.status == "all-in":
                status = "allin"
            elif s.status == "sitting out":
                status = "out"
            elif p.in_hand.known:
                status = "in" if p.in_hand.value else "folded"
            seat.status = Val(status, p.in_hand.confidence if status else 0.0)
        read.seats.append(seat)
    if lay.button_box is not None:
        x, y, w, h = lay.button_box
        read.dealer_at = (x + w / 2.0, y + h / 2.0)
    boxes = list(lay.action_boxes)
    for k, a in enumerate(lay.actions):
        b = boxes[k] if k < len(boxes) else None
        read.buttons.append(ButtonRead(a.kind, a.amount, (b.x + b.w / 2.0, b.y + b.h / 2.0) if b else None,
                                       b.text if b else ""))
    read.buttons_conf = lay.actions_conf
    read.your_turn = Val(st.hero_to_act.value, st.hero_to_act.confidence)
    read.hand = lay.hand_id
    return read


# ------------------------------------------------------------------ to the advice's state
def _field(v: Val, threshold: float) -> Field:
    return Field.auto(v.value, v.conf, threshold) if v.value is not None else Field(None, v.conf, "auto")


def to_state(read: TableRead, threshold: float = 0.70) -> GameState:
    """The GameState the tracker and the advice read: seat 0 is yours, then clockwise."""
    T = threshold
    st = GameState()
    mine = list(read.mine[:2])
    st.hero_cards = [_field(c, T) for c in mine] + [Field() for _ in range(2 - len(mine))]
    st.board = [_field(c, T) for c in read.board[:5]]
    n = len(st.board)
    street = {0: "preflop", 3: "flop", 4: "turn", 5: "river"}.get(n)
    board_conf = min([c.conf for c in read.board] or [0.9])
    st.street = Field.auto(street, board_conf, T) if street else Field(None, 0.3, "auto")
    st.pot = _field(read.pot, T)
    st.pot_includes_bets = bool(read.pot_total)
    if read.sb.known and read.bb.known:
        st.blinds = Field.auto((float(read.sb.value), float(read.bb.value)), min(read.sb.conf, read.bb.conf), T)

    seats = read.clockwise()
    dealt = [i for i, s in enumerate(seats) if s.status.value not in ("out",)]
    dealer = [i for i, s in enumerate(seats) if s.dealer.value]
    positions = {}
    pos_conf = 0.0
    if len(dealer) == 1 and dealer[0] in dealt and len(dealt) >= 2:
        positions = assign_positions(dealt, dealer[0])
        pos_conf = seats[dealer[0]].dealer.conf * 0.95
    players: List[Player] = []
    hero_found = False
    for i, s in enumerate(seats):
        is_hero = i == 0 and bool(s.you.value)
        hero_found |= is_hero
        p = Player(seat=i, is_hero=is_hero, name=str(s.name.value or ""), anchor=s.at)
        p.stack = _field(s.stack, T)
        p.bet = _field(s.bet, T)
        status = s.status.value
        if status in ("in", "allin"):
            p.in_hand = Field.auto(True, s.status.conf, T)
        elif status in ("folded", "out"):
            p.in_hand = Field.auto(False, s.status.conf, T)
        if s.did.known and s.did.value in DID:
            amount = float(s.bet.value) if s.did.value in ("bet", "call", "raise", "all-in") and s.bet.known else None
            p.last_action = Field.auto(Action(s.did.value, amount), s.did.conf, T)
        if i in positions:
            p.position = Field.auto(positions[i], pos_conf, T)
        players.append(p)
    if not hero_found:
        hero = Player(seat=-1, is_hero=True)
        if any(c.known for c in mine):
            hero.in_hand = Field.auto(True, 0.9, T)
        players.insert(0, hero)
    st.players = players

    if read.your_turn.known:
        st.hero_to_act = Field.auto(bool(read.your_turn.value), read.your_turn.conf, T)
        if read.your_turn.value:
            conf = min(read.your_turn.conf, read.buttons_conf) if read.buttons else read.your_turn.conf * 0.5
            st.available_actions = Field.auto([b.action() for b in read.buttons], conf, T)
        else:
            st.available_actions = Field.auto([], read.your_turn.conf, T)
    st.to_call = _to_call(st, read, T)
    return st


def _to_call(st: GameState, read: TableRead, T: float) -> Field:
    kinds = {b.kind: b for b in read.buttons}
    if read.buttons and read.your_turn.value:
        if "check" in kinds:
            return Field.auto(0.0, read.buttons_conf, T)
        if "call" in kinds and kinds["call"].amount is not None:
            return Field.auto(float(kinds["call"].amount), read.buttons_conf, T)
        if "all-in" in kinds and kinds["all-in"].amount is not None and "call" not in kinds:
            return Field.auto(float(kinds["all-in"].amount), read.buttons_conf * 0.85, T)
    hero = st.hero
    opp = [p.bet for p in st.opponents]
    if hero is None or not opp or not hero.bet.known or any(not b.known for b in opp):
        return Field()
    conf = min([hero.bet.confidence] + [b.confidence for b in opp]) * 0.95
    value = max(0.0, max(float(b.value) for b in opp) - float(hero.bet.value))
    if hero.stack.known:
        value = min(value, float(hero.stack.value))
    return Field.auto(value, conf, T)
