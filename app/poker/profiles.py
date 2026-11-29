"""How each opponent plays, learned while watching (watch mode only).

Every read of the table adds to simple counts per opponent, once per hand:

- hands: hands they were dealt into (seen with chips and cards, an action or a bet);
- VPIP: hands where they put chips in before the flop beyond their blind (call or raise);
- PFR: hands where they raised before the flop;
- after the flop: bets and raises against calls, and folds when facing a bet.

The chips come from the hand tracker (what left each stack, valid only when it adds up
to the pot) and the action labels the client shows ("Call", "Raise", "Fold"). A raise
is credited to the player whose chips first went above everyone else's; a player who
only matches that amount called.

From about 12 hands on, each opponent gets a style that the advice can use:

    station  plays a lot of hands and rarely raises: calls too much, rarely bluffs
    nit      plays very few hands: when they put chips in, they have something
    tag      a solid regular: plays a normal share of hands and raises most of them
    lag      plays many hands and raises a lot of them
    maniac   plays most hands and raises most of those

Players are told apart by the name on screen, or by their seat when no name was read
(app/poker/players.py: names the text reader got a little wrong, players who change seats,
a seat player whose name is read later). With a file to keep them in (Settings, "Remember
players"), what was learned about each named player is saved after every hand and is there
the next time they sit down: players.json in the app's data folder, on this Mac only, at
most MAX_SAVED players (the least recently seen go first). Names and styles are for the
screen and the advice only: they are never part of the text sent to an AI.

The same reads also feed the record of who bet on each round of the hand being played
(history.py), which the river solver's range estimate uses.
"""
from __future__ import annotations

import datetime
import json
import os
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path
from typing import Dict, Optional, Set, Tuple

from app.state.model import GameState, Player

from .history import BettingRecord
from .players import Roster

MIN_HANDS = 12  # fewer hands than this: no style yet
MAX_SAVED = 5000  # players kept in the file, about 200 bytes each
MIN_READS_SAVED = 2  # a name read only once may be a misread: not saved
PRIOR_HANDS = 4.0  # small samples lean towards a typical player (25% played, 18% raised)
PRIOR_VPIP, PRIOR_PFR = 0.25, 0.18
EPS = 0.01

STYLES = ("station", "nit", "tag", "lag", "maniac")


@dataclass
class PlayerStats:
    hands: int = 0
    vpip: int = 0
    pfr: int = 0
    post_aggr: int = 0  # streets on which they bet or raised
    post_calls: int = 0  # streets on which they called a bet
    faced_bets: int = 0  # streets on which they had to answer a bet and we saw what they did
    folds_to_bet: int = 0

    @property
    def vpip_rate(self) -> float:
        return self.vpip / self.hands if self.hands else 0.0

    @property
    def pfr_rate(self) -> float:
        return self.pfr / self.hands if self.hands else 0.0

    @property
    def aggression(self) -> Optional[float]:
        """Share of their after-the-flop actions (bets, raises, calls) that were bets or raises."""
        n = self.post_aggr + self.post_calls
        return self.post_aggr / n if n else None

    @property
    def fold_to_bet(self) -> Optional[float]:
        return self.folds_to_bet / self.faced_bets if self.faced_bets else None

    def added(self, other: "PlayerStats") -> "PlayerStats":
        return PlayerStats(self.hands + other.hands, self.vpip + other.vpip, self.pfr + other.pfr,
                           self.post_aggr + other.post_aggr, self.post_calls + other.post_calls,
                           self.faced_bets + other.faced_bets, self.folds_to_bet + other.folds_to_bet)


@dataclass
class _HandFlags:
    """What one player did in the hand being played (each counted once per hand)."""
    dealt: bool = False
    vpip: bool = False
    pfr: bool = False
    aggr_streets: Set[int] = field(default_factory=set)
    call_streets: Set[int] = field(default_factory=set)
    faced_streets: Set[int] = field(default_factory=set)
    folded_to_bet: bool = False
    folded: bool = False

    def merged(self, other: "_HandFlags") -> "_HandFlags":
        """The same player's hand seen under two keys (their seat, then their name)."""
        return _HandFlags(self.dealt or other.dealt, self.vpip or other.vpip, self.pfr or other.pfr,
                          self.aggr_streets | other.aggr_streets, self.call_streets | other.call_streets,
                          self.faced_streets | other.faced_streets, self.folded_to_bet or other.folded_to_bet,
                          self.folded or other.folded)

    def as_stats(self) -> PlayerStats:
        if not self.dealt:
            return PlayerStats()
        return PlayerStats(1, int(self.vpip), int(self.pfr), len(self.aggr_streets),
                           len(self.call_streets - self.aggr_streets), len(self.faced_streets),
                           int(self.folded_to_bet))


def classify(stats: PlayerStats) -> Optional[str]:
    """One of STYLES, or None below MIN_HANDS hands."""
    if stats.hands < MIN_HANDS:
        return None
    n = stats.hands + PRIOR_HANDS
    vpip = (stats.vpip + PRIOR_VPIP * PRIOR_HANDS) / n
    pfr = (stats.pfr + PRIOR_PFR * PRIOR_HANDS) / n
    if vpip >= 0.50 and pfr >= 0.30:
        return "maniac"
    if vpip >= 0.28 and pfr >= 0.20:
        return "lag"
    if vpip >= 0.35 and pfr <= 0.12:
        return "station"
    if vpip <= 0.15:
        return "nit"
    if vpip < 0.28:
        return "tag"
    # loose, raising somewhere between the two: whichever it raises more like
    return "lag" if pfr >= 0.5 * vpip else "station"


def rates(stats: PlayerStats) -> Optional[Tuple[float, float]]:
    """(share of hands played, share of hands raised) before the flop, leaning towards a
    typical player while the sample is small. None before any hand was seen."""
    if not stats.hands:
        return None
    n = stats.hands + PRIOR_HANDS
    return ((stats.vpip + PRIOR_VPIP * PRIOR_HANDS) / n, (stats.pfr + PRIOR_PFR * PRIOR_HANDS) / n)


def describe(stats: PlayerStats) -> str:
    """Short wording for the screen, e.g. "plays 48% of hands, raises 6%"."""
    if not stats.hands:
        return ""
    text = f"plays {round(100 * stats.vpip_rate)}% of hands, raises {round(100 * stats.pfr_rate)}%"
    aggr = stats.aggression
    if aggr is not None and stats.post_aggr + stats.post_calls >= 8:
        text += f", bets or raises {round(100 * aggr)}% of the time after the flop"
    return text


class Profiles:
    def __init__(self, store: Optional[Path] = None) -> None:
        """store: the file to keep named players in between sessions (None: this session only)."""
        self.store = Path(store) if store else None
        self.roster = Roster()
        self._totals: Dict[str, PlayerStats] = {}
        self._last: Dict[str, str] = {}  # key -> the day they were last seen
        self._load()
        self.reset()

    def reset(self) -> None:
        """Watching starts again, perhaps at another table: the hand in progress and the seats
        are forgotten; what was learned about named players is kept."""
        self._totals = {k: v for k, v in self._totals.items() if k.startswith("name:")}
        self.roster.clear_seats()
        self._hand: Optional[int] = None
        self._flags: Dict[str, _HandFlags] = {}
        self._top: Dict[int, float] = {}  # per street: most chips anyone had put in that street so far
        self.history = BettingRecord()  # who bet on each round of the hand being played

    def forget(self) -> None:
        """Everything learned about every player, the saved file included."""
        self._totals, self._last, self.roster = {}, {}, Roster()
        self.reset()
        if self.store is not None:
            try:
                self.store.unlink()
            except OSError:
                pass

    def keep_in(self, store: Optional[Path]) -> None:
        """Start or stop keeping players in a file (Settings, "Remember players"). What the
        file holds already is added to what this session learned, never written over."""
        store = Path(store) if store else None
        if store == self.store:
            return
        self.store = store
        self._load()

    def known(self) -> int:
        """How many named players there are profiles for."""
        return sum(1 for k in self._totals if k.startswith("name:"))

    # ------------------------------------------------------------ public
    def key_for(self, p: Player) -> Optional[str]:
        """Who this is (players.py): their key from this read, else they are looked up and
        added by name and seat."""
        if p.is_hero:
            return None
        if not p.ident:
            self._renamed(self.roster.identify([p]))
        return self.roster.resolve(p.ident) or None

    def update(self, state: GameState, info=None, hand_number: Optional[int] = None) -> None:
        """Feed one read (after the tracker and the hand memory have seen it). `info` is the
        tracker's TrackInfo for this read; `hand_number` the hand memory's count."""
        if hand_number is not None and hand_number != self._hand:
            self._flush()
            self._hand = hand_number
        self._renamed(self.roster.identify(state.players))
        self.history.update(state, hand_number, self.key_for)
        street = len(state.board)
        valid = bool(info is not None and getattr(info, "valid", False))
        contrib: Dict[int, float] = dict(getattr(info, "contributions", {}) or {}) if valid else {}
        street_bets: Dict[int, float] = dict(getattr(info, "street_bets", {}) or {}) if valid else {}
        sb, bb = self._blinds(state, info)

        # Who put chips above everyone else this street on this read: that's a bet or a
        # raise. Someone who only matches the most put in called.
        amounts = contrib if street == 0 else street_bets
        floor = (bb or 0.0) if street == 0 else 0.0
        top_before = self._top.get(street, floor)
        raiser = None
        if amounts and (street > 0 or bb):
            above = {i: v for i, v in amounts.items() if v > top_before + EPS}
            if above:
                best = max(above.values())
                leaders = [i for i, v in above.items() if abs(v - best) <= EPS]
                if len(leaders) == 1:
                    raiser = leaders[0]
                self._top[street] = best
        facing_bet = self._top.get(street, floor) > floor + EPS

        for i, p in enumerate(state.players):
            key = self.key_for(p)
            if key is None:
                continue
            f = self._flags.setdefault(key, _HandFlags())
            act = p.last_action.value.kind if p.last_action.known else None
            c = contrib.get(i)
            has_hand = (p.in_hand.known and p.in_hand.value) or act is not None or (c is not None and c > EPS)
            if has_hand and (p.stack.known or c is not None):
                f.dealt = True
            if f.folded:
                continue  # a label left over from when they folded: nothing new
            if street == 0:
                self._preflop(f, p, act, c, sb, bb, raiser == i)
            else:
                self._postflop(f, act, street_bets.get(i), street, raiser == i, facing_bet)
            if act == "fold":
                f.folded = True

    def stats_for(self, key: Optional[str]) -> PlayerStats:
        """Counts for this player, the hand in progress included."""
        key = self.roster.resolve(key)
        if key is None:
            return PlayerStats()
        total = self._totals.get(key, PlayerStats())
        cur = self._flags.get(key)
        return total.added(cur.as_stats()) if cur is not None else total

    def style_for(self, key: Optional[str]) -> Optional[str]:
        return classify(self.stats_for(key))

    def label_for(self, key: Optional[str]) -> str:
        return describe(self.stats_for(key))

    def annotate(self, state: GameState) -> None:
        """Put each opponent's style and wording on the state, and the betting so far in this
        hand once one opponent is left on the river (fields for the screen and the advice
        only)."""
        for p in state.opponents:
            stats = self.stats_for(self.key_for(p))
            p.style = classify(stats)
            p.style_note = describe(stats) if p.style else ""
            p.played = rates(stats)
        state.betting = self.history.line(state, self.key_for) if len(state.board) == 5 else None

    # ----------------------------------------------------------- private
    @staticmethod
    def _preflop(f: _HandFlags, p: Player, act, c, sb, bb, raised_here: bool) -> None:
        if c is not None:
            pos = p.position.value if p.position.known else None
            if pos in ("SB", "BTN/SB"):
                forced = sb
            elif pos == "BB":
                forced = bb
            elif pos is not None:
                forced = 0.0
            else:
                forced = bb  # seat unknown: only chips above a big blind are surely by choice
            if forced is not None and c > forced + EPS:
                f.vpip = True
        if act in ("call", "raise", "bet", "all-in"):
            f.vpip = True
        if act in ("raise", "bet") or (act == "all-in" and bb and c is not None and c > bb + EPS):
            f.pfr = True
        if raised_here:
            f.pfr = f.vpip = True

    @staticmethod
    def _postflop(f: _HandFlags, act, street_bet, street: int, raised_here: bool, facing_bet: bool) -> None:
        if act in ("bet", "raise", "all-in") or raised_here:
            f.aggr_streets.add(street)
            if facing_bet and act == "raise":
                f.faced_streets.add(street)
        elif act == "call" or (street_bet is not None and street_bet > EPS and facing_bet
                               and street not in f.aggr_streets):
            f.call_streets.add(street)
            f.faced_streets.add(street)
        elif act == "fold" and facing_bet:
            f.faced_streets.add(street)
            f.folded_to_bet = True

    def _flush(self) -> None:
        today = datetime.date.today().isoformat()
        seen = False
        for key, f in self._flags.items():
            if f.dealt:
                self._totals[key] = self._totals.get(key, PlayerStats()).added(f.as_stats())
                self._last[key] = today
                seen = True
        self._flags = {}
        self._top = {}
        if seen:
            self._save()

    def _renamed(self, renames: Dict[str, str]) -> None:
        """Seat players whose names were read: what was learned goes with them."""
        for old, new in renames.items():
            if old in self._totals:
                self._totals[new] = self._totals.get(new, PlayerStats()).added(self._totals.pop(old))
            if old in self._flags:
                f = self._flags.pop(old)
                self._flags[new] = f.merged(self._flags[new]) if new in self._flags else f
            self.history.rename(old, new)

    # ------------------------------------------------------------ the file
    def _load(self) -> None:
        if self.store is None or not self.store.exists():
            return
        try:
            data = json.loads(self.store.read_text(encoding="utf-8"))
            players = data["players"]
        except (OSError, ValueError, KeyError, TypeError):
            try:  # unreadable: kept aside, never written over
                self.store.replace(self.store.with_suffix(".unreadable.json"))
            except OSError:
                pass
            return
        names = {f.name for f in fields(PlayerStats)}
        for key, d in players.items():
            if not isinstance(d, dict) or not key.startswith("name:"):
                continue
            try:
                stats = PlayerStats(**{k: int(v) for k, v in d.items() if k in names})
                self.roster.know(key, dict(d.get("names") or {}))
                self._totals[key] = self._totals.get(key, PlayerStats()).added(stats)
            except (TypeError, ValueError):
                continue
            self._last[key] = max(self._last.get(key, ""), str(d.get("last") or ""))

    def _save(self) -> None:
        if self.store is None:
            return
        rows = []
        for key, stats in self._totals.items():
            person = self.roster.people.get(key)
            if not key.startswith("name:") or "#" in key or person is None or not stats.hands:
                continue
            if sum(person.spellings.values()) < MIN_READS_SAVED:
                continue
            names = dict(person.spellings.most_common(5))
            rows.append((self._last.get(key, ""), key, dict(asdict(stats), names=names, last=self._last.get(key, ""))))
        rows.sort(key=lambda r: r[0], reverse=True)  # the most recently seen first
        data = {"version": 1, "players": {key: row for _, key, row in rows[:MAX_SAVED]}}
        tmp = self.store.with_suffix(".tmp")
        try:
            self.store.parent.mkdir(parents=True, exist_ok=True)
            tmp.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
            os.replace(tmp, self.store)
        except OSError:
            pass

    @staticmethod
    def _blinds(state: GameState, info) -> Tuple[Optional[float], Optional[float]]:
        b = None
        if state.blinds.known and state.blinds.value:
            b = state.blinds.value
        elif info is not None and getattr(info, "blinds", None):
            b = info.blinds
        try:
            return (float(b[0]), float(b[1])) if b else (None, None)
        except (TypeError, ValueError, IndexError):
            return None, None
