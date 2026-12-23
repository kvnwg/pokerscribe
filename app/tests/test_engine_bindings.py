"""pokerscribe_engine: the Rust engine from Python (engine/crates/py).

The module is built from Rust and is optional: the app runs without it. When it isn't
built, every test here is skipped. To build it: engine/crates/py/README.md.

Checked here: the evaluator against treys (the evaluator the app already uses), the
rules engine against the 10,000 PokerKit hands the Rust tests replay, so the bindings are
known to hand over exactly what the engine works out, and matches in the arena with Rust
and Python agents (B0 itself is tested in test_b0_arena.py).
"""
import copy
import json
import os
import random
import re
import struct

import pytest

pe = pytest.importorskip("pokerscribe_engine", reason="the Rust engine module isn't built (engine/crates/py/README.md)")

from app.poker import hands  # noqa: E402
from app.solver import ranking  # noqa: E402

ENGINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine", "crates")
FIXTURES = os.path.join(ENGINE, "nlhe", "tests", "fixtures", "pokerkit_nlhe.txt")
DECK = [r + s for r in "23456789TJQKA" for s in "cdhs"]  # in the engine's order: 2c is 0, As is 51
STREETS = ["preflop", "flop", "turn", "river"]


def test_the_module_is_the_one_in_the_repo():
    with open(os.path.join(ENGINE, "py", "Cargo.toml")) as f:
        version = re.search(r'^version = "([^"]+)"', f.read(), re.M).group(1)
    assert pe.__version__ == version, "an older build is installed: build it again (engine/crates/py/README.md)"
    assert pe.MAX_PLAYERS == 6 and pe.MAX_RANK == 7462


def test_the_type_stubs_name_what_the_module_has():
    """engine/crates/py/pokerscribe_engine.pyi is written by hand: keep it in step."""
    import ast

    with open(os.path.join(ENGINE, "py", "pokerscribe_engine.pyi")) as f:
        stub = ast.parse(f.read())

    def names(body):
        return ({n.name for n in body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
                | {n.target.id for n in body if isinstance(n, ast.AnnAssign)})

    public = {n for n in dir(pe) if not n.startswith("_") and n != "pokerscribe_engine"} | {"__version__"}
    assert names(stub.body) - {"Card", "Cards", "Answer", "Agent"} == public
    for cls in (pe.State, pe.LegalActions, pe.View, pe.MatchReport, pe.ToyGame, pe.ToyEnv, pe.TableEnv, pe.HuEnv, pe.PolicyNet):
        node = next(n for n in stub.body if isinstance(n, ast.ClassDef) and n.name == cls.__name__)
        assert {n for n in names(node.body) if not n.startswith("_")} == {n for n in dir(cls) if not n.startswith("_")}


# --------------------------------------------------------------- the cards
def test_a_card_is_a_string_or_the_engines_number():
    assert [pe.card_index(c) for c in ("2c", "2d", "2h", "2s", "3c", "Ah", "As")] == [0, 1, 2, 3, 4, 50, 51]
    assert [pe.card_string(i) for i in range(52)] == DECK
    assert all(pe.card_index(pe.card_string(i)) == i for i in range(52))
    assert pe.card_index("ah") == pe.card_index("AH") == 50  # either case, like the eval crate
    assert pe.card_string("td") == "Td" and pe.card_index(7) == 7


def test_the_engines_numbers_are_not_the_python_solvers():
    # Both are rank * 4 + suit, but the engine orders the suits c, d, h, s and
    # app/solver/ranking.py orders them s, h, d, c. Pass strings between the two.
    assert pe.card_index("As") == 51 and ranking.card_index("As") == 48
    assert pe.card_index("Ah") == ranking.card_index("Ad") == 50


@pytest.mark.parametrize("bad, error", [("1h", ValueError), ("Ax", ValueError), ("Ahh", ValueError), ("", ValueError),
                                        (52, ValueError), (-1, ValueError), (2 ** 70, TypeError),
                                        (True, TypeError), (1.0, TypeError), (None, TypeError), (["Ah"], TypeError)])
def test_what_is_not_a_card_is_refused(bad, error):
    with pytest.raises(error):
        pe.card_index(bad)
    with pytest.raises(error):
        pe.eval7(["2c", "3d", "4h", "5s", "7c", "8d", bad])


# ----------------------------------------------------------- the evaluator
def test_eval7_takes_strings_ints_or_one_string():
    royal = ["Ah", "Kh", "Qh", "Jh", "Th", "2c", "3d"]
    assert pe.eval7(royal) == pe.MAX_RANK == 7462
    assert pe.eval7(tuple(royal)) == pe.eval7([pe.card_index(c) for c in royal]) == 7462
    assert pe.eval7("AhKh QhJhTh 2c3d") == pe.eval7("Ah,Kh,Qh,Jh,Th,2c,3d") == 7462
    assert pe.eval7(["Ah", 46, "Qh", 38, "Th", 0, "3d"]) == 7462  # mixed is fine too
    assert pe.eval7(iter(royal)) == 7462  # anything that can be looped over
    assert pe.eval5("7c5d4h3s2c") == 1  # the worst hand there is
    assert pe.eval7("AhAd KcKs QhQc 4d") == pe.eval7("AhAd KcKs Qh2c 4d")  # the kicker plays either way
    assert pe.eval7("AsAd 2c7h9s JdQc") > pe.eval7("KsKd 2c7h9s JdQc")  # higher is better


def test_the_evaluator_is_treys_upside_down():
    # treys counts from 1 (royal flush) to 7462 (the worst hand); the engine the other way.
    rng = random.Random(20261126)
    for _ in range(20000):
        cards = rng.sample(DECK, 7)
        assert pe.eval7(cards) == 7463 - hands.evaluate(cards[:2], cards[2:]), cards
    for _ in range(3000):
        cards = rng.sample(DECK, 6)
        assert pe.eval6(cards) == 7463 - hands.evaluate(cards[:2], cards[2:]), cards
        assert pe.eval5(cards[:5]) == 7463 - hands.evaluate(cards[:2], cards[2:5]), cards


def test_the_evaluator_orders_hands_as_the_python_ranking_does():
    rng = random.Random(7)
    for _ in range(3000):
        cards = rng.sample(DECK, 9)
        a, b = cards[:2] + cards[4:], cards[2:4] + cards[4:]
        engine = (pe.eval7(a) > pe.eval7(b)) - (pe.eval7(a) < pe.eval7(b))
        python = (ranking.hand_value(a) > ranking.hand_value(b)) - (ranking.hand_value(a) < ranking.hand_value(b))
        assert engine == python, cards


def test_hand_categories():
    names = [pe.hand_category(pe.eval5(h)) for h in (
        "AhKd9c7s2h", "AhAd9c7s2h", "AhAd9c9s2h", "AhAdAc7s2h", "5h4d3c2sAh", "AhKh9h7h2h", "AhAdAc7s7h", "AhAdAcAs2h",
        "5h4h3h2hAh")]
    assert names == ["high card", "pair", "two pair", "three of a kind", "straight", "flush", "full house",
                     "four of a kind", "straight flush"]
    assert pe.hand_category(1) == "high card" and pe.hand_category(7462) == "straight flush"
    for bad in (0, 7463):
        with pytest.raises(ValueError):
            pe.hand_category(bad)


def test_the_evaluator_wants_the_right_number_of_different_cards():
    with pytest.raises(ValueError, match="eval7 takes 7 cards, got 6"):
        pe.eval7("AhKhQhJhTh2c")
    with pytest.raises(ValueError, match="eval5 takes 5 cards, got 7"):
        pe.eval5("AhKhQhJhTh2c3d")
    with pytest.raises(ValueError, match="Ah is there twice"):
        pe.eval7(["Ah", "Kh", "Qh", "Jh", "Th", "2c", 50])
    with pytest.raises(TypeError):
        pe.eval7(7)


# ------------------------------------------------------------- a new hand
def heads_up(**kw):
    """1/2 blinds, 200 each, the button on seat 0. AhKd against 7c2d on a queen-high board."""
    args = dict(hole=[["Ah", "Kd"], ["7c", "2d"]], board=["Qs", "Jh", "2c", "7d", "Th"])
    args.update(kw)
    return pe.new_hand([200, 200], 1, 2, **args)


def test_a_new_hand_posts_the_blinds():
    h = heads_up()
    assert (h.num_players, h.button, h.small_blind_seat, h.big_blind_seat) == (2, 0, 0, 1)
    assert (h.small_blind, h.big_blind, h.ante) == (1, 2, 0)
    assert h.starting_stacks == [200, 200] and h.stacks == [199, 198] and h.bets == [1, 2]
    assert h.committed == [1, 2] and h.pot == 3 and h.max_bet == 2 and h.full_raise == 2
    assert h.street == "preflop" and h.board == [] and not h.is_terminal
    assert h.current_player == 0  # heads-up, the button posts the small blind and acts first
    assert h.hole_cards(0) == ["Ah", "Kd"] and h.hole_cards(1) == ["7c", "2d"]
    assert repr(h) == "State(2 players, preflop, pot 3, seat 0 to act)"
    assert isinstance(h, pe.State)


def test_state_takes_the_arguments_of_new_hand():
    args = ([300, 250, 100], 5, 10)
    a = pe.new_hand(*args, ante=1, button=2, seed=99)
    b = pe.State(*args, ante=1, button=2, seed=99)
    assert a == b and a.ante == 1 and a.button == 2 and a.small_blind_seat == 0 and a.big_blind_seat == 1
    assert a.committed == [6, 11, 1] and a.current_player == 2  # the seat after the big blind


def test_cards_can_be_given_as_strings_ints_or_pairs():
    board = ["Qs", "Jh", "2c", "7d", "Th"]
    a = heads_up()
    b = pe.new_hand([200, 200], 1, 2, hole=["AhKd", "7c2d"], board="QsJh2c 7d Th")
    c = pe.new_hand([200, 200], 1, 2, hole=[(pe.card_index("Ah"), pe.card_index("Kd")), ("7c", "2d")],
                    board=[pe.card_index(x) for x in board])
    assert a == b == c


def test_a_seed_always_gives_the_same_cards():
    a, b, c = (pe.new_hand([200] * 6, 1, 2, seed=s) for s in (42, 42, 43))
    cards = lambda h: [h.hole_cards(s) for s in range(6)]  # noqa: E731
    assert cards(a) == cards(b) != cards(c) and a == b and a != c
    dealt = [x for pair in cards(a) for x in pair]
    assert len(set(dealt)) == 12 and all(x in DECK for x in dealt)
    assert pe.new_hand([200, 200], 1, 2, seed=2 ** 64 - 1).current_player == 0  # any 64-bit seed


@pytest.mark.parametrize("args, kw, message", [
    (([200], 1, 2), dict(seed=1), "1 players"),
    (([200] * 7, 1, 2), dict(seed=1), "7 players"),
    (([200, 0], 1, 2), dict(seed=1), "seat 1 has no chips"),
    (([200, 200], 3, 2), dict(seed=1), "small blind is larger"),
    (([200, 200], 1, 0), dict(seed=1), "big blind must be at least 1"),
    (([200, 200], 1, 2), dict(seed=1, button=2), "button 2 is not a seat"),
    (([200, 200], 1, 2), dict(), "give either seed"),
    (([200, 200], 1, 2), dict(seed=1, hole=["AhKd", "7c2d"], board="QsJh2c7dTh"), "give either seed"),
    (([200, 200], 1, 2), dict(hole=["AhKd", "7c2d"]), "give either seed"),
    (([200, 200], 1, 2), dict(hole=["AhKd"], board="QsJh2c7dTh"), "hole cards for 1 seats, but 2 stacks"),
    (([200, 200], 1, 2), dict(hole=["AhKd", "7c"], board="QsJh2c7dTh"), "two hole cards, got 1"),
    (([200, 200], 1, 2), dict(hole=["AhKd", "7c2d"], board="QsJh2c7d"), "five cards"),
    (([200, 200], 1, 2), dict(hole=["AhKd", "Ah2d"], board="QsJh2c7dTh"), "Ah is dealt twice"),
    (([200, 200], 1, 2), dict(hole=["AhKd", "7c2d"], board="QsJh2c7dKd"), "Kd is dealt twice"),
])
def test_a_table_that_makes_no_sense_is_refused(args, kw, message):
    with pytest.raises(ValueError, match=message):
        pe.new_hand(*args, **kw)


def test_chips_are_whole_numbers():
    with pytest.raises(TypeError):
        pe.new_hand([200.5, 200], 1, 2, seed=1)
    with pytest.raises(OverflowError):
        pe.new_hand([-200, 200], 1, 2, seed=1)
    h = heads_up()
    with pytest.raises(TypeError):
        h.apply("raise", 6.0)


# ------------------------------------------------------------ legal actions
def test_legal_actions():
    h = heads_up()
    legal = h.legal_actions()
    assert (legal.fold, legal.check, legal.call) == (True, False, 1)
    assert (legal.min_raise_to, legal.max_raise_to, legal.can_raise) == (4, 200, True)
    assert legal.names() == ["fold", "call", "raise"]
    assert repr(legal) == "LegalActions(fold=True, check=False, call=1, min_raise_to=4, max_raise_to=200)"
    assert legal.allows("fold") and legal.allows("call") and not legal.allows("check")
    assert legal.allows("raise", 4) and legal.allows("raise", 200) and legal.allows("bet", 50)
    assert not legal.allows("raise", 3) and not legal.allows("raise", 201)
    assert legal == h.legal_actions() and hash(legal) == hash(h.legal_actions())
    with pytest.raises(AttributeError):
        legal.fold = False  # read-only

    h.apply("call")
    legal = h.legal_actions()  # the big blind's option
    assert (legal.fold, legal.check, legal.call, legal.min_raise_to, legal.max_raise_to) == (False, True, None, 4, 200)
    assert legal.names() == ["check", "raise"]


def test_nothing_is_legal_once_the_hand_is_over():
    h = heads_up()
    h.apply("fold")
    legal = h.legal_actions()
    assert legal.names() == [] and not legal.can_raise and legal.call is None
    with pytest.raises(ValueError, match="the hand is over"):
        h.apply("check")


# -------------------------------------------------------------------- apply
def test_a_hand_to_the_showdown():
    h = heads_up()
    h.apply("raise", 6)  # to 6 in all
    assert h.bets == [6, 2] and h.current_player == 1 and h.legal_actions().call == 4
    h.apply("call")
    assert h.street == "flop" and h.board == ["Qs", "Jh", "2c"] and h.bets == [0, 0] and h.pot == 12
    assert h.current_player == 1  # after the flop the big blind acts first
    h.apply("check")
    h.apply("bet", 8)  # an opening bet is a raise to the engine; "bet" is another name for it
    h.apply("call")
    assert h.street == "turn" and h.board == ["Qs", "Jh", "2c", "7d"] and h.pot == 28
    h.apply("check")
    h.apply("check")
    assert h.street == "river" and h.board == ["Qs", "Jh", "2c", "7d", "Th"]
    with pytest.raises(ValueError, match="not over"):
        h.payouts()
    with pytest.raises(ValueError, match="not over"):
        h.final_stacks()
    h.apply("check")
    h.apply("check")
    assert h.is_terminal and h.current_player is None
    # AhKd makes the broadway straight; 7c2d has two pair
    assert h.payouts() == [14, -14] and h.final_stacks() == [214, 186]
    assert h.pots() == [(28, [0, 1])]
    assert repr(h) == "State(2 players, river, pot 28, over)"
    assert h.history() == [
        {"street": "preflop", "seat": 0, "action": "raise", "amount": 6, "added": 5},
        {"street": "preflop", "seat": 1, "action": "call", "amount": None, "added": 4},
        {"street": "flop", "seat": 1, "action": "check", "amount": None, "added": 0},
        {"street": "flop", "seat": 0, "action": "raise", "amount": 8, "added": 8},
        {"street": "flop", "seat": 1, "action": "call", "amount": None, "added": 8},
        {"street": "turn", "seat": 1, "action": "check", "amount": None, "added": 0},
        {"street": "turn", "seat": 0, "action": "check", "amount": None, "added": 0},
        {"street": "river", "seat": 1, "action": "check", "amount": None, "added": 0},
        {"street": "river", "seat": 0, "action": "check", "amount": None, "added": 0},
    ]


def test_an_action_that_is_not_legal_changes_nothing():
    h = heads_up()
    before = h.copy()
    for action, amount, message in [("check", None, "check is not legal here"),
                                    ("raise", 3, "raise to 3 is not legal here"),
                                    ("raise", 201, "raise to 201 is not legal here"),
                                    ("raise", None, "raise needs an amount"),
                                    ("bet", None, "bet needs an amount"),
                                    ("call", 1, "call takes no amount"),
                                    ("fold", 0, "fold takes no amount"),
                                    ("all in", None, "unknown action"),
                                    ("Fold", None, "unknown action")]:
        with pytest.raises(ValueError, match=message):
            h.apply(action, amount)
        assert h == before and h.history() == []


def test_a_fold_ends_the_hand_and_the_uncalled_bet_goes_back():
    h = heads_up()
    h.apply("raise", 50)
    h.apply("fold")
    assert h.is_terminal and h.payouts() == [2, -2] and h.final_stacks() == [202, 198]
    assert h.pot == 4  # the 48 nobody called went back


def test_an_all_in_runs_the_board_out_and_makes_side_pots():
    # seat 0 has the button; seat 1 is the small blind with 30, seat 2 the big blind with 100
    h = pe.new_hand([200, 30, 100], 1, 2, hole=["AsAh", "KsKh", "QsQh"], board="2c7d9hJc3s")
    assert h.current_player == 0
    h.apply("raise", 200)
    h.apply("call")  # all in for 30
    assert h.is_all_in(1) and not h.is_all_in(2) and not h.is_folded(1)
    h.apply("call")  # all in for 100
    assert h.is_terminal and h.street == "river" and len(h.board) == 5
    assert h.pots() == [(90, [0, 1, 2]), (140, [0, 2])]  # the 100 nobody could call went back
    assert h.committed == [100, 30, 100]
    assert h.payouts() == [130, -30, -100] and h.final_stacks() == [330, 0, 0]
    with pytest.raises(IndexError, match="seat 3 is not at the table"):
        h.hole_cards(3)
    with pytest.raises(IndexError):
        h.is_folded(5)


def test_a_split_pot_gives_the_odd_chip_to_the_first_winner_after_the_button():
    # everyone plays the board; the small blind folds, leaving 5 chips for two players
    h = pe.new_hand([100, 100, 100], 1, 2, hole=["2c3d", "2d3h", "2h3s"], board="AcKdQhJsTc")
    h.apply("call")  # the button
    h.apply("fold")  # the small blind
    for _ in range(7):  # the big blind's option, then three streets of checks
        h.apply("check")
    assert h.is_terminal and h.is_folded(1)
    assert h.payouts() == [0, -1, 1]  # 5 chips for seats 0 and 2: 2 each, the odd one to seat 2


def test_copies_are_independent():
    h = heads_up()
    h.apply("call")
    a, b, c = h.copy(), copy.copy(h), copy.deepcopy(h)
    h.apply("raise", 10)
    assert a == b == c != h and a.bets == [2, 2] and h.bets == [2, 10]
    a.apply("check")
    assert a.street == "flop" and b.street == "preflop"


# ------------------------------------------------- the engine, through Python
def test_random_hands_keep_every_chip():
    rng = random.Random(5)
    for k in range(2000):
        n = rng.randint(2, 6)
        stacks = [rng.randint(1, 300) for _ in range(n)]
        h = pe.new_hand(stacks, 1, 2, ante=rng.randint(0, 2), button=rng.randrange(n), seed=k)
        steps = 0
        while not h.is_terminal:
            legal = h.legal_actions()
            action = rng.choice(legal.names())
            if action == "raise":
                h.apply("raise", rng.randint(legal.min_raise_to, legal.max_raise_to))
            else:
                h.apply(action)
            steps += 1
            assert steps < 500
        assert sum(h.payouts()) == 0 and sum(h.final_stacks()) == sum(stacks)
        assert [f - s for f, s in zip(h.final_stacks(), stacks)] == h.payouts()
        assert len(h.history()) == steps


def _fixture_hands():
    with open(FIXTURES) as f:
        for line in f:
            line = line.rstrip("\n")
            if line and not line.startswith("#"):
                head, stacks, cards, steps, final, pots = line.split(" | ")
                yield ([int(x) for x in head.split()], [int(x) for x in stacks.split()],
                       [int(x) for x in cards.split()], steps.split(), [int(x) for x in final.split()], pots)


def test_the_pokerkit_hands_replay_through_the_bindings():
    """The 10,000 PokerKit hands of engine/crates/nlhe (see its README), played through
    Python: whose turn it is, the street, every stack, the legal actions and the raise
    range at each decision, then the pots and the final stacks."""
    hands_played = decisions = showdowns = 0
    for k, (head, stacks, cards, steps, final, pots) in enumerate(_fixture_hands()):
        n, small, big, ante = head
        button = k % n
        seat = lambda p: (button + 1 + p) % n  # noqa: E731 (PokerKit's player 0 sits after the button)
        by_seat = lambda values: [values[(s - button - 1) % n] for s in range(n)]  # noqa: E731
        hole = by_seat([cards[2 * p:2 * p + 2] for p in range(n)])
        h = pe.new_hand(by_seat(stacks), small, big, ante=ante, button=button, hole=hole, board=cards[2 * n:2 * n + 5])
        for step in steps:
            player, street, behind, fold, call, low, high, _flag, action = step.split(",")
            assert h.current_player == seat(int(player)) and h.street == STREETS[int(street)], (k, step)
            assert h.stacks == by_seat([int(x) for x in behind.split("/")]), (k, step)
            legal = h.legal_actions()
            assert (legal.fold, legal.check, legal.call) == (fold == "1", call == "0", int(call) or None), (k, step)
            want = (None, None) if low == "-" else (int(low), int(high))
            assert (legal.min_raise_to, legal.max_raise_to) == want, (k, step)
            if action[0] == "r":
                h.apply("raise", int(action[1:]))
            else:
                h.apply({"f": "fold", "k": "check", "c": "call"}[action])
            decisions += 1
        assert h.is_terminal and len(h.history()) == len(steps), k
        assert h.final_stacks() == by_seat(final), k
        if pots != "-":
            want_pots = [(int(amount), sorted(seat(int(p)) for p in players.split(".")))
                         for amount, players in (pot.split(":") for pot in pots.split())]
            assert h.pots() == want_pots, k
            showdowns += 1
        hands_played += 1
    assert hands_played == 10000 and decisions == 64284 and showdowns > 5000


def test_the_example_in_the_readme():
    hand = pe.new_hand([200, 200], 1, 2, seed=7)  # heads-up, 1/2 blinds, the button on seat 0
    while not hand.is_terminal:
        legal = hand.legal_actions()
        hand.apply("check" if legal.check else "call")
    assert hand.street == "river" and len(hand.board) == 5
    net = hand.payouts()
    assert sum(net) == 0 and sorted(abs(x) for x in net) in ([0, 0], [2, 2])


# ------------------------------------------------------ matches in the arena
def _same_match(a, b):
    """Two reports are the same match apart from the agents' names, the threads and the time."""
    def strip(report):
        d = report.to_dict()
        d.pop("timing")
        d.pop("agents")
        d["config"].pop("threads")
        d["results"] = [{k: v for k, v in r.items() if k != "agent"} for r in d["results"]]
        return d

    return strip(a) == strip(b)


def test_the_rust_agents_by_name():
    assert pe.agents() == ["fold", "call", "raise", "minraise", "jam", "random", "tag", "tag-loose",
                           "mixed", "mixed-loose",
                           "lbr-fold", "lbr-call", "lbr-jam", "lbr-min-raise", "lbr-call-or-raise", "lbr-random"]
    with pytest.raises(ValueError, match='no agent is called "nobody"'):
        pe.run_match(["tag", "nobody"], 10)
    with pytest.raises(TypeError, match="act"):
        pe.run_match(["tag", 42], 10)


def test_a_blueprint_is_named_by_its_strategy_file(tmp_path):
    # "blueprint:<file>" plays the strategy in that file (engine/crates/blueprint). A file that
    # can't be loaded is an error that names it, not "no agent".
    missing = tmp_path / "missing.bps"
    with pytest.raises(ValueError, match=re.escape(f"blueprint:{missing}")):
        pe.run_match(["tag", f"blueprint:{missing}"], 10)
    damaged = tmp_path / "damaged.bps"
    damaged.write_bytes(b"PSBLUEP\n" + bytes(100))
    with pytest.raises(ValueError, match="blueprint:"):
        pe.run_match(["tag", f"blueprint:{damaged}"], 10)


def test_the_search_agent_is_named_by_its_strategy_file(tmp_path):
    # "search:<file>" plays depth-limited search (engine/crates/search) on the blueprint in that
    # file. As with "blueprint:", a file that can't be loaded is an error that names it.
    missing = tmp_path / "missing.bps"
    with pytest.raises(ValueError, match=re.escape(f"search:{missing}")):
        pe.run_match(["tag", f"search:{missing}"], 10)
    damaged = tmp_path / "damaged.bps"
    damaged.write_bytes(b"PSBLUEP\n" + bytes(100))
    with pytest.raises(ValueError, match="search:"):
        pe.run_match(["tag", f"search:{damaged}"], 10)
    # "?tables=<dir>" gives the bucket tables, for a file trained on another machine: the
    # file is still the one named, and the error names it.
    with pytest.raises(ValueError, match=re.escape(f"search:{missing}?tables={tmp_path}")):
        pe.run_match(["tag", f"search:{missing}?tables={tmp_path}"], 10)
    with pytest.raises(ValueError, match=r"missing\.bps"):
        pe.run_match(["tag", f"search:{missing}?tables={tmp_path}"], 10)


def _strategy_header(path, **game):
    # A strategy file's header alone (engine/crates/blueprint/src/file.rs: the magic, the
    # format, the header's length, the JSON header): what the loaders read first, enough for
    # their rake and ante checks. Loading the strategy itself then fails.
    header = {
        "format": 1, "built_by": "test",
        "game": {"stack": 20_000, "small_blind": 50, "big_blind": 100, "menu": "test",
                 "decision_points": 1, "actions": 1, "buckets": [1, 1, 1, 1], **game},
        "spec": None, "tables": None,
        "info_sets": 1, "visited": 1, "slots": 1, "iterations": 1, "train_seconds": 0.0,
    }
    text = json.dumps(header).encode()
    path.write_bytes(b"PSBLUEP\n" + struct.pack("<II", 1, len(text)) + text)


def test_strategy_files_trained_with_a_rake_or_another_ante_are_refused(tmp_path):
    # Phase 10: a strategy trained with a rake plays only at a table with that rake (a
    # blueprint; the searchers and Strategy play without one), and one trained with an ante
    # only at a table with that ante.
    raked = tmp_path / "raked.bps"
    _strategy_header(raked, rake={"basis_points": 500, "cap": 300, "no_flop_no_drop": True})
    for kind in ("blueprint", "search"):
        with pytest.raises(ValueError, match=f"{kind}:.*trained with a rake"):
            pe.run_match(["tag", f"{kind}:{raked}"], 10)
    with pytest.raises(ValueError, match="blueprint:.*trained with a rake"):
        pe.Strategy(f"blueprint:{raked}")
    # K1 at a big blind of 100 chips is the file's rake: the check passes and what fails is
    # loading the rest of this file. At another rake it is refused; the searcher always.
    with pytest.raises(ValueError, match="blueprint:") as refused:
        pe.run_match(["tag", f"blueprint:{raked}"], 10, rake="5,3,nfnd")
    assert "trained with" not in str(refused.value)
    with pytest.raises(ValueError, match="blueprint:.*trained with a rake.*the table's is 500 basis "
                                         "points, cap Some\\(400\\)"):
        pe.run_match(["tag", f"blueprint:{raked}"], 10, rake="5,4,nfnd")
    with pytest.raises(ValueError, match="search:.*trained with a rake.*plays without one"):
        pe.run_match(["tag", f"search:{raked}"], 10, rake="5,3,nfnd")
    anted = tmp_path / "anted.bps"
    _strategy_header(anted, ante=25)
    for kind in ("blueprint", "search"):
        with pytest.raises(ValueError, match=f"{kind}:.*an ante of 25 chips and the table's is 0"):
            pe.run_match(["tag", f"{kind}:{anted}"], 10)
        # At its own ante the check passes: what fails is loading the rest of this file.
        with pytest.raises(ValueError, match=f"{kind}:") as refused:
            pe.run_match(["tag", f"{kind}:{anted}"], 10, ante=25)
        assert "trained with" not in str(refused.value)
    # Neither a rake nor an ante: only the load fails, as for any damaged file.
    plain = tmp_path / "plain.bps"
    _strategy_header(plain)
    for kind in ("blueprint", "search"):
        with pytest.raises(ValueError, match=f"{kind}:") as refused:
            pe.run_match(["tag", f"{kind}:{plain}"], 10)
        assert "trained with" not in str(refused.value)


def test_files_are_memory_mapped_with_map_1(tmp_path):
    # "?map=1" (after the tables, "&map=1") memory-maps the strategy file, and for search the
    # leaf tables, instead of reading them into memory: the same play (the Rust tests check it
    # bit for bit). A file that can't be loaded is refused as without it, naming the file, and
    # a map= value other than 1, on, 0 or off is an error.
    missing = tmp_path / "missing.bps"
    damaged = tmp_path / "damaged.bps"
    damaged.write_bytes(b"PSBLUEP\n" + bytes(100))
    for kind in ("blueprint", "search"):
        for suffix in ("?map=1", "?map=on", f"?tables={tmp_path}&map=1", "?map=0", "?map=off"):
            name = f"{kind}:{missing}{suffix}"
            with pytest.raises(ValueError, match=re.escape(name)):
                pe.run_match(["tag", name], 10)
            with pytest.raises(ValueError, match=r"missing\.bps"):
                pe.run_match(["tag", name], 10)
        for suffix in ("", "?map=1"):
            with pytest.raises(ValueError, match="damaged") as read:
                pe.run_match(["tag", f"{kind}:{damaged}"], 10)
            with pytest.raises(ValueError, match="damaged") as mapped:
                pe.run_match(["tag", f"{kind}:{damaged}{suffix}"], 10)
            # The same refusal, whichever way the file is opened.
            assert str(mapped.value).split(": ", 1)[1] == str(read.value).split(": ", 1)[1]
        with pytest.raises(ValueError, match="map=1 or map=0"):
            pe.run_match(["tag", f"{kind}:{missing}?map=yes"], 10)
    with pytest.raises(ValueError, match=re.escape(f"blueprint:{missing}?map=1")):
        pe.Strategy(f"blueprint:{missing}?map=1")
    with pytest.raises(ValueError, match="map=1 or map=0"):
        pe.Strategy(f"blueprint:{missing}?map=2")


def test_a_table_blueprint_takes_read_rules_in_its_name(tmp_path):
    # "&read=<rules>" (ROADMAP 4.1 item 2: blueprint::ReadRules, never-all-in and last-node joined by +; before
    # "&map=") plays a table strategy file with those rules; the Rust tests check what they
    # change. Unknown rules are an error; a heads-up file and the search agent refuse them; a
    # file that can't be loaded is refused as without them, naming the file.
    missing = tmp_path / "missing.bps"
    for suffix in ("?read=never-all-in", f"?tables={tmp_path}&read=never-all-in&map=1", "?read=none",
                   "?read=last-node", "?read=never-all-in+last-node&map=1"):
        name = f"blueprint:{missing}{suffix}"
        with pytest.raises(ValueError, match=r"missing\.bps"):
            pe.run_match(["tag", name], 10)
        with pytest.raises(ValueError, match=r"missing\.bps"):
            pe.Strategy(name)
    with pytest.raises(ValueError, match="never-all-in"):
        pe.run_match(["tag", f"blueprint:{missing}?read=sometimes"], 10)
    with pytest.raises(ValueError, match="never-all-in"):
        pe.Strategy(f"blueprint:{missing}?read=sometimes")
    with pytest.raises(ValueError, match="read= is for blueprint agents"):
        pe.run_match(["tag", f"search:{missing}?read=never-all-in"], 10)
    heads_up = tmp_path / "heads_up.bps"
    _strategy_header(heads_up)
    with pytest.raises(ValueError, match="read= is for table strategy files"):
        pe.run_match(["tag", f"blueprint:{heads_up}?read=never-all-in"], 10)
    with pytest.raises(ValueError, match="read= is for table strategy files"):
        pe.Strategy(f"blueprint:{heads_up}?read=never-all-in")


def test_the_table_preflop_search_is_named_by_its_table_file(tmp_path):
    # "pfsearch:<file>" plays a table strategy file with the preflop search of pots of two
    # (engine/crates/search, table_preflop; the Rust tests check its play). In run_match and
    # Strategy alike: a file that can't be loaded is an error naming it, with any of the
    # blueprint's options; a heads-up file and an unknown read rule are refused.
    missing = tmp_path / "missing.bps"
    for suffix in ("", f"?tables={tmp_path}", "?read=never-all-in&map=1", "?map=1"):
        name = f"pfsearch:{missing}{suffix}"
        with pytest.raises(ValueError, match=r"missing\.bps"):
            pe.run_match(["tag", name], 10)
        with pytest.raises(ValueError, match=re.escape(name)):
            pe.run_match(["tag", name], 10)
        with pytest.raises(ValueError, match=re.escape(name)):
            pe.Strategy(name)
    with pytest.raises(ValueError, match="never-all-in"):
        pe.run_match(["tag", f"pfsearch:{missing}?read=sometimes"], 10)
    with pytest.raises(ValueError, match="never-all-in"):
        pe.Strategy(f"pfsearch:{missing}?read=sometimes")
    heads_up = tmp_path / "heads_up.bps"
    _strategy_header(heads_up)
    for opened in (lambda n: pe.run_match(["tag", n], 10), pe.Strategy):
        with pytest.raises(ValueError, match="pfsearch: is for table strategy files"):
            opened(f"pfsearch:{heads_up}")
    assert not any(a.startswith("pfsearch") for a in pe.agents())


def test_the_table_preflop_search_takes_its_settings_after_the_other_options(tmp_path):
    # The preflop search's own options (search::table_preflop::OPTION_KEYS: pf-trigger,
    # pf-target, pf-iters, pf-leaf-choice, pf-play, pf-floor, pf-leaf) come after a pfsearch:
    # name's others; the file is still the one named, and a bad value is refused before it is
    # opened, in run_match and Strategy alike.
    missing = tmp_path / "missing.bps"
    for suffix in ("?pf-iters=1600", "?read=never-all-in&map=1&pf-trigger=0.25&pf-floor=0.02",
                   f"?map=1&pf-leaf={tmp_path / 'other.pfleaf'}&pf-play=final"):
        name = f"pfsearch:{missing}{suffix}"
        for opened in (lambda n: pe.run_match(["tag", n], 10), pe.Strategy):
            with pytest.raises(ValueError, match=r"missing\.bps"):
                opened(name)
    for bad, why in (("pf-iters=0", "positive"), ("pf-play=last", "average or final"),
                     ("pf-floor=1", "strictly between"), ("pf-iters=1&map=1", "come last"),
                     ("pf-iters=1&pf-iters=2", "twice")):
        for opened in (lambda n: pe.run_match(["tag", n], 10), pe.Strategy):
            with pytest.raises(ValueError, match=why):
                opened(f"pfsearch:{missing}?map=1&{bad}")


def test_the_six_max_searcher_is_named_by_its_table_file(tmp_path):
    # "search6:<file>[?options]" is Mark 4's six-max searcher on a table strategy file
    # (Phase 8b, engine/crates/search, seat6 and six; the Rust tests check its play, and
    # `search table-match` seats it on built tables). In run_match and Strategy alike: a file
    # that can't be loaded is an error naming it, with any of its options in any order (the
    # multiway search's and the leaf tables' among them); a heads-up file, an unknown or
    # repeated option, an unknown read rule or leaf option, and a multiway option without the
    # multiway search are refused.
    missing = tmp_path / "missing.bps"
    for suffix in ("", f"?tables={tmp_path}", "?iters=40/30/100&read=never-all-in&map=1",
                   f"?leaf={tmp_path}/x.leaf&work=none/none/9&min=16",
                   "?leaf-choice=opponent&read=never-all-in&leaf-values=f16",
                   "?mturn=river&miters=4096/4096/8192&multi=average&mthreads=2"):
        name = f"search6:{missing}{suffix}"
        with pytest.raises(ValueError, match=re.escape(name)):
            pe.run_match(["tag", name], 10)
        with pytest.raises(ValueError, match=r"missing\.bps"):
            pe.Strategy(name)
    for bad, says in (("?read=sometimes", "never-all-in"), ("?clock=8", "the options are"),
                      ("?iters=40/30", "flop/turn/river"), ("?map=1&map=0", "twice"),
                      ("?miters=1/2/3", "needs multi=average or multi=final"),
                      ("?leaf-values=f8", "f32 or f16"), ("?leaf-choice=me", "both or opponent")):
        with pytest.raises(ValueError, match=says):
            pe.run_match(["tag", f"search6:{missing}{bad}"], 10)
        with pytest.raises(ValueError, match=says):
            pe.Strategy(f"search6:{missing}{bad}")
    heads_up = tmp_path / "heads_up.bps"
    _strategy_header(heads_up)
    with pytest.raises(ValueError, match="search6: is for table strategy files"):
        pe.run_match(["tag", f"search6:{heads_up}"], 10)
    with pytest.raises(ValueError, match="search6: is for table strategy files"):
        pe.Strategy(f"search6:{heads_up}")
    assert not any(a.startswith("search6") for a in pe.agents())


def test_a_match_from_python_adds_up_and_repeats():
    report = pe.run_match(["call", "tag"], 3000, seed=7)
    d = report.to_dict()
    assert d["format"] == "pokerscribe-arena/1" and d["config"]["lineup"] == [0, 1]
    assert d["hands"] == 6000 and d["replays_per_deal"] == 2 and d["config"]["duplicate"]
    call, tag = d["results"]
    assert (call["agent"], tag["agent"]) == ("call", "tag")
    assert call["bb_per_100"] == -tag["bb_per_100"] and tag["bb_per_100"] > 4 * tag["se"]
    assert [s["position"] for s in tag["by_seat"]] == ["BTN/SB", "BB"]
    assert report.result("tag") == tag and report.result(0) == call and report.result("nobody") is None
    # the same seed, any number of threads: the same match to the last bit; another seed differs
    assert _same_match(report, pe.run_match(["call", "tag"], 3000, seed=7, threads=1))
    assert _same_match(report, pe.run_match(["call", "tag"], 3000, seed=7, threads=3))
    assert not _same_match(report, pe.run_match(["call", "tag"], 3000, seed=8))
    plain = pe.run_match(["call", "tag"], 3000, seed=7, duplicate=False, all_in_equity=False).to_dict()
    assert plain["hands"] == 3000 and plain["scoring"] == "actual chips"
    six = pe.run_match(["call", "tag"], 500, seed=7, players=6).to_dict()
    assert six["config"]["lineup"] == [1, 0, 0, 0, 0, 0] and six["hands"] == 3000
    assert pe.run_match(["call", "tag"], 50, lineup=[0, 1, 1]).to_dict()["config"]["lineup"] == [0, 1, 1]
    with pytest.raises(ValueError, match="at least 1 deal"):
        pe.run_match(["call", "tag"], 0)


def test_a_match_from_python_takes_a_rake():
    # The arena command's --rake (Phase 10): K1 is 5% of each pot, at most 3 big blinds, no
    # flop no drop. Every result is net of it: per seat held, what the agents win and what
    # the house takes add up to nothing, after all-in equity and in real chips, and what the
    # seats paid is the house's take. No rake is the match as before, to the bit.
    plain = pe.run_match(["call", "tag"], 1500, seed=7)
    assert _same_match(plain, pe.run_match(["call", "tag"], 1500, seed=7, rake="none"))
    assert "rake" not in plain.to_dict() and "rake" not in plain.to_dict()["config"]
    assert all("rake_paid_bb_per_100" not in r for r in plain.to_dict()["results"])
    for players in (2, 6):
        report = pe.run_match(["call", "tag"], 400, seed=7, players=players, rake="5,3,nfnd")
        d = report.to_dict()
        assert d["config"]["rake"] == {"percent": 5.0, "cap_bb": 3.0, "no_flop_no_drop": True}
        house = d["rake"]
        assert house["structure"] == "5,3,nfnd"
        assert house["bb_per_100_hands"] > 0 and house["raked_hands"] > 0
        assert 0 < house["flop_share"] <= 1
        per_seat = lambda key: sum(r[key] * r["seats"] for r in d["results"]) / players
        for key in ("actual_bb_per_100", "bb_per_100"):
            assert per_seat(key) == pytest.approx(-house["bb_per_100_hands"] / players, abs=1e-6)
        assert per_seat("rake_paid_bb_per_100") == pytest.approx(house["bb_per_100_hands"] / players,
                                                                 abs=1e-6)
        assert "rake 5,3,nfnd" in report.summary()
        assert _same_match(report, pe.run_match(["call", "tag"], 400, seed=7, players=players,
                                                rake="5,3,nfnd", threads=1))
    # A Python agent plays at a raked table as at any other; the rake comes out of the pot.
    class Caller:
        name = "caller"

        def act(self, view):
            return "call" if view.legal_actions().call is not None else "check"

    raked = pe.run_match([Caller(), "tag"], 200, seed=3, rake="5,3,nfnd").to_dict()
    assert raked["rake"]["raked_hands"] > 0 and raked["results"][0]["illegal_actions"] == 0
    assert raked["results"][0]["rake_paid_bb_per_100"] > 0
    for bad in ("5", "5,3,maybe", "101,3", "-1,3", "5,-2"):
        with pytest.raises(ValueError, match="rake: "):
            pe.run_match(["call", "tag"], 10, rake=bad)


def test_a_match_from_python_is_also_scored_with_aivat():
    """AIVAT next to the main figure: the chances of `mixed` and of a Strategy (an LBR chump)
    are known and their decisions corrected; the rule bot's and a Python agent's are not."""
    d = pe.run_match(["tag", "mixed"], 2000, seed=11, stack=2000).to_dict()
    assert d["aivat_scoring"].startswith("AIVAT") and d["config"]["aivat"]["facing"] == "minimum-defense"
    tag, mixed = (r["aivat"] for r in d["results"])
    assert tag["corrected_decisions"] == 0 and tag["unknown_decisions"] > 0
    assert mixed["corrected_decisions"] > 0 and mixed["unknown_decisions"] == 0
    assert mixed["unexplained_decisions"] == 0 and mixed["bb_per_100"] == -tag["bb_per_100"]
    assert abs(mixed["minus_main"]) < 4 * mixed["minus_main_se"]
    assert abs(mixed["se_ratio"] - mixed["se"] / d["results"][1]["se"]) < 1e-9
    assert "AIVAT" in pe.run_match(["tag", "mixed"], 50, seed=11).summary()
    chump = pe.run_match(["tag", "lbr-random"], 200, seed=11).to_dict()["results"][1]["aivat"]
    assert chump["corrected_decisions"] > 0 and chump["unknown_decisions"] == 0
    python = pe.run_match(["tag", _Watcher("w")], 50, seed=11).to_dict()["results"][1]["aivat"]
    assert python["corrected_decisions"] == 0 and python["unknown_decisions"] > 0
    off = pe.run_match(["tag", "mixed"], 50, seed=11, aivat=False).to_dict()
    assert off["aivat_scoring"] is None and all(r["aivat"] is None for r in off["results"])
    other = pe.run_match(["tag", "mixed"], 50, seed=11, aivat_facing="taken-back", aivat_boards=300)
    assert other.to_dict()["config"]["aivat"] == {"boards": 300, "facing": "taken-back"}
    with pytest.raises(ValueError, match="minimum-defense"):
        pe.run_match(["tag", "mixed"], 10, aivat_facing="nobody")


def test_the_report_saves_prints_and_reads_back(tmp_path):
    report = pe.run_match(["tag", "random"], 200, seed=3)
    assert json.loads(report.to_json()) == report.to_dict()
    path = tmp_path / "match.json"
    report.save(str(path))
    assert json.loads(path.read_text()) == report.to_dict()
    text = report.summary()
    assert text == str(report) and "tag" in text and "random" in text and "BTN/SB" in text
    assert repr(report).startswith("MatchReport(400 hands")


def test_strategies_play_through_the_strategy_hook():
    """LBR's chumps are Strategy implementations; through the adapter they play exactly as the
    arena's bots that do the same thing, so the match is the same to the last bit."""
    for bot, chump in (("call", "lbr-call"), ("fold", "lbr-fold"), ("jam", "lbr-jam")):
        assert _same_match(pe.run_match(["tag", bot], 2000, seed=5, aivat=False),
                           pe.run_match(["tag", chump], 2000, seed=5, aivat=False))
        # AIVAT gives the same figures too (a choice made with chance 1 has no luck to take
        # out), but only the chump's decisions count as corrected: it reports its chances.
        x, y = (pe.run_match(["tag", name], 2000, seed=5).to_dict()["results"] for name in (bot, chump))
        for a, b in zip(x, y):
            assert (a["aivat"]["bb_per_100"], a["aivat"]["se"]) == (b["aivat"]["bb_per_100"], b["aivat"]["se"])
        assert x[1]["aivat"]["corrected_decisions"] == 0 and x[1]["aivat"]["unknown_decisions"] > 0
        assert y[1]["aivat"]["corrected_decisions"] > 0 and y[1]["aivat"]["unknown_decisions"] == 0
    for chump in ("lbr-random", "lbr-call-or-raise"):
        d = pe.run_match(["tag", chump], 2000, seed=5).to_dict()
        assert all(r["illegal_actions"] == 0 for r in d["results"]) and d["results"][0]["bb_per_100"] > 0


class _Watcher:
    """A Python agent that plays random legal actions and checks, at every decision, that
    its view is the hand replayed in the engine with its own cards and the board."""

    def __init__(self, name):
        self.name = name
        self.decisions = self.showdowns_seen = 0
        self.nets = []

    def replay(self, view):
        n = view.num_players
        mine = list(view.hole)
        spare = [c for c in DECK if c not in mine + list(view.board)]
        hole = [mine if s == view.seat else [spare.pop(), spare.pop()] for s in range(n)]
        board = list(view.board) + [spare.pop() for _ in range(5 - len(view.board))]
        h = pe.new_hand(view.starting_stacks, view.small_blind, view.big_blind, view.ante, view.button,
                        hole=hole, board=board)
        for m in view.history():
            h.apply(m["action"], m["amount"])
        return h

    def begin_hand(self, view):
        assert view.history() == [] and view.street == "preflop" and view.net is None and not view.is_over

    def act(self, view):
        h = self.replay(view)
        assert h.current_player == view.seat and h.legal_actions() == view.legal_actions()
        for name in ("street", "board", "stacks", "bets", "committed", "pot", "max_bet", "full_raise", "button",
                     "small_blind_seat", "big_blind_seat", "starting_stacks"):
            assert getattr(h, name) == getattr(view, name), name
        assert view.to_call == (view.legal_actions().call or 0) and len(set(view.hole)) == 2
        others = [s for s in range(view.num_players) if s != view.seat]
        assert view.shown(view.seat) == view.hole and all(view.shown(s) is None for s in others)
        assert [view.is_folded(s) for s in range(view.num_players)] == [h.is_folded(s) for s in range(h.num_players)]
        self.decisions += 1
        legal = view.legal_actions()
        moves = [m for m in ("fold", "check", "call") if getattr(legal, m) not in (False, None)]
        if legal.can_raise:
            moves += ["min", "max"]
        move = moves[view.pick([1.0] * len(moves))]
        if move in ("min", "max"):
            return ("raise" if view.max_bet else "bet", legal.min_raise_to if move == "min" else legal.max_raise_to)
        return move

    def end_hand(self, view):
        assert view.is_over and view.net is not None
        self.nets.append(view.net)
        others = [s for s in range(view.num_players) if s != view.seat]
        showdown = not any(view.is_folded(s) for s in range(view.num_players))
        for s in others:
            shown = view.shown(s)
            assert (shown is not None) == showdown
            if shown:
                assert len(shown) == 2 and not set(shown) & set(view.hole + view.board)
        self.showdowns_seen += showdown


def test_a_python_agent_sees_its_own_cards_and_what_is_public():
    a, b = _Watcher("a"), _Watcher("b")
    d = pe.run_match([a, b], 300, seed=11).to_dict()
    assert [r["agent"] for r in d["results"]] == ["a", "b"]
    assert d["results"][0]["illegal_actions"] == d["results"][1]["illegal_actions"] == 0
    assert a.decisions > 600 and b.decisions > 600 and a.showdowns_seen > 30
    # each hand's two results add up to 0 (heads-up, both see every hand, in the same order)
    assert len(a.nets) == len(b.nets) == 600 and all(x + y == 0 for x, y in zip(a.nets, b.nets))
    # a Python agent against a Rust one; the same seed gives the same match
    first = pe.run_match([_Watcher("w"), "tag"], 200, seed=4)
    assert _same_match(first, pe.run_match([_Watcher("w"), "tag"], 200, seed=4))
    assert first.to_dict()["timing"]["threads"] == 1  # Python agents play on one thread unless asked


def test_a_python_agent_answers_in_any_of_the_forms():
    class Plays:
        def __init__(self, answer):
            self.answer = answer

        def act(self, view):
            return self.answer(view)

    def first_legal(view):
        legal = view.legal_actions()
        return "check" if legal.check else "call"

    d = pe.run_match([Plays(first_legal), "fold"], 50).to_dict()
    assert d["agents"] == ["Plays", "fold"] and d["results"][0]["illegal_actions"] == 0
    # a bet ("bet" or "raise", with the total bet of the street) and a tuple with None
    bettor = Plays(lambda v: ("bet", v.legal_actions().min_raise_to) if v.legal_actions().can_raise
                   else ("call", None) if v.legal_actions().call else "check")
    assert pe.run_match([bettor, "call"], 50).to_dict()["results"][0]["illegal_actions"] == 0
    # an illegal action is the arena's business: replaced by a check or a fold, and counted
    # (so a player whose every answer is illegal scores exactly as the fold bot does)
    illegal = pe.run_match([Plays(lambda v: ("raise", 1)), "call"], 50, seed=6)
    d = illegal.to_dict()
    assert d["results"][0]["illegal_actions"] == 250  # each deal: folds on the button, checks 4 streets in the BB
    assert d["results"][0]["bb_per_100"] == pe.run_match(["fold", "call"], 50, seed=6).result(0)["bb_per_100"]


def test_an_error_in_a_python_agent_stops_the_match():
    class Breaks:
        def __init__(self):
            self.calls = 0

        def act(self, view):
            self.calls += 1
            if self.calls == 5:
                raise RuntimeError("broken on purpose")
            return "check" if view.legal_actions().check else "call"

    broken = Breaks()
    with pytest.raises(RuntimeError, match="broken on purpose"):
        pe.run_match([broken, "tag"], 1000)
    assert broken.calls == 5  # not asked again once it had failed

    class Mumbles:
        def act(self, view):
            return 42

    with pytest.raises(TypeError, match="must return"):
        pe.run_match([Mumbles(), "tag"], 10)
    for bad in ("shove", ("raise",), ("call", 5)):
        with pytest.raises((ValueError, TypeError)):
            pe.run_match([type("Bad", (), {"act": lambda self, v, bad=bad: bad})(), "tag"], 10)


def test_pick_draws_from_the_decisions_random_number():
    picks = []

    class Picker:
        def act(self, view):
            with pytest.raises(ValueError):
                view.pick([0.0, 0.0])
            with pytest.raises(ValueError):
                view.pick([1.0, -1.0])
            picks.append((view.pick([1.0, 1.0, 1.0]), view.pick([1.0, 1.0, 1.0]), view.pick([0.0, 1.0])))
            return "check" if view.legal_actions().check else "call"

    pe.run_match([Picker(), "call"], 100, seed=2)
    assert all(a == b and c == 1 for a, b, c in picks)  # the same decision draws the same number
    assert {a for a, _, _ in picks} == {0, 1, 2}


def test_a_strategy_says_its_chances_for_the_player_to_act(tmp_path):
    """pe.Strategy (Phase 8, B8): LBR's chumps and blueprint files, asked at any State for
    the player to act. The chances are legal, add up to 1, and come from what that player
    sees: other seats' cards and the board still to come change nothing."""
    h = pe.new_hand([10000] * 3, 50, 100, button=0, hole=["AsKd", "7c2h", "9s9d"], board="2c3d4h5s6c")
    call = pe.Strategy("lbr-call")
    assert call.name == "lbr-call" and repr(call) == 'Strategy("lbr-call")'
    assert call.probabilities(h) == [("call", 1.0)]
    h.apply("call"), h.apply("call")
    assert call.probabilities(h) == [("check", 1.0)]  # the big blind, nothing to call
    random_ = pe.Strategy("lbr-random")
    other = pe.new_hand([10000] * 3, 50, 100, button=0, hole=["QsQd", "8c8h", "9s9d"], board="AcKdTh5s6c")
    other.apply("call"), other.apply("call")
    chances = random_.probabilities(h)
    assert chances == random_.probabilities(other)  # seat 2 holds the same cards, nothing public differs
    assert abs(sum(p for _, p in chances) - 1) < 1e-12
    legal = h.legal_actions()
    for move, p in chances:
        assert p > 0 and (legal.allows(move) if isinstance(move, str) else legal.allows(*move))
    assert {m if isinstance(m, str) else m[0] for m, _ in chances} == {"check", "raise"}
    jam = pe.Strategy("lbr-jam").probabilities(h)
    assert jam == [(("raise", legal.max_raise_to), 1.0)]
    while not h.is_terminal:
        h.apply("check" if h.legal_actions().check else "call")
    with pytest.raises(ValueError, match="over"):
        call.probabilities(h)
    with pytest.raises(ValueError, match="can.t say its chances"):
        pe.Strategy("tag")  # an arena bot, not a Strategy
    missing = tmp_path / "missing.bps"
    with pytest.raises(ValueError, match=re.escape(f"blueprint:{missing}")):
        pe.Strategy(f"blueprint:{missing}")
    damaged = tmp_path / "damaged.bps"
    damaged.write_bytes(b"PSBLUEP\nnot a strategy file")
    with pytest.raises(ValueError, match="blueprint:"):
        pe.Strategy(f"blueprint:{damaged}")
