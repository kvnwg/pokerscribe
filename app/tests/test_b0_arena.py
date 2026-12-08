"""B0 against Rust agents in the arena (tools/b0_arena.py).

Checked here: B0 sees each spot exactly as in tools/simulate.py (the same hand replayed in
the simulator gives the same GameState at every one of B0's decisions); each instruction
becomes the move the simulator would make, and every one that isn't legal as said is
counted and logged; B0 against B0 comes out at 0; B0 beats the arena's always-call and
always-fold bots; the same seed gives the same match; B0 itself is unchanged.
"""
import json
import os
import random
import sys

import pytest

pe = pytest.importorskip("pokerscribe_engine", reason="the Rust engine module isn't built (engine/crates/py/README.md)")

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools")
DECK = [r + s for r in "23456789TJQKA" for s in "cdhs"]
# The hand-by-hand comparisons with the simulator play at blinds 32/64: one simulator chip
# (blinds 1/2) is 32 engine chips, so every amount is a binary fraction and the simulator's
# float sums are exact. At the arena's 50/100 they would differ in the last bits (12.42 as a
# sum of other decimals is not quite 621 / 50), and the simulator would sometimes offer a
# raise to a player whose stack exactly covers the call. The matches play at 50/100.
UNIT = 32
SB, BB = 32, 64
DEEP, SHORT = 100 * BB, 6 * BB


@pytest.fixture(scope="module")
def tools():
    sys.path.insert(0, TOOLS)
    try:
        import b0_arena
        import compare
        import simulate
    finally:
        sys.path.remove(TOOLS)
    return b0_arena, simulate, compare


class StateView:
    """A pokerscribe_engine State seen from one seat, under the arena View's names."""

    def __init__(self, state, seat):
        self._state, self.seat = state, seat

    def __getattr__(self, name):
        return getattr(self._state, name)

    @property
    def hole(self):
        return self._state.hole_cards(self.seat)

    @property
    def to_call(self):
        return self._state.legal_actions().call or 0


def _random_hand(seed, stack, b0, sim, me):
    """A heads-up hand in the engine (blinds 32/64, the button on seat 0) with random legal
    actions: its cards, its moves, and the GameState B0 gets at each of seat me's turns."""
    rng = random.Random(seed)
    deck = DECK[:]
    rng.shuffle(deck)
    hole, board = [deck[0:2], deck[2:4]], deck[4:9]
    h = pe.new_hand([stack, stack], SB, BB, hole=hole, board=board)
    moves, seen = [], []
    while not h.is_terminal:
        seat, legal = h.current_player, h.legal_actions()
        if seat == me:
            seen.append(sim.app_state(*b0.table(StateView(h, me))).to_json())
        options = [("fold", None)] * legal.fold + [("check", None)] * (3 * legal.check)
        options += [("call", None)] * (3 * (legal.call is not None))
        if legal.can_raise:
            lo, hi = legal.min_raise_to, legal.max_raise_to
            options += [("raise", lo), ("raise", hi), ("raise", rng.randint(lo, hi))]
        kind, amount = rng.choice(options)
        moves.append((seat, kind, amount))
        h.apply(kind, amount)
    return h, hole, board, moves, seen


def test_b0_sees_each_spot_exactly_as_in_the_simulator(tools, monkeypatch):
    """The same hand played in the simulator (the same cards, the same moves) gives B0 the same
    GameState at each of its decisions, to the last bit: stacks, bets, pot, blinds, the seat
    names "BTN/SB" and "BB", each player's last action, the cards and the buttons. The hands
    are random, 100 big blinds deep and 6 deep (all-ins), with B0 on the button and in the
    big blind. The simulator also pays the same result."""
    b0, sim, compare = tools
    script = []

    def scripted(h, i):
        seat, kind, amount = script.pop(0)
        assert seat == sim_to_engine[i], "the simulator and the engine disagree on who acts"
        return kind, (amount / UNIT if kind == "raise" else 0.0)

    def app_decide(h, i, budget_ms, stats):
        simulated.append(sim.app_state(h, i).to_json())
        return scripted(h, i)

    monkeypatch.setattr(sim, "app_decide", app_decide)
    monkeypatch.setattr(sim, "bot_decide", lambda h, i, rng: scripted(h, i))
    spots, streets, positions, all_ins = 0, set(), set(), 0
    for k in range(400):
        stack = DEEP if k % 2 else SHORT
        me = (k // 2) % 2
        final, hole, board, moves, seen = _random_hand(k, stack, b0, sim, me)
        # the simulator's seats: B0 is its seat 0, the other player its seat 1
        sim_to_engine = [me, 1 - me]
        script[:] = moves
        simulated = []
        stats = compare.new_stats()
        net = sim.play_hand(["app", "bot"], button=(0 - me) % 2, seed=k, budget_ms=0, depth_bb=stack / BB,
                            stats=stats, names=["You", "P1"], hole_override={0: tuple(hole[me]), 1: tuple(hole[1 - me])},
                            board_override=dict(enumerate(board)))
        assert script == [], k
        assert simulated == seen, k
        assert net[0] == final.payouts()[me] / UNIT, k
        spots += len(seen)
        for st in seen:
            streets.add(st["street"]["value"])
            positions.add(next(p["position"]["value"] for p in st["players"] if p["is_hero"]))
        all_ins += any(final.is_all_in(s) for s in range(2))
    assert spots > 600 and streets == {"preflop", "flop", "turn", "river"} and positions == {"BTN/SB", "BB"}
    assert all_ins > 50


def test_the_spot_reads_as_the_app_reads_a_table(tools):
    """One spot by hand: B0 in the big blind facing a raise to 3 big blinds, 100 deep."""
    b0, sim, _ = tools
    h = pe.new_hand([10000, 10000], 50, 100, hole=["AsKd", "7c2h"], board="2c3d4h5s6c")
    h.apply("raise", 300)
    st = sim.app_state(*b0.table(StateView(h, 1)))
    hero, other = st.players
    assert [c.value for c in st.hero_cards] == ["7c", "2h"] and st.board == []
    assert st.blinds.value == (1.0, 2.0) and st.street.value == "preflop"
    assert (hero.seat, hero.position.value, hero.stack.value, hero.bet.value) == (0, "BB", 198.0, 2.0)
    assert (other.seat, other.position.value, other.stack.value, other.bet.value) == (1, "BTN/SB", 194.0, 6.0)
    assert other.last_action.value.kind == "raise" and other.last_action.value.amount == 6.0
    assert hero.last_action.value is None and st.pot.value == 0.0 and not st.pot_includes_bets
    assert st.to_call.value == 4.0 and [a.kind for a in st.available_actions.value] == ["fold", "call", "raise"]
    with pytest.raises(ValueError, match="blinds 1/2"):
        b0.table(StateView(pe.new_hand([10000, 10000], 40, 100, seed=1), 0))
    with pytest.raises(ValueError, match="antes"):
        b0.table(StateView(pe.new_hand([10000, 10000], 50, 100, ante=10, seed=1), 0))


def _instructions(sim, h, me):
    """Every kind of instruction B0 can give, at sizes around the legal ones."""
    from app.poker.advice import Advice

    seat = h.seats[me]
    total, pot, current = seat.stack + seat.bet, h.pot, h.current
    out = [Advice("fold", "FOLD", ""), Advice("check", "CHECK", ""), Advice("call", "CALL", ""),
           Advice("raise", "RAISE", ""), Advice("all-in", f"ALL IN ({total:g})", "", amount=total),
           Advice("all-in", f"CALL ALL IN ({seat.stack:g})", "", amount=seat.stack),
           Advice("wait", "WAIT", ""), Advice("unknown", "CAN'T READ THE BOARD", "")]
    for size in (0.5, 1.5, 2.0, current + 1.0, 2.5 * current, current + h.min_raise, pot, total - 1, total, 2 * total):
        if size <= 0:
            continue
        word = "bet" if current == 0 else "raise"
        out.append(Advice(word, f"{word.upper()} {size:g}", "", amount=size))
    return out


def test_each_instruction_becomes_the_simulators_move(tools):
    """At random spots, every kind of instruction: the engine move puts in the same chips and
    folds the same as the simulator's own move for it (simulate.app_move, then simulate.act).
    One that is legal as said is played as said; one that isn't is named, never passed over."""
    b0, sim, _ = tools
    import copy

    checked = named = 0
    for k in range(120):
        stack = DEEP if k % 2 else SHORT
        me = k % 2
        final, hole, board, moves, _ = _random_hand(1000 + k, stack, b0, sim, me)
        h = pe.new_hand([stack, stack], SB, BB, hole=hole, board=board)
        for seat, kind, amount in moves:
            if seat == me:
                view = StateView(h, me)
                hand, i = b0.table(view)
                legal = h.legal_actions()
                for adv in _instructions(sim, hand, i):
                    action, problem = b0.engine_action(view, hand, i, adv)
                    played = h.copy()
                    played.apply(*([action] if isinstance(action, str) else action))
                    theirs = copy.deepcopy(hand)
                    sim.act(theirs, i, *sim.app_move(theirs, i, adv))
                    other = theirs.seats[1 - i]
                    at_risk = other.put_in + other.stack  # chips past this the other player can't match
                    assert played.is_folded(me) == theirs.seats[i].folded, (k, adv)
                    # the same chips, to the whole engine chip a size like 2/3 of the pot is rounded to
                    assert abs(min(played.committed[me] / UNIT, at_risk) - min(theirs.seats[i].put_in, at_risk)) <= (
                        0.5 / UNIT), (k, adv, action)
                    # legal as said, or named
                    said = {"fold": ("fold", None), "check": ("check", None), "call": ("call", None)}.get(adv.action)
                    if adv.action == "all-in" and adv.headline.startswith("CALL"):
                        said = ("call", None)
                    elif adv.action == "all-in":
                        said = ("raise", legal.max_raise_to) if legal.can_raise else None
                    elif adv.action in ("bet", "raise") and adv.amount is not None:
                        said = ("raise", int(round(adv.amount * UNIT)))
                    literal = said is not None and legal.allows(*said)
                    if adv.action == "all-in" and not literal and not adv.headline.startswith("CALL"):
                        literal = legal.call is not None and legal.call >= h.stacks[me]  # calling is all in
                    assert (problem is None) == literal, (k, adv, action, problem)
                    if problem is None:  # played exactly as said (ALL IN by calling, when a call is all in)
                        assert action == ("call" if said is None else said[0] if said[1] is None else said), (k, adv)
                    checked += 1
                    named += problem is not None
            h.apply(kind, amount)
    assert checked > 3000 and named > 1000


def test_what_is_wrong_with_an_instruction_is_named_as_the_simulator_names_it(tools):
    from app.poker.advice import Advice

    b0, sim, _ = tools

    def spot(*moves, stack=10000):
        h = pe.new_hand([stack, stack], 50, 100, hole=["AsKd", "7c2h"], board="2c3d4h5s6c")
        for m in moves:
            h.apply(*m)
        view = StateView(h, h.current_player)
        return view, *b0.table(view)

    # the turn, checked to B0 in a pot of two big blinds (4 of the simulator's chips)
    turn = spot(("call",), ("check",), ("check",), ("check",))
    assert turn[0].street == "turn" and turn[0].pot == 200
    cases = [
        (turn, Advice("bet", "BET 1.5", "", amount=1.5), ("raise", 100), "below the minimum bet or raise"),
        (turn, Advice("bet", "BET 3", "", amount=3.0), ("raise", 150), None),
        (turn, Advice("fold", "FOLD", ""), "check", "fold when checking is free"),
        (turn, Advice("call", "CALL", ""), "check", "call with nothing to call"),
        (turn, Advice("bet", "BET", ""), ("raise", 133), "bet or raise with no amount"),  # 2/3 of the pot of 4
        (turn, Advice("bet", "BET 500", "", amount=500.0), ("raise", 9900), "more than the stack"),
        (turn, Advice("wait", "WAIT", ""), "check", "WAIT on your turn"),
        (turn, Advice("all-in", "ALL IN (198)", "", amount=198.0), ("raise", 9900), None),
    ]
    facing = spot(("raise", 300))  # B0 in the big blind facing a raise to 3 big blinds
    cases += [
        (facing, Advice("check", "CHECK", ""), "fold", "check facing a bet"),
        (facing, Advice("raise", "RAISE TO 8", "", amount=8.0), ("raise", 500), "below the minimum bet or raise"),
        (facing, Advice("raise", "RAISE", ""), ("raise", 900), "bet or raise with no amount"),  # 3 times the bet
        (facing, Advice("call", "CALL 4", "", amount=4.0), "call", None),
    ]
    shove = spot(("raise", 10000))  # facing an all-in: no raise is possible, calling puts B0 all in
    cases += [
        (shove, Advice("all-in", "ALL IN (200)", "", amount=200.0), "call", None),
        (shove, Advice("all-in", "CALL ALL IN (198)", "", amount=198.0), "call", None),
        (shove, Advice("raise", "RAISE TO 150", "", amount=150.0), "call", "raise when only a call is allowed"),
    ]
    short = spot(("raise", 200), stack=200)  # 2 big blinds deep: the button jams, B0 can only call
    cases += [(short, Advice("raise", "RAISE TO 4", "", amount=4.0), "call", "raise when only a call is allowed")]
    for (view, h, me), adv, want, problem in cases:
        assert b0.engine_action(view, h, me, adv) == (want, problem), adv.headline


def test_illegal_instructions_are_counted_and_logged(tools, monkeypatch, tmp_path):
    """In a match, an instruction that isn't legal as said is played as the simulator plays it,
    counted, and written to the log with the spot."""
    from app.poker.advice import Advice

    b0, sim, _ = tools
    monkeypatch.setattr(sim, "decision", lambda h, me, overrides, st: Advice("bet", "BET 1.5", "", amount=1.5))
    log = tmp_path / "illegal.jsonl"
    report, player = b0.run("call", 20, seed=3, log=str(log))
    s = player.stats()
    assert s["instructions"] > 40 and s["illegal"] == {"below the minimum bet or raise": s["instructions"]}
    lines = [json.loads(x) for x in log.read_text().splitlines()]
    assert len(lines) == s["instructions"] and len(s["illegal_examples"]) == b0.EXAMPLES
    first = lines[0]
    assert first["problem"] == "below the minimum bet or raise" and first["instruction"]["headline"] == "BET 1.5"
    assert first["played"][0] == "raise" and first["played"][1] == first["legal"]["min_raise_to"]
    assert first["hand"] == 0 and len(first["cards"]) == 4 and first["position"] in ("BTN/SB", "BB")
    assert report.result("b0")["illegal_actions"] == 0  # the arena got legal actions only


def test_always_wrong_instructions_are_counted_with_their_spots(tools, monkeypatch):
    """The simulator's always-wrong checks run on every instruction, and the first spots that
    fail one are kept, with what failed. Here B0 is made to go all in with every hand before
    the flop, 100 big blinds deep: legal, but always wrong outside the top 5% of hands."""
    from app.poker import hands
    from app.poker.advice import Advice

    b0, sim, _ = tools
    monkeypatch.setattr(sim, "decision", lambda h, me, overrides, st: Advice("all-in", "ALL IN (200)", "", amount=200))
    report, player = b0.run("fold", 40, seed=4)
    s = player.stats()
    wrong = sum(s["always_wrong"].values())
    assert s["illegal"] == {} and 0 < wrong < s["instructions"]
    assert all(k.startswith("all in 100bb deep preflop with ") for k in s["always_wrong"])
    assert len(s["always_wrong_examples"]) == min(wrong, b0.EXAMPLES)
    for ex in s["always_wrong_examples"]:
        cls = hands.preflop_class((ex["cards"][:2], ex["cards"][2:]))
        assert ex["always_wrong"] == [f"all in 100bb deep preflop with {cls}"]
        assert ex["problem"] is None and ex["played"] == ["raise", 10_000] and ex["street"] == "preflop"


# ------------------------------------------------------------- the matches
def test_b0_against_b0_is_zero(tools):
    """In duplicate play B0 meets itself on the same cards from both seats: exactly 0. In plain
    play the deals don't cancel, and the result is 0 within the standard error."""
    b0, _, _ = tools
    report, first = b0.run(b0.opponent("b0"), 20, seed=5)
    for r in report.to_dict()["results"]:
        assert r["bb_per_100"] == 0.0 and r["se"] == 0.0 and r["illegal_actions"] == 0
    assert first.instructions > 20 and first.stats()["illegal"] == {}
    plain = b0.run(b0.opponent("b0"), 60, seed=5, duplicate=False)[0].result("b0")
    assert plain["se"] > 0 and abs(plain["bb_per_100"]) < 3 * plain["se"]


def test_b0_beats_always_call_and_always_fold(tools):
    """By more than 2.5 SE each. Sized from the 1000-deal runs (docs/research/runs/phase6_b0_arena):
    against fold B0 wins 35 bb/100 with an sd per deal of 37, against call 240 with an sd of
    606. At 150 deals that is 4.9 SE expected against call, under 2.5 about 1 time in 100 (60
    deals, 3.1 SE expected, was too few). Every hand against call goes to the river, so this
    is the slow test (about a minute)."""
    b0, _, _ = tools
    for bot, deals in (("fold", 30), ("call", 150)):
        report, player = b0.run(bot, deals, seed=2)
        r = report.result("b0")
        assert r["bb_per_100"] > 2.5 * r["se"] > 0, (bot, r)
        assert player.stats()["illegal"] == {} and player.stats()["always_wrong"] == {}


def test_the_same_seed_gives_the_same_match_and_b0_is_unchanged(tools):
    from app.poker import advice

    b0, _, _ = tools
    before = dict(advice.TUNING)

    def match(seed):
        report, player = b0.run("tag", 25, seed=seed)
        d = report.to_dict()
        d.pop("timing")
        s = player.stats()
        s.pop("seconds")
        return d, s

    first = match(9)
    assert match(9) == first and match(10)[0] != first[0]
    assert advice.TUNING == before  # B0's settings are put back after every decision


# ------------------------------------------------------------- six-max (Phase 8, B7)
def _random_table_hand(seed, stacks, button, b0, sim, me):
    """A hand at a table of len(stacks) in the engine (blinds 32/64) with random legal actions:
    its cards, its moves, and the GameState B0 gets at each of seat me's turns."""
    rng = random.Random(seed)
    deck = DECK[:]
    rng.shuffle(deck)
    n = len(stacks)
    hole, board = [deck[2 * i:2 * i + 2] for i in range(n)], deck[2 * n:2 * n + 5]
    h = pe.new_hand(stacks, SB, BB, button=button, hole=hole, board=board)
    moves, seen = [], []
    while not h.is_terminal:
        seat, legal = h.current_player, h.legal_actions()
        if seat == me:
            seen.append(sim.app_state(*b0.table(StateView(h, me))).to_json())
        options = [("fold", None)] * legal.fold + [("check", None)] * (3 * legal.check)
        options += [("call", None)] * (3 * (legal.call is not None))
        if legal.can_raise:
            lo, hi = legal.min_raise_to, legal.max_raise_to
            options += [("raise", lo), ("raise", hi), ("raise", rng.randint(lo, hi))]
        kind, amount = rng.choice(options)
        moves.append((seat, kind, amount))
        h.apply(kind, amount)
    return h, hole, board, moves, seen


def test_b0_sees_each_six_max_spot_exactly_as_in_the_simulator(tools, monkeypatch):
    """As heads-up: the same hand at a table of 3 to 6, played in the simulator with the same
    cards and moves, gives B0 the same GameState at each of its decisions, to the last bit
    (positions BTN, SB, BB, UTG, HJ, CO, each player's last action, side pots and short
    all-ins included), and pays B0 the same, to the odd chip of a split pot. The stacks are
    100 big blinds, 6, or a mix of the two and 30."""
    b0, sim, compare = tools
    script = []

    def scripted(h, i):
        seat, kind, amount = script.pop(0)
        assert seat == sim_to_engine[i], "the simulator and the engine disagree on who acts"
        return kind, (amount / UNIT if kind == "raise" else 0.0)

    def app_decide(h, i, budget_ms, stats):
        simulated.append(sim.app_state(h, i).to_json())
        return scripted(h, i)

    depths = []
    monkeypatch.setattr(sim, "app_decide", app_decide)
    monkeypatch.setattr(sim, "bot_decide", lambda h, i, rng: scripted(h, i))
    monkeypatch.setattr(sim, "stack_sizes", lambda styles, seed, depth_bb, stacks="even": depths)
    spots, streets, positions, all_ins, sizes = 0, set(), set(), 0, set()
    for k in range(400):
        n = 6 if k % 4 else 3 + (k // 4) % 3
        rng = random.Random(k)
        kind = k % 3
        stacks = [DEEP] * n if kind == 0 else [SHORT] * n if kind == 1 else [
            rng.choice((DEEP, SHORT, 30 * BB)) for _ in range(n)]
        me, button = rng.randrange(n), rng.randrange(n)
        final, hole, board, moves, seen = _random_table_hand(5000 + k, stacks, button, b0, sim, me)
        # the simulator's seats: B0 is its seat 0, then the engine's seats after B0 in order
        sim_to_engine = [(j + me) % n for j in range(n)]
        depths[:] = [stacks[e] / BB for e in sim_to_engine]
        script[:] = moves
        simulated = []
        stats = compare.new_stats()
        net = sim.play_hand(["app"] + ["bot"] * (n - 1), button=(button - me) % n, seed=k, budget_ms=0,
                            depth_bb=0, stats=stats, names=["You"] + [f"P{j}" for j in range(1, n)],
                            hole_override={j: tuple(hole[e]) for j, e in enumerate(sim_to_engine)},
                            board_override=dict(enumerate(board)))
        assert script == [], k
        assert simulated == seen, k
        assert abs(net[0] * UNIT - final.payouts()[me]) < 1, k
        spots += len(seen)
        sizes.add(n)
        for st in seen:
            streets.add(st["street"]["value"])
            positions.add(next(p["position"]["value"] for p in st["players"] if p["is_hero"]))
        all_ins += sum(final.is_all_in(s) for s in range(n)) >= 2
    assert spots > 600 and streets == {"preflop", "flop", "turn", "river"} and sizes == {3, 4, 5, 6}
    assert {"BTN", "SB", "BB", "UTG", "HJ", "CO"} <= positions and all_ins > 50


def test_the_lineups(tools):
    """B0 at all but one place by default, or at the places asked for; the side with fewer first."""
    b0, _, _ = tools
    assert b0.lineup() == [0, 1] and b0.lineup(2, 1) == [0, 1]
    assert b0.lineup(6) == [1, 0, 0, 0, 0, 0] and b0.lineup(6, 1) == [0, 1, 1, 1, 1, 1]
    assert b0.lineup(4, 2) == [0, 0, 1, 1] and b0.lineup(5, 3) == [1, 1, 0, 0, 0]
    for players, seats in ((6, 0), (6, 6), (2, 2), (7, None), (1, None)):
        with pytest.raises(ValueError):
            b0.lineup(players, seats)


def test_b0_at_a_table_of_b0_is_zero(tools):
    """Six B0 at one table (two players, one at five places): every replay of a deal is the same
    hand, so each side's results over a deal's six replays add up to the whole table's, 0."""
    b0, _, _ = tools
    report, first = b0.run(b0.opponent("b0"), 3, seed=5, players=6)
    d = report.to_dict()
    assert d["config"]["lineup"] == [1, 0, 0, 0, 0, 0] and d["hands"] == 18
    for r in d["results"]:
        assert r["bb_per_100"] == 0.0 and r["se"] == 0.0 and r["illegal_actions"] == 0
    assert first.hands == 18 and first.instructions > 18 and first.stats()["illegal"] == {}


def test_the_two_six_max_lineups_against_a_rust_agent(tools):
    """One opponent among five B0, and one B0 among five: each side's seats as asked, every hand
    counted once for B0 however many places it plays, legal actions only, and the two sides'
    chips adding up to zero."""
    b0, _, _ = tools
    for seats, b0_seats in ((5, None), (1, 1)):
        report, player = b0.run("tag", 4, seed=6, players=6, b0_seats=b0_seats)
        d = report.to_dict()
        mine, theirs = (next(r for r in d["results"] if r["agent"] == a) for a in ("b0", "tag"))
        assert (mine["seats"], theirs["seats"]) == (seats, 6 - seats)
        assert mine["hands"] == 4 * 6 * seats and player.hands == 24 and player.instructions > 10
        assert mine["illegal_actions"] == theirs["illegal_actions"] == 0 and player.stats()["illegal"] == {}
        assert abs(mine["hands"] * mine["bb_per_100"] + theirs["hands"] * theirs["bb_per_100"]) < 1e-6
        assert [s["position"] for s in mine["by_seat"]] == ["BTN", "SB", "BB", "UTG", "HJ", "CO"]



def test_a_raked_match_and_its_parts_pooled(tools, tmp_path, capsys):
    """--rake (K1: 5%, at most 3 big blinds, no flop no drop) reaches the match; with
    --processes the parts are pooled, the rake each agent paid and the house's take weighted
    by hands. Parts at different rakes are not pooled."""
    b0, _, _ = tools
    b0.main(["tag", "--deals", "4", "--seed", "40", "--rake", "5,3,nfnd"])
    assert "rake 5,3,nfnd" in capsys.readouterr().out
    out = tmp_path / "raked.json"
    b0.main(["tag", "--deals", "20", "--seed", "40", "--rake", "5,3,nfnd", "--processes", "2",
             "--out", str(out)])
    assert "rake 5,3,nfnd" in capsys.readouterr().out
    pooled = json.loads(out.read_text())
    parts = [b0.run("tag", 10, seed=seed, rake="5,3,nfnd")[0].to_dict() for seed in (40, 41)]
    hands = sum(p["hands"] for p in parts)
    assert pooled["config"]["rake"] == {"percent": 5.0, "cap_bb": 3.0, "no_flop_no_drop": True}
    assert pooled["rake"]["structure"] == "5,3,nfnd"
    assert pooled["rake"]["raked_hands"] == sum(p["rake"]["raked_hands"] for p in parts) > 0
    assert pooled["rake"]["bb_per_100_hands"] == pytest.approx(
        sum(p["hands"] * p["rake"]["bb_per_100_hands"] for p in parts) / hands)
    for index in (0, 1):
        a, b = (next(x for x in p["results"] if x["index"] == index) for p in parts)
        r = pooled["results"][index]
        assert r["bb_per_100"] == pytest.approx((a["bb_per_100"] + b["bb_per_100"]) / 2)
        assert r["rake_paid_bb_per_100"] == pytest.approx(
            (a["hands"] * a["rake_paid_bb_per_100"] + b["hands"] * b["rake_paid_bb_per_100"])
            / (a["hands"] + b["hands"]))
    plain = b0.run("tag", 10, seed=40)[0].to_dict()
    assert "rake" not in b0.pool_reports([plain]) and "rake_paid_bb_per_100" not in \
        b0.pool_reports([plain])["results"][0]
    with pytest.raises(ValueError, match="not at one rake"):
        b0.pool_reports([parts[0], plain])

def test_the_sizes_of_a_match(tools):
    b0, _, _ = tools
    assert b0.split(10, 3) == [4, 3, 3] and b0.split(2, 5) == [1, 1] and b0.split(7, 1) == [7]
    assert b0.deals_needed(100.0) == 625 and b0.deals_needed(100.0, edge=5.0) == 2500
    assert b0.gate_deals(625) == 10_000 and b0.gate_deals(12_001) == 13_000 and b0.gate_deals(13_000) == 13_000


def test_matches_on_several_processes_are_pooled_deal_by_deal(tools, tmp_path, capsys):
    """--processes 2 plays the two parts on seeds s and s + 1, exactly the matches one process
    plays on them, and pools them: the mean weighted by deals, the SE from the parts' SEs as
    one sample a deal, B0's counts added. One part pooled alone is itself."""
    b0, _, _ = tools
    out = tmp_path / "pooled.json"
    b0.main(["tag", "--players", "6", "--deals", "5", "--seed", "40", "--processes", "2", "--out", str(out)])
    pooled = json.loads(out.read_text())
    assert "to read: tag, the side with one place" in capsys.readouterr().out
    parts = []
    for deals, seed in ((3, 40), (2, 41)):
        report, player = b0.run("tag", deals, seed=seed, players=6)
        d = report.to_dict()
        d["b0"] = [player.stats()]
        parts.append(d)
    saved = [json.loads(p.read_text()) for p in (tmp_path / "pooled.json.parts").glob("*.json")]
    assert len(saved) == 2
    def timeless(d):
        return {k: v if k != "b0" else [{x: y for x, y in s.items() if x != "seconds"} for s in v]
                for k, v in d.items() if k != "timing"}

    for mine, theirs in zip(parts, sorted(saved, key=lambda d: d["config"]["seed"])):
        assert timeless(mine) == timeless(theirs)
    assert pooled["deals"] == 5 and pooled["hands"] == 30 and pooled["parts"] == [
        {"seed": 40, "deals": 3}, {"seed": 41, "deals": 2}]
    for index in (0, 1):
        r = pooled["results"][index]
        a, b = (next(x for x in d["results"] if x["index"] == index) for d in parts)
        assert r["bb_per_100"] == pytest.approx((3 * a["bb_per_100"] + 2 * b["bb_per_100"]) / 5)
        assert r["se"] == pytest.approx(((3 * a["se"]) ** 2 + (2 * b["se"]) ** 2) ** 0.5 / 5)
        assert r["sd_per_deal"] == pytest.approx(r["se"] * 5 ** 0.5)
        assert r["aivat"]["bb_per_100"] == pytest.approx((3 * a["aivat"]["bb_per_100"] + 2 * b["aivat"]["bb_per_100"]) / 5)
        assert r["hands"] == a["hands"] + b["hands"] and r["seats"] == a["seats"]
    assert pooled["b0"][0]["hands"] == 30
    assert pooled["b0"][0]["instructions"] == sum(d["b0"][0]["instructions"] for d in parts)
    alone = b0.pool_reports([parts[0]])["results"]
    for r, x in zip(alone, parts[0]["results"]):
        assert (r["bb_per_100"], r["plain_se"], r["aivat"]["se"]) == pytest.approx(
            (x["bb_per_100"], x["plain_se"], x["aivat"]["se"]))
        assert r["se"] == pytest.approx(x["se"])


def test_a_shard_of_a_match_plays_its_own_deals_and_shards_pool_to_the_match(tools, tmp_path):
    """--first-deal F plays deals F to F + n - 1 of the seed's match (run_match's first_deal):
    two shards of one seed, deals 0 to 2 and 3 to 4, add up to the five-deal match in chips,
    and the second shard is not the match's first two deals. (S1b's launch job shards its B0
    arena this way, tools/s1b_launch.)"""
    b0, _, _ = tools
    whole = b0.run("tag", 5, seed=40, players=6)[0].to_dict()
    outs = []
    for first, deals in ((0, 3), (3, 2)):
        out = tmp_path / f"shard-{first}.json"
        b0.main(["tag", "--players", "6", "--deals", str(deals), "--seed", "40",
                 "--first-deal", str(first), "--out", str(out)])
        outs.append(json.loads(out.read_text()))
    head = b0.run("tag", 2, seed=40, players=6)[0].to_dict()
    pooled = b0.pool_reports(outs)
    assert pooled["deals"] == 5 and pooled["hands"] == whole["hands"]
    for index in (0, 1):
        w = next(x for x in whole["results"] if x["index"] == index)
        r = next(x for x in pooled["results"] if x["index"] == index)
        assert r["bb_per_100"] == pytest.approx(w["bb_per_100"], abs=1e-9)
    first = outs[0]["results"][0]["bb_per_100"]
    assert first == pytest.approx(b0.run("tag", 3, seed=40, players=6)[0].to_dict()["results"][0]["bb_per_100"])
    assert [x["bb_per_100"] for x in outs[1]["results"]] != [x["bb_per_100"] for x in head["results"]]
    with pytest.raises(SystemExit):
        b0.main(["tag", "--players", "6", "--deals", "4", "--first-deal", "2", "--processes", "2"])
