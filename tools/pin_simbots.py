"""Record decisions of the simulator's bots for the Rust copy to repeat (engine/crates/arena/src/simbots.rs).

    python tools/pin_simbots.py            # writes engine/crates/arena/tests/data/simbots_pinned.txt
    python tools/pin_simbots.py --check    # asks the file's questions of today's simulate.bot_decide

The bots play each other and a player who acts at random, six-max and heads-up, at 100 big blinds
and at uneven stacks. Every bot decision is recorded with the random numbers it drew (rounded to
four digits, so both copies draw the same; every amount is a whole engine chip, a fiftieth of the
simulator's) until each style has decided at least 1,000 times.
One line a hand:

    stacks|button|hole cards by seat|board|bots by seat, name#number (- for the random player)|hands behind the bots|moves

A move is its seat and f (fold), x (check), c (call) or r and the amount raised to; a bot's own
decision has ~ and its random numbers after it. The held-out styles are here to compare two copies
of their code; no strategy is played against them.
"""
from __future__ import annotations

import argparse
import os
import random
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]

import simulate as sim  # noqa: E402

PATH = os.path.join(ROOT, "engine", "crates", "arena", "tests", "data", "simbots_pinned.txt")
SEED = 1316601  # the exam's tuning range (docs/research/seeds.json, exam-tuning)
EACH = 1000  # decisions a style, at least
MIXES = (("station", "nit", "tag", "lag", "maniac"), ("fish247", "overbettor", "minbettor", "trapper", "mimic"),
         ("switcher", "regular", "wildcard", "trapper", "nit"))


class Draws:
    """A random stream that keeps what it gave, to four digits."""

    def __init__(self, rng):
        self.rng, self.given = rng, []

    def random(self):
        self.given.append(round(self.rng.random(), 4))
        return self.given[-1]


class Given:
    """The random numbers of the file, in order; asking for more is a difference."""

    def __init__(self, numbers):
        self.left = list(numbers)

    def random(self):
        return self.left.pop(0)


def whole(amount: float) -> float:
    """The amount in whole engine chips, so the simulator plays exactly the spots the file asks about."""
    return round(amount * sim.UNIT) / sim.UNIT


def random_move(h, me, budget_ms, stats):
    """The player who acts at random, so the bots see limps, raises of every size and all-ins."""
    r = random.Random(f"pin/{h.rng_key}/{len(h.log)}")
    s = h.seats[me]
    total, to_call = s.stack + s.bet, h.current - s.bet
    x = r.random()
    if to_call > 0 and x < 0.15:
        return "fold", 0.0
    if x < 0.65:
        return ("call" if to_call > 0 else "check"), 0.0
    if x < 0.68:
        return "raise", total
    return "raise", whole(min(total, h.current + max(sim.BB, h.pot * r.uniform(0.2, 1.5))))


def text(move) -> str:
    return {"fold": "f", "check": "x", "call": "c"}.get(move[0]) or f"r{move[1]}"


def record(styles, button, seed, stacks, number):
    """One hand's line and its bots' decisions by style and street, up to the last decision the
    rules engine can follow. The decision itself is the engine's reading of the bot's answer."""
    names = [f"{s}{seed % 5 if s == 'wildcard' else k}" for k, s in enumerate(styles)]
    kept, last, counts, skipped = {}, None, [], 0
    original = sim.bot_decide

    def decide(h, i, rng):
        nonlocal last, skipped
        draws = Draws(rng)
        kind, to = original(h, i, draws)
        to = whole(to)
        if skipped:
            return kind, to
        try:
            state = sim.engine_state(h, i)
            s = h.seats[i]
            chips = min(max(to, h.current + h.min_raise), s.stack + s.bet)  # what simulate.act makes of a raise
            move = sim._engine_action(state, kind, chips, chips >= s.stack + s.bet - 1e-9)
        except (sim.Unreplayable, sim.HandOver):
            skipped += 1
            return kind, to
        k = len(state.history())
        kept[k] = (h.seats[i].style, draws.given)
        last = (state, i, move)
        counts.append((h.seats[i].style, len(h.board)))
        return kind, to

    sim.bot_decide, app = decide, sim.app_decide
    sim.app_decide = random_move
    try:
        stats = sim.defaultdict(list, preflop_first=Counter(), by_pos=sim.defaultdict(list),
                                by_street=sim.defaultdict(list))
        sim.play_hand(styles, button, seed, 0, 100.0, stats, stacks=stacks, names=names, number=number, keyed=True)
    finally:
        sim.bot_decide, sim.app_decide = original, app
    if last is None:
        return None, counts, skipped
    state, seat, move = last
    moves = []
    for k, m in enumerate(state.history() + [None]):
        who, said = (m["seat"], (m["action"], m.get("amount"))) if m else (seat, move)
        moves.append(f"{who}{text(said)}" + (f"~{','.join(map(str, kept[k][1]))}" if k in kept else ""))
    n = len(styles)
    line = "|".join([",".join(map(str, state.starting_stacks)), str(state.button),
                     "".join(c for s in range(n) for c in state.hole_cards(s)),
                     "".join(state.board),
                     ",".join("-" if s == "app" else f"{s}#{sim._bot_number(sim.Seat(s, name=nm))}"
                              for s, nm in zip(styles, names)), str(number), " ".join(moves)])
    return line, counts, skipped


def write(path: str) -> None:
    lines, done, streets, skipped, k = [], Counter(), Counter(), 0, 0
    styles_wanted = [s for s in list(sim.STYLES) + list(sim.HELD_OUT)]
    while min(done[s] for s in styles_wanted) < EACH:
        mix = MIXES[k % 3] if min(done[s] for s in styles_wanted[:5]) < EACH else MIXES[1 + k % 2]
        styles = ["app", *mix] if k % 7 else ["app", mix[k // 7 % 5]]
        line, counts, lost = record(styles, k % len(styles), SEED * 100003 + k, "even" if k % 3 else "uneven", k)
        skipped += lost
        if line is not None and any(done[s] < EACH for s, _ in counts):
            lines.append(line)
            done.update(s for s, _ in counts)
            streets.update(b for _, b in counts)
        k += 1
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write("# tools/pin_simbots.py: do not edit by hand. stacks|button|hole|board|bots|hands behind|moves\n")
        f.write("\n".join(lines) + "\n")
    print(f"{len(lines)} hands, {sum(done.values())} decisions, {dict(done)}\nby board cards {dict(streets)}; "
          f"{skipped} hands cut short where the rules engine can't follow the simulator")


def questions(path: str):
    """Every bot decision of the file: the line's number, style, hand number and random numbers, the
    spot as a simulate.Hand and the seat, and the recorded answer."""
    for no, line in enumerate(open(path), 1):
        if line.startswith("#"):
            continue
        stacks, button, hole, board, bots, number, moves = line.rstrip("\n").split("|")
        stacks = [int(x) / sim.UNIT for x in stacks.split(",")]
        n, button = len(stacks), int(button)
        cards = [hole[i:i + 2] for i in range(0, len(hole), 2)]
        deck = [board[i:i + 2] for i in range(0, len(board), 2)]
        seats = []
        for i, bot in enumerate(bots.split(",")):
            style, _, num = bot.partition("#")
            style = "app" if style == "-" else style
            seats.append(sim.Seat(style, stack=stacks[i], name=f"{style}{num}", cards=(cards[2 * i], cards[2 * i + 1])))
        h = sim.Hand(seats, button, number=int(number))
        for i, amt in zip(sim.blind_seats(button, n), (sim.SB, sim.BB)):
            seats[i].stack, seats[i].bet, seats[i].put_in = seats[i].stack - amt, amt, amt
        h.current = sim.BB
        for move in moves.split(" "):
            body, _, draws = move.partition("~")
            i, kind = int(body[0]), body[1]
            while need_card(h, i):
                h.pot_before, h.current, h.min_raise = h.pot, 0.0, sim.BB
                for s in seats:
                    s.bet, s.acted = 0.0, False
                h.board = deck[:max(3, len(h.board) + 1)]
            if "~" in move:
                yield no, seats[i].style, [float(x) for x in draws.split(",") if x], h, i, body[1:]
            sim.act(h, i, {"f": "fold", "x": "check", "c": "call", "r": "raise"}[kind],
                    int(body[2:]) / sim.UNIT if kind == "r" else 0.0)


def need_card(h, i) -> bool:
    """Whether the street is over before seat i's move: everyone still betting has acted and matched."""
    return len(h.board) < 5 and all(s.folded or s.all_in or (s.acted and s.bet >= h.current - 1e-9) for s in h.seats)


def check(path: str):
    """Today's simulate.bot_decide on the file's questions: decisions by style and the differences."""
    asked, wrong = Counter(), []
    for no, style, draws, h, i, answer in questions(path):
        given = Given(draws)
        kind, to = sim.bot_decide(h, i, given)
        s = h.seats[i]
        said = {"fold": "f", "check": "x", "call": "c"}.get(kind)
        ok = said == answer and not given.left
        if said is None:
            total = s.stack + s.bet
            chips = min(max(to, h.current + h.min_raise), total)
            if answer[0] == "r":
                ok = round(chips * sim.UNIT) == int(answer[1:]) and not given.left
            else:  # a raise that adds nothing, or that the rules don't allow, is a call
                ok = answer in "cx" and not given.left
        asked[style] += 1
        if not ok:
            wrong.append((no, style, answer, kind, to))
    return asked, wrong


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--path", default=PATH)
    a = ap.parse_args()
    if not a.check:
        write(a.path)
    asked, wrong = check(a.path)
    print(f"{sum(asked.values())} decisions checked, {len(wrong)} differ", *wrong[:10], sep="\n")
    return 1 if wrong else 0


if __name__ == "__main__":
    raise SystemExit(main())
