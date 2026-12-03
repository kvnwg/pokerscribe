"""The capture benchmark's own parts: the field scorer, the frame code and the meta scaling
(tools/fieldscore.py, tools/capture_channels.py). Pure functions, no display needed."""
from types import SimpleNamespace

import numpy as np

from app.state.model import Field, GameState, Player
from tools.capture_channels import CELL, DirectChannel, code_strip, read_code, scale_meta
from tools.fieldscore import CORRECT, INCORRECT, MISSING, Tally, score_frame


def _hand(stacks, bets, folded=None, pot=100.0, current=0.0):
    seats = [SimpleNamespace(name=f"P{i}", stack=s, bet=b, folded=(folded or [False] * len(stacks))[i],
                             cards=("Ah", "Kd") if i == 0 else None)
             for i, (s, b) in enumerate(zip(stacks, bets))]
    return SimpleNamespace(seats=seats, pot=pot, current=current, position=lambda i: ["BTN", "SB", "BB"][i])


def _state(players, board=(), hero_cards=(), pot=None):
    st = GameState()
    st.players = players
    st.board = [Field(c, 0.9, "auto") if c else Field(None, 0.3, "auto", guess=None) for c in board]
    st.hero_cards = [Field(c, 0.9, "auto") if not c.startswith("?") else Field(None, 0.3, "auto", guess=c[1:])
                     for c in hero_cards]
    st.pot = Field(pot, 0.9, "auto") if pot is not None else Field()
    return st


def _player(name, anchor, stack, bet=None, hero=False, position=None, in_hand=True):
    p = Player(seat=0 if hero else 1, name=name)
    p.is_hero = hero
    p.anchor = anchor
    p.stack = Field(stack, 0.9, "auto") if stack is not None else Field()
    p.bet = Field(bet, 0.8, "auto") if bet is not None else Field()
    p.position = Field(position, 0.9, "auto") if position else Field()
    p.in_hand = Field(in_hand, 0.9, "auto")
    return p


PLATES = [(100, 400, 80, 30), (100, 100, 80, 30), (400, 100, 80, 30)]


def _score(st, h, view, hero_turn=False, show_bets=True):
    return score_frame(st, None, PLATES, h, view, 1.0, hero_turn, show_bets, lambda s: s.pot.value)


def test_scorer_separates_correct_incorrect_and_missing():
    h = _hand([1000, 950, 800], [0, 20, 40])
    view = SimpleNamespace(phase_play=True, hero_cards=["Ah", "Kd"], board=["2c", "7h", "Ts"], acting=None)
    st = _state([_player("You", (100, 400), 1000, hero=True, position="BTN"),
                 _player("P1", (100, 100), 905, bet=20, position="SB"),  # stack wrong
                 ],  # P2 not found at all
                board=["2c", "7d", "Ts"], hero_cards=["Ah", "?Kd"], pot=100.0)
    by = {f.key: f for f in _score(st, h, view).fields}
    assert by[("seat", 0)].outcome == CORRECT and by[("seat", 2)].outcome == MISSING
    assert by[("stack", 1)].outcome == INCORRECT and by[("stack", 2)].outcome == MISSING
    assert by[("bet", 1)].outcome == CORRECT and by[("bet", 2)].outcome == MISSING
    assert by[("bet", 0)].outcome == CORRECT  # nothing bet, nothing read
    # a card's rank and suit are scored apart; an unlearned card is missing, with its guess shown
    assert by[("board rank", 1)].outcome == CORRECT and by[("board suit", 1)].outcome == INCORRECT
    assert by[("hero rank", 1)].outcome == MISSING and by[("hero rank", 1)].read == "guess K"
    assert by[("pot", 0)].outcome == CORRECT


def test_a_bet_the_layout_never_draws_cant_be_missed():
    h = _hand([1000, 950], [0, 20])
    view = SimpleNamespace(phase_play=True, hero_cards=[], board=[], acting=None)
    st = _state([_player("You", (100, 400), 1000, hero=True, position="BTN"),
                 _player("P1", (100, 100), 950, position="SB")])
    keys = {f.key for f in _score(st, h, view, show_bets=False).fields}
    assert ("bet", 1) not in keys
    keys = {f.key: f.outcome for f in _score(st, h, view, show_bets=True).fields}
    assert keys[("bet", 1)] == MISSING


def test_complete_state_and_tally():
    h = _hand([1000, 950], [0, 0])
    view = SimpleNamespace(phase_play=False, hero_cards=[], board=[], acting=None)
    good = _state([_player("You", (100, 400), 1000, hero=True), _player("P1", (100, 100), 950)])
    bad = _state([_player("You", (100, 400), 1000, hero=True), _player("P1", (100, 100), 9500)])
    t = Tally()
    t.add(_score(good, h, view))
    t.add(_score(bad, h, view))
    assert (t.frames, t.complete) == (2, 1)
    assert t.counts["stack"] == {CORRECT: 3, INCORRECT: 1}
    assert "Complete game states (every field correct): 1/2" in t.table()


def test_frame_code_round_trip_and_scaled():
    for frame in (0, 1, 4242, 65535):
        strip = code_strip(400, frame)
        assert read_code(strip, 1.0) == frame
        big = np.repeat(np.repeat(strip, 2, axis=0), 2, axis=1)  # a 2x (Retina) grab
        assert read_code(big, 2.0) == frame


def test_frame_code_rejects_a_half_drawn_or_missing_strip():
    strip = code_strip(400, 77)
    strip[:, 2 * CELL:4 * CELL] = 128  # cells caught half way between two pictures
    assert read_code(strip, 1.0) is None
    assert read_code(np.zeros((CELL, 400, 3), np.uint8), 1.0) is None


def test_scale_meta_and_direct_channel():
    meta = {"plates": [(100, 50, 80, 20)], "board_boxes": [(10, 20, 30, 40)], "hero_boxes": [],
            "buttons": [("Fold", (1, 2, 3, 4))]}
    m2 = scale_meta(meta, 2.0, 2.0)
    assert m2["plates"] == [(200, 100, 160, 40)] and m2["buttons"] == [("Fold", (2, 4, 6, 8))]
    img = np.full((60, 300, 3), 7, np.uint8)
    out, m, info = DirectChannel().acquire(img, meta)
    assert out is not img and (out == img).all() and m is meta and info.fresh


def test_an_unread_picture_is_missing_never_wrong():
    """A picture the capture refused (or never got) scores as an empty read: what the table shows
    is missing, what it doesn't show is right, nothing is incorrect, so refusing pictures can't
    raise a capture's accuracy."""
    from tools.fieldscore import FALSE_POSITIVE, outcome4, unread_frame

    h = _hand([1000, 950, 800], [0, 20, 40], current=40.0)
    view = SimpleNamespace(phase_play=True, hero_cards=["Ah", "Kd"], board=["2c", "7h", "Ts"], acting=2)
    sc = unread_frame(h, view, PLATES, 1.0, False, True, lambda s: None)
    by = {f.key: f for f in sc.fields}
    assert {f.outcome for f in sc.fields} == {CORRECT, MISSING}
    assert by[("board count", 0)].outcome == MISSING and by[("board count", 0)].read is None
    assert by[("bet", 0)].outcome == CORRECT  # nothing bet, nothing read
    assert by[("bet", 1)].outcome == MISSING and by[("stack", 2)].outcome == MISSING
    assert by[("acting seat", 0)].outcome == MISSING and by[("hero to act", 0)].outcome == CORRECT
    assert not sc.complete and all(outcome4(f) != FALSE_POSITIVE for f in sc.fields)
    # on the hero's turn the amount to call and the turn itself are missing too
    by = {f.key: f for f in unread_frame(h, view, PLATES, 1.0, True, True, lambda s: None).fields}
    assert by[("to call", 0)].outcome == MISSING and by[("hero to act", 0)].outcome == MISSING


def test_truth_fields_are_the_same_whatever_is_read():
    """The fields the truth alone fixes (the base of every rate in tools/capture_stats.py) don't
    depend on the read: an extra seat read, or a bet read on a layout that doesn't draw bets,
    adds a field to the score but not to the base."""
    from tools.fieldscore import truth_keys

    h = _hand([1000, 950, 800], [0, 20, 40], current=40.0)
    view = SimpleNamespace(phase_play=True, hero_cards=["Ah", "Kd"], board=["2c", "7h", "Ts"], acting=2)
    st = _state([_player("You", (100, 400), 1000, hero=True), _player("P1", (100, 100), 950, bet=20),
                 _player("P2", (400, 100), 800, bet=40), _player("Ghost", (700, 700), 10)],
                board=["2c", "7h", "Ts"], hero_cards=["Ah", "Kd"], pot=60.0)
    for show_bets in (True, False):
        base = truth_keys(h, view, PLATES, 1.0, False, show_bets, lambda s: None)
        assert base == truth_keys(h, view, PLATES, 1.0, False, show_bets, lambda s: s.pot.value)
        keys = {f.key for f in _score(st, h, view, show_bets=show_bets).fields}
        assert ("seat", ("extra", 3)) in keys - base  # a false positive: scored, not in the base
        if not show_bets:
            assert ("bet", 1) in keys - base  # a bet read where none is drawn
        assert base <= keys


def test_the_button_is_reported_without_changing_the_field_counts():
    """R13 names the button: it is the position field of the seat that has it, shown as its own
    row and not counted twice."""
    h = _hand([1000, 950, 800], [0, 20, 40])
    view = SimpleNamespace(phase_play=True, hero_cards=["Ah", "Kd"], board=[], acting=None)
    st = _state([_player("You", (100, 400), 1000, hero=True, position="SB"),  # the button is seat 0: wrong
                 _player("P1", (100, 100), 950, bet=20, position="SB"),
                 _player("P2", (400, 100), 800, bet=40, position="BB")], hero_cards=["Ah", "Kd"], pot=100.0)
    t = Tally()
    t.add(_score(st, h, view))
    assert t.button == {INCORRECT: 1}
    assert sum(t.counts["position"].values()) == 3 and t.total()[INCORRECT] >= 1
    table = t.table()
    assert "| button (the button seat's position, counted above) | 1 |" in table
    assert table.index("**all fields**") < table.index("button (the button seat")
