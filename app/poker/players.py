"""Who is who at the table, from one read to the next, and from one session to the next.

Each opponent gets a key that stays the same while they play: "name:<name>" once their name
has been read (lower case, letters and digits only), else "seat:<x>,<y>" for their seat until
it is. Every read is matched to the players already known, all seats at once and one player per
seat:

- the same name: that player, wherever they sit now (players change seats, and come back
  another day: names from earlier sessions are known too);
- at the same seat, a name the text reader got a little wrong: letters it mixes up (0 and O,
  1, l and I, 5 and S, rn and m, vv and w), one letter off in a name of five letters or more,
  or the name cut short ("Christoph..."). Different numbers are different players ("Bot12" is
  not "Bot13");
- no name read (the plate shows a move such as "Call", or the text couldn't be read): the
  player last seen at that seat;
- a name nobody known has: a new player. Someone with another name sitting where a player sat
  is a new player too, never the old one.

A seat-only player whose name is then read at that seat becomes that name, and what was learned
about them goes with it (identify() reports the renames). The name shown is the spelling read
most often. Names and keys are for the screen, the profiles and the advice only, never for the
text sent to an AI.
"""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from difflib import SequenceMatcher
from typing import Dict, List, Optional, Tuple

from app.state.model import Player

SEAT_TOLERANCE = 40.0  # px: a seat is drawn in the same place on every read
NOT_NAMES = {"fold", "folded", "check", "call", "bet", "raise", "allin", "all", "sittingout", "sitout", "away",
             "empty", "emptyseat", "seat", "sithere", "waiting", "winner", "dealer", "post", "smallblind",
             "bigblind", "muck", "show", "thinking"}
_LOOKALIKE = str.maketrans({"0": "o", "1": "l", "i": "l", "|": "l", "!": "l", "5": "s", "$": "s"})


def name_key(name: str) -> Optional[str]:
    """'name:george' for 'GEORGE.', None for no name, a number or a word a plate shows instead
    of a name ('Call', 'Sitting out')."""
    norm = re.sub(r"[^a-z0-9]", "", (name or "").lower())
    if len(norm) < 2 or norm.isdigit() or norm in NOT_NAMES or re.sub(r"\d+$", "", norm) in NOT_NAMES:
        return None  # "Call 40" is a move, not a name
    return f"name:{norm}"


def skeleton(name: str) -> str:
    """The name with the letters a text reader mixes up made the same."""
    s = (name or "").lower().replace("rn", "m").replace("vv", "w")
    s = re.sub(r"(\.\.\.|…)\s*$", "", s)
    return re.sub(r"[^a-z0-9]", "", s.translate(_LOOKALIKE))


def cut_short(name: str) -> bool:
    return bool(re.search(r"(\.\.\.|…)\s*$", name or ""))


def close_names(a: str, b: str) -> bool:
    """Two readings of one name: the same letters once look-alikes are evened out, one cut
    short of the other, or one letter off in a name of five letters or more."""
    sa, sb = skeleton(a), skeleton(b)
    if not sa or not sb:
        return False
    if sa == sb:
        return True
    da, db = re.sub(r"\D", "", sa), re.sub(r"\D", "", sb)
    if (da or db) and da != db and not (cut_short(a) or cut_short(b)):
        return False  # other numbers: another player
    if (cut_short(a) or cut_short(b)) and min(len(sa), len(sb)) >= 4 and (sa.startswith(sb) or sb.startswith(sa)):
        return True
    if min(len(sa), len(sb)) >= 5 and abs(len(sa) - len(sb)) <= 1:
        return SequenceMatcher(None, sa, sb).ratio() >= 0.8
    return False


@dataclass
class Person:
    key: str
    spellings: Counter = field(default_factory=Counter)
    seat: Optional[Tuple[float, float]] = None

    @property
    def name(self) -> str:
        if not self.spellings:
            return ""
        return max(self.spellings.items(), key=lambda kv: (kv[1], len(kv[0])))[0]

    def fits(self, name: str) -> int:
        """3: a name read for them before, 2: close to one, 0: not them."""
        key = name_key(name)
        if any(name_key(s) == key for s in self.spellings):
            return 3
        return 2 if any(close_names(name, s) for s in self.spellings) else 0


class Roster:
    def __init__(self) -> None:
        self.people: Dict[str, Person] = {}
        self.renamed: Dict[str, str] = {}  # old key -> the key it became
        self._seats: List[Tuple[float, float]] = []

    # ------------------------------------------------------------------ public
    def know(self, key: str, spellings: Dict[str, int]) -> None:
        """A player known from before (the saved profiles), by name."""
        if not key.startswith("name:"):
            return
        person = self.people.setdefault(key, Person(key))
        person.spellings.update({n: int(c) for n, c in spellings.items() if n})

    def clear_seats(self) -> None:
        """Watching starts again (another table, perhaps): names stay, seats are forgotten."""
        for key in [k for k in self.people if k.startswith("seat:")]:
            del self.people[key]
        for p in self.people.values():
            p.seat = None
        self._seats = []

    def resolve(self, key: Optional[str]) -> Optional[str]:
        seen = set()
        while key in self.renamed and key not in seen:
            seen.add(key)
            key = self.renamed[key]
        return key

    def identify(self, players: List[Player]) -> Dict[str, str]:
        """Give every opponent in this read its key (Player.ident) and the name it goes by;
        returns the renames this read made (old key -> new key)."""
        reads = [(i, p) for i, p in enumerate(players) if not p.is_hero and (p.anchor or name_key(p.name))]
        seats = {i: self._snap(p.anchor) if p.anchor else None for i, p in reads}
        scored = []
        for i, p in reads:
            named = name_key(p.name) is not None
            for person in self.people.values():
                here = seats[i] is not None and person.seat == seats[i]
                if named:
                    fit = person.fits(p.name)
                    if fit == 3:
                        s = 31 if here else 30
                    elif fit == 2 and here:
                        s = 21  # a near spelling counts only at the seat they sit in
                    elif here and not person.spellings:
                        s = 5  # nobody had a name at this seat yet: now we know it
                    else:
                        continue
                elif here:
                    s = 4
                else:
                    continue
                scored.append((s, i, person.key))
        scored.sort(key=lambda t: -t[0])
        taken_reads, taken_people, match = set(), set(), {}
        for s, i, key in scored:
            if i in taken_reads or key in taken_people:
                continue
            match[i] = key
            taken_reads.add(i)
            taken_people.add(key)
        renames: Dict[str, str] = {}
        for i, p in reads:
            seat = seats[i]
            key = match.get(i)
            if key is None:
                key = name_key(p.name) or f"seat:{seat[0]:.0f},{seat[1]:.0f}"
                if key in self.people:  # a name known, sitting elsewhere, and taken by another read
                    key = self._spare(key)
                self.people[key] = Person(key)
            person = self.people[key]
            if name_key(p.name):
                person.spellings[p.name.strip()] += 1
                if key.startswith("seat:"):
                    key = self._name(person, renames)
                    person = self.people[key]
            if seat is not None:
                for other in self.people.values():
                    if other is not person and other.seat == seat:
                        other.seat = None  # someone else sits there now
                person.seat = seat
            p.ident = key
            if person.name:
                p.name = person.name
        return renames

    # ----------------------------------------------------------------- private
    def _name(self, person: Person, renames: Dict[str, str]) -> str:
        """A seat-only player's name was read: from now on they go by it."""
        old, new = person.key, name_key(person.name)
        if new is None:
            return old
        del self.people[old]
        if new in self.people:  # known before by name: the same player
            known = self.people[new]
            known.spellings.update(person.spellings)
            known.seat = person.seat or known.seat
        else:
            person.key = new
            self.people[new] = person
        self.renamed[old] = new
        renames[old] = new
        return new

    def _spare(self, key: str) -> str:
        k = 2
        while f"{key}#{k}" in self.people:
            k += 1
        return f"{key}#{k}"

    def _snap(self, anchor) -> Tuple[float, float]:
        x, y = float(anchor[0]), float(anchor[1])
        for k in self._seats:
            if abs(k[0] - x) + abs(k[1] - y) <= SEAT_TOLERANCE:
                return k
        self._seats.append((x, y))
        return (x, y)
