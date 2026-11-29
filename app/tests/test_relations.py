"""The table's rules (app/recognition/relations.py): each one catches what breaks it and lets a
right table through; two reads put together; the result as the advice's GameState."""
import copy

import pytest

from app.recognition.relations import RULES, check, settle
from app.recognition.table_model import ButtonRead, SeatRead, TableRead, Val, to_state


def v(x, conf=0.9):
    return Val(x, conf)


def seat(name, stack, bet, at, bet_at=None, status="in", dealer=False, you=False, turn=False, did=None):
    return SeatRead(name=v(name), stack=v(float(stack)), bet=v(float(bet)), status=v(status), dealer=v(dealer),
                    you=v(you), turn=v(turn), did=v(did) if did else Val(), at=at, bet_at=bet_at)


def table() -> TableRead:
    """Before the flop, four players in an 800 x 600 picture: you (small blind) at the bottom,
    then clockwise the big blind on the left, a raiser at the top, the dealer on the right, who
    called. Your turn: 5 to call."""
    r = TableRead("claude", (800, 600))
    r.money, r.sb, r.bb, r.pot, r.pot_total = v("play"), v(1.0), v(2.0), v(0.0), False
    r.mine, r.mine_at = [v("As"), v("Kh")], (400, 500)
    r.seats = [
        seat("You", 99, 1, (400, 560), (400, 470), you=True, turn=True),
        seat("Marlow", 98, 2, (100, 300), (190, 300)),
        seat("Quinn", 94, 6, (400, 50), (400, 130), did="raise"),
        seat("Rhea", 94, 6, (700, 300), (610, 300), dealer=True, did="call"),
    ]
    r.dealer_at = (660, 345)
    r.buttons = [ButtonRead("fold"), ButtonRead("call", 5.0), ButtonRead("raise", 10.0)]
    r.buttons_conf = 0.9
    r.your_turn = v(True)
    return r


def rules_hit(r):
    return sorted({p.rule for p in check(r)})


def test_a_right_table_breaks_no_rule():
    assert check(table()) == []
    flop = table()
    flop.board, flop.board_at = [v("2c"), v("7d"), v("Jh")], (400, 300)
    for s in flop.seats:
        s.bet = v(0.0)
    flop.pot = v(26.0)
    flop.buttons = [ButtonRead("check"), ButtonRead("bet", 2.0)]
    assert check(flop) == []
    assert len(RULES) >= 20


@pytest.mark.parametrize("change, rule, blamed", [
    (lambda r: r.mine.__setitem__(1, v("Ah")) or r.board.extend([v("Ah"), v("2c"), v("3d")]),
     "each_card_once", {"mine.1", "board.0"}),
    (lambda r: r.board.extend([v("2c"), v("3d")]), "board_count", {"board.0", "board.1"}),
    (lambda r: r.mine.pop(), "two_cards_or_none", {"mine.0"}),
    (lambda r: setattr(r.seats[1], "you", v(True)), "one_you", {"you"}),
    (lambda r: setattr(r.seats[2], "dealer", v(True)), "one_dealer", {"dealer"}),
    (lambda r: setattr(r.seats[2], "turn", v(True)), "one_turn", {"turn"}),
    (lambda r: setattr(r, "your_turn", v(False)), "buttons_on_your_turn", {"buttons", "your_turn"}),
    (lambda r: r.buttons.append(ButtonRead("check")), "check_or_call", {"buttons"}),
    (lambda r: setattr(r.buttons[1], "amount", 50.0), "call_is_the_difference",
     {"buttons", "seats.0.bet", "seats.2.bet"}),
    (lambda r: setattr(r.seats[2], "bet", v(60.0)), "call_is_the_difference", {"buttons", "seats.2.bet"}),
    (lambda r: setattr(r.buttons[2], "amount", 6.0), "raise_goes_above", {"buttons"}),
    (lambda r: setattr(r.seats[0], "stack", v(3.0)), "all_in_is_what_you_have", {"buttons", "seats.0.stack"}),
    (lambda r: setattr(r, "bb", v(20.0)), "blinds_shape", {"sb", "bb"}),
    (lambda r: setattr(r.seats[1], "bet", v(0.5)), "blinds_put_in", {"seats.1.bet", "bb", "dealer"}),
    (lambda r: setattr(r.seats[1], "stack", v(-5.0)), "nothing_negative", {"seats.1.stack"}),
    (lambda r: setattr(r.seats[3], "bet_at", (760, 300)), "bet_toward_the_middle", {"seats.3.bet"}),
    (lambda r: setattr(r.seats[2], "bet_at", (130, 290)), "bet_by_its_seat", {"seats.2.bet"}),
    (lambda r: setattr(r, "dealer_at", (140, 330)), "dealer_by_its_seat", {"dealer"}),
    (lambda r: setattr(r, "mine_at", (420, 90)), "your_cards_at_your_seat", {"mine.0", "you"}),
    (lambda r: setattr(r.seats[2], "name", v("marlow")), "names_differ", {"seats.1.name", "seats.2.name"}),
])
def test_each_rule_catches_what_breaks_it(change, rule, blamed):
    r = table()
    change(r)
    hits = [p for p in check(r) if p.rule == rule]
    assert hits, rules_hit(r)
    assert blamed <= set(sum((p.blame for p in hits), []))


def test_after_the_flop_the_pot_holds_two_big_blinds_and_the_board_lies_in_the_ring():
    r = table()
    r.board, r.board_at = [v("2c"), v("7d"), v("Jh")], (400, 300)
    for s in r.seats:
        s.bet = v(0.0)
    r.buttons = [ButtonRead("check"), ButtonRead("bet", 2.0)]
    r.pot = v(3.0)
    assert "pot_after_the_flop" in rules_hit(r)
    r.pot, r.board_at = v(26.0), (780, 590)
    assert "board_inside_the_seats" in rules_hit(r)


def test_a_seat_with_nothing_left_is_all_in():
    r = table()
    r.seats[2].stack = v(0.0)
    assert "nothing_left_is_all_in" in rules_hit(r)
    r.seats[2].status = v("allin")
    assert "nothing_left_is_all_in" not in rules_hit(r)


def local_of(r: TableRead) -> TableRead:
    out = copy.deepcopy(r)
    out.source = "local"
    return out


def test_two_readers_agreeing_are_near_certain():
    s = settle(table(), local_of(table()))
    assert s.problems == [] and not s.disagreed
    assert s.read.get("seats.2.bet").conf == pytest.approx(0.98) and "buttons" in s.agreed


def test_a_rule_decides_between_the_readers():
    """Claude read Quinn's raise as 60 (a 6 with a 0 too many): the call button says 5, so the
    bet is 6, as the local reader read it."""
    claude = table()
    claude.seats[2].bet = v(60.0)
    s = settle(claude, local_of(table()))
    assert s.taken == ["seats.2.bet"] and s.read.get("seats.2.bet").value == 6.0 and s.problems == []
    st = to_state(s.read)
    assert st.to_call.value == 5.0 and [float(p.bet.value) for p in st.players] == [1.0, 2.0, 6.0, 6.0]


def test_a_disagreement_nothing_settles_is_unknown_unless_one_reader_is_sure():
    claude = table()
    claude.seats[1].stack = v(93.0)  # no rule says whether 93 or 98 is right
    s = settle(claude, local_of(table()))
    assert "seats.1.stack" in s.disagreed and not s.read.get("seats.1.stack").conf >= 0.7
    assert not to_state(s.read).players[1].stack.known  # UNKNOWN to the advice
    sure = local_of(table())
    sure.mine[1] = v("Kh", 0.99)  # an exact card shape, confirmed once
    claude.mine[1] = v("Kd")
    s = settle(claude, sure)
    assert s.read.get("mine.1").value == "Kh" and "mine.1" in s.taken
    s = settle(claude, local_of(table()), tie="main")
    assert s.read.get("seats.1.stack").value == 93.0 and s.read.get("seats.1.stack").conf == pytest.approx(0.8)


def test_what_only_one_reader_read_is_used_and_what_still_breaks_a_rule_is_unknown():
    claude = table()
    claude.pot = Val()
    s = settle(claude, local_of(table()))
    assert s.read.get("pot").value == 0.0 and "pot" in s.filled
    claude = table()
    claude.seats[2].bet = v(60.0)
    s = settle(claude)  # nobody to ask: the values the rule blames are UNKNOWN
    assert s.problems and s.read.get("seats.2.bet").conf < 0.7 and s.read.get("buttons").conf < 0.7


def test_the_state_for_the_advice():
    st = to_state(table())
    assert [p.name for p in st.players] == ["You", "Marlow", "Quinn", "Rhea"]  # yours first, clockwise
    assert [p.position.value for p in st.players] == ["SB", "BB", "CO", "BTN"]
    assert st.players[0].is_hero and st.hero_to_act.value is True and st.to_call.value == 5.0
    assert [a.describe() for a in st.available_actions.value] == ["Fold", "Call 5", "Raise to 10"]
    assert st.blinds.value == (1.0, 2.0) and st.street.value == "preflop"
    assert st.players[2].last_action.value.kind == "raise" and st.players[2].last_action.value.amount == 6.0
    assert [c.value for c in st.hero_cards] == ["As", "Kh"] and st.validate() == []


def test_seats_listed_in_any_order_come_out_clockwise_from_yours():
    r = table()
    r.seats = [r.seats[2], r.seats[3], r.seats[0], r.seats[1]]
    r.seats.append(SeatRead(status=v("empty"), at=(150, 80)))
    st = to_state(r)
    assert [p.name for p in st.players] == ["You", "Marlow", "Quinn", "Rhea"]


def test_a_card_the_local_reader_only_guessed_still_counts():
    """The same card from Claude and from the local reader's unsure guess is near certain; two
    different cards are a question for you (UNKNOWN, Claude's card as the guess), never a pick."""
    local = local_of(table())
    local.mine = [v("As", 0.4), v("Kh", 0.4)]  # a deck it hasn't learned yet: guesses only
    s = settle(table(), local)
    assert s.read.get("mine.0").conf == pytest.approx(0.98) and to_state(s.read).hero_cards[0].known
    claude = table()
    claude.mine[1] = v("Kd")  # Claude misread the suit
    st = to_state(settle(claude, local).read)
    assert st.hero_cards[0].value == "As" and not st.hero_cards[1].known and st.hero_cards[1].guess == "Kd"


def test_the_dealer_button_one_seat_off_is_moved_back_whole():
    """Claude put the button one seat on (at Quinn's): the blinds' chips say it's at Rhea's, as
    the local reader read it, so the button moves back and every position is right."""
    claude = table()
    claude.seats[3].dealer, claude.seats[0].dealer = v(False), v(True)  # one seat on, clockwise
    s = settle(claude, local_of(table()))
    assert "dealer" in s.taken and s.read.get("dealer").value == 3 and s.problems == []
    assert [p.position.value for p in to_state(s.read).players] == ["SB", "BB", "CO", "BTN"]
