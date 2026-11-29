"""What has to hold between the things on a poker table, and settling two reads with it.

Each rule looks at a TableRead (table_model.py) and names what is wrong and which values could
be the cause ("blame", as paths: "pot", "seats.2.bet", "buttons"). The rules are of three kinds:

- counts: one dealer button, one seat that is yours, at most one seat whose turn it is, 0, 3,
  4 or 5 cards in the middle, none or two cards of yours, each card at most once;
- money: the call button asks for the biggest bet less yours, a check button means nobody bet
  more than you, a raise goes above the bet, all in is no more than you have, the big blind
  is one to three small blinds, before the flop the blinds have put their chips in, after it
  the pot holds at least two big blinds, nothing is negative, a seat with nothing left is
  all in;
- places, what is where relative to what: a bet lies between its seat and the middle of the
  table and nearer its own seat than any other, the cards in the middle lie inside the ring
  of seats, the dealer button lies next to the dealer's seat, your cards lie at your seat,
  no two seats have the same name.

settle(claude, local) puts the two readers' reads together: where they agree the value is
near certain; where only one read it, that one counts; where they disagree and a rule fails,
the other reader's value is tried and kept if it makes the rule hold. What still breaks a rule
afterwards loses confidence, so it is UNKNOWN to the advice rather than wrong.
"""
from __future__ import annotations

import copy
import math
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Sequence

from app.state.model import CARD_RE

from .table_model import Point, TableRead, Val, dist

TOL = 0.011  # amounts within 1.1% (or a hundredth) are the same


def same_amount(a: float, b: float) -> bool:
    return abs(float(a) - float(b)) <= max(0.01, TOL * max(abs(float(a)), abs(float(b))))


@dataclass
class Problem:
    rule: str
    text: str
    blame: List[str] = field(default_factory=list)


Rule = Callable[[TableRead], List[Problem]]
RULES: List[Rule] = []


def rule(fn: Rule) -> Rule:
    RULES.append(fn)
    return fn


def check(read: TableRead, rules: Sequence[Rule] = ()) -> List[Problem]:
    out: List[Problem] = []
    for r in rules or RULES:
        out.extend(r(read))
    return out


# -------------------------------------------------------------------- helpers
def _seats(read: TableRead):
    """(index into read.seats, seat) for the seats with someone in them."""
    return [(i, s) for i, s in enumerate(read.seats) if s.status.value != "empty"]


def _num(v: Val) -> Optional[float]:
    return float(v.value) if v.known else None


def _your(read: TableRead):
    mine = [(i, s) for i, s in _seats(read) if s.you.value]
    return mine[0] if len(mine) == 1 else (None, None)


def _bets(read: TableRead):
    return [(i, s, float(s.bet.value)) for i, s in _seats(read) if s.bet.known]


def _cards_dealt(read: TableRead) -> bool:
    return any(c.known for c in read.mine) or bool(read.board) or \
        sum(1 for _, s in _seats(read) if s.status.value in ("in", "allin")) >= 2


# ---------------------------------------------------------------------- counts
@rule
def cards_are_cards(read: TableRead) -> List[Problem]:
    out = []
    for path in [f"board.{i}" for i in range(len(read.board))] + [f"mine.{i}" for i in range(len(read.mine))] + \
            [f"seats.{i}.shows.{j}" for i, s in enumerate(read.seats) for j in range(len(s.shows))]:
        v = read.get(path)
        if v.known and not CARD_RE.match(str(v.value)):
            out.append(Problem("cards_are_cards", f"{v.value!r} is not a card", [path]))
    return out


@rule
def each_card_once(read: TableRead) -> List[Problem]:
    where: Dict[str, List[str]] = {}
    paths = [f"board.{i}" for i in range(len(read.board))] + [f"mine.{i}" for i in range(len(read.mine))] + \
        [f"seats.{i}.shows.{j}" for i, s in enumerate(read.seats) for j in range(len(s.shows))]
    for path in paths:
        v = read.get(path)
        if v.known:
            where.setdefault(str(v.value), []).append(path)
    return [Problem("each_card_once", f"{card} is read twice", ps) for card, ps in where.items() if len(ps) > 1]


@rule
def board_count(read: TableRead) -> List[Problem]:
    if len(read.board) in (0, 3, 4, 5):
        return []
    return [Problem("board_count", f"{len(read.board)} cards in the middle (0, 3, 4 or 5 can be there)",
                    [f"board.{i}" for i in range(len(read.board))])]


@rule
def two_cards_or_none(read: TableRead) -> List[Problem]:
    if len(read.mine) in (0, 2):
        return []
    return [Problem("two_cards_or_none", f"{len(read.mine)} cards of yours", [f"mine.{i}" for i in range(len(read.mine))])]


@rule
def one_you(read: TableRead) -> List[Problem]:
    mine = [i for i, s in _seats(read) if s.you.value]
    if len(mine) <= 1:
        return []
    return [Problem("one_you", f"{len(mine)} seats marked as yours", ["you"])]


@rule
def one_dealer(read: TableRead) -> List[Problem]:
    dealers = [i for i, s in _seats(read) if s.dealer.value]
    if len(dealers) > 1:
        return [Problem("one_dealer", f"{len(dealers)} dealer buttons", ["dealer"])]
    if not dealers and _cards_dealt(read) and read.dealer_at is not None:
        return [Problem("one_dealer", "a dealer button but no seat for it", [])]
    return []


@rule
def one_turn(read: TableRead) -> List[Problem]:
    turns = [i for i, s in _seats(read) if s.turn.value]
    out = []
    if len(turns) > 1:
        out.append(Problem("one_turn", f"{len(turns)} seats to act at once", ["turn"]))
    i, me = _your(read)
    if read.your_turn.value is True and len(turns) == 1 and me is not None and turns[0] != i:
        out.append(Problem("one_turn", "your turn, and another seat's turn too", ["your_turn", "turn"]))
    return out


@rule
def seat_count(read: TableRead) -> List[Problem]:
    n = len(_seats(read))
    if n and not 2 <= n <= 10:
        return [Problem("seat_count", f"{n} players at the table", [])]
    return []


# ----------------------------------------------------------------------- money
@rule
def nothing_negative(read: TableRead) -> List[Problem]:
    out = []
    for path in ["sb", "bb", "ante", "pot"] + [f"seats.{i}.{k}" for i, _ in _seats(read) for k in ("stack", "bet")]:
        v = read.get(path)
        if v.known and float(v.value) < 0:
            out.append(Problem("nothing_negative", f"{path} is negative", [path]))
    return out


@rule
def buttons_on_your_turn(read: TableRead) -> List[Problem]:
    if read.buttons and read.your_turn.value is False:
        return [Problem("buttons_on_your_turn", "buttons to press but not your turn", ["buttons", "your_turn"])]
    return []


@rule
def check_or_call(read: TableRead) -> List[Problem]:
    kinds = {b.kind for b in read.buttons}
    out = []
    if "check" in kinds and "call" in kinds:
        out.append(Problem("check_or_call", "both a check and a call button", ["buttons"]))
    if "bet" in kinds and ("call" in kinds or "raise" in kinds):
        out.append(Problem("check_or_call", "a bet button next to a call or raise", ["buttons"]))
    return out


def _to_match(read: TableRead):
    """(the biggest bet of the others, its seat index, your bet, your stack, your index), or None."""
    i, me = _your(read)
    if me is None or not me.bet.known:
        return None
    others = [(j, s, b) for j, s, b in _bets(read) if j != i]
    if not others or any(not s.bet.known for j, s in _seats(read) if j != i and s.status.value in ("in", "allin")):
        return None
    j, _, top = max(others, key=lambda t: t[2])
    return top, j, float(me.bet.value), _num(me.stack), i


@rule
def call_is_the_difference(read: TableRead) -> List[Problem]:
    m = _to_match(read)
    calls = [b for b in read.buttons if b.kind == "call" and b.amount is not None]
    if m is None or not calls:
        return []
    top, j, mine, stack, i = m
    owed = max(0.0, top - mine)
    if stack is not None:
        owed = min(owed, stack)
    got = float(calls[0].amount)
    # some clients print the total you'd have in ("Call 60" when you have 20 in and owe 40)
    if same_amount(got, owed) or (stack is not None and same_amount(got, min(top, mine + stack))):
        return []
    return [Problem("call_is_the_difference", f"call {got:g}, but the bet is {top:g} and yours {mine:g}",
                    ["buttons", f"seats.{j}.bet", f"seats.{i}.bet"])]


@rule
def check_means_nothing_to_call(read: TableRead) -> List[Problem]:
    m = _to_match(read)
    if m is None or not any(b.kind == "check" for b in read.buttons):
        return []
    top, j, mine, _, i = m
    if top <= mine + 1e-9 or same_amount(top, mine):
        return []
    return [Problem("check_means_nothing_to_call", f"a check button, but a bet of {top:g} against your {mine:g}",
                    ["buttons", f"seats.{j}.bet", f"seats.{i}.bet"])]


@rule
def raise_goes_above(read: TableRead) -> List[Problem]:
    m = _to_match(read)
    if m is None:
        return []
    top, j, mine, stack, i = m
    out = []
    for b in read.buttons:
        if b.kind != "raise" or b.amount is None:
            continue
        to = float(b.amount)
        everything = stack is not None and same_amount(to, stack + mine)
        if (to <= top or same_amount(to, top)) and not everything:
            out.append(Problem("raise_goes_above", f"raise to {to:g}, no more than the bet {top:g}",
                               ["buttons", f"seats.{j}.bet"]))
    return out


@rule
def all_in_is_what_you_have(read: TableRead) -> List[Problem]:
    i, me = _your(read)
    if me is None or not me.stack.known:
        return []
    have = float(me.stack.value) + (float(me.bet.value) if me.bet.known else 0.0)
    out = []
    for b in read.buttons:
        if b.amount is not None and b.kind in ("call", "bet", "raise", "all-in"):
            if float(b.amount) > have and not same_amount(b.amount, have):
                out.append(Problem("all_in_is_what_you_have", f"{b.kind} {b.amount:g} is more than your {have:g}",
                                   ["buttons", f"seats.{i}.stack"]))
    return out


@rule
def blinds_shape(read: TableRead) -> List[Problem]:
    sb, bb, ante = _num(read.sb), _num(read.bb), _num(read.ante)
    out = []
    if sb is not None and bb is not None and sb > 0 and not (sb <= bb <= 3.01 * sb):
        out.append(Problem("blinds_shape", f"blinds {sb:g}/{bb:g}", ["sb", "bb"]))
    if ante is not None and bb is not None and ante > bb:
        out.append(Problem("blinds_shape", f"an ante of {ante:g} above the big blind {bb:g}", ["ante", "bb"]))
    return out


@rule
def blinds_put_in(read: TableRead) -> List[Problem]:
    """Before the flop the big blind has at least the big blind in front, unless all in."""
    bb = _num(read.bb)
    if read.board or bb is None:
        return []
    seats = [s for s in read.clockwise() if s.status.value not in ("out",)]
    dealer = [k for k, s in enumerate(seats) if s.dealer.value]
    if len(dealer) != 1 or len(seats) < 2:
        return []
    k = dealer[0]
    big = seats[(k + 1) % len(seats)] if len(seats) == 2 else seats[(k + 2) % len(seats)]
    if not big.bet.known or big.status.value in ("allin", "folded"):
        return []
    if float(big.bet.value) >= bb or same_amount(float(big.bet.value), bb):
        return []
    j = read.seats.index(big)
    return [Problem("blinds_put_in", f"the big blind's seat has {float(big.bet.value):g} in, the big blind is {bb:g}",
                    [f"seats.{j}.bet", "bb", "dealer"])]


@rule
def pot_after_the_flop(read: TableRead) -> List[Problem]:
    bb, pot = _num(read.bb), _num(read.pot)
    if not read.board or bb is None or pot is None:
        return []
    total = pot if read.pot_total else pot + sum(b for _, _, b in _bets(read))
    if total + 1e-9 >= 2 * bb or same_amount(total, 2 * bb):
        return []
    return [Problem("pot_after_the_flop", f"a pot of {pot:g} after the flop with a big blind of {bb:g}", ["pot", "bb"])]


@rule
def nothing_left_is_all_in(read: TableRead) -> List[Problem]:
    out = []
    for i, s in _seats(read):
        if s.stack.known and float(s.stack.value) == 0 and s.status.value == "in" and s.bet.known \
                and float(s.bet.value) > 0:
            out.append(Problem("nothing_left_is_all_in", f"seat {i} has nothing left but isn't all in",
                               [f"seats.{i}.stack", f"seats.{i}.status"]))
    return out


# ---------------------------------------------------------------------- places
def _angle(a: Point, b: Point) -> float:
    return math.atan2(b[1] - a[1], b[0] - a[0])


def _seat_gap(read: TableRead) -> float:
    pts = [s.at for _, s in _seats(read) if s.at is not None]
    gaps = [min(dist(p, q) for q in pts if q is not p) for p in pts] if len(pts) >= 2 else []
    return min(gaps) if gaps else float(max(read.size) or 1)


@rule
def bet_toward_the_middle(read: TableRead) -> List[Problem]:
    c = read.center()
    out = []
    for i, s in _seats(read):
        if s.bet_at is None or s.at is None or not s.bet.known or float(s.bet.value) <= 0:
            continue
        d_seat, d_bet = dist(s.at, c), dist(s.bet_at, c)
        turn = abs((_angle(s.at, s.bet_at) - _angle(s.at, c) + math.pi) % (2 * math.pi) - math.pi)
        if d_bet >= d_seat or (dist(s.at, s.bet_at) > 0.25 * d_seat and turn > math.radians(75)):
            out.append(Problem("bet_toward_the_middle", f"seat {i}'s bet isn't between it and the middle",
                               [f"seats.{i}.bet"]))
    return out


@rule
def bet_by_its_seat(read: TableRead) -> List[Problem]:
    out = []
    for i, s in _seats(read):
        if s.bet_at is None or s.at is None or not s.bet.known or float(s.bet.value) <= 0:
            continue
        own = dist(s.bet_at, s.at)
        nearer = [j for j, o in _seats(read) if j != i and o.at is not None and dist(s.bet_at, o.at) < 0.6 * own]
        if nearer:
            out.append(Problem("bet_by_its_seat", f"seat {i}'s bet lies by seat {nearer[0]}", [f"seats.{i}.bet"]))
    return out


@rule
def board_inside_the_seats(read: TableRead) -> List[Problem]:
    pts = [s.at for _, s in _seats(read) if s.at is not None]
    if not read.board or read.board_at is None or len(pts) < 3:
        return []
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    x, y = read.board_at
    if x0 <= x <= x1 and y0 <= y <= y1:
        return []
    return [Problem("board_inside_the_seats", "the cards in the middle lie outside the ring of seats",
                    [f"board.{i}" for i in range(len(read.board))])]


@rule
def dealer_by_its_seat(read: TableRead) -> List[Problem]:
    if read.dealer_at is None:
        return []
    seats = [(i, s) for i, s in _seats(read) if s.at is not None]
    dealers = [i for i, s in seats if s.dealer.value]
    if len(dealers) != 1 or len(seats) < 2:
        return []
    near = min(seats, key=lambda t: dist(t[1].at, read.dealer_at))[0]
    own = dist(read.seats[dealers[0]].at, read.dealer_at)
    if near == dealers[0] or own <= 1.25 * dist(read.seats[near].at, read.dealer_at):
        return []
    return [Problem("dealer_by_its_seat", f"the dealer button lies by seat {near}, not seat {dealers[0]}",
                    ["dealer"])]


@rule
def your_cards_at_your_seat(read: TableRead) -> List[Problem]:
    i, me = _your(read)
    if me is None or me.at is None or read.mine_at is None or not any(c.known for c in read.mine):
        return []
    others = [(j, s) for j, s in _seats(read) if j != i and s.at is not None]
    if not others:
        return []
    j, near = min(others, key=lambda t: dist(t[1].at, read.mine_at))
    if dist(me.at, read.mine_at) <= 1.25 * dist(near.at, read.mine_at):
        return []
    return [Problem("your_cards_at_your_seat", f"your cards lie by seat {j}, not yours",
                    [f"mine.{k}" for k in range(len(read.mine))] + ["you"])]


@rule
def names_differ(read: TableRead) -> List[Problem]:
    seen: Dict[str, List[int]] = {}
    for i, s in _seats(read):
        if s.name.known and str(s.name.value).strip():
            seen.setdefault(str(s.name.value).strip().lower(), []).append(i)
    return [Problem("names_differ", f"two seats named {name!r}", [f"seats.{i}.name" for i in ids])
            for name, ids in seen.items() if len(ids) > 1]


# -------------------------------------------------------------- two reads, settled
@dataclass
class Settled:
    read: TableRead
    problems: List[Problem]  # what still breaks a rule
    agreed: List[str]  # values both readers read the same
    disagreed: Dict[str, Val]  # values they read differently, nothing settled: the other reader's
    taken: List[str]  # values taken from the other reader, as they made a rule hold
    filled: List[str]  # values only the other reader read

    @property
    def real_money(self) -> bool:
        return self.read.money.value == "real"


def same(a, b) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):
        return bool(a) == bool(b)
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return same_amount(a, b)
    if isinstance(a, tuple) and isinstance(b, tuple):
        return len(a) == len(b) and all(x[0] == y[0] and (x[1] is None or y[1] is None or same_amount(x[1], y[1]))
                                        for x, y in zip(a, b))
    if isinstance(a, str) and isinstance(b, str):
        return a.strip().lower() == b.strip().lower()
    return a == b


def match_seats(a: TableRead, b: TableRead) -> Dict[int, int]:
    """Seat index in a -> seat index in b: the same name, else the nearest nameplate within
    half the gap between two seats."""
    pairs: Dict[int, int] = {}
    left = {j for j, _ in _seats(b)}
    for i, s in _seats(a):
        if s.name.known:
            hit = [j for j in left if b.seats[j].name.known and same(str(s.name.value), str(b.seats[j].name.value))]
            if len(hit) == 1:
                pairs[i] = hit[0]
                left.discard(hit[0])
    reach = 0.5 * min(_seat_gap(a), _seat_gap(b))
    cands = sorted((dist(s.at, b.seats[j].at), i, j) for i, s in _seats(a) if i not in pairs for j in left)
    for d, i, j in cands:
        if d <= reach and i not in pairs and j in left:
            pairs[i] = j
            left.discard(j)
    return pairs


def _counterpart(path: str, pairs: Dict[int, int], other: TableRead) -> Optional[Val]:
    if path in TableRead.ONE_SEAT:  # the other read's seat, as a seat of this read
        o = other.get(path)
        back = {j: i for i, j in pairs.items()}
        return Val(back[o.value], o.conf) if o.known and o.value in back else None
    parts = path.split(".")
    if parts[0] == "seats":
        j = pairs.get(int(parts[1]))
        if j is None:
            return None
        parts[1] = str(j)
    try:
        return other.get(".".join(parts))
    except (IndexError, AttributeError):
        return None


SURE = 0.98  # both readers read it the same
TAKEN = 0.85  # the other reader's value, which made a rule hold
ALONE = 0.95  # a reader this sure (exact card shapes, say) wins a disagreement with one that isn't
SPLIT = 0.80  # the readers disagree, nothing says which is right, and tie="main": the main one's
BLAMED = 0.5  # what a rule still blames, or a disagreement nothing settles: UNKNOWN


def settle(main: TableRead, other: Optional[TableRead] = None, rules: Sequence[Rule] = (),
           tie: str = "unknown") -> Settled:
    """Put two reads of the same picture together, `main` first (Claude's), then check them.

    Where they disagree and no rule says which is right, the surer reader wins if only one is
    sure (ALONE); otherwise the value is UNKNOWN (tie="unknown", the default: a value nobody
    can vouch for is no use to the advice), or the main reader's, less sure (tie="main")."""
    read = copy.deepcopy(main)
    read.source = "settled"
    agreed: List[str] = []
    differ: Dict[str, Val] = {}
    filled: List[str] = []
    if other is not None:
        pairs = match_seats(read, other)
        if read.board_at is None:
            read.board_at = other.board_at
        if read.mine_at is None:
            read.mine_at = other.mine_at
        if read.dealer_at is None:
            read.dealer_at = other.dealer_at
        for i, j in pairs.items():
            s, o = read.seats[i], other.seats[j]
            s.at = s.at or o.at
            s.bet_at = s.bet_at or o.bet_at
        for path in read.paths():
            o = _counterpart(path, pairs, other)
            v = read.get(path)
            card = path.startswith(("board.", "mine.")) or ".shows." in path
            # a card the other reader only guessed still counts: the same card read twice is
            # near certain, two different cards are a question for you, never a guess
            if o is None or not o.known or (o.conf < 0.6 and not card) or path == "money":
                continue
            if path == "buttons" and not o.value:
                continue
            if not v.known:
                read.put(path, Val(o.value, round(o.conf * 0.9, 3)))
                filled.append(path)
            elif same(v.value, o.value):
                read.put(path, Val(v.value, max(v.conf, SURE)))
                agreed.append(path)
            else:
                differ[path] = o
    taken: List[str] = []
    problems = check(read, rules)
    for _ in range(8):  # each round takes one value from the other reader, while that helps
        best = None
        for p in problems:
            for path in p.blame:
                if path not in differ:
                    continue
                trial = copy.deepcopy(read)
                trial.put(path, Val(differ[path].value, TAKEN))
                left = check(trial, rules)
                if len(left) < len(problems) and (best is None or len(left) < len(best[2])):
                    best = (path, trial, left)
        if best is None:
            break
        path, read, problems = best
        taken.append(path)
        del differ[path]
    for path, o in list(differ.items()):
        v = read.get(path)
        if o.conf >= ALONE > v.conf:
            read.put(path, Val(o.value, round(o.conf * 0.95, 3)))
            taken.append(path)
            del differ[path]
        elif v.conf >= ALONE > o.conf or tie == "main":
            read.put(path, Val(v.value, min(v.conf, SPLIT)))
        else:
            read.put(path, Val(v.value, min(v.conf, BLAMED)))
    for p in problems:
        suspects = [b for b in p.blame if b not in agreed] or p.blame
        for path in suspects:
            v = read.get(path)
            if v.known:
                read.put(path, Val(v.value, min(v.conf, BLAMED)))
    return Settled(read, problems, agreed, differ, taken, filled)
