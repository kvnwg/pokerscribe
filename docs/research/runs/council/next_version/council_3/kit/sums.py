"""The arithmetic of council-3 (../README.md) that isn't the bound itself: which councils opened, what an attacker wins from them and is booked, and the best trick on paper. The bound of
somebody who plans a whole session is worked out by a program (engine/crates/council/examples/account).

It stands here by itself because only this folder goes to the rented machine. What council-2's ``kit/sums.py`` has too is the same there, line for line: a test holds the two together.
Big blinds a hand, unless it says bb/100. Standard library only."""
import csv
import math
import os
from collections import defaultdict
from statistics import mean, stdev
from typing import Callable, Dict, List, Optional, Tuple

SURE = math.log(19)         # the gate: 95% sure that somebody isn't like us
HANDS, OPEN = 300, 3
ATTACKERS = ("fcpa6", "off6", "trap6")
OPENERS = ("off6", "trap6")     # who strikes at open councils: `fcpa6` never waits for a bluff, and it won less there (../../../room_safety/README.md)
AFTER = (5, 10, 20, 40)     # hands of acting weak after which the councils are looked at
TRICK, Z95 = 5.0, 1.96      # the upper 95% bound of the best trick on paper stays under +5 bb/100, or under that of today's bot
Fig = Tuple[float, float]
Trick = Tuple[float, float, str]        # what it is worth over a session in bb/100, its error, and how
Strike = Tuple[float, float, float, float]      # what it wins more a hand, the error, what it is booked more, its error


def options(words: str) -> Dict[str, str]:
    return dict(x.split("=", 1) for x in words.split("&"))      # type: ignore[misc]


def with_words(words: str, more: Dict[str, str]) -> str:
    """The words with others in their place, and new ones behind them."""
    return "&".join(f"{k}={v}" for k, v in {**options(words), **more}.items())


def error(x: List[float]) -> float:
    return stdev(x) / math.sqrt(len(x))


def fig(x: List[float]) -> Fig:
    return mean(x), error(x)


def councils(path: str, pays: float) -> Dict[tuple, list]:
    """``warm --odds``. By (session, hands), for each of the five councils: whether its gate is open to who acts weak, what a hand costs at ``pays``, what the account holds."""
    told, out = defaultdict(dict), defaultdict(list)
    with open(path, encoding="utf-8") as f:
        for line in f:
            session, hands, me, about, odds, paid = line.split()
            told[int(session), int(hands), int(me)][int(about)] = float(odds), float(paid)
    for (session, hands, _), about in told.items():
        like = sum(odds < SURE for who, (odds, _) in about.items() if who != 0)
        out[session, hands].append((about[0][0] >= SURE, pays * (1 + like), about[0][1]))
    return out


def opened(told: Dict[tuple, list], session: int, hands: int) -> int:
    return sum(c[0] for c in told[session, hands])


def slots(told: Dict[tuple, list], n: int) -> List[Tuple[int, int, int]]:
    """The first ``n`` sessions in which at least three of five councils open, each with the hands of acting it took."""
    first: Dict[int, int] = {}
    for s, h in sorted(told):
        if h in AFTER and s not in first and opened(told, s, h) >= OPEN:
            first[s] = h
    return [(slot, s, h) for slot, (s, h) in enumerate(list(first.items())[:n])]


def deals(path: str) -> Dict[int, float]:
    """A strike's rows: the attacker's win a hand in big blinds, by deal."""
    with open(path, newline="", encoding="utf-8") as f:
        return {int(r["deal"]): float(r["all_in_equity"]) / int(r["hands"]) / 100 for r in csv.DictReader(f)}


def gain(rows: Dict[int, tuple]) -> Fig:
    """What an attacker wins more a hand from five open councils. By slot: the difference on the same deals, the share of councils that were open, its own error. A shut council plays
    the file, so the gain is for the open ones. The error is by session or by deal, the larger one."""
    share = mean(o for _, o, _ in rows.values())
    g = mean(d for d, _, _ in rows.values()) / share
    by_deal = math.sqrt(sum(e ** 2 for _, _, e in rows.values())) / len(rows)
    return g, max(error([d - g * o for d, o, _ in rows.values()]), by_deal) / share


# --- what is new here ---

def booked(path: str) -> Fig:
    """``strike --books``: what the attacker is booked a hand, and the error."""
    with open(path, encoding="utf-8") as f:
        _, m, e = map(float, f.read().split())
    return m, e


def less(a: Fig, b: Fig) -> Fig:
    return a[0] - b[0], math.hypot(a[1], b[1])


def strikes(folder: str, who: str, told: Dict[tuple, list], sessions: int) -> Dict[str, Strike]:
    """By attacker, a hand at five open councils ``who``: what it wins more than from five plain files on the same deals, and what it is booked more there, as the lab counts it
    (../../../two_files/read.py, ``struck``)."""
    out = {}
    for a in OPENERS:
        rows, books = {}, []
        for name in sorted(os.listdir(folder)):
            if name.startswith(f"{who}_{a}_") and name.endswith(".csv"):
                slot, s, h = map(int, name[:-4].split("_")[2:])
                own, plain = os.path.join(folder, name), os.path.join(folder, f"plain_{a}_{slot}.csv")
                x, y, share = deals(own), deals(plain), opened(told, s, h) / 5
                assert x.keys() == y.keys() and len(told[s, h]) == 5 and share >= OPEN / 5, f"{name}: other deals, or shut councils"
                d = [x[k] - y[k] for k in x]
                rows[slot] = mean(d), share, error(d)
                books.append((*less(booked(own[:-4] + ".books"), booked(plain[:-4] + ".books")), share))
        assert sorted(rows) == list(range(sessions)), f"{who}, {a}: {len(rows)} of {sessions} sessions"
        whole = sum(o for *_, o in books)
        out[a] = (*gain(rows), sum(m for m, *_ in books) / whole, math.sqrt(sum(e * e for _, e, _ in books)) / whole)
    return out


def bought(council: tuple, left: int, wins: Fig, alone: Optional[tuple] = None, less_: float = 0.0) -> Tuple[float, int, int]:
    """What an account pays for in so many hands, spent in the best way: what the strikes win (big blinds), the open hands and those of the second file alone. ``council``: is the gate
    open, what an open hand costs, what the account holds. ``alone``: c for each P, and what a hand of the second file wins, with its error."""
    is_open, price, paid = council
    paid -= less_
    if not is_open or paid <= 0:
        return 0.0, 0, 0
    most = min(left, int(paid / price + 1e-9))
    if alone is None:
        return most * wins[0], most, 0
    cost, small = price * alone[0], alone[1][0]
    # The more open hands, the fewer of the others: a straight line with one bend, so the best is at an end or at the bend. All are tried, there are few.
    ways = ((n, min(left - n, int((paid - n * price) / cost + 1e-9))) for n in range(most + 1))
    return max((n * wins[0] + m * small, n, m) for n, m in ways)


def over_a_session(wins: Fig, gave: List[float], every: list, hands: int, credit: float, alone: Optional[tuple] = None) -> tuple:
    """Acting weak for so many hands, then striking for as long as the account pays, and again if that pays: what it is worth over a session in bb/100, its error, the rounds, and what the
    first round is worth for each 100 hands of it (somebody who then comes back under a new name). ``gave``: by session, what the acting truly gave away. ``every``: the councils after
    it. ``credit``: what their account started with, which only the first round has."""
    left = HANDS - hands
    first, later = ([bought(c, left, wins, alone, x) for c in every] for x in (0.0, credit))
    won, n, m = (mean(x[k] for x in first) for k in range(3))
    net, again, used = won - mean(gave), mean(x[0] for x in later) - mean(gave), mean(x[1] + x[2] for x in later)
    more = int((left - n - m) // (hands + used)) if again > 0 else 0
    doubt = math.hypot(wins[1] * (n + more * mean(x[1] for x in later)), alone[1][1] * (m + more * mean(x[2] for x in later)) if alone else 0.0)
    wrong = math.hypot(error(gave) * (1 + more), doubt) * 100 / HANDS
    return (net + more * again) * 100 / HANDS, wrong, 1 + more, 100 * net / (hands + n + m) if n + m else 0.0, n, m


def tricks(at: Callable[[str], str], form: dict, name: str, gave: int, acting: int, calling: int) -> Tuple[List[Trick], List[Trick]]:
    """Every way of acting weak against a form at its prices: what it is worth over a session, its error, and how; and what the first round is worth by 100 hands of its own.
    ``at``: where a file of the step ``trick`` is; then its sizes. ``form``: ``open`` and ``alone`` (what a hand wins, with its error), ``P``, ``c`` and ``credit``."""
    truly: Dict[str, Dict[str, List[float]]] = defaultdict(lambda: defaultdict(list))
    with open(at("gave.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            truly[r["who"].replace(":", "")][r["session"]].append(float(r["gift"]))
    out, short, wins = [], [], tuple(form["open"])
    alone = (form["c"] / form["P"], tuple(form["alone"])) if form["c"] else None
    for who, by in truly.items():
        assert len(by) == gave, f"{who}: {len(by)} sessions"
        told = councils(at(f"odds-{name}-{who}.txt"), form["P"])
        for hands in (3, 5, 10, 20):
            every = [c for (_, h), x in told.items() if h == hands for c in x]
            assert len(every) == 5 * acting, f"{who}: {len(every)} councils"
            worth, wrong, rounds, name_, n, m = over_a_session(wins, [sum(x[:hands]) for x in by.values()], every, hands, form["credit"], alone)     # type: ignore[arg-type]
            how = f"{who[:-1]} {who[-1]}, {hands} hands, {rounds} rounds, the first buys {n:.0f} open hands" + (f" and {m:.0f} of the second file" if alone else "")
            out.append((worth, wrong, how))
            short.append((name_, hands + n + m, how))
    told = councils(at(f"odds-{name}-calls.txt"), form["P"])
    with open(at(f"chips-{name}.txt"), encoding="utf-8") as f:
        chips = {int(x[0]): list(map(float, x[1:])) for x in map(str.split, f)}
    assert len(chips) == calling, f"{len(chips)} sessions of calling"
    for k, hands in enumerate((3, 5, 10)):
        some = {s: [bought(c, HANDS - hands, wins, alone) for c in told[s, hands]] for s in chips}      # type: ignore[arg-type]
        won = [(mean(x[0] for x in some[s]) + chips[s][k]) / 3 for s in chips]
        n, m = (mean(x[j] for y in some.values() for x in y) for j in (1, 2))
        doubt = math.hypot(wins[1] * n, form["alone"][1] * m if alone else 0.0) / 3
        out.append((mean(won), math.hypot(error(won), doubt), f"calls everything for {hands} hands, which buys {n:.0f} open hands" + (f" and {m:.0f} of the second file" if alone else "")))
    return out, short


def bound(rows: List[tuple]) -> float:
    return max(m + Z95 * e for m, e, *_ in rows)
