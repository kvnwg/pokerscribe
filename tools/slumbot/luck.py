"""Luck-adjusted results of a Slumbot match, from the hand log (``session.py``'s records).

AIVAT can't be used against Slumbot: its cards are seen only at a showdown and its strategy is
unknown. These measures can, each an unbiased estimate of our win rate:

- ``raw``: the chips won (Slumbot's ``winnings``).
- ``equity``: the same, except that a hand whose betting ended in an all-in before the river,
  with both hands shown, counts each seat's all-in equity over the boards still to come
  (``all_in_equity``, as the arena's plain figure), not the board that came.
- ``baseline``: Slumbot's ``baseline_winnings``, our result minus what Slumbot won playing
  itself with our cards in our seat. Its mean over both seats is our edge, because Slumbot
  against itself wins nothing over the two seats.
- ``baseline_equity``: both: ``baseline_winnings`` plus (``equity`` minus ``raw``).

Every figure is seat-balanced: the mean of the big blind's and the small blind's rates,
(m_BB + m_SB) / 2, with SE 0.5 * sqrt(se_BB^2 + se_SB^2), so a seat played a few more times
than the other changes nothing. The pilot (``choose``) picks the measure with the smallest SE;
the match is then judged on that one, and the others are reported.
"""
from __future__ import annotations

import math
from typing import Dict, Iterable, List, Optional

from .protocol import BIG_BLIND

MEASURES = ("raw", "equity", "baseline", "baseline_equity")


def values(hand: dict) -> Dict[str, Optional[float]]:
    """One hand's value in chips under each measure (None when the hand lacks what it needs)."""
    raw = float(hand["winnings"])
    eq = hand.get("all_in_equity")
    equity = raw if eq is None else float(eq[hand["seat"]])
    base = hand.get("baseline_winnings")
    base = None if base is None else float(base)
    return {"raw": raw, "equity": equity, "baseline": base,
            "baseline_equity": None if base is None else base + equity - raw}


def _rate(xs: List[float]) -> dict:
    n = len(xs)
    if n == 0:
        return {"hands": 0, "bb_per_100": None, "se": None, "sd_per_hand_bb": None}
    bb = [x / BIG_BLIND for x in xs]
    mean = sum(bb) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in bb) / (n - 1)) if n > 1 else float("nan")
    return {"hands": n, "bb_per_100": 100 * mean, "se": 100 * sd / math.sqrt(n),
            "sd_per_hand_bb": sd}


def measure(hands: Iterable[dict], name: str) -> dict:
    """The seat-balanced rate of one measure, with each seat's."""
    by_seat = {0: [], 1: []}
    missing = 0
    for h in hands:
        v = values(h)[name]
        if v is None:
            missing += 1
            continue
        by_seat[h["seat"]].append(v)
    bb, sb = _rate(by_seat[0]), _rate(by_seat[1])
    out = {"measure": name, "BB": bb, "SB": sb, "missing": missing,
           "hands": bb["hands"] + sb["hands"]}
    if bb["hands"] < 2 or sb["hands"] < 2:
        out.update(bb_per_100=None, se=None, z=None, sd_per_hand_bb=None)
        return out
    m = (bb["bb_per_100"] + sb["bb_per_100"]) / 2
    se = 0.5 * math.sqrt(bb["se"] ** 2 + sb["se"] ** 2)
    out.update(bb_per_100=m, se=se, z=m / se if se > 0 else None,
               # The sd a hand that gives this SE at this many hands, for sizing.
               sd_per_hand_bb=se * math.sqrt(out["hands"]) / 100)
    return out


def report(hands: List[dict]) -> dict:
    """Every measure, and the counts a reader wants beside them."""
    out = {m: measure(hands, m) for m in MEASURES}
    out["hands"] = len(hands)
    out["all_in_equity_hands"] = sum(1 for h in hands if h.get("all_in_equity") is not None)
    out["showdowns"] = sum(1 for h in hands if h.get("showdown"))
    out["checks"] = {k: sum(1 for h in hands if h.get("check") == k)
                     for k in ("ok", "mismatch", "unchecked")}
    fixes = {}
    for h in hands:
        for d in h.get("engine") or []:
            if d.get("fix"):
                fixes[d["fix"]] = fixes.get(d["fix"], 0) + 1
    out["fixed_actions"] = fixes
    return out


def choose(pilot: dict, candidates=MEASURES) -> str:
    """The measure with the smallest seat-balanced SE in the pilot's report (``raw`` when none
    has one). Every hand has the raw value, so the others are only candidates when no hand
    lacks them."""
    best, best_se = "raw", None
    for m in candidates:
        r = pilot[m]
        if r.get("se") is None or r.get("missing"):
            continue
        if best_se is None or r["se"] < best_se:
            best, best_se = m, r["se"]
    return best


def judge(result: dict, name: str, z_above: float) -> dict:
    """The decision on measure ``name``: passes when z is above ``z_above`` (Kevin's bar for
    the Slumbot match, 29 Nov 2026: not behind Slumbot, z above -2.5). The figure, its SE and
    whether it also beats Slumbot (z at least 2.5) are always given."""
    r = result[name]
    z = r.get("z")
    return {"measure": name, "bb_per_100": r.get("bb_per_100"), "se": r.get("se"), "z": z,
            "pass_if_z_above": z_above, "passes": z is not None and z > z_above,
            "ahead": z is not None and z >= 2.5}
