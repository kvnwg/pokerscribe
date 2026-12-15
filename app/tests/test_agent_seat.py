"""A Rust strategy in the app's seat of the simulator (Phase 8, B8): tools/simulate.py replays
the hand in the rules engine (engine_state), asks the strategy and plays its move
(agent_decision), and tools/compare.py compares it with B0 in the same seat on the same seeds.

Checked here: at every app decision of random hands on the held-out tables the engine's hand
is the simulator's (who acts, the street, folds, stacks and bets to the chip), and the few it
can't follow are named; the move drawn is the one played, the same chips in both; the draws
are keyed, so a strategy against itself is exactly 0 and a hand replayed with it is the same
up to where the variants part; with several processes the comparison is the same.
"""
import copy
import json
import os
import random
import sys

import pytest

pe = pytest.importorskip("pokerscribe_engine", reason="the Rust engine module isn't built (engine/crates/py/README.md)")

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools")


@pytest.fixture(scope="module")
def tools():
    sys.path.insert(0, TOOLS)
    try:
        import compare
        import simulate
    finally:
        sys.path.remove(TOOLS)
    return simulate, compare


def _rough(sim):
    """An app that folds, calls, raises any size and moves all in, so the replay meets every
    kind of hand (decided from the hand's key, so it repeats)."""
    from app.poker.advice import Advice

    def decide(h, me, overrides, st=None):
        rng = random.Random(f"{h.rng_key}/{len(h.spots)}")
        seat = h.seats[me]
        total, to_call, r = seat.stack + seat.bet, h.current - seat.bet, rng.random()
        if r < 0.2:
            return Advice("fold" if to_call > 0 else "check", "X", "")
        if r < 0.5:
            return Advice("call" if to_call > 0 else "check", "X", "")
        if r < 0.6:
            return Advice("all-in", "ALL IN", "", amount=total)
        return Advice("raise", "RAISE", "", amount=min(total, h.current + max(h.min_raise, rng.uniform(0.3, 1.5) * h.pot)))

    return decide


def _hands(sim, compare, tables, n, stacks="even", variant=None, shadow=None, seed=777):
    for table in tables:
        for k in range(n):
            d, r = divmod(k, 6)
            styles, names = sim.seating(table, seed, d, 6)
            st = compare.new_stats(variant, shadow)
            sim.play_hand(styles, d % 6, seed * 100003 + d, 0, 100.0, st, stacks, names, None, k + 1, rotate=r,
                          keyed=True)
            yield st


def test_the_engine_replays_the_simulators_hand(tools, monkeypatch):
    sim, compare = tools
    monkeypatch.setattr(sim, "decision", _rough(sim))
    real = sim.app_decide
    seen = {"decisions": 0, "replayed": 0, "missed": []}

    def check(h, i, budget_ms, stats):
        seen["decisions"] += 1
        try:
            state = sim.engine_state(h, i)
        except sim.Unreplayable as e:
            seen["missed"].append(str(e))
            return real(h, i, budget_ms, stats)
        assert state.current_player == i and state.street == sim.STREETS[len(h.board)]
        assert state.board == h.board and state.hole_cards(i) == list(h.seats[i].cards)
        for j, s in enumerate(h.seats):
            assert abs(state.stacks[j] - s.stack * sim.UNIT) <= 2 * sim.SLIVER
            assert abs(state.bets[j] - s.bet * sim.UNIT) <= 2 * sim.SLIVER
            assert state.is_folded(j) == s.folded
        to_call = h.current - h.seats[i].bet
        legal = state.legal_actions()
        assert legal.check == (to_call <= 1e-9) or (legal.call or 0) <= sim.SLIVER
        seen["replayed"] += 1
        return real(h, i, budget_ms, stats)

    monkeypatch.setattr(sim, "app_decide", check)
    tables = ("heldout", "regulars", "switchers", "wildcards")
    for stacks in ("even", "uneven"):
        for _ in _hands(sim, compare, tables, 300, stacks):
            pass
    assert seen["decisions"] > 4000
    assert len(seen["missed"]) <= seen["decisions"] // 500, seen["missed"]
    assert all("for less than a full raise" in m or "to act on" in m for m in seen["missed"])


def test_a_raise_the_betting_was_not_reopened_for_cant_be_replayed(tools, monkeypatch):
    """Three players: the app opens to 3 big blinds, the small blind calls, the big blind goes
    all in for 3.5 (half a raise short), and the app raises again, which the simulator allows
    and the rules don't. At its next decision the engine can't follow, and a strategy in the
    seat checks (counted). A raise that nobody can answer (all the others all in) is a call."""
    from app.poker.advice import Advice

    sim, compare = tools
    script = {0: [("raise", 6.0), ("raise", 20.0)], 1: [("call", 0.0), ("call", 0.0), ("check", 0.0)],
              2: [("raise", 7.0)]}
    monkeypatch.setattr(sim, "bot_decide", lambda h, i, rng: script[i].pop(0) if script[i] else ("check", 0.0))
    monkeypatch.setattr(sim, "stack_sizes", lambda styles, seed, depth_bb, stacks="even": [100.0, 100.0, 3.5])
    asked = []

    def decision(h, me, overrides, st=None):
        if script[0]:
            kind, to = script[0].pop(0)
            return Advice("raise", "RAISE", "", amount=to)
        asked.append(sim.agent_decision(h, me, "lbr-call"))
        return asked[-1]

    monkeypatch.setattr(sim, "decision", decision)
    stats = compare.new_stats()
    sim.play_hand(["app", "bot", "bot"], 0, 1, 0, 100.0, stats, keyed=True)
    assert asked and asked[0].basis == "agent-fallback" and asked[0].action == "check"
    assert "raises after an all-in for less than a full raise" in asked[0].reason
    # all the others all in: the raise is a call (the simulator gives the extra back)
    state = pe.new_hand([10000, 200, 1000], 50, 100, button=0, hole=["AsKd", "7c2h", "9s9d"], board="2c3d4h5s6c")
    state.apply("raise", 300)
    state.apply("call")  # the small blind all in for 200
    state.apply("raise", 1000)  # the big blind all in
    assert state.current_player == 0 and not state.legal_actions().can_raise
    assert sim._engine_action(state, "raise", 40.0, False) == ("call",)


def _scripted_hand(sim, compare, monkeypatch, bots, app_moves, stacks=None):
    """One three-handed hand, the app on the button: the bots play `bots` ({seat: [moves]},
    then check), the app plays `app_moves` and then asks lbr-call through agent_decision.
    Returns the stats, and the app's instructions from agent_decision with the hand at each."""
    from app.poker.advice import Advice

    monkeypatch.setattr(sim, "bot_decide", lambda h, i, rng: bots[i].pop(0) if bots[i] else ("check", 0.0))
    if stacks is not None:
        monkeypatch.setattr(sim, "stack_sizes", lambda styles, seed, depth_bb, stacks_="even": list(stacks))
    asked = []

    def decision(h, me, overrides, st=None):
        if app_moves:
            kind, to = app_moves.pop(0)
            return Advice(kind, kind.upper(), "", amount=to)
        asked.append((sim.agent_decision(h, me, "lbr-call"), copy.deepcopy(h)))
        return asked[-1][0]

    monkeypatch.setattr(sim, "decision", decision)
    stats = compare.new_stats()
    sim.play_hand(["app", "bot", "bot"], 0, 1, 0, 100.0, stats, keyed=True)
    return stats, asked


def test_a_full_call_matches_the_bet_exactly(tools):
    """Floating point: 22.4799430268625 + (179.87646234935076 - 22.4799430268625) is 2.8e-14
    under 179.87646234935076. A full call must leave the caller's bet equal to the bet it
    calls, or the betting round asks it again for the dust (Phase 8's 13 unreplayable
    decisions, 1 Dec 2026)."""
    sim, _ = tools
    seats = [sim.Seat("app", stack=200.0), sim.Seat("bot", stack=200.0)]
    h = sim.Hand(seats, 0)
    sim.act(h, 0, "raise", 22.4799430268625)
    sim.act(h, 1, "raise", 179.87646234935076)
    sim.act(h, 0, "call", 0.0)
    assert seats[0].bet == h.current == 179.87646234935076
    assert abs(seats[0].put_in - 179.87646234935076) < 1e-9 and abs(seats[0].stack - 20.12353765064924) < 1e-9
    assert h.log[-1][:2] == (0, "call") and h.log[-1][2] > 157


def test_a_closed_round_asks_nobody_again_and_the_engine_follows(tools, monkeypatch):
    """Phase 8's open item (experiments.md, G4: 13 of 11,646 decisions the engine couldn't
    replay, "the engine has seat 0 to act on the flop, the simulator seat 3 on the preflop").
    The app raises to 22.48, the small blind re-raises to 179.88, and the app calls. In floats
    the app's bet was 2.8e-14 under the raise, so the simulator asked it again before the flop
    for that dust while the engine, in whole chips, was already on the flop: the engine
    couldn't follow, and the strategy's fallback (check) became a fold of 179.88 chips. Now the
    round closes and the strategy plays the flop, the turn and the river."""
    sim, compare = tools
    stats, asked = _scripted_hand(sim, compare, monkeypatch,
                                  {1: [("raise", 179.87646234935076)], 2: [("fold", 0.0)]},
                                  [("raise", 22.4799430268625), ("call", None)])
    assert [a.basis for a, _ in asked] == ["agent"] * 3
    assert [len(h.board) for _, h in asked] == [3, 4, 5]
    assert stats["agent"]["unreplayable"] == 0
    assert stats["last"]["final_live"] == (0, 1)
    for _, h in asked:
        assert not any(kind == "call" and 0 < amount < 1e-9 for _, kind, amount, _ in h.log)


def test_a_raise_rounded_to_all_in_ends_the_engines_hand_and_the_app_checks(tools, monkeypatch):
    """The Phase 8 gate's crash (G4, tables-8551-heldout, 1 Dec 2026): a bot raises to 199.996
    of its 200 chips, and the app calls with as many. Rounded to whole engine chips the raise is
    all in, so both are all in there and the engine deals the board out; here both keep 0.004
    chips, so the simulator still plays the flop, the turn and the river between them. A
    strategy in the app's seat was asked at a hand that was over ("the hand is over: nobody is
    to act") and the run stopped. Nothing is left to decide: the app checks to the showdown
    (basis "agent-over", counted)."""
    sim, compare = tools
    stats, asked = _scripted_hand(sim, compare, monkeypatch, {1: [("fold", 0.0)], 2: [("raise", 199.996)]},
                                  [("call", None), ("call", None)])
    assert len(asked) == 3  # the flop, the turn and the river
    for adv, h in asked:
        assert adv.action == "check" and adv.basis == "agent-over"
        assert "the hand is over in the engine: seats [0, 2] are all in there" in adv.reason
        for i in (0, 2):  # a sliver behind here, all in there
            assert not h.seats[i].all_in and 0 < h.seats[i].stack <= sim.SLIVER / sim.UNIT
    assert stats["agent"]["decisions"] == stats["agent"]["hand_over"] == 3
    assert stats["agent"]["unreplayable"] == 0
    last = stats["last"]
    assert len(last["final_board"]) == 5 and last["final_live"] == (0, 2)
    assert abs(last["final_put_in"][0] - 199.996) < 1e-9 and abs(last["final_put_in"][2] - 199.996) < 1e-9


def test_the_app_with_chips_against_a_sliver_checks_every_street(tools, monkeypatch):
    """Uneven stacks: the big blind has 80.0082 chips (4,000 engine chips) and calls the app's
    raise to 80, all in there and 0.0082 behind here. The app keeps 120 chips and the engine's
    hand is over: the app checks on the flop, and on the turn and the river its own checks
    since are no reason the engine can't follow (they add nothing)."""
    sim, compare = tools
    stats, asked = _scripted_hand(sim, compare, monkeypatch, {1: [("fold", 0.0)], 2: [("call", 0.0)]},
                                  [("raise", 80.0)], stacks=[100.0, 100.0, 40.0041])
    assert [(a.action, a.basis) for a, _ in asked] == [("check", "agent-over")] * 3
    assert all("seats [2] are all in there, with 0.41 engine chips" in a.reason for a, _ in asked)
    assert stats["agent"]["hand_over"] == 3 and stats["agent"]["unreplayable"] == 0
    assert stats["last"]["final_live"] == (0, 2) and len(stats["last"]["final_board"]) == 5


def test_the_comparison_names_each_deal_where_the_hand_was_over(tools, monkeypatch):
    """compare.py lists every play in which the strategy met a hand over in the engine, by deck
    and rotation, the replays from the split included (the gate's crash was in one), so a run
    on the cloud names the deal. Here the big blind raises to 199.996 whenever it is limped to:
    in the five rotations where the app isn't the big blind, the strategy calls and meets the
    hand over on the flop, in the first play and in each of the five replays."""
    from app.poker.advice import Advice

    sim, compare = tools

    def bot(h, i, rng):
        if not h.board and h.current == sim.BB and i == sim.blind_seats(h.button, len(h.seats))[1]:
            return "raise", 199.996
        return ("fold", 0.0) if h.current > h.seats[i].bet else ("check", 0.0)

    def decision(h, me, overrides, st=None):
        if sim.agent_name(overrides) is None:
            return Advice("check", "CHECK", "")  # the base: folds to a bet, checks otherwise
        if not h.board:
            return Advice("call", "CALL", "")
        return sim.agent_decision(h, me, "lbr-call")

    monkeypatch.setattr(sim, "bot_decide", bot)
    monkeypatch.setattr(sim, "decision", decision)
    sa, sb, diffs, replayed, extra = compare.paired({}, {"agent": "lbr-call"}, 6, "heldout", 3,
                                                    method="duplicate", resample=6)
    found = extra["hand_over"]
    assert replayed == 5 and {x["deck"] for x in found} == {0} and {x["played"] for x in found} == {"other"}
    rotations = {x["rotation"] for x in found}
    assert len(rotations) == 5
    for r in rotations:
        assert sorted(x["replay"] for x in found if x["rotation"] == r) == [0, 1, 2, 3, 4, 5]
    assert sb["agent"]["hand_over"] == 5 * 3 and sb["agent"]["unreplayable"] == 0  # flop, turn, river


def test_a_hand_the_engine_has_over_for_another_reason_is_named_not_a_crash(tools, monkeypatch):
    """A hand the engine has over while the simulator's isn't, other than by rounding (here the
    river checked round in the engine, the app still to act here): the engine can't follow it
    (Unreplayable), so a strategy in the seat checks (counted) and the run goes on."""
    sim, compare = tools
    seen = []

    def at_the_river(h, me, overrides, st=None):
        from app.poker.advice import Advice

        if len(h.board) == 5 and not seen:
            closed = copy.deepcopy(h)
            closed.log.append((me, "check", 0, 5))  # the river checked round: over in the engine
            with pytest.raises(sim.Unreplayable, match="the engine's hand is over, the simulator has seat 0 to act"):
                sim.engine_state(closed, me)
            seen.append(sim.agent_decision(closed, me, "lbr-call"))
        return Advice("call" if h.current > h.seats[me].bet else "check", "X", "")

    monkeypatch.setattr(sim, "bot_decide", lambda h, i, rng: ("call", 0.0) if h.current > h.seats[i].bet
                        else ("check", 0.0))
    monkeypatch.setattr(sim, "decision", at_the_river)
    sim.play_hand(["app", "bot", "bot"], 0, 1, 0, 100.0, compare.new_stats(), keyed=True)
    assert len(seen) == 1 and seen[0].action == "check" and seen[0].basis == "agent-fallback"


def test_the_move_drawn_is_the_move_played(tools, monkeypatch):
    """At random spots, every kind of move a strategy can make (fold, check, call, the smallest
    raise, the largest, any size): the instruction agent_decision makes of it, played by the
    simulator (app_move, act), puts in the chips the engine's move does, to the chip."""
    sim, compare = tools

    class Scripted:
        """A strategy that answers with one legal move, chosen by the spot's key."""

        def probabilities(self, state):
            legal = state.legal_actions()
            rng = random.Random(repr(state.history()))
            moves = [m for m in ("fold", "check", "call") if legal.allows(m)]
            if legal.can_raise:
                lo, hi = legal.min_raise_to, legal.max_raise_to
                moves += [("raise", lo), ("raise", hi), ("raise", rng.randint(lo, hi))]
            self.move = rng.choice(moves)
            self.state = state
            return [(self.move, 1.0)]

    scripted = Scripted()
    monkeypatch.setattr(sim, "strategy", lambda name: scripted)
    real = sim.app_decide
    kinds = set()

    def check(h, i, budget_ms, stats):
        move = real(h, i, budget_ms, stats)
        assert h.spots[-1]["move"] == move[0]
        played = copy.deepcopy(h)
        sim.act(played, i, *move)
        engine = scripted.state.copy()
        engine.apply(*([scripted.move] if isinstance(scripted.move, str) else scripted.move))
        assert played.seats[i].folded == engine.is_folded(i)
        assert abs(played.seats[i].put_in * sim.UNIT - engine.committed[i]) <= 2 * sim.SLIVER, (move, scripted.move)
        kinds.add(scripted.move if isinstance(scripted.move, str) else
                  "all in" if scripted.move[1] == scripted.state.legal_actions().max_raise_to else "raise")
        return move

    monkeypatch.setattr(sim, "app_decide", check)
    for st in _hands(sim, compare, ("heldout", "wildcards"), 120, variant={"agent": "scripted"}):
        assert st["agent"]["decisions"] > 0 or not st["last"]["spots"]
        assert st["agent"]["unreplayable"] == 0
    assert kinds == {"fold", "check", "call", "raise", "all in"}


def test_a_strategy_against_itself_is_exactly_zero(tools):
    """The same strategy as both variants draws the same numbers at every decision (keyed by
    the hand and the decision), so no hand differs."""
    sim, compare = tools
    agent = {"agent": "lbr-random"}
    sa, sb, diffs, replayed, extra = compare.paired(agent, dict(agent), 60, "heldout", 5, method="duplicate",
                                                    resample=6)
    assert replayed == 0 and diffs == [0.0] * 60 and sa["hands"] == sb["hands"]
    assert sa["agent"]["decisions"] > 100 and sa["agent"]["unreplayable"] == 0


def test_a_hand_replayed_with_the_strategy_is_the_same_up_to_where_they_part(tools):
    """B0 plays with the strategy as its shadow; where they part, the hand played with the
    strategy makes the same moves as B0 up to that decision and another one there."""
    sim, compare = tools
    agent = {"agent": "lbr-random"}
    parted = 0
    base = list(_hands(sim, compare, ("heldout",), 30, variant={}, shadow=agent))
    again = list(_hands(sim, compare, ("heldout",), 30, variant=agent))
    for a, b in zip(base, again):
        if not a["diverged"]:
            continue
        parted += 1
        j = a["last"]["diverge_at"]
        moves = [[(s["move"], s["to_bb"]) for s in st["last"]["spots"]] for st in (a, b)]
        assert moves[0][:j] == moves[1][:j] and moves[0][j] != moves[1][j]
    assert parted > 10


def test_the_comparison_with_a_strategy_is_the_same_on_two_processes(tools):
    sim, compare = tools
    agent = {"agent": "lbr-random"}
    one = compare.run_paired({}, agent, 24, "heldout", 9, method="duplicate", resample=3, jobs=1)
    two = compare.run_paired({}, agent, 24, "heldout", 9, method="duplicate", resample=3, jobs=2)
    assert one[2] == two[2] and one[3] == two[3] and one[4]["resampled"] == two[4]["resampled"]
    assert one[0]["agent"]["decisions"] == two[0]["agent"]["decisions"] > 0


def test_workers_with_the_searcher_start_fresh(tools):
    # A forked worker waits forever at search6's first search (its Rust thread pool isn't
    # copied by a fork), so its workers are spawned and load the strategies themselves.
    _, compare = tools
    context, preload = compare._worker_context(["search6:/x/six.bps?map=1", "blueprint:/x/six.bps"])
    assert context.get_start_method() == "spawn" and not preload
    # The table preflop search too: its flop starts are valued on a Rust thread pool.
    context, preload = compare._worker_context(["pfsearch:/x/six.bps?map=1", "blueprint:/x/six.bps"])
    assert context.get_start_method() == "spawn" and not preload
    context, preload = compare._worker_context(["blueprint:/x/six.bps"])
    assert context.get_start_method() == "fork" and preload
    assert compare._worker_context([]) == (None, False)


def test_spawned_workers_give_the_same_comparison(tools, monkeypatch):
    # The searcher's path: workers that start fresh, each loading the strategy itself, give
    # the comparison hand for hand as one process does.
    import multiprocessing

    sim, compare = tools
    monkeypatch.syspath_prepend(TOOLS)  # a spawned worker imports compare by name
    monkeypatch.setattr(compare, "_worker_context", lambda agents: (multiprocessing.get_context("spawn"), False))
    agent = {"agent": "lbr-random"}
    one = compare.run_paired({}, agent, 24, "heldout", 9, method="duplicate", resample=3, jobs=1)
    two = compare.run_paired({}, agent, 24, "heldout", 9, method="duplicate", resample=3, jobs=2)
    assert one[2] == two[2] and one[3] == two[3] and one[4]["resampled"] == two[4]["resampled"]
    assert one[0]["agent"]["decisions"] == two[0]["agent"]["decisions"] > 0


def test_a_variant_on_the_command_line(tools):
    sim, _ = tools
    assert sim.parse_variant('{"bet_size": 0.5}') == {"bet_size": 0.5}
    assert sim.parse_variant("blueprint:/x/six.bps") == {"agent": "blueprint:/x/six.bps"}
    assert sim.parse_variant("lbr-call") == {"agent": "lbr-call"}
    r0 = "search6:/x/six.bps?read=never-all-in&iters=40/30/100"
    assert sim.parse_variant(r0) == {"agent": r0}
    a = "pfsearch:/x/six.bps?tables=/t/k10&read=never-all-in+near-all-in&map=1"
    assert sim.parse_variant(a) == {"agent": a}
    assert sim.agent_name({"bet_size": 0.5}) is None and sim.agent_name(None) is None


def test_a_table_blueprints_decisions_off_its_tree_are_counted_by_street(tools, monkeypatch):
    # S1b blueprint 2 (PLAN.md, sections 6 and 8): the share of a table blueprint's decisions
    # off its abstract tree, by street. off_tree_note asks the strategy's reading(): no decision
    # point is off the tree. Other strategies, and a heads-up file (reading() refuses it), get
    # no note; count_agent adds the notes up by agent and street.
    import types

    from app.poker.advice import Advice

    sim, compare = tools

    class Reading:
        def __init__(self, name):
            self.name = name

        def reading(self, state):
            if "heads-up" in self.name:
                raise ValueError("reading() is for table blueprints")
            return (None if "off" in self.name else 7), []

    monkeypatch.setattr(sim, "strategy", Reading)
    flop, river = types.SimpleNamespace(board=[1, 2, 3]), types.SimpleNamespace(board=[1, 2, 3, 4, 5])
    assert sim.off_tree_note("blueprint:/x/off.bps", None, flop) == ("blueprint:/x/off.bps", "flop", True)
    assert sim.off_tree_note("blueprint:/x/on.bps", None, river) == ("blueprint:/x/on.bps", "river", False)
    assert sim.off_tree_note("blueprint:/x/heads-up.bps", None, flop) is None
    assert sim.off_tree_note("lbr-random", None, flop) is None
    stats = {}
    for note in (("b:a", "flop", True), ("b:a", "flop", False), ("b:a", "river", False), ("b:c", "preflop", True)):
        adv = Advice("check", "CHECK", "", basis="agent")
        adv.off_tree = note
        sim.count_agent(stats, adv)
    sim.count_agent(stats, Advice("check", "CHECK", "", basis="agent"))  # no note: not counted there
    assert stats["off_tree"] == {"b:a": {"flop": [2, 1], "river": [1, 0]}, "b:c": {"preflop": [1, 1]}}
    assert stats["agent"]["decisions"] == 5
    assert compare.merge_off_tree(stats["off_tree"], None, {"b:a": {"flop": [3, 0]}}) == {
        "b:a": {"flop": [5, 1], "river": [1, 0]}, "b:c": {"preflop": [1, 1]}}


def test_the_saved_run_counts_each_strategys_decisions_by_name(tools, monkeypatch, tmp_path):
    # S1b Route L's free check, item (v): a decision of the searcher's the engine could not
    # replay is told apart from one of the base's. Each instruction agent_decision makes carries
    # its strategy's name; count_agent adds the counts up by name (whichever play the hand was
    # in), the --jobs merge adds them count by count, and compare.py --save keeps them beside
    # their sum with the first such decisions, each naming its strategy.
    from app.poker.advice import Advice

    sim, compare = tools

    def engine_step(h, me, name):  # agent_decision's body without the engine
        move = "call" if h.current > h.seats[me].bet else "check"
        if name == "lbr-call" and len(h.board) == 3:
            return Advice(move, "X", f"{name}: on the flop", basis="agent-fallback")
        return Advice(move, "X", name, basis="agent")

    monkeypatch.setattr(sim, "_agent_decision", engine_step)
    path = tmp_path / "saved.json"
    monkeypatch.setattr(sys, "argv", ["compare.py", "lbr-call", "12", "--base", "lbr-check", "--tables",
                                      "stations", "--seed", "5", "--save", str(path)])
    compare.main()
    t = json.load(open(path))["tables"]["stations"]
    by = t["agent_by_name"]
    assert set(by) == {"lbr-call", "lbr-check"}
    assert by["lbr-check"]["decisions"] > 0 and by["lbr-check"]["unreplayable"] == 0
    assert by["lbr-call"]["decisions"] > by["lbr-call"]["unreplayable"] > 0
    for k in ("decisions", "unreplayable", "hand_over"):
        assert by["lbr-call"][k] + by["lbr-check"][k] == t["agent"][k]
    assert 0 < len(t["agent_examples"]) <= 20
    assert all(x == "lbr-call: on the flop" for x in t["agent_examples"])
    assert compare.merge_agent_counts(by, None, {"lbr-call": {"decisions": 2, "unreplayable": 1}}) == {
        "lbr-call": {k: by["lbr-call"][k] + {"decisions": 2, "unreplayable": 1}.get(k, 0)
                     for k in ("decisions", "unreplayable", "hand_over")},
        "lbr-check": by["lbr-check"]}


def test_the_off_tree_count_is_the_same_on_two_processes(tools, monkeypatch):
    # The --jobs merge adds the workers' off-tree counts cell by cell (a nested dict, not a list).
    sim, compare = tools
    monkeypatch.setattr(sim, "off_tree_note",
                        lambda name, state, h: (name, sim.STREETS[len(h.board)], len(h.spots) % 3 == 0))
    agent = {"agent": "lbr-random"}
    one = compare.run_paired({}, agent, 24, "heldout", 9, method="duplicate", resample=3, jobs=1)
    two = compare.run_paired({}, agent, 24, "heldout", 9, method="duplicate", resample=3, jobs=2)
    assert one[1]["off_tree"] == two[1]["off_tree"]
    assert one[1]["agent_by_name"] == two[1]["agent_by_name"] == {
        "lbr-random": {k: one[1]["agent"].get(k, 0) for k in ("decisions", "unreplayable", "hand_over")}}
    cells = one[1]["off_tree"]["lbr-random"]
    assert set(cells) <= {"preflop", "flop", "turn", "river"} and "preflop" in cells
    assert sum(n for n, _ in cells.values()) == one[1]["agent"]["decisions"]
    assert 0 < sum(off for _, off in cells.values()) < one[1]["agent"]["decisions"]
