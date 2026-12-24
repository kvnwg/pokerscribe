"""Moves, hands and results in plain words."""
from __future__ import annotations

from collections import Counter
from typing import Dict, List, Optional, Sequence, Tuple

RANKS = "23456789TJQKA"
ONE = dict(zip(RANKS, ("two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "jack", "queen", "king", "ace")))
MANY = {r: ("sixes" if r == "6" else w + "s") for r, w in ONE.items()}
MOST_ROWS = 6  # of advice
STREETS = {"preflop": "Before the flop", "flop": "Flop", "turn": "Turn", "river": "River"}
SUIT = {"s": "♠", "h": "♥", "d": "♦", "c": "♣"}


def chips(x: float) -> str:
    return f"{x:,.0f}"


def cards(codes: Sequence[str]) -> str:
    """Ah Td as A♥ 10♦ (with the sign that asks for a plain letter, not a picture)."""
    return " ".join(("10" if c[0] == "T" else c[0]) + SUIT[c[1]] + "\ufe0e" for c in codes)


def _straight(ranks: set) -> Optional[str]:
    for top in range(12, 2, -1):
        run = [(top - k) % 13 for k in range(5)]  # the five below a five is an ace
        if all(RANKS[r] in ranks for r in run):
            return RANKS[top]
    return None


def made(category: str, seven: Sequence[str]) -> str:
    """What somebody holds: the engine's name for it, with its ranks: "two pair, kings and tens"."""
    counts = Counter(c[0] for c in seven)
    by = lambda n: sorted((r for r, k in counts.items() if k >= n), key=RANKS.index, reverse=True)
    if category == "high card":
        return f"{ONE[by(1)[0]]} high"
    if category == "pair":
        return f"a pair of {MANY[by(2)[0]]}"
    if category == "two pair":
        return f"two pair, {MANY[by(2)[0]]} and {MANY[by(2)[1]]}"
    if category == "three of a kind":
        return f"three {MANY[by(3)[0]]}"
    if category == "four of a kind":
        return f"four {MANY[by(4)[0]]}"
    if category == "full house":
        three = by(3)[0]
        return f"a full house, {MANY[three]} over {MANY[next(r for r in by(2) if r != three)]}"
    suit, _ = Counter(c[1] for c in seven).most_common(1)[0]
    flush = {c[0] for c in seven if c[1] == suit}
    if category == "straight":
        return f"a straight, {ONE[_straight(set(counts))]} high"
    if category == "flush":
        return f"a flush, {ONE[max(flush, key=RANKS.index)]} high"
    top = _straight(flush)
    return "a royal flush" if top == "A" else f"a straight flush, {ONE[top]} high"


def move(m: Dict, bet_before: int, all_in: bool = False) -> str:
    """A move that was made: "Raise to 300"."""
    if m["action"] == "raise":
        what = f"{'Raise to' if bet_before else 'Bet'} {chips(m['to'])}"
    elif m["action"] == "call":
        what = f"Call {chips(m['added'])}"
    else:
        what = m["action"].capitalize()
    return what + (", all in" if all_in else "")


def option(action: str, to: Optional[int], bet: int, most: int) -> str:
    """A move that could be made: "all in, 10,000". `bet` is what the others have bet, `most` all in."""
    if action != "raise":
        return action
    if to == most:
        return f"all in, {chips(to)}"
    return f"{'raise to' if bet else 'bet'} {chips(to)}"


def percent(p: float) -> str:
    return "under 1%" if p < 0.005 else "over 99%" if 0.995 <= p < 1 - 1e-9 else f"{p:.0%}"


def advice(rows: Sequence[Tuple[str, Optional[int], float]], bet: int, most: int) -> List[Tuple[str, float]]:
    """The bot's chances, the likeliest move first; in a long list the rarest are counted together."""
    all_ = [(option(a, to, bet, most), p) for a, to, p in sorted(rows, key=lambda x: -x[2])]
    if len(all_) <= MOST_ROWS:
        return all_
    return all_[:MOST_ROWS - 1] + [("something else", sum(p for _, p in all_[MOST_ROWS - 1:]))]


def sentence(rows: Sequence[Tuple[str, float]]) -> str:
    """"Raise to 300: 70%, call: 30%"."""
    text = ", ".join(f"{what}: {percent(p)}" for what, p in rows)
    return text[:1].upper() + text[1:]


def names(who: Sequence[str]) -> str:
    return who[0] if len(who) == 1 else ", ".join(who[:-1]) + " and " + who[-1]


def ending(seen: Dict, who: Sequence[str]) -> List[str]:
    """Who won what, one line for each winner's pots together: "You win 1,250 with two pair, kings and tens"."""
    result, lines = seen["result"], []
    pots: List[Tuple[Tuple[int, ...], int]] = []
    for pot in result["pots"]:  # pots with the same winners are one to the eye
        winners = tuple(sorted(pot["winners"]))
        if pots and pots[-1][0] == winners:
            pots[-1] = (winners, pots[-1][1] + pot["amount"])
        else:
            pots.append((winners, pot["amount"]))
    for k, (winners, amount) in enumerate(pots):
        what = chips(amount) if len(pots) == 1 else f"the {'main' if k == 0 else 'side'} pot of {chips(amount)}"
        category = result["made"][winners[0]]
        seven = (seen["places"][winners[0]]["cards"] or []) + seen["board"]
        held = f" with {made(category, seven)}" if category else ""
        if len(winners) == 1:
            verb = "win" if who[winners[0]] == "You" else "wins"
            lines.append(f"{who[winners[0]]} {verb} {what}{held}")
        else:
            lines.append(f"{names([who[w] for w in winners])} share {what}{held}")
    return lines
