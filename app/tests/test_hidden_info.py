"""Hidden information and legal actions through the Python agent paths (roadmap of 2 Dec 2026,
S0-min item 1, S0.5). The Rust paths (the arena's seats, the gate's, search and `search serve`,
with lab blueprints) are in engine/crates/search/tests/hidden_info.rs.

Checked here, each against the opponents' hole cards replaced by other cards (none of theirs,
none of the agent's, none on the board):
- pokerscribe_engine.Strategy asked at a State that holds every card (the simulator's app seat
  asks it so): the same chances, bit for bit, and with other board cards still to come;
- the simulator's app seat (tools/simulate.py, the path of tools/compare.py and G4's held-out
  tables) with B0 and with a Rust strategy: at every decision of real hands, the same
  instruction when the opponents hold other cards;
- B0 in the arena (tools/b0_arena.py, G4's B0 matches) and the py crate's Rust seats in
  run_match: what a seat is shown never has another seat's cards before a showdown or a board
  card not yet dealt, and no action is illegal.
"""
import copy
import os
import random
import sys

import pytest

pe = pytest.importorskip("pokerscribe_engine", reason="the Rust engine module isn't built (engine/crates/py/README.md)")

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools")

RANKS, SUITS = "23456789TJQKA", "cdhs"
DECK = [r + s for r in RANKS for s in SUITS]


@pytest.fixture(scope="module")
def tools():
    sys.path.insert(0, TOOLS)
    try:
        import b0_arena
        import compare
        import simulate
    finally:
        sys.path.remove(TOOLS)
    return simulate, compare, b0_arena


def _other_holes(holes, me, board, rng):
    """`holes` with every seat but `me` given other cards: none of the originals, none of
    `me`'s, none on `board`."""
    used = {c for pair in holes for c in pair} | set(board)
    spare = [c for c in DECK if c not in used]
    rng.shuffle(spare)
    out = []
    for i, pair in enumerate(holes):
        out.append(tuple(pair) if i == me else (spare.pop(), spare.pop()))
    return out


# ------------------------------------------------------------------ Strategy at a full State
def _strategy_worlds(name, players, hands, seed):
    """Plays `hands` hands with Strategy(name) in seat h % players and card-blind opponents
    (a draw from the hand's seed); at each of its decisions asks it in three states with the
    same betting: as dealt, with the opponents' cards replaced, and with the board cards still
    to come replaced. Returns the decisions compared."""
    strategy = pe.Strategy(name)
    decisions = 0
    stack, sb, bb = 10_000, 50, 100
    for h in range(hands):
        rng = random.Random(f"{seed}/{h}")
        me, button = h % players, (h // players) % players
        deck = DECK[:]
        rng.shuffle(deck)
        holes = [tuple(deck[2 * i:2 * i + 2]) for i in range(players)]
        board = deck[2 * players:2 * players + 5]
        swapped = _other_holes(holes, me, board, rng)
        rest = [c for c in DECK if c not in {x for p in swapped + holes for x in p} | set(board)]
        rng.shuffle(rest)

        def state(hole, cards):
            return pe.new_hand([stack] * players, sb, bb, button=button, hole=["".join(p) for p in hole],
                               board="".join(cards))

        worlds = [state(holes, board), state(swapped, board)]
        # the board still to come replaced, from the flop, the turn and the river on
        futures = [(k, state(holes, board[:k] + rest[:5 - k])) for k in (0, 3, 4)]
        step = 0
        while not worlds[0].is_terminal:
            cur = worlds[0].current_player
            legal = worlds[0].legal_actions()
            if cur == me:
                probs = strategy.probabilities(worlds[0])
                assert strategy.probabilities(worlds[1]) == probs, f"{name}: the opponents' cards changed its chances"
                for k, w in futures:
                    if len(worlds[0].board) <= k and not w.is_terminal:
                        assert strategy.probabilities(w) == probs, f"{name}: a card not yet dealt changed its chances"
                for move, p in probs:
                    if p > 0:
                        assert (legal.allows(move) if isinstance(move, str) else legal.allows("raise", move[1])), move
                decisions += 1
                u = random.Random(f"{seed}/{h}/{step}").random() * sum(p for _, p in probs)
                for move, p in probs:
                    u -= p
                    if u < 0:
                        break
            else:
                r = random.Random(f"{seed}/{h}/{step}/blind").random()
                if legal.can_raise and r < 0.3:
                    move = ("raise", legal.min_raise_to + int(r * 10 * (legal.max_raise_to - legal.min_raise_to)) // 3)
                elif legal.fold and r > 0.85:
                    move = "fold"
                else:
                    move = "check" if legal.check else "call"
            step += 1
            for w in worlds + [w for _, w in futures]:
                if not w.is_terminal:
                    if isinstance(move, str):
                        w.apply(move)
                    else:
                        w.apply("raise", min(max(move[1], w.legal_actions().min_raise_to), w.legal_actions().max_raise_to))
    return decisions


@pytest.mark.parametrize("name", ["lbr-fold", "lbr-call", "lbr-jam", "lbr-call-or-raise", "lbr-random"])
def test_a_strategy_asked_at_a_full_state_sees_only_its_own_cards(name):
    for players in (2, 6):
        assert _strategy_worlds(name, players, 40, 5) > 20


# ------------------------------------------------------------------ the simulator's app seat
def _app_seat_check(sim, compare, monkeypatch, variant, tables, hands, seed):
    """Real hands at `tables` with `variant` in the app's seat. At each of its decisions the
    instruction is asked again with the opponents' cards replaced: it must be the same."""
    real = sim.app_decide
    seen = {"decisions": 0}

    def check(h, me, budget_ms, stats):
        rng = random.Random(f"{h.rng_key}/{len(h.spots)}")
        other = copy.deepcopy(h)
        holes = _other_holes([s.cards for s in h.seats], me, h.board, rng)
        for s, cards in zip(other.seats, holes):
            s.cards = cards
        sim.clear_advice_cache()
        a = sim.decision(copy.deepcopy(h), me, variant)
        b = sim.decision(other, me, variant)
        assert a == b, f"the opponents' cards changed the instruction: {a} became {b}"
        seen["decisions"] += 1
        return real(h, me, budget_ms, stats)

    monkeypatch.setattr(sim, "app_decide", check)
    for table in tables:
        for k in range(hands):
            d, r = divmod(k, 6)
            styles, names = sim.seating(table, seed, d, 6)
            stats = compare.new_stats(variant, None)
            sim.play_hand(styles, d % 6, seed * 100003 + d, 0, 100.0, stats, "even", names, None, k + 1, rotate=r,
                          keyed=True)
    return seen["decisions"]


def test_b0_in_the_app_seat_sees_only_its_own_cards(tools, monkeypatch):
    sim, compare, _ = tools
    assert _app_seat_check(sim, compare, monkeypatch, None, ["heldout", "mixed"], 30, 41) > 60


@pytest.mark.parametrize("name", ["lbr-call-or-raise", "lbr-random"])
def test_a_rust_strategy_in_the_app_seat_sees_only_its_own_cards(tools, monkeypatch, name):
    sim, compare, _ = tools
    assert _app_seat_check(sim, compare, monkeypatch, {"agent": name}, ["heldout", "switchers"], 60, 42) > 100


# ------------------------------------------------------------------ what a seat is shown in the arena
def _check_view(view):
    """A seat's view shows its own cards, the board dealt so far and, at a showdown, the cards
    turned up: nothing else."""
    n = view.num_players
    assert len(view.hole) == 2
    assert len(view.board) == {"preflop": 0, "flop": 3, "turn": 4, "river": 5}[view.street]
    for j in range(n):
        if j != view.seat and not view.is_over:
            assert view.shown(j) is None, f"seat {view.seat} is shown seat {j}'s cards"
    assert not any(hasattr(view, a) for a in ("hole_cards", "deal", "state", "deck")), dir(view)


class Spy:
    """A card-blind seat that checks every view it is shown."""

    def __init__(self, name="spy"):
        self.name = name
        self.views = 0

    def begin_hand(self, view):
        _check_view(view)

    def act(self, view):
        _check_view(view)
        self.views += 1
        legal = view.legal_actions()
        r = random.Random(view.seed * 31 + len(view.history())).random()
        if legal.can_raise and r < 0.3:
            return ("raise", legal.min_raise_to)
        if legal.fold and r > 0.85:
            return "fold"
        return "check" if legal.check else "call"


def test_b0_in_the_arena_is_shown_only_its_own_cards_and_plays_legally(tools):
    _, _, b0_arena = tools

    class CheckedB0(b0_arena.B0Player):
        def act(self, view):
            _check_view(view)
            return super().act(view)

    b0 = CheckedB0()
    for players, deals in ((2, 30), (6, 8)):
        report = pe.run_match([b0, "random"], deals, 43, players=players, stack=10_000, aivat=False)
        assert all(r["illegal_actions"] == 0 for r in report.to_dict()["results"])
    assert b0.instructions > 100
    spy = Spy()
    report = pe.run_match([spy, b0], 6, 44, players=6, stack=10_000, aivat=False)
    assert spy.views > 10 and all(r["illegal_actions"] == 0 for r in report.to_dict()["results"])


@pytest.mark.parametrize("name", ["random", "tag", "mixed", "lbr-call-or-raise", "lbr-random", "lbr-jam"])
def test_the_rust_seats_of_run_match_act_legally(name):
    for players in (2, 6):
        spy = Spy()
        report = pe.run_match([spy, name], 40, 45, players=players, stack=10_000, aivat=False)
        results = report.to_dict()["results"]
        assert all(r["illegal_actions"] == 0 for r in results), results
        assert spy.views > 0


def test_the_check_catches_an_app_that_peeks(tools, monkeypatch):
    """The comparison itself: an app that raises when its cards beat the best opponent's
    (read from the simulator's hand, as a leak would) is caught."""
    from app.poker import hands
    from app.poker.advice import Advice
    from app.poker.ranges import preflop_percentile

    sim, compare, _ = tools

    def peek(h, me, overrides, st=None):
        mine = preflop_percentile(hands.preflop_class(h.seats[me].cards))
        best = min(preflop_percentile(hands.preflop_class(s.cards)) for i, s in enumerate(h.seats) if i != me)
        seat = h.seats[me]
        if mine < best:
            return Advice("all-in", "ALL IN", "peeked", amount=seat.stack + seat.bet)
        return Advice("call" if h.current > seat.bet else "check", "X", "peeked")

    monkeypatch.setattr(sim, "decision", peek)
    with pytest.raises(AssertionError, match="the opponents' cards changed the instruction"):
        _app_seat_check(sim, compare, monkeypatch, None, ["heldout"], 30, 46)
