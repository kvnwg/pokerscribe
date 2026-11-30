"""Synthetic test pictures with their truth, drawn by PokerScribe's own demo table
(app/tests/demo_table.py). No real poker client and no captured table is involved.

Three suites:

  base      every demo layout, as the reader was developed on them
  unseen    layouts never used in reader development: a demo layout with new colours, text
            size, window scale and compression, made from a seed (perturb())
  degraded  the same tables, pixels made worse after drawing: low contrast, blur, noise,
            heavy JPEG (degrade()). The truth does not change.
  scaled    the same tables shown smaller or bigger after drawing (a window resized, a HiDPI
            screenshot, a phone screen): 0.5x, 0.75x, 1.5x, 2x. The truth's places scale with it.
  wild      what broke on outside screenshots, drawn (1 Dec 2026): action tags under the plate or
            over the picture with and without card backs, a points bar, 11 seats. These were used
            to fix those bugs, so they are reproductions, not held out.

Each item is (name, image, truth); truth follows pokerscribe_vision/evaluation.py. Tables are
random but within what a client shows (bets not above stacks, blinds before the flop, one
seat acting). Hands are not played: each picture stands alone, which is all a reader needs.
"""
from __future__ import annotations

import random
from dataclasses import replace
from typing import Dict, Iterator, List, Optional, Tuple

import cv2
import numpy as np

from app.tests.demo_table import Layout, SeatView, TableView, _shown_name, amount_text, layouts, render

NAMES = ["You", "Marlow", "Quinn", "Jasper", "Rhea", "Toby", "Ines", "Otto", "Pia", "Sven", "Wren", "Yara"]
RANKS, SUITS = "23456789TJQKA", "shdc"
DECK = [r + s for r in RANKS for s in SUITS]
DEGRADATIONS = ("lowcontrast", "blur", "noise", "jpeg40")
SCALES = (0.5, 0.75, 1.5, 2.0)

Item = Tuple[str, np.ndarray, dict]


def seat_count(lay: Layout) -> int:
    return len(lay.used_slots) if lay.used_slots is not None else len(lay.slots)


def _buttons(lay: Layout, to_call: float, current: float, stack: float, bet: float) -> List[str]:
    long = lay.button_labels == "long"

    def m(x):
        return amount_text(x, lay)

    total = stack + bet
    if to_call > 0:
        if to_call >= stack:
            out = ["Fold", f"All in {m(stack)}" if long else f"Call {m(stack)}"]
        else:
            out = ["Fold", f"Call {m(to_call)}", f"Raise to {m(min(total, 2 * current))}" if long else "Raise"]
    else:
        out = ["Check", (f"Raise to {m(min(total, 2 * current))}" if long else "Raise") if current > 0
               else (f"Bet {m(min(total, 2))}" if long else "Bet")]
    return [b.upper() for b in out] if lay.upper_buttons else out


def random_view(rng: random.Random, lay: Layout, hand_no: int) -> TableView:
    n = seat_count(lay)
    deck = DECK[:]
    rng.shuffle(deck)
    hero = [deck.pop(), deck.pop()]
    board_n = rng.choices([0, 3, 4, 5], weights=[3, 3, 2, 2])[0]
    board = [deck.pop() for _ in range(board_n)]
    button = rng.randrange(n)
    folded = {i for i in range(1, n) if rng.random() < 0.3}
    if len(folded) >= n - 1:
        folded.discard(max(folded))
    stacks = [float(rng.randrange(20, 400)) for _ in range(n)]
    bets = [0.0] * n
    if board_n == 0:
        sb, bb = (button + 1) % n, (button + 2) % n
        bets[sb], bets[bb] = 1.0, 2.0
        current = 2.0
        if rng.random() < 0.5:
            raiser = rng.choice([i for i in range(n) if i not in folded])
            current = float(rng.choice([4, 5, 6, 8]))
            bets[raiser] = current
    else:
        current = 0.0
        if rng.random() < 0.6:
            better = rng.choice([i for i in range(n) if i not in folded])
            current = float(rng.choice([2, 4, 6, 10, 15, 24]))
            bets[better] = current
            for i in range(n):
                if i != better and i not in folded and rng.random() < 0.4:
                    bets[i] = current
    for i in range(n):
        bets[i] = min(bets[i], stacks[i])
        stacks[i] -= bets[i]
    all_in = set()
    live = [i for i in range(1, n) if i not in folded]
    if live and rng.random() < 0.12:
        k = rng.choice(live)
        bets[k] += stacks[k]
        stacks[k] = 0.0
        all_in.add(k)
    collected = 0.0 if board_n == 0 else float(rng.randrange(3, 60) * 2)
    seats = []
    tags = {}
    for i in range(n):
        s = SeatView(NAMES[i], round(stacks[i], 2), round(bets[i], 2), has_cards=i not in folded, all_in=i in all_in)
        if (lay.action_tags or lay.tags_below) and i != 0 and rng.random() < (0.8 if lay.tags_below else 0.5):
            s.tag = "Fold" if i in folded else ("Raise" if bets[i] and bets[i] >= current and current > 2 else
                                                 ("Call" if bets[i] else "Check"))
            if lay.tags_below and i in all_in:
                s.tag = "All-in"
            elif lay.tags_below and board_n == 0 and i not in folded and bets[i] in (1.0, 2.0) and current == 2.0:
                s.tag = "Small Blind" if bets[i] == 1.0 else "Big Blind"
            tags[i] = s.tag
        seats.append(s)
    actors = [i for i in range(n) if i not in folded and i not in all_in]
    acting = rng.choice(actors) if actors and rng.random() < 0.85 else None
    buttons: List[str] = []
    if acting == 0:
        to_call = max(0.0, max(bets) - bets[0])
        buttons = _buttons(lay, to_call, max(bets), stacks[0], bets[0])
    return TableView(seats, hero, board, collected, button, acting, buttons, hand_no=hand_no,
                     timer_left=rng.uniform(0.2, 0.9))


def preflop_view(rng: random.Random, lay: Layout, hand_no: int) -> Tuple[TableView, Dict[int, str]]:
    """A table before the flop with the action played in order: blinds posted, then from the
    first player to act each one folds, calls (limps) or raises, up to a random point in the
    orbit. Returns the view and each seat's true role ("small_blind", "big_blind", "call",
    "raise"; folded players without chips in front have none)."""
    n = seat_count(lay)
    deck = DECK[:]
    rng.shuffle(deck)
    hero = [deck.pop(), deck.pop()]
    button = rng.randrange(n)
    sb, bb = (button, (button + 1) % n) if n == 2 else ((button + 1) % n, (button + 2) % n)
    stacks = [float(rng.randrange(40, 400)) for _ in range(n)]
    bets = [0.0] * n
    bets[sb], bets[bb] = 1.0, 2.0
    roles = {sb: "small_blind", bb: "big_blind"}
    folded: set = set()
    current = 2.0
    first = (bb + 1) % n
    order = [(first + k) % n for k in range(n)]  # first to act ... the big blind last
    stop = rng.randrange(0, n + 1)
    for seat in order[:stop]:
        r = rng.random()
        if seat != 0 and r < 0.4:
            folded.add(seat)
        elif r < 0.75 or bets[seat] >= stacks[seat]:
            if current > bets[seat]:
                bets[seat] = current
                roles[seat] = "call"
        else:
            current = float(min(stacks[seat], max(current + 2, round(current * rng.choice([2.0, 2.5, 3.0])))))
            bets[seat] = current
            roles[seat] = "raise"
    for i in range(n):
        bets[i] = min(bets[i], stacks[i])
        stacks[i] -= bets[i]
    for i in folded:
        if bets[i] == 0:
            roles.pop(i, None)
    live = [s for s in order[stop:] + order[:stop] if s not in folded]
    acting = live[0] if live else None
    seats = [SeatView(NAMES[i], round(stacks[i], 2), round(bets[i], 2), has_cards=i not in folded) for i in range(n)]
    buttons: List[str] = []
    if acting == 0:
        buttons = _buttons(lay, max(0.0, max(bets) - bets[0]), max(bets), stacks[0], bets[0])
    view = TableView(seats, hero, [], 0.0, button, acting, buttons, hand_no=hand_no, timer_left=rng.uniform(0.2, 0.9))
    return view, roles


def truth_of(view: TableView, lay: Layout, meta: dict) -> dict:
    u = lay.unit
    seats = []
    for i, s in enumerate(view.seats):
        state = "all_in" if s.all_in else ("in_hand" if s.has_cards else "folded")
        name = None if (s.tag and not lay.tags_below) else _shown_name(s.name, lay)
        seats.append({
            "index": i, "is_hero": i == 0, "plate": [float(v) for v in meta["plates"][i]],
            "name": name, "stack": None if s.all_in else round(s.stack * u, 2),
            "bet": (round(s.bet * u, 2) if s.bet > 0 else 0.0) if lay.show_bets else None, "state": state,
        })
    bets = sum(s.bet for s in view.seats)
    header = lay.header or ""
    return {
        "layout": lay.name,
        "seats": seats,
        "hero_cards": list(view.hero_cards),
        "board": list(view.board),
        "shown_cards": [c for s in view.seats if s.shown for c in s.shown],
        "pot": {"collected": round(view.collected * u, 2), "total": round((view.collected + bets) * u, 2),
                "mode": lay.pot_mode},
        "dealer_seat": view.button,
        "acting_seat": view.acting,
        "hero_to_act": bool(view.buttons),
        "buttons": list(view.buttons),
        "hand_id": str(357_618_000 + view.hand_no) if lay.hand_id and view.hand_no else None,
        "blinds": [1.0 * u, 2.0 * u] if "/" in header else None,
    }


def perturb(base: Layout, rng: random.Random, k: int) -> Layout:
    """A layout no reader change was tuned on: the base's geometry, new look."""

    def color(lo=20, hi=200):
        return tuple(rng.randrange(lo, hi) for _ in range(3))

    felt = color(30, 150)
    return replace(base, name=f"{base.name}~u{k}", felt=felt,
                   felt_edge=tuple(max(0, c - 30) for c in felt), background=color(10, 60),
                   back=color(30, 200), timer_color=color(120, 255),
                   text_size=max(16, base.text_size + rng.choice([-2, -1, 1, 2, 3])),
                   scale=rng.choice([0.75, 0.85, 1.0, 1.15, 1.3]),
                   jpeg_quality=rng.choice([None, 90, 75]))


def degrade(img: np.ndarray, kind: str, rng: random.Random) -> np.ndarray:
    if kind == "lowcontrast":  # washed out: 55% contrast around mid grey
        return np.clip(img.astype(np.float32) * 0.55 + 0.45 * 128, 0, 255).astype(np.uint8)
    if kind == "blur":
        return cv2.GaussianBlur(img, (3, 3), 0.9)
    if kind == "noise":
        noise = np.random.default_rng(rng.randrange(1 << 30)).normal(0, 7, img.shape)
        return np.clip(img.astype(np.float32) + noise, 0, 255).astype(np.uint8)
    if kind == "jpeg40":
        ok, enc = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 40])
        return cv2.imdecode(enc, cv2.IMREAD_COLOR)
    raise ValueError(kind)


def _draw(lay: Layout, rng: random.Random, hand_no: int) -> Tuple[np.ndarray, dict]:
    view = random_view(rng, lay, hand_no)
    img, meta = render(view, lay)
    return img, truth_of(view, lay, meta)


def base_layouts(names: Optional[List[str]] = None) -> Dict[str, Layout]:
    all_ = layouts()
    return {k: all_[k] for k in (names or list(all_))}


def suite(name: str, frames: int, seed: int, layout_names: Optional[List[str]] = None) -> Iterator[Item]:
    # one generator per layout (and degradation), so an item doesn't depend on which others are asked for
    lays = base_layouts(layout_names)
    if name == "base":
        for lname, lay in lays.items():
            rng = random.Random(f"base:{seed}:{lname}")
            for f in range(frames):
                img, truth = _draw(lay, rng, 100 + f)
                yield f"base/{lname}/{f}", img, truth
    elif name == "unseen":
        for k, (lname, lay) in enumerate(lays.items()):
            rng = random.Random(f"unseen:{seed}:{lname}")
            new = perturb(lay, rng, k)
            for f in range(frames):
                img, truth = _draw(new, rng, 200 + f)
                truth["layout"] = new.name
                yield f"unseen/{new.name}/{f}", img, truth
    elif name == "degraded":
        for kind in DEGRADATIONS:
            for lname, lay in lays.items():
                rng = random.Random(f"degraded:{seed}:{kind}:{lname}")
                for f in range(frames):
                    img, truth = _draw(lay, rng, 300 + f)
                    truth["degradation"] = kind
                    yield f"degraded/{kind}/{lname}/{f}", degrade(img, kind, rng), truth
    elif name == "scaled":
        for f_ in SCALES:
            for lname, lay in lays.items():
                rng = random.Random(f"scaled:{seed}:{f_}:{lname}")
                for f in range(frames):
                    img, truth = _draw(lay, rng, 400 + f)
                    yield f"scaled/x{f_:g}/{lname}/{f}", *scale_item(img, truth, f_)
    elif name == "wild":
        for lname, lay in wild_layouts().items():
            rng = random.Random(f"wild:{seed}:{lname}")
            for f in range(frames):
                img, truth = _draw(lay, rng, 500 + f)
                yield f"wild/{lname}/{f}", img, truth
    else:
        raise ValueError(f"unknown suite {name!r}")


def scale_item(img: np.ndarray, truth: dict, f: float) -> Tuple[np.ndarray, dict]:
    """The picture resized by f, and its truth with every place scaled with it."""
    h, w = img.shape[:2]
    out = cv2.resize(img, (int(round(w * f)), int(round(h * f))), interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC)
    t = dict(truth, scale=f)
    t["seats"] = [dict(s, plate=[v * f for v in s["plate"]]) for s in truth["seats"]]
    return out, t


def wild_layouts() -> Dict[str, Layout]:
    from app.tests.demo_table import ELEVEN_MAX

    L = layouts()
    return {
        "tags_avatar": replace(L["stock"], name="tags_avatar", tags_below=True),
        "tags_avatar_nobacks": replace(L["stock"], name="tags_avatar_nobacks", tags_below=True, opp_backs=False),
        "tags_plate_nobacks": replace(L["green"], name="tags_plate_nobacks", tags_below=True, opp_backs=False),
        "tags_plate": replace(L["wireframe"], name="tags_plate", tags_below=True),
        "points_bar": replace(L["avatars"], name="points_bar", points_bar=True, top_bar=False),
        "eleven": replace(L["wireframe"], name="eleven", slots=list(ELEVEN_MAX), used_slots=None, width=1600,
                          height=1000, text_size=18),
    }
