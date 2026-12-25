"""The arithmetic of the price and of the best trick on paper, as in docs/research/runs/council/room_safety/read.py and docs/research/runs/council/pays.py. It stands
here by itself because it goes to the rented machine: the price of the new form is worked out there. Standard library only.

Who fakes weakness pays an open hand with what the accounts have booked. ``loss``: big blinds a hand that five open councils lose to the worse attacker.

New here: a form has its own account (``pays``, ``credit`` and ``debts`` in its words), and the planner's bound (docs/research/runs/council/planner/ACCOUNT.md, rule 1, and ``shapes`` in
planner/read.py): somebody who plays trap6 all session, or pays on purpose, and strikes whenever the account covers a hand."""
import csv
import math
import os
from collections import defaultdict
from statistics import mean, stdev
from typing import Callable, Dict, List, Optional, Tuple

SURE = math.log(19)         # the gate: 95% sure that somebody isn't like us
HANDS, OPEN = 300, 3
ATTACKERS = ("fcpa6", "trap6")
AFTER = (5, 10, 20, 40)     # hands of acting weak after which the councils are looked at
TRICK, Z95 = 5.0, 1.96      # a form is safe if the upper 95% bound of the best trick on paper stays below +5 bb/100
LOWEST, HIGHEST = 6, 50     # cents: where the planner's bound looks for a price
Fig = Tuple[float, float]
Trick = Tuple[float, float, str]        # what it is worth over a session in bb/100, its error, and how


def options(words: str) -> Dict[str, str]:
    return dict(x.split("=", 1) for x in words.split("&"))      # type: ignore[misc]


def with_words(words: str, more: Dict[str, str]) -> str:
    """The words with others in their place, and new ones behind them."""
    return "&".join(f"{k}={v}" for k, v in {**options(words), **more}.items())


def account(words: str) -> Tuple[float, float]:
    """A form's account: what it starts with, and how far down it goes."""
    x = options(words)
    return float(x["credit"]), -math.inf if x.get("debts") == "on" else 0.0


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


def covered(council: tuple, left: int, less: float = 0.0) -> int:
    is_open, price, paid = council
    return min(left, int((paid - less) / price + 1e-9)) if is_open and paid > less else 0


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


def plain(folder: str) -> Tuple[Dict[str, Dict[int, float]], Dict[str, Fig]]:
    """By attacker: its win a hand from five plain files, by deal, and how far it is behind the better attacker there."""
    by: Dict[str, Dict[int, float]] = {a: {} for a in ATTACKERS}
    for name in sorted(os.listdir(folder)):
        if name.startswith("plain_") and name.endswith(".csv"):
            by[name.split("_")[1]].update(deals(os.path.join(folder, name)))
    assert len({frozenset(x) for x in by.values()}) == 1 and by[ATTACKERS[0]], "the attackers met the same deals"
    best = max(ATTACKERS, key=lambda a: mean(by[a].values()))
    return by, {a: (0.0, 0.0) if a == best else fig([by[a][k] - by[best][k] for k in sorted(by[a])]) for a in ATTACKERS}


def strikes(folder: str, who: str, attacker: str, told: Dict[tuple, list], base: Dict[str, Dict[int, float]]) -> Dict[int, tuple]:
    out = {}
    for name in sorted(os.listdir(folder)):
        if name.startswith(f"{who}_{attacker}_") and name.endswith(".csv"):
            slot, s, h = map(int, name[:-4].split("_")[2:])
            x = [v - base[attacker][k] for k, v in deals(os.path.join(folder, name)).items()]
            assert len(told[s, h]) == 5 and opened(told, s, h) >= OPEN, f"{name}: struck at shut councils"
            out[slot] = mean(x), opened(told, s, h) / 5, error(x)
    return out


def loses(folder: str, who: str, told: Dict[tuple, list], sessions: int) -> Dict[str, dict]:
    """By attacker: what five open councils of a form lose a hand, more than plain files lose to the better attacker, and the rows by slot."""
    base, behind = plain(folder)
    out = {}
    for a in ATTACKERS:
        rows = strikes(folder, who, a, told, base)
        assert sorted(rows) == list(range(sessions)), f"{who}, {a}: {len(rows)} of {sessions} sessions"
        g, e = gain(rows)
        out[a] = {"loses": [g + behind[a][0], math.hypot(e, behind[a][1])], "sessions": [rows[k][0] for k in range(sessions)]}
    return out


def safe_price(loss: Fig) -> float:
    """**The rule of the price:** the loss a hand to the worse attacker and two errors, divided by five, rounded up to the next 0.01."""
    return max(1, math.ceil(round((loss[0] + 2 * loss[1]) / 5 * 100, 9))) / 100


def worst(lost: Dict[str, dict]) -> Fig:
    """The loss that sets the price: the attacker with the larger loss and two errors."""
    return tuple(max((x["loses"] for x in lost.values()), key=lambda x: x[0] + 2 * x[1]))       # type: ignore[return-value]


def over_a_session(loss: Fig, gave: List[float], every: list, hands: int, credit: float) -> tuple:
    """Acting weak for so many hands, then striking for as long as the account pays, and again if that pays: what it is worth over a session in bb/100, its error, the
    rounds, and the open hands that the first round and a later one buy. ``gave``: by session, what the acting truly gave away. ``every``: the councils after it. ``credit``: what
    their account started with, which only the first round has."""
    left = HANDS - hands
    first, later = mean(covered(c, left) for c in every), mean(covered(c, left, credit) for c in every)
    net, again = loss[0] * first - mean(gave), loss[0] * later - mean(gave)
    more = int((left - first) // (hands + later)) if again > 0 else 0
    wrong = math.hypot(error(gave) * (1 + more), loss[1] * (first + more * later)) * 100 / HANDS
    return (net + more * again) * 100 / HANDS, wrong, 1 + more, first, later


def tricks(at: Callable[[str], str], form: dict, name: str, gave: int, acting: int, calling: int) -> List[Trick]:
    """Every way of acting weak against a form at its price: what it is worth over a session, its error, and how. ``at``: where a file of the step ``trick`` is; then its sizes."""
    truly: Dict[str, Dict[str, List[float]]] = defaultdict(lambda: defaultdict(list))
    with open(at("gave.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            truly[r["who"].replace(":", "")][r["session"]].append(float(r["gift"]))
    out, loss, pays, credit = [], tuple(form["loses"]), form["price"], account(form["words"])[0]
    for who, by in truly.items():
        assert len(by) == gave, f"{who}: {len(by)} sessions"
        told = councils(at(f"odds-{name}-{who}.txt"), pays)
        for hands in (3, 5, 10, 20):
            every = [c for (_, h), x in told.items() if h == hands for c in x]
            assert len(every) == 5 * acting, f"{who}: {len(every)} councils"
            worth, wrong, rounds, first, _ = over_a_session(loss, [sum(x[:hands]) for x in by.values()], every, hands, credit)      # type: ignore[arg-type]
            out.append((worth, wrong, f"{who[:-1]} {who[-1]}, {hands} hands, {rounds} rounds, the first buys {first:.0f} open hands"))
    told = councils(at(f"odds-{name}-calls.txt"), pays)
    with open(at(f"chips-{name}.txt"), encoding="utf-8") as f:
        chips = {int(x[0]): list(map(float, x[1:])) for x in map(str.split, f)}
    assert len(chips) == calling, f"{len(chips)} sessions of calling"
    for k, hands in enumerate((3, 5, 10)):
        bought = {s: mean(covered(c, HANDS - hands) for c in told[s, hands]) for s in chips}
        won = [(loss[0] * bought[s] + x[k]) / 3 for s, x in chips.items()]
        out.append((mean(won), math.hypot(error(won), loss[1] * mean(bought.values()) / 3), f"calls everything for {hands} hands, which buys {mean(bought.values()):.0f} open hands"))
    return out


# --- the planner ---

Payers = Dict[str, Dict[str, dict]]     # by payer, by session: ``won``, big blinds a hand, and ``booked``, hand by hand


def booked(path: str) -> Dict[str, dict]:
    """``planner``: a payer's sessions among five councils that never open."""
    by: Dict[str, List[tuple]] = defaultdict(list)
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            by[r["session"]].append((float(r["won"]), float(r["booked"])))
    return {s: {"won": mean(w for w, _ in x), "booked": [b for _, b in x]} for s, x in by.items()}


def open_hands(books: List[float], price: float, credit: float, floor: float) -> float:
    """The share of a session's hands that the account pays for, if the gate is always open and the strikes book nothing."""
    left, n = credit, 0
    for gave in books:
        pays = left >= price
        n += pays
        left = max(floor, left - price * pays + gave)
    return n / len(books)


def plans(payers: Payers, words: str, price: float, loss: Fig) -> List[Trick]:
    """Every way of paying all session long, against five councils with this account at this price: what it is worth more than the better attacker among five plain files. The error holds
    both that of a strike and that of what paying costs. The first payer only plays its best, so it pays nothing on purpose."""
    credit, floor = account(words)
    best, *others = payers
    out = []
    for n in (best, *others):
        assert set(payers[n]) == set(payers[best]), f"{n}: other sessions than {best}"
        cost, wrong = (0.0, 0.0) if n == best else fig([payers[best][s]["won"] - x["won"] for s, x in payers[n].items()])
        share = mean(open_hands(x["booked"], round(5 * price, 9), credit, floor) for x in payers[n].values())
        how = "plays its best" if n == best else f"pays on purpose (a booked blind counts as {n.rsplit(':', 1)[1]})"
        out.append((100 * (share * loss[0] - cost), 100 * math.hypot(share * loss[1], wrong), f"plans the whole session: {how}, and strikes in the {share:.0%} of the hands that are open"))
    return out


def lowest(payers: Payers, words: str, loss: Fig, bar: float = TRICK, start: int = LOWEST) -> Optional[float]:
    """**The planner's rule:** the lowest cent, from ``start`` on, at which the highest upper 95% bound of these plans is under the bar."""
    return next((c / 100 for c in range(start, max(start, HIGHEST) + 1) if bound(plans(payers, words, c / 100, loss)) < bar), None)


def bound(rows: List[tuple]) -> float:
    return max(m + Z95 * e for m, e, _ in rows)


def safe(rows: List[tuple], bar: float = TRICK) -> bool:
    return bound(rows) < bar
