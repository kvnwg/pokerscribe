"""Phase 0 self-test: PokerScribe plays on a demo table of our own and every read is
checked against the truth.

    python tools/selftest.py [--layouts wireframe,green,...] [--hands 30] [--seed 1] [--drop 0.1]
                             [--out DIR] [--fields] [--camera PROFILE[:raw]] [--camera-seed N]

The table is drawn by app/tests/demo_table.py from the simulator's game (tools/simulate.py:
same rules, same bots). After every action a picture of the table is drawn and goes through
exactly what watch mode does with a capture: the reader, the hand tracker, the hand memory
and the advice. When PokerScribe asks to confirm a card, the self-test answers as you would
(so each deck is learned once, as in the app). On your turn the instruction it gives is what
the hero plays. Nothing here touches a real poker client.

Checked on every picture: seats found, stacks, bets, who is still in, the button, your
cards, the board, the pot, whose turn it is. On your turn: the amount to call, and the
instruction against the one PokerScribe gives when it is handed the true table (same maths,
so any difference comes from reading), plus the never-wrong rules from tools/simulate.py
(no fold when checking is free, no WAIT on your turn, raises above the current bet ...).
Off your turn: whether it shows a move instead of WAIT.

--camera PROFILE reads every picture through a simulated camera instead
(tools/capture_channels.py CameraChannel; docs/research/CAPTURE_REQUIREMENTS.md): the picture is
shown full screen to a camera_sim profile (uvc-clean, uvc-mjpeg, phone-nominal, phone-hard, bad),
calibrated once with the chart, and each frame goes through CameraSource, the FrameNormalizer and
the quality gate before the same reader. A frame the gate refuses is never read: it is counted by
reason, scored as an empty read in the field counts (accuracy stays over every picture), and on
your turn it is "picture refused on your turn" (the hero then plays the true table's move).
PROFILE:raw gives the reader the camera's frame unmodified, cut to the table's box, with no gate.
--camera-seed sets the rig (pose, optics, lamp); by default it is --seed.

--drop skips that share of the pictures between your turns (missed captures). Examples of
every kind of mistake are saved to --out with the picture, so they can be replayed.

--interact plays your moves through app/interact (a plan per move, carried out by its runner on
the simulator's buttons, tools/interact_backends.py) instead of making them directly. The game
is the same either way; any move the runner fails to make is counted ("interaction failed").
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import random
import sys
import tempfile
import time
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2  # noqa: E402

from app.poker.advice import advise  # noqa: E402
from app.poker.calculator import pot_for_odds  # noqa: E402
from app.recognition.hand import HandMemory  # noqa: E402
from app.recognition.recognizer import TableRecognizer  # noqa: E402
from app.recognition.tracker import HandTracker  # noqa: E402
from app.state.model import Action, Field, GameState, Player  # noqa: E402
from app.tests.demo_table import Layout, SeatView, TableView, amount_text, for_players, layouts, render  # noqa: E402
from app.vision.card_recognizer import CardRecognizer  # noqa: E402
from app.vision.ocr import FallbackOcr  # noqa: E402
from tools.fieldscore import Tally, close, match_seats, score_frame, unread_frame  # noqa: E402
from tools.simulate import (BB, POSITIONS, SB, TABLES, Hand, Seat, act, bot_decide, check_advice,  # noqa: E402
                            showdown, sim_compute, variant)

NAMES = ["You", "Marlow", "Quinn", "Jasper", "Rhea", "Toby", "Ines", "Otto", "Pia", "Sven"]
TOP_UP_BB = 40  # a player below this many big blinds tops up to 100 between hands


# ---------------------------------------------------------------- PokerScribe
class Scribe:
    """What the app does with each capture while watching."""

    def __init__(self, learned_dir: str):
        cards = CardRecognizer(learned_dir, 0.70, require_learned=True)
        self.rec = TableRecognizer(cards, FallbackOcr("auto"), 0.70)
        self.tracker = HandTracker()
        self.hand = HandMemory()

    def read(self, img):
        res = self.rec.recognize(img)
        info = self.tracker.update(res.state)
        self.hand.update(res.state, [r.box for r in res.board_readings], info.new_hand, res.layout.hand_id)
        with variant(None):
            computed = sim_compute(res.state) if _cards_known(res.state) and not res.state.validate() else {}
            res.state.computed = computed
            adv = advise(res.state, computed, numbers_checked=info.valid)
        return res, info, adv

    def confirm(self, res, truth_hero: List[str], truth_board: List[str]) -> int:
        """Answer "Are these cards right?" the way the user would: teach each unclear card."""
        n = 0
        st = res.state
        for kind, fields, readings, truth in (("hero", st.hero_cards, res.hero_readings, truth_hero),
                                              ("board", st.board, res.board_readings, truth_board)):
            for i, f in enumerate(fields):
                if f.known:
                    continue
                # both are in table order (left to right), as the user sees them
                code = truth[i] if i < len(truth) else None
                if code is None:
                    continue
                r = self._reading(kind, i, readings)
                if r is not None and r.glyphs is not None:
                    self.rec.cards.learn(r.glyphs, code)
                self.hand.confirm(kind, i, code)
                n += 1
        return n

    def _reading(self, kind, i, readings):
        """The card read at that place (board indexes can shift when a card was remembered)."""
        if kind == "hero":
            return readings[i] if i < len(readings) else None
        x = self.hand.board_x(i)
        if x is None:
            return None
        near = [r for r in readings if r is not None and abs(r.center[0] - x) < 0.5 * r.box[2]]
        return near[0] if near else None


def _cards_known(st: GameState) -> bool:
    return len(st.hero_cards) == 2 and all(c.known for c in st.hero_cards) and all(c.known for c in st.board)


# ------------------------------------------------------------------ the game
class Table:
    def __init__(self, seed: int, table: str = "mixed", depth_bb: float = 100.0, players: int = 6):
        self.rng = random.Random(seed)
        styles = ["app"] + self.rng.sample(TABLES[table], 5)
        styles += [self.rng.choice(TABLES[table]) for _ in range(players - 6)]  # more than six
        self.seats = [Seat(st, stack=depth_bb * BB, name=NAMES[i]) for i, st in enumerate(styles[:players])]
        self.button = self.rng.randrange(players)
        self.hand_no = 0
        self.depth = depth_bb

    def top_up(self) -> None:
        for s in self.seats:
            if s.stack < TOP_UP_BB * BB:
                s.stack = self.depth * BB


def view_of(h: Hand, acting: Optional[int], hand_no: int, lay: Layout, phase: str = "play",
            shown: bool = False) -> TableView:
    seats = []
    for i, s in enumerate(h.seats):
        has = phase != "between" and not s.folded
        tag = None
        if s.last is not None and phase == "play":
            tag = {"fold": "Fold", "check": "Check", "call": "Call", "raise": "Raise", "bet": "Bet",
                   "all-in": "All in"}[s.last.kind]
            if s.last.kind == "raise" and not h.board and h.current <= BB:
                tag = "Raise"
        seats.append(SeatView(s.name, round(s.stack, 2), round(s.bet, 2), has_cards=has, all_in=s.all_in,
                              shown=tuple(s.cards) if shown and has and i != 0 else None, tag=tag))
    hero = list(h.seats[0].cards) if phase != "between" and not h.seats[0].folded else []
    buttons: List[str] = []
    if acting == 0:
        buttons = hero_buttons(h, lay)
    return TableView(seats, hero, list(h.board) if phase != "between" else [], h.pot_before, h.button,
                     acting, buttons, hand_no, timer_left=0.3 + 0.6 * ((hand_no * 7 + len(h.log)) % 10) / 10)


def hero_buttons(h: Hand, lay: Layout) -> List[str]:
    s = h.seats[0]
    to_call = h.current - s.bet
    long = lay.button_labels == "long"
    total = s.stack + s.bet

    def money(x: float) -> str:
        return amount_text(x, lay)

    if to_call > 0:
        if to_call >= s.stack:
            return ["Fold", f"All in {money(s.stack)}" if long else f"Call {money(s.stack)}"]
        out = ["Fold", f"Call {money(to_call)}"]
        min_to = min(total, h.current + h.min_raise)
        out.append(f"Raise to {money(min_to)}" if long else "Raise")
        return out
    out = ["Check"]
    if h.current > 0:
        out.append(f"Raise to {money(min(total, h.current + h.min_raise))}" if long else "Raise")
    else:
        out.append(f"Bet {money(min(total, BB))}" if long else "Bet")
    return out


# --------------------------------------------------------------- the truth
def truth_state(h: Hand, tags: bool = False) -> GameState:
    """The table as it really is, in the shape the advice reads it (what is on screen only:
    no opponents' cards, and last actions only on a layout that shows them)."""
    players = []
    for i, s in enumerate(h.seats):
        p = Player(seat=i, is_hero=i == 0, position=Field.manual(h.position(i)),
                   stack=Field.manual(round(s.stack, 2)), bet=Field.manual(round(s.bet, 2)),
                   in_hand=Field.manual(not s.folded), name=s.name)
        if tags and s.last is not None:
            p.last_action = Field.manual(Action(s.last.kind))  # a tag shows the word, not the amount
        players.append(p)
    st = GameState(hero_cards=[Field.manual(c) for c in h.seats[0].cards], board=[Field.manual(c) for c in h.board],
                   players=players)
    st.street = Field.manual({0: "preflop", 3: "flop", 4: "turn", 5: "river"}[len(h.board)])
    st.pot = Field.manual(h.pot_before)
    st.blinds = Field.manual((SB, BB))
    me = h.seats[0]
    to_call = max(0.0, h.current - me.bet)
    st.to_call = Field.manual(min(to_call, me.stack))
    acts = [Action("fold"), Action("call", min(to_call, me.stack))] if to_call > 0 else [Action("check")]
    if me.stack > to_call:
        acts.append(Action("raise" if h.current > 0 else "bet"))
    st.available_actions = Field.manual(acts)
    st.hero_to_act = Field.manual(True)
    return st


def reference_advice(h: Hand, tags: bool = False):
    st = truth_state(h, tags)
    with variant(None):
        computed = sim_compute(st)
        st.computed = computed
        return advise(st, computed, numbers_checked=True)


# ----------------------------------------------------------------- checking
class Report:
    def __init__(self, name: str, out: Optional[str], unit: float = 1.0):
        self.name = name
        self.out = out
        self.unit = unit  # amounts on screen are the game's times this
        self.c: Counter = Counter()
        self.examples: Dict[str, List[dict]] = defaultdict(list)
        self.saved = 0
        self.log = None
        self.show_bets = True  # whether the layout draws bets (a bet not drawn can't be missed)
        self.tally = Tally()  # every field: correct, incorrect or missing (tools/fieldscore.py)
        self.quality: list = []  # each camera frame's quality (CaptureInfo.quality), camera channels
        if out:
            os.makedirs(out, exist_ok=True)
            self.log = open(os.path.join(out, "frames.jsonl"), "a")

    def bad(self, kind: str, img, detail: str, extra: Optional[dict] = None) -> None:
        self.c[kind] += 1
        ex = self.examples[kind]
        if len(ex) >= 4:
            return
        item = {"detail": detail}
        if extra:
            item.update(extra)
        if self.out and img is not None:
            self.saved += 1
            path = os.path.join(self.out, f"{kind.replace(' ', '_')}_{len(ex)}.png")
            cv2.imwrite(path, img)
            item["image"] = path
        ex.append(item)


def scaled(adv, unit: float):
    """The instruction in the game's chips (the table draws every amount times `unit`)."""
    if unit == 1.0 or adv.amount is None:
        return adv
    out = copy.copy(adv)
    out.amount = adv.amount / unit
    return out


def check_frame(rep: Report, img, meta, h: Hand, view: TableView, res, info, adv, hero_turn: bool):
    """Count the mistakes on this picture; returns its field-by-field score."""
    st: GameState = res.state
    rep.c["frames"] += 1
    score = score_frame(st, res.layout, meta["plates"], h, view, rep.unit, hero_turn, rep.show_bets, pot_for_odds)
    rep.tally.add(score)
    u = rep.unit
    plates = meta["plates"]
    seat_of = match_seats(st, plates)
    found = set(seat_of.values())
    missing = [i for i in range(len(h.seats)) if i not in found]
    if missing:
        rep.bad("seat not found", img, f"seats {missing} ({', '.join(h.seats[i].name for i in missing)})")
    if len(st.players) > len(h.seats) or len(seat_of) < len([p for p in st.players if p.is_hero or p.anchor]):
        rep.bad("extra seat", img, f"{len(st.players)} players read: {[p.name for p in st.players]}")
    for k, p in enumerate(st.players):
        i = seat_of.get(k)
        if i is None:
            continue
        s = h.seats[i]
        if p.stack.known and not close(float(p.stack.value) / u, s.stack):
            rep.bad("stack wrong", img, f"{s.name}: read {p.stack.value} ({p.stack.source}), true {s.stack:g}")
        elif not p.stack.known:
            rep.c["stack unknown"] += 1
        if view.phase_play and p.bet.known and not close(float(p.bet.value) / u, s.bet):
            rep.bad("bet wrong", img, f"{s.name}: read {p.bet.value} ({p.bet.source}), true {s.bet:g}")
        if view.phase_play and i != 0 and p.in_hand.known and bool(p.in_hand.value) == s.folded:
            rep.bad("in hand wrong", img, f"{s.name}: read in hand={p.in_hand.value}, folded={s.folded}")
        if view.phase_play and p.position.known and p.position.value != h.position(i):
            rep.bad("position wrong", img, f"{s.name}: read {p.position.value}, true {h.position(i)}")
    if view.phase_play and not h.seats[0].folded:
        for kind, fields, truth in (("hero card", st.hero_cards, view.hero_cards), ("board card", st.board, view.board)):
            got = [f.value for f in fields if f.known]
            wrong = [g for g in got if g not in truth]
            if wrong:
                rep.bad(f"{kind} wrong", img, f"read {[f.value for f in fields]}, true {truth}")
        if len(st.board) != len(view.board):
            rep.bad("board count wrong", img, f"read {len(st.board)} cards, true {len(view.board)}")
        pot = pot_for_odds(st)
        if pot is not None and not close(pot / u, h.pot):
            rep.bad("pot wrong", img, f"read {pot:g} (pot {st.pot.value}, includes bets {st.pot_includes_bets}), "
                    f"true {h.pot:g}")
    # whose turn: the seat with the timer bar or glow
    lay = res.layout
    if view.phase_play and view.acting is not None:
        rep.c["turns shown"] += 1
        if lay.acting_seat is None:
            rep.c["acting seat not read"] += 1
        else:
            cx, cy = lay.seats[lay.acting_seat].center
            seat = min(range(len(plates)), key=lambda i: (plates[i][0] - cx) ** 2 + (plates[i][1] - cy) ** 2)
            if seat != view.acting:
                rep.bad("acting seat wrong", img, f"read {h.seats[seat].name}, true {h.seats[view.acting].name}")
    elif lay.acting_seat is not None:
        rep.bad("acting seat when nobody acts", img, f"read seat {lay.acting_seat}")
    if hero_turn:
        rep.c["your turns"] += 1
        if not (st.hero_to_act.known and st.hero_to_act.value):
            rep.bad("your turn missed", img, f"hero_to_act={st.hero_to_act.value}")
        true_call = min(max(0.0, h.current - h.seats[0].bet), h.seats[0].stack)
        if st.to_call.known and not close(float(st.to_call.value) / u, true_call):
            rep.bad("to call wrong", img, f"read {st.to_call.value} ({st.to_call.source}), true {true_call:g}")
        elif not st.to_call.known:
            rep.c["to call unknown"] += 1
    elif view.phase_play and view.acting is not None and h.seats[0].cards and not h.seats[0].folded:
        rep.c["their turns"] += 1
        if st.hero_to_act.known and st.hero_to_act.value:
            rep.bad("their turn read as yours", img, f"acting {h.seats[view.acting].name}")
        if adv.action not in ("wait", "unknown"):
            rep.c["move shown on their turn"] += 1
            if len(rep.examples["move shown on their turn"]) < 2:
                rep.bad("move shown on their turn (example)", img, f"{adv.headline}, acting {h.seats[view.acting].name}")
                rep.c["move shown on their turn (example)"] -= 1
    if rep.log:
        rep.log.write(json.dumps({"layout": rep.name, "hand": view.hand_no, "board": len(view.board),
                                  "acting": view.acting, "advice": adv.headline, "track": info.valid,
                                  "state": st.to_json()}, default=str) + "\n")
    return score


def refused_frame(rep: Report, meta, h: Hand, view: TableView, hero_turn: bool, cap):
    """A picture the capture refused: counted by reason and scored as an empty read (nothing was
    read, so each field is missing except where the table shows nothing)."""
    rep.c["frames"] += 1
    rep.c["pictures refused by the capture"] += 1
    for r in (cap.refused if cap is not None else []):
        rep.c[f"refused: {r}"] += 1
    if hero_turn:
        rep.c["your turns"] += 1
        rep.bad("picture refused on your turn", None, ", ".join(cap.refused) if cap is not None else "")
    score = unread_frame(h, view, meta["plates"], rep.unit, hero_turn, rep.show_bets, pot_for_odds)
    rep.tally.add(score)
    return score


def judge_decision(rep: Report, img, h: Hand, adv, ref) -> None:
    stats = {"problems": Counter(), "examples": []}
    check_advice(h, 0, adv, stats)
    for p, n in stats["problems"].items():
        rep.bad(f"never-wrong rule: {p}", img, f"{adv.headline} ({adv.reason}); truth would say {ref.headline}")
    rep.c["decisions"] += 1
    if adv.action == ref.action and (adv.amount is None or ref.amount is None or close(adv.amount, ref.amount)):
        rep.c["same instruction"] += 1
        return
    kind = "different amount" if adv.action == ref.action else "different instruction"
    rep.bad(kind, img, f"read: {adv.headline} ({adv.reason}) | truth: {ref.headline} ({ref.reason})")


# ------------------------------------------------------------------- play
def applied_move(h: Hand, kind: str, to: float) -> Tuple[str, float]:
    """The move act() really makes from (kind, to): a fold when checking is free is a check, a
    raise is at least the minimum and at most your chips, and a raise you can't make is a call."""
    s = h.seats[0]
    to_call = h.current - s.bet
    if kind == "fold" and to_call <= 0:
        return "check", 0.0
    if kind == "check" and to_call > 0:
        return "fold", 0.0
    if kind == "raise":
        to = min(max(to, h.current + h.min_raise), s.stack + s.bet)
        if to <= h.current:
            return "call", 0.0
        return ("bet" if h.current == 0 else "raise"), to
    return kind, 0.0


def hero_move(h: Hand, adv) -> Tuple[str, float]:
    """What the hero does when following the instruction (as tools/simulate.py)."""
    s = h.seats[0]
    to_call = h.current - s.bet
    total = s.stack + s.bet
    if adv.action in ("bet", "raise"):
        to = adv.amount
        if to is None:
            to = h.current * 3 if h.current > 0 else max(BB, 2 / 3 * h.pot)
        return "raise", min(total, to)
    if adv.action == "all-in":
        return ("call", 0.0) if adv.headline.startswith("CALL") else ("raise", total)
    if adv.action == "call":
        return ("call", 0.0) if to_call > 0 else ("check", 0.0)
    return ("check", 0.0) if to_call <= 0 else ("fold", 0.0)


class Run:
    def __init__(self, lay: Layout, seed: int, out: Optional[str], drop: float, players: int = 6,
                 interact: bool = False, channel=None, on_frame=None, hero_follows_truth: bool = False):
        self.lay = lay
        self.table = Table(seed, players=players)
        self.rep = Report(lay.name, out, lay.unit)
        self.rep.show_bets = lay.show_bets
        # how each drawn picture reaches the reader: None reads the picture as drawn. A channel
        # (tools/capture_channels.py) returns (picture, meta, info) as some capture path saw it.
        self.channel = channel
        # called after every picture is read and checked (tools/capture_diag.py)
        self.on_frame = on_frame
        # True: the hero plays the true table's instruction, not the one read, so every capture
        # channel sees the same pictures in the same order (what was read is still judged)
        self.hero_follows_truth = hero_follows_truth
        self.read_seconds = 0.0  # the last picture's read, confirmations included
        self.cpu_seconds = 0.0  # the last picture's capture and read, CPU time
        self.learned = tempfile.mkdtemp(prefix="selftest-learned-")
        self.scribe = Scribe(self.learned)
        self.drop = drop
        self.rng = random.Random(seed * 13 + 5)
        self.runner = self.buttons = None
        if interact:
            from app.interact import Runner, Settings
            from tools.interact_backends import SimBackend

            self.buttons = SimBackend()
            log = os.path.join(out, "interact.jsonl") if out else None
            self.runner = Runner(self.buttons, Settings(call_timeout=10.0, verify_timeout=1.0, log_path=log))

    def hero_plays(self, h: Hand, img, kind: str, to: float) -> None:
        """Your move: made directly, or through app/interact with --interact."""
        if self.runner is None:
            act(h, 0, kind, to)
            return
        from app.interact import PlanError, plan_for_move
        from tools.interact_backends import TURN_OVER

        move, amount = applied_move(h, kind, to)
        self.buttons.open_turn(h)
        self.rep.c["moves through app/interact"] += 1
        made = self.buttons.moves
        try:
            # repr: the amount typed is read back as exactly the same number
            plan = plan_for_move(move, amount, self.buttons.targets(), expect=TURN_OVER, money=repr)
            out = self.runner.run(plan)
            problem = "" if out.ok else f"{plan.label}: {out.status}, {out.reason}"
        except PlanError as exc:
            problem = f"{move} {amount:g}: {exc}"
        if problem:
            self.rep.bad("interaction failed", img, problem)
            if self.buttons.moves == made:
                act(h, 0, kind, to)  # the self-test makes the move itself, so the game goes on

    def frame(self, h: Hand, acting: Optional[int], phase: str = "play", shown: bool = False, must: bool = False):
        view = view_of(h, acting, self.table.hand_no, self.lay, phase, shown)
        view.phase_play = phase == "play"
        if not must and acting != 0 and self.drop and self.rng.random() < self.drop:
            self.rep.c["pictures skipped"] += 1
            return None
        drawn, drawn_meta = render(view, self.lay)
        c = time.process_time()
        if self.channel is None:
            img, meta, cap = drawn, drawn_meta, None
        else:
            img, meta, cap = self.channel.acquire(drawn, drawn_meta)
        hero_turn = acting == 0
        if cap is not None and cap.quality:
            self.rep.quality.append(cap.quality)
        if img is None:  # the capture refused the picture (a camera frame the quality gate turned down)
            self.read_seconds = 0.0
            self.cpu_seconds = time.process_time() - c
            score = refused_frame(self.rep, meta, h, view, hero_turn, cap)
            if self.on_frame is not None:
                self.on_frame(self, drawn, drawn_meta, None, meta, cap, h, view, None, None, None, score, hero_turn)
            return None, None
        t = time.perf_counter()
        res, info, adv = self.read_picture(self.scribe, img, view, h, hero_turn, phase)
        self.read_seconds = time.perf_counter() - t
        self.cpu_seconds = time.process_time() - c  # capture and read, all threads of this process
        score = check_frame(self.rep, img, meta, h, view, res, info, adv, hero_turn)
        if self.on_frame is not None:
            self.on_frame(self, drawn, drawn_meta, img, meta, cap, h, view, res, info, adv, score, hero_turn)
        return img, adv

    def read_picture(self, scribe, img, view, h: Hand, hero_turn: bool, phase: str):
        """Read one picture as the app does, answering "Are these cards right?" as you would."""
        res, info, adv = scribe.read(img)
        if hero_turn and adv.action == "unknown" and adv.headline.startswith("CONFIRM"):
            n = scribe.confirm(res, view.hero_cards, view.board)
            self.rep.c["cards confirmed"] += n
            res, info, adv = scribe.read(img)  # the app reads again after you confirm
        elif not hero_turn and any(not f.known and f.guess for f in res.state.hero_cards + res.state.board) \
                and phase == "play" and not h.seats[0].folded:
            # off your turn you'd confirm too (the yellow message is up): do it now
            self.rep.c["cards confirmed"] += scribe.confirm(res, view.hero_cards, view.board)
        return res, info, adv

    def betting_round(self, h: Hand, first: int) -> None:
        n = len(h.seats)
        order = [(first + k) % n for k in range(n)]
        while True:
            moved = False
            for i in order:
                s = h.seats[i]
                if s.folded or s.all_in:
                    continue
                if len(h.active()) == 1:
                    return
                if s.acted and s.bet >= h.current:
                    continue
                if all(o.folded or o.all_in for j, o in enumerate(h.seats) if j != i) and s.bet >= h.current:
                    continue
                got = self.frame(h, i)
                if i == 0:
                    img, adv = got
                    ref = reference_advice(h, self.lay.action_tags)
                    if adv is None:  # the capture refused the picture: no instruction was shown
                        adv = ref
                    elif adv.action in ("wait", "unknown"):
                        self.rep.bad("no instruction on your turn", img, f"{adv.headline}: {adv.reason}")
                        adv = ref
                    else:
                        adv = scaled(adv, self.lay.unit)
                        judge_decision(self.rep, img, h, adv, ref)
                    if self.hero_follows_truth:
                        adv = ref
                    kind, to = hero_move(h, adv)
                    self.hero_plays(h, img, kind, to)
                else:
                    kind, to = bot_decide(h, i, self.rng)
                    to = float(round(to))  # play chips: whole amounts
                    act(h, i, kind, to)
                moved = True
            if not moved:
                return

    def play_hand(self) -> None:
        t = self.table
        t.top_up()
        n = len(t.seats)
        t.button = (t.button + 1) % n
        t.hand_no += 1
        rng = random.Random(self.rng.random())
        deck = __import__("app.poker.hands", fromlist=["DECK"]).DECK[:]
        rng.shuffle(deck)
        for s in t.seats:
            s.bet = s.put_in = 0.0
            s.folded = s.all_in = s.acted = False
            s.last = None
        for k, s in enumerate(t.seats):
            s.cards = (deck[2 * k], deck[2 * k + 1])
        board = deck[2 * n: 2 * n + 5]
        h = Hand(t.seats, t.button)
        self.frame(h, None, phase="between")
        sb_i, bb_i = (t.button + 1) % n, (t.button + 2) % n
        for i, amt in ((sb_i, SB), (bb_i, BB)):
            t.seats[i].stack -= amt
            t.seats[i].bet = t.seats[i].put_in = amt
        h.current = BB
        self.betting_round(h, (t.button + 3) % n)
        for cards in (3, 4, 5):
            if len(h.active()) == 1:
                break
            h.pot_before = h.pot
            for s in t.seats:
                s.bet = 0.0
                s.acted = False
                if not s.folded:
                    s.last = None
            h.current = 0.0
            h.min_raise = BB
            h.board = board[:cards]
            if sum(1 for i in h.active() if not t.seats[i].all_in) >= 2:
                first = next(((t.button + k) % n for k in range(1, n + 1)
                              if not t.seats[(t.button + k) % n].folded and not t.seats[(t.button + k) % n].all_in))
                self.betting_round(h, first)
            else:
                self.frame(h, None)  # all in: the cards are dealt with nobody to act
        if len(h.active()) > 1:
            h.board = board[:5]
            h.pot_before = h.pot
            for s in t.seats:
                s.bet = 0.0
            self.frame(h, None, shown=True)  # showdown: cards turned face up
        won = showdown(h)
        for i, w in won.items():
            t.seats[i].stack += w
        h.pot_before = 0.0
        for s in t.seats:
            s.bet = 0.0
        self.frame(h, None, shown=len(h.active()) > 1)  # the pot goes to the winner

    def go(self, hands: int) -> Report:
        try:
            for _ in range(hands):
                self.play_hand()
        finally:
            if self.runner is not None:
                self.runner.close()
        return self.rep


# --------------------------------------------------------------- reporting
ORDER = ["seat not found", "extra seat", "stack wrong", "bet wrong", "in hand wrong", "position wrong",
         "hero card wrong", "board card wrong", "board count wrong", "pot wrong", "acting seat wrong",
         "acting seat when nobody acts", "your turn missed",
         "to call wrong", "their turn read as yours", "no instruction on your turn",
         "picture refused on your turn", "different instruction", "different amount", "interaction failed"]


def summary(rep: Report, fields: bool = False) -> str:
    c = rep.c
    lines = [f"== {rep.name}: {c['frames']} pictures, {c['your turns']} of your turns, "
             f"{c['decisions']} instructions, {c['cards confirmed']} cards confirmed, "
             f"{c['pictures skipped']} pictures skipped"]
    if c["decisions"]:
        lines.append(f"   same instruction as from the true table: {c['same instruction']}/{c['decisions']} "
                     f"({100 * c['same instruction'] / c['decisions']:.0f}%)")
    if c["their turns"]:
        lines.append(f"   a move shown instead of WAIT on someone else's turn: {c['move shown on their turn']}/"
                     f"{c['their turns']}")
    lines.append(f"   stacks unknown: {c['stack unknown']}, to call unknown: {c['to call unknown']}, "
                 f"acting seat not read: {c['acting seat not read']}/{c['turns shown']}")
    if c["moves through app/interact"]:
        lines.append(f"   moves made through app/interact: {c['moves through app/interact'] - c['interaction failed']}/"
                     f"{c['moves through app/interact']}")
    kinds = [k for k in ORDER if c[k]] + sorted(k for k in c if k.startswith("never-wrong") and c[k])
    for k in kinds:
        lines.append(f"   {k}: {c[k]}")
        for ex in rep.examples[k][:3]:
            lines.append(f"      - {ex['detail']}" + (f"  [{os.path.basename(ex['image'])}]" if ex.get("image") else ""))
    if not kinds:
        lines.append("   no mistakes")
    if c["pictures refused by the capture"] or rep.quality:
        reasons = ", ".join(f"{k[len('refused: '):]} {c[k]}" for k in sorted(c) if k.startswith("refused: ") and c[k])
        lines.append(f"   pictures refused by the capture: {c['pictures refused by the capture']}/{c['frames']}"
                     + (f" ({reasons})" if reasons else ""))
    if rep.quality:
        import numpy as np

        blur = np.array([q["blur"] for q in rep.quality])
        glare = np.array([q["glare"] for q in rep.quality])
        lines.append(f"   camera quality: blur median {np.median(blur):.2f} px (max {blur.max():.2f}), "
                     f"glare share max {glare.max():.3f}, exposure median "
                     f"{np.median([q['exposure'] for q in rep.quality]):.2f}")
    t = rep.tally.total()
    if rep.tally.frames:
        lines.append(f"   fields: {sum(t.values())} checked, {t['incorrect']} incorrect, {t['missing']} missing; "
                     f"complete game states {rep.tally.complete}/{rep.tally.frames}")
    if fields:
        lines.append("")
        lines.append(rep.tally.table())
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--layouts", default=",".join(layouts()))
    ap.add_argument("--hands", type=int, default=20)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--drop", type=float, default=0.0)
    ap.add_argument("--out", default=None, help="folder for examples of mistakes (pictures and a log)")
    ap.add_argument("--players", type=int, default=6, help="players at the table (layouts with fewer seat spots "
                                                          "are skipped)")
    ap.add_argument("--interact", action="store_true", help="make your moves through app/interact's runner")
    ap.add_argument("--fields", action="store_true", help="print each field's correct / incorrect / missing counts")
    ap.add_argument("--camera", default=None, help="read through a simulated camera: a camera_sim profile (uvc-clean, "
                                                   "uvc-mjpeg, phone-nominal, phone-hard, bad), :raw for the "
                                                   "unmodified frame")
    ap.add_argument("--camera-seed", type=int, default=None, help="the camera rig's seed (default: --seed)")
    args = ap.parse_args()
    if args.camera:
        from tools.capture_channels import make_channel

        try:
            make_channel(f"camera:{args.camera}")
        except ValueError as exc:
            ap.error(str(exc))
    lays = layouts()
    for name in args.layouts.split(","):
        t0 = time.time()
        lay = for_players(lays[name], args.players)
        if lay is None:
            print(f"== {name}: skipped, it has seats for {len(lays[name].slots)} players")
            continue
        out = os.path.join(args.out, name) if args.out else None
        channel = None
        if args.camera:
            from tools.capture_channels import make_channel

            channel = make_channel(f"camera:{args.camera}", seed=args.seed if args.camera_seed is None
                                   else args.camera_seed)
        rep = Run(lay, args.seed, out, args.drop, args.players, args.interact, channel=channel).go(args.hands)
        print(summary(rep, args.fields))
        print(f"   ({time.time() - t0:.0f} s)")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
