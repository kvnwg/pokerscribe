"""Play heads-up against one of our bots yourself, in the terminal, offline.

    python tools/play_bot.py "blueprint:$HOME/phase6/run1/strategy-512000000.bps?tables=$HOME/abstraction/k200"
    python tools/play_bot.py tag --hands 20          # a simple bot, to try the tool out

The Phase 6 blueprint (it512M) is the strongest bot that fits on an 8 GB Mac. Phase 7's search
plays better still but needs about 40 GB of memory (docs/research/experiments.md, "Phase 7:
the gate run"), so it runs here only on a big machine: "search:<file>?tables=<dir>".

At each of your turns you see your cards, the board, the pot, both stacks and what the bot did,
then type:

    f        fold                 c        check, or call
    r 600    raise to 600         h / p    bet or raise half the pot / the pot
    a        all in               q        stop

Amounts are chips: blinds 50 and 100, and everyone starts every hand with --stack-bb big
blinds (200, the depth the Phase 6 blueprint was trained for: play it at that depth). At the
end: hands played, your result in big blinds, and bb/100 with its standard error. A few hundred
hands say little about who is better (the standard error is large); the arena's bot-against-bot
matches are the measure.

The hands are played by the Rust arena (pokerscribe_engine.run_match), with you as a Python
agent, without the duplicate replay (you would see the same cards twice) and with real
results (no all-in equity). Against our own bots, offline (rule 4).
"""
from __future__ import annotations

import argparse
import math
import os
import random
import sys
from typing import Callable, List, Optional

SMALL_BLIND, BIG_BLIND = 50, 100
NAMES = {"preflop": "Before the flop", "flop": "Flop", "turn": "Turn", "river": "River"}


class Stop(Exception):
    """You typed q (or closed the input)."""


def bb(chips: float) -> str:
    x = chips / BIG_BLIND
    return f"{x:g} bb" if x == int(x) else f"{x:.1f} bb"


def money(chips: float) -> str:
    return f"{int(chips):,} ({bb(chips)})"


class You:
    """You, as a Python agent in the arena: each decision is asked in the terminal."""

    name = "you"

    def __init__(self, ask: Callable[[str], str] = input, say: Callable[[str], None] = print) -> None:
        self.ask, self.say = ask, say
        self.nets: List[float] = []  # your result of each hand, in chips
        self._seen = 0
        self._street = ""
        self._bet_on_street = False

    # ------------------------------------------------------------------ the arena's calls
    def begin_hand(self, view) -> None:
        self._seen, self._street, self._bet_on_street = 0, "", False
        me = view.seat
        where = "on the button (small blind)" if me == view.button else "in the big blind"
        self.say(f"\n=== Hand {len(self.nets) + 1}: you are {where}, with {_cards(view.hole)}. "
                 f"Stacks {money(view.starting_stacks[me])} each.")

    def act(self, view):
        self._show_history(view)
        me, bot = view.seat, 1 - view.seat
        legal = view.legal_actions()
        self.say(f"  Pot {money(view.pot)}. You {money(view.stacks[me])} behind, bot {money(view.stacks[bot])}."
                 + (f" Board {_cards(view.board)}." if view.board else ""))
        options = ["f fold"] if legal.fold else []
        options.append("c check" if legal.check else f"c call {money(legal.call)}")
        if legal.can_raise:
            options.append(f"r <to> raise to {legal.min_raise_to:,} to {legal.max_raise_to:,}, h, p, a")
        while True:
            try:
                text = self.ask(f"  Your cards {_cards(view.hole)}. {' | '.join(options)} > ")
            except EOFError:
                raise Stop()
            action, why = parse(text, view)
            if action is not None:
                return action
            self.say(f"  {why}")

    def end_hand(self, view) -> None:
        self._show_history(view)
        bot = 1 - view.seat
        shown = view.shown(bot)
        board = f" Board {_cards(view.board)}." if view.board else ""
        cards = f" The bot had {_cards(shown)}." if shown else ""
        self.nets.append(float(view.net))
        word = "won" if view.net > 0 else "lost" if view.net < 0 else "broke even,"
        self.say(f"  You {word} {money(abs(view.net))}.{board}{cards} "
                 f"Total: {bb(sum(self.nets))} over {len(self.nets)} hand{'s' if len(self.nets) != 1 else ''}.")

    # ------------------------------------------------------------------ what happened
    def _show_history(self, view) -> None:
        hist = view.history()
        for h in hist[self._seen:]:
            if h["street"] != self._street:
                self._street = h["street"]
                self._bet_on_street = h["street"] == "preflop"  # the blinds are the bet before the flop
                if h["street"] != "preflop":
                    self.say(f"  {NAMES.get(h['street'], h['street'])}: {_cards(_board_at(view, h['street']))}")
            self.say(f"    {describe(h, view.seat, self._bet_on_street)}")
            if h["action"] in ("raise", "bet"):
                self._bet_on_street = True
        self._seen = len(hist)


def describe(h: dict, me: int, bet_before: bool = True) -> str:
    """One action as a line: "Bot raises to 600 (6 bb)", "You bet 200 (2 bb)"."""
    who = "You" if h["seat"] == me else "Bot"
    act = h["action"]
    if act in ("raise", "bet"):
        if not bet_before:
            return f"{who} {'bet' if who == 'You' else 'bets'} {money(h['amount'])}"
        return f"{who} {'raise' if who == 'You' else 'raises'} to {money(h['amount'])}"
    if act == "call":
        return f"{who} {'call' if who == 'You' else 'calls'} {money(h['added'])}"
    if act in ("small_blind", "big_blind", "post", "blind"):
        return f"{who} {'post' if who == 'You' else 'posts'} {money(h['added'])}"
    verb = {"fold": "fold", "check": "check"}.get(act, act)
    return f"{who} {verb if who == 'You' else verb + 's'}"


def parse(text: str, view):
    """Your typed answer as the arena's action, or (None, what's wrong)."""
    legal = view.legal_actions()
    t = (text or "").strip().lower()
    if t in ("q", "quit", "stop"):
        raise Stop()
    if t in ("f", "fold"):
        return ("fold", "") if legal.fold else (None, "Nobody bet: check instead (c).")
    if t in ("c", "check", "call", "k"):
        return ("check" if legal.check else "call"), ""
    if t in ("a", "all in", "allin", "shove"):
        if legal.can_raise:
            return ("raise", legal.max_raise_to), ""
        return ("call" if legal.call else "check"), ""  # all in by calling
    if not legal.can_raise:
        return None, "You can't raise here: f, c or a."
    if t in ("h", "p"):
        frac = 0.5 if t == "h" else 1.0
        after_call = view.pot + (legal.call or 0)
        to = int(round(view.max_bet + frac * after_call))
        return ("raise", min(max(to, legal.min_raise_to), legal.max_raise_to)), ""
    parts = t.replace(",", "").split()
    if parts and parts[0] in ("r", "b", "raise", "bet") and len(parts) == 2:
        try:
            to = int(float(parts[1]))
        except ValueError:
            return None, "Raise to how much? e.g. r 600"
        if not legal.min_raise_to <= to <= legal.max_raise_to:
            return None, f"Raise to between {legal.min_raise_to:,} and {legal.max_raise_to:,} (a: all in)."
        return ("raise", to), ""
    return None, "Type f, c, r <to>, h, p, a or q."


def summary(nets: List[float]) -> str:
    n = len(nets)
    if not n:
        return "No hands finished."
    total = sum(nets) / BIG_BLIND
    text = f"{n} hands, you {'won' if total >= 0 else 'lost'} {abs(total):g} bb"
    if n >= 2:
        mean = sum(nets) / n
        sd = math.sqrt(sum((x - mean) ** 2 for x in nets) / (n - 1))
        text += f": {100 * mean / BIG_BLIND:+.1f} ± {100 * sd / math.sqrt(n) / BIG_BLIND:.1f} bb/100"
    return text + "."


def _cards(cards) -> str:
    return " ".join(cards) if cards else "-"


def _board_at(view, street: str) -> list:
    return list(view.board)[: {"flop": 3, "turn": 4, "river": 5}.get(street, 0)]


def play(bot: str, hands: int, stack_bb: int, seed: Optional[int], you: Optional[You] = None) -> You:
    import pokerscribe_engine as pe

    you = you or You()
    try:
        pe.run_match([you, os.path.expanduser(bot)], hands, seed if seed is not None else random.randrange(2 ** 63),
                     stack=stack_bb * BIG_BLIND, small_blind=SMALL_BLIND, big_blind=BIG_BLIND,
                     duplicate=False, all_in_equity=False, aivat=False, threads=1)
    except Stop:
        pass
    return you


def main(argv: Optional[List[str]] = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("bot", help='the bot: "blueprint:<file>?tables=<dir>", "search:<file>?tables=<dir>", or tag, ...')
    ap.add_argument("--hands", type=int, default=100)
    ap.add_argument("--stack-bb", type=int, default=200, help="each hand's starting stacks, in big blinds")
    ap.add_argument("--seed", type=int, default=None, help="the same seed deals the same cards")
    args = ap.parse_args(argv)
    try:
        import pokerscribe_engine  # noqa: F401
    except ImportError:
        sys.exit("Needs the Rust module: .venv/bin/python -m pip install ./engine/crates/py")
    print(f"Playing {args.bot} heads-up, {args.hands} hands at {args.stack_bb} big blinds. q stops.")
    you = play(args.bot, args.hands, args.stack_bb, args.seed)
    print("\n" + summary(you.nets))


if __name__ == "__main__":
    main()
