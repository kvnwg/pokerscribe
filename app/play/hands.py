"""Keeps the hands on this computer, in the PHH format that tools/phh reads: one file a session, no names in it."""
from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Sequence


def default_folder() -> Path:
    override = os.environ.get("POKERSCRIBE_HOME")
    return Path(override) / "hands" if override else Path.home() / "Documents" / "PokerScribe hands"


def phh(seen: Dict, all_cards: Sequence[Sequence[str]], stack: int, when: datetime, asked: bool, players: Sequence[str]) -> str:
    """One finished hand. Players are counted from the small blind, as the format wants it."""
    n = len(seen["places"])
    first = seen["small_blind"]
    order = [(first + k) % n for k in range(n)]
    number = {place: k + 1 for k, place in enumerate(order)}
    small, big = seen["blinds"]
    blinds = {seen["small_blind"]: small, seen["big_blind"]: big}
    actions = [f"d dh p{number[p]} {''.join(all_cards[p])}" for p in order]
    board, dealt, street = seen["board"], 0, "preflop"
    size = {"preflop": 0, "flop": 3, "turn": 4, "river": 5}

    def deal(to: int) -> None:
        nonlocal dealt
        for a, b in ((0, 3), (3, 4), (4, 5)):
            if dealt <= a and b <= to:
                actions.append("d db " + "".join(board[a:b]))
                dealt = b

    for m in seen["moves"]:
        if m["street"] != street:
            street = m["street"]
            deal(size[street])
        word = {"fold": "f", "check": "cc", "call": "cc"}.get(m["action"]) or f"cbr {m['to']}"
        actions.append(f"p{number[m['place']]} {word}")
    # Once nobody can bet any more the format turns the hands up first and then deals the rest of the board.
    if seen["result"]["showdown"]:
        actions += [f"p{number[p]} sm {''.join(all_cards[p])}" for p in order if not seen["places"][p]["folded"]]
    deal(len(board))
    text = lambda items: "[" + ", ".join(f"'{x}'" for x in items) + "]"
    lines = [
        "variant = 'NT'",
        "ante_trimming_status = true",
        f"antes = {[0] * n}",
        f"blinds_or_straddles = {[blinds.get(p, 0) for p in order]}",
        f"min_bet = {big}",
        f"starting_stacks = {[stack] * n}",
        f"actions = {text(actions)}",
        f"hand = {seen['hand']}",
        f"year = {when.year}",
        f"month = {when.month}",
        f"day = {when.day}",
        f"players = {text(players[p] for p in order)}",
        f"finishing_stacks = {[seen['result']['stacks'][p] for p in order]}",
        f"_asked_our_bot = {'true' if asked else 'false'}",
    ]
    return "\n".join(lines) + "\n"


class HandFile:
    """The session's file. It's there from the first finished hand on."""

    def __init__(self, folder: Optional[Path] = None, now: Optional[datetime] = None):
        self.folder = Path(folder) if folder else default_folder()
        started = now or datetime.now()
        self.path = self.folder / f"{started:%Y-%m-%d %H-%M-%S}.phhs"
        self.count = 0
        k = 1
        while self.path.exists():  # two sessions in one second
            k += 1
            self.path = self.folder / f"{started:%Y-%m-%d %H-%M-%S} ({k}).phhs"

    def add(self, seen: Dict, all_cards: List[List[str]], stack: int, asked: bool, players: Sequence[str]) -> None:
        self.folder.mkdir(parents=True, exist_ok=True)
        self.count += 1
        with open(self.path, "a", encoding="utf-8", newline="\n") as f:  # the same file on every computer
            f.write(f"[{self.count}]\n{phh(seen, all_cards, stack, datetime.now(), asked, players)}\n")
