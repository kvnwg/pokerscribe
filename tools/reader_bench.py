"""How well the screen reader reads, and nothing else: no strategy, no instructions, offline.

    python tools/reader_bench.py known --per-layout 10            # our 12 demo layouts
    python tools/reader_bench.py unseen --tables 200 --seed 9001  # tables it has never seen
    ... --out <folder>                                             # failure pictures and a log

Each picture is drawn by the demo table (app/tests/demo_table.py) from a random moment of a hand
(the street, stacks, bets, folds, all-ins, the dealer button, whose turn, the buttons, cards
shown at a showdown), read by TableRecognizer alone, and compared with what was drawn. The
strategy engine is never imported: nothing here decides a move.

"unseen" draws every table from a fresh random layout: the seats' places, the table's size,
colours and felt, the text font and size, the deck (card size, rank font, drawn or font suits,
two or four colours, face and back colours), the currency and how amounts are written, the pot's
label, plates or round pictures, buttons, your cards (bigger, overlapping, fanned, dimmed after
you fold), the picture's scale; then the picture itself: brightness and contrast, gamma, uneven
lighting, blur, noise, clutter in the margins (banners, round icons, a clock, a table number),
something lying over part of one of your cards, and JPEG compression last. The card fonts are
ones the reader's templates were never built from (tools/build_templates.py, RANK_FONTS), so a
right card is the reader generalizing, not recognizing a template. The seed decides everything:
the same seed draws the same tables. Judge changes on seeds you didn't look at while making them.

Measured separately, each as right, wrong, missed (and made up where that can happen):
card ranks and suits (yours, the board's, and cards shown at other seats), face-down cards (a
back read as a face-up card is the worst mistake there is: never allowed), cards held or not
(backs against a folded seat), stacks, bets, button amounts, positions, the pot, your turn, and
seats found. Cards are scored on the reader's best reading (its guess where it isn't sure);
"wrong, sure" counts the wrong ones it was sure of, which the app would use without asking.
The report gives accuracy by category, then by what was varied (rank font, scale, ...), then
the failures, each with its picture and what was drawn.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
import tempfile
import time
from collections import defaultdict
from dataclasses import asdict, dataclass, field, replace
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2  # noqa: E402
import numpy as np  # noqa: E402

from app.recognition.recognizer import TableRecognizer  # noqa: E402
from app.state.positions import assign_positions  # noqa: E402
from app.tests.demo_table import (EIGHT_MAX, NINE_MAX, SIX_MAX, Layout, SeatView, TableView, amount_text,  # noqa: E402
                                  layouts, render)
from app.tests.synthetic import Theme, find_font  # noqa: E402
from app.vision.card_recognizer import CardRecognizer  # noqa: E402
from app.vision.ocr import FallbackOcr  # noqa: E402

RANKS, SUITS = "23456789TJQKA", "shdc"
DECK = [r + s for r in RANKS for s in SUITS]

# Text fonts for names and amounts (whatever of these is installed).
TEXT_POOL = [
    "DejaVuSans.ttf", "DejaVuSans-Bold.ttf", "DejaVuSerif.ttf", "LiberationSans-Regular.ttf",
    "LiberationSans-Bold.ttf", "LiberationSerif-Regular.ttf", "FreeSans.ttf", "FreeSansBold.ttf",
    "FreeSerif.ttf", "Carlito-Regular.ttf", "Carlito-Bold.ttf", "Caladea-Regular.ttf", "Inter-Regular.otf",
    "Inter-Medium.otf", "Inter-SemiBold.otf", "Inter-Regular.ttf", "JetBrainsMono-Regular.ttf",
    "CrimsonText-Regular.ttf", "GilliusADF-Regular.otf", "texgyreheros-regular.otf", "texgyreadventor-regular.otf",
    "lmsans10-regular.otf", "Loma.ttf", "Arial.ttf", "Verdana.ttf", "Helvetica.ttc", "Avenir.ttc",
]
# Card rank fonts the templates were never built from (tools/build_templates.py, RANK_FONTS).
RANK_POOL = [
    "texgyreadventor-bold.otf", "GilliusADF-Bold.otf", "Loma-Bold.ttf", "lmsans10-bold.otf",
    "CrimsonText-Bold.ttf", "texgyreschola-bold.otf", "texgyrebonum-bold.otf", "texgyrecursor-bold.otf",
    "JetBrainsMono-Bold.ttf", "JetBrainsMono-ExtraBold.ttf", "Inter-ExtraBold.otf", "Inter-SemiBold.otf",
    "DejaVuSansMono-Bold.ttf", "FreeMonoBold.ttf", "LiberationMono-Bold.ttf", "LiberationSerif-Regular.ttf",
    "FreeSerif.ttf", "lmroman10-bold.otf", "Arial Black.ttf", "Futura.ttc", "Gill Sans.ttc",
]
SUIT_POOL = ["FreeSerif.ttf", "FreeSans.ttf"]  # fonts with suit symbols that the suit templates weren't built from
SYLLABLES = ["ka", "ri", "mo", "zen", "lu", "tor", "vi", "an", "del", "sa", "ber", "no", "qui", "ex", "pal", "ju",
             "ro", "tik", "gra", "fe", "os", "mi", "ul", "dra", "ce"]
SB, BB = 1.0, 2.0
# where the pictures sit on tables with round player pictures (as app/tests/demo_table.py's "avatars")
AVATAR_SLOTS = [(0.50, 0.80), (0.24, 0.76), (0.09, 0.45), (0.24, 0.13), (0.50, 0.10), (0.76, 0.13), (0.91, 0.45),
                (0.76, 0.76)]


def _fonts(names: List[str]) -> List[str]:
    out = []
    for n in names:
        p = find_font(n)
        if p and p not in out:
            out.append(p)
    return out


# ------------------------------------------------------------------------- random tables
def random_layout(rng: random.Random, name: str, players: int) -> Tuple[Layout, dict]:
    """A layout nobody drew by hand, and what was chosen (for the report)."""
    avatar = rng.random() < 0.35 and players <= 8
    if avatar:
        base, felt_box, ratio = AVATAR_SLOTS, (0.17, 0.19, 0.83, 0.70), rng.uniform(0.72, 0.80)
    else:
        base = rng.choice([SIX_MAX, EIGHT_MAX, NINE_MAX]) if players <= 6 else rng.choice([EIGHT_MAX, NINE_MAX])
        base = base if len(base) >= players else NINE_MAX
        felt_box, ratio = (0.17, 0.20, 0.83, 0.74), rng.uniform(0.66, 0.76)
    jit = rng.uniform(0.0, 0.02)
    slots = [(min(0.95, max(0.05, x + rng.uniform(-jit, jit))), min(0.92, max(0.1, y + rng.uniform(-jit, jit))))
             for x, y in base]
    slots[0] = base[0]
    used = None
    if len(slots) != players:
        k = len(slots)
        used = sorted({int(j * k / players + 0.5) % k for j in range(players)})
        if len(used) != players:
            used = list(range(players))
    hue = rng.choice(["green", "blue", "red", "grey", "purple", "teal"])
    felt = {"green": (30, 110, 64), "blue": (28, 70, 130), "red": (120, 34, 40), "grey": (72, 72, 66),
            "purple": (80, 40, 110), "teal": (24, 104, 104)}[hue]
    felt = tuple(int(max(0, min(255, c * rng.uniform(0.75, 1.25)))) for c in felt)
    bg = tuple(rng.randint(8, 40) for _ in range(3))
    plate = tuple(rng.randint(20, 80) for _ in range(3))
    light = rng.randint(200, 250)
    text_fonts, rank_fonts = _fonts(TEXT_POOL), _fonts(RANK_POOL)
    text_font = rng.choice(text_fonts) if text_fonts else None
    rank_font = rng.choice(rank_fonts) if rank_fonts else None
    suit_fonts = _fonts(SUIT_POOL)
    suit_font = rng.choice(suit_fonts) if suit_fonts and rng.random() < 0.3 else None
    card_w = rng.randint(44, 80)
    card_h = int(card_w * rng.uniform(1.3, 1.5))
    face = tuple(rng.randint(232, 255) for _ in range(3))
    deck = Theme(card_w=card_w, card_h=card_h, rank_font=rank_font, suit_font=suit_font,
                 four_color=rng.random() < 0.3, face=face)
    pot_mode = rng.choice(["total", "pot", "all"])
    currency = rng.choice(["$", "$", "€", "£", ""])
    lay = Layout(
        name,
        width=rng.randint(1000, 1600), height=0, background=bg, felt=felt, felt_box=felt_box,
        felt_edge=tuple(int(c * 0.6) for c in felt),
        slots=slots, used_slots=used, empty_seat_text=rng.choice(["Empty seat", "Sit here", "Open", ""]),
        text_font=text_font, text_size=rng.randint(16, 28),
        plate=plate, plate_edge=tuple(min(255, c + 50) for c in plate),
        name_color=(light, light, light - 5), stack_color=rng.choice([(light, light, light), (255, 214, 102),
                                                                       (150, 230, 150)]),
        hero_plate=tuple(rng.randint(10, 90) for _ in range(3)), currency=currency,
        pot_mode=pot_mode, show_bets=pot_mode != "all",
        header=rng.choice(["", "Table {cur}{sb}/{cur}{bb}".replace("{sb}", "1").replace("{bb}", "2"),
                           "Blinds {sb}/{bb} · No Limit Hold'em", "Practice table 7"]),
        timer_bar=rng.random() < 0.6, glow=rng.random() < 0.7, hand_id=rng.random() < 0.5,
        empty_board_slots=rng.random() < 0.5, question_slots=rng.random() < 0.15, deck=deck,
        hero_card_scale=rng.choice([1.0, 1.0, 1.25, 1.5, 1.8]),
        back=tuple(rng.randint(20, 200) for _ in range(3)),
        button_labels=rng.choice(["short", "long"]), upper_buttons=rng.random() < 0.3,
        buttons_style=rng.choice(["row", "row", "column", "bar"]), sizing_buttons=rng.random() < 0.3,
        action_tags=rng.random() < 0.2,
        seat_style="avatar" if avatar else "plate", name_above=avatar and rng.random() < 0.3,
        amount_fmt=rng.choice(["prefix", "suffix", "spaced", "nocomma"]) if currency else "prefix",
        stack_box=rng.choice(["none", "pill", "outline"]) if avatar else "none",
        bet_fmt=rng.choice(["chip", "chip", "bare"]),
        level=rng.choice(["none", "none", "corner", "text"] + (["badge"] if avatar else [])),
        acting_ring=avatar and rng.random() < 0.5,
        pot_style=rng.choice(["label", "tight", "stacked"]) if pot_mode != "total" else "label",
        hero_card_overlap=rng.choice([0.0, 0.0, rng.uniform(0.1, 0.45)]),
        hero_card_tilt=rng.choice([0.0, 0.0, rng.uniform(3.0, 12.0)]),
        folded_card_dim=rng.uniform(0.3, 0.6) if rng.random() < 0.5 else 0.0,
        unit=rng.choice([1.0, 1.0, 5.0, 10.0, 0.05]),
        scale=rng.choice([1.0, 1.0, rng.uniform(0.6, 1.3)]),
    )
    lay = replace(lay, height=int(lay.width * ratio))
    chosen = {
        "rank_font": os.path.basename(rank_font or "default"), "text_font": os.path.basename(text_font or "default"),
        "suit_font": os.path.basename(suit_font) if suit_font else "drawn", "card_h": card_h,
        "four_color": deck.four_color, "seat_style": lay.seat_style, "felt": hue, "currency": currency or "none",
        "amount_fmt": lay.amount_fmt, "pot_mode": pot_mode,
        "overlap": ("none" if not lay.hero_card_overlap else
                    "under 30%" if lay.hero_card_overlap < 0.3 else "30% and over"),
        "tilt": ("upright" if not lay.hero_card_tilt else
                 "under 8 deg" if lay.hero_card_tilt < 8 else "8 deg and over"),
        "hero_scale": lay.hero_card_scale, "scale": round(lay.scale, 2),
        "unit": lay.unit, "size": (lay.width, lay.height),
    }
    return lay, chosen


def random_name(rng: random.Random) -> str:
    n = "".join(rng.choice(SYLLABLES) for _ in range(rng.randint(2, 3)))
    n = n.capitalize() if rng.random() < 0.6 else n
    if rng.random() < 0.35:
        n += str(rng.randint(1, 999))
    return n[:12]


def random_view(rng: random.Random, n: int, lay: Layout, hand_no: int) -> TableView:
    """One moment of a hand at n seats (screen order, yours first), consistent with itself."""
    deck = DECK[:]
    rng.shuffle(deck)
    street = rng.choices(["preflop", "flop", "turn", "river", "showdown"], [3, 2, 2, 2, 1])[0]
    board_n = {"preflop": 0, "flop": 3, "turn": 4, "river": 5, "showdown": 5}[street]
    button = rng.randrange(n)
    names = []
    while len(names) < n:
        nm = random_name(rng)
        if nm.lower() not in (x.lower() for x in names):
            names.append(nm)
    stacks = [round(rng.uniform(4, 600), rng.choice([0, 0, 1, 2])) for _ in range(n)]
    bets = [0.0] * n
    folded = [False] * n
    order = [(button + 1 + k) % n for k in range(n)] if n > 2 else [button, (button + 1) % n]
    if street == "preflop":
        sb_i, bb_i = (order[0], order[1]) if n > 2 else (button, (button + 1) % n)
        bets[sb_i], bets[bb_i] = SB, BB
        level = BB
        for i in (order[2:] if n > 2 else []):
            r = rng.random()
            if r < 0.45:
                folded[i] = True
            elif r < 0.75:
                bets[i] = level
            elif r < 0.95:
                level = round(level * rng.uniform(2.0, 3.5))
                bets[i] = level
    elif street != "showdown":
        out = rng.sample(range(n), k=rng.randint(0, max(0, n - 2)))
        for i in out:
            folded[i] = True
        live = [i for i in range(n) if not folded[i]]
        if rng.random() < 0.6 and live:
            bettor = rng.choice(live)
            level = round(rng.uniform(2, 60), rng.choice([0, 0, 1]))
            bets[bettor] = level
            for i in live:
                if i != bettor and rng.random() < 0.5:
                    bets[i] = level
    else:
        out = rng.sample(range(n), k=rng.randint(0, max(0, n - 2)))
        for i in out:
            folded[i] = True
    for i in range(n):
        stacks[i] = max(stacks[i], bets[i] + 1)
        stacks[i] = round(stacks[i] - bets[i], 2)
    all_in = [False] * n
    if rng.random() < 0.15:
        i = rng.choice([k for k in range(n) if not folded[k]] or [0])
        bets[i] = round(bets[i] + stacks[i], 2) if street != "showdown" else bets[i]
        stacks[i], all_in[i] = 0.0, True
    hero_folded = folded[0]
    shown: Dict[int, Tuple[str, str]] = {}
    cards = {i: (deck[2 * i], deck[2 * i + 1]) for i in range(n)}
    board = deck[2 * n: 2 * n + board_n]
    if street == "showdown":
        live = [i for i in range(1, n) if not folded[i]]
        for i in live:
            if rng.random() < 0.85:
                shown[i] = cards[i]
    collected = 0.0 if street == "preflop" else round(rng.uniform(3, 400), rng.choice([0, 1, 2]))
    live = [i for i in range(n) if not folded[i] and not all_in[i]]
    acting = None if street == "showdown" or not live else rng.choice(live)
    buttons: List[str] = []
    if acting == 0:
        top = max(bets)
        to_call = round(min(top - bets[0], stacks[0]), 2)
        long = lay.button_labels == "long"
        if to_call > 0:
            buttons = ["Fold", f"Call {amount_text(to_call, lay)}"]
            if stacks[0] > to_call:
                min_to = round(min(stacks[0] + bets[0], top + max(BB, top - BB)), 2)
                buttons.append(f"Raise to {amount_text(min_to, lay)}" if long else "Raise")
        else:
            buttons = ["Check", f"Bet {amount_text(min(stacks[0], BB), lay)}" if long else "Bet"]
    seats = [SeatView(names[i], stacks[i], bets[i], has_cards=not folded[i], all_in=all_in[i], shown=shown.get(i),
                      tag=None) for i in range(n)]
    hero_cards = list(cards[0]) if (not hero_folded or lay.folded_card_dim) else []
    return TableView(seats, hero_cards, board, collected, button, acting, buttons, hand_no=hand_no,
                     timer_left=rng.uniform(0.15, 0.95))


# ------------------------------------------------------------------------- the picture
@dataclass
class Effects:
    contrast: float = 1.0
    brightness: float = 0.0
    gamma: float = 1.0
    lighting: str = "even"
    light_strength: float = 0.0
    blur: float = 0.0
    noise: float = 0.0
    clutter: int = 0
    over_card: bool = False
    over_index: bool = False  # something over the top-left corner of your first card: its rank and suit hidden
    jpeg: Optional[int] = None


def random_effects(rng: random.Random) -> Effects:
    return Effects(
        contrast=rng.choice([1.0, rng.uniform(0.7, 1.3)]), brightness=rng.choice([0.0, rng.uniform(-30, 30)]),
        gamma=rng.choice([1.0, rng.uniform(0.75, 1.35)]), lighting=rng.choice(["even", "vignette", "gradient"]),
        light_strength=rng.uniform(0.1, 0.45), blur=rng.choice([0.0, 0.0, rng.uniform(0.3, 1.2)]),
        noise=rng.choice([0.0, rng.uniform(1.0, 6.0)]), clutter=rng.choice([0, 1, 2, 4, 6]),
        over_card=rng.random() < 0.25, jpeg=rng.choice([None, None, rng.randint(55, 95)]),
    )


CLUTTER_TEXT = ["Welcome back!", "Daily bonus", "Tournaments", "Lobby", "Table 8", "21:37", "Chat", "Settings",
                "Leaderboard", "Missions 2/5", "New!", "Sound on"]


def apply_effects(img: np.ndarray, meta: dict, lay: Layout, fx: Effects, rng: random.Random) -> np.ndarray:
    out = img.copy()
    H, W = out.shape[:2]
    k = lay.scale
    keep = [(x - w / 2 - 10, y - h / 2 - 10, x + w / 2 + 10, y + h / 2 + 10) for x, y, w, h in meta["plates"]]
    keep += [(x - 6, y - 6, x + w + 6, y + h + 6) for _, (x, y, w, h) in meta["buttons"]]
    keep += [(x * k - 6, y * k - 6, (x + w) * k + 6, (y + h) * k + 6) for x, y, w, h in
             meta["hero_boxes"] + meta["board_boxes"]]
    # clutter in the margins, never over a plate, a button or a card
    for _ in range(fx.clutter):
        for _try in range(20):
            cw, ch = rng.randint(40, 180), rng.randint(24, 60)
            x = rng.choice([rng.randint(0, max(1, int(0.12 * W))),
                            rng.randint(int(0.80 * W), max(int(0.80 * W) + 1, W - cw))])
            y = rng.choice([rng.randint(0, max(1, int(0.12 * H))),
                            rng.randint(int(0.84 * H), max(int(0.84 * H) + 1, H - ch))])
            box = (x, y, x + cw, y + ch)
            if any(not (box[2] < a or box[0] > c or box[3] < b or box[1] > d) for a, b, c, d in keep):
                continue
            col = tuple(float(rng.randint(30, 220)) for _ in range(3))
            if rng.random() < 0.5:
                sub = out[y:y + ch, x:x + cw]
                sub[:] = (sub * 0.4 + np.array(col) * 0.6).astype(np.uint8)
                cv2.putText(out, rng.choice(CLUTTER_TEXT), (x + 6, y + ch // 2 + 6), cv2.FONT_HERSHEY_SIMPLEX,
                            0.45 + 0.2 * rng.random(), (240, 240, 240), 1, cv2.LINE_AA)
            else:
                r = ch // 2
                cv2.circle(out, (x + r, y + r), r, col, -1, cv2.LINE_AA)
                cv2.circle(out, (x + r, y + r), max(2, r // 3), (250, 250, 250), -1, cv2.LINE_AA)
            keep.append(box)
            break
    # something over the lower right of one of your cards (an emoji, a chat bubble): the index stays clear
    if fx.over_card and meta["hero_boxes"]:
        x, y, w, h = rng.choice(meta["hero_boxes"])
        x, y, w, h = x * k, y * k, w * k, h * k
        r = int(0.28 * h)
        cv2.circle(out, (int(x + 0.78 * w), int(y + 0.80 * h)), r, (40, 200, 230), -1, cv2.LINE_AA)
    if fx.over_index and meta["hero_boxes"]:
        x, y, w, h = meta["hero_boxes"][0]
        x, y, w, h = x * k, y * k, w * k, h * k
        cv2.rectangle(out, (int(x - 2), int(y - 2)), (int(x + 0.55 * w), int(y + 0.5 * h)), (70, 60, 200), -1)
    # lighting, contrast, gamma, blur, noise
    out = out.astype(np.float32)
    if fx.lighting != "even":
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        if fx.lighting == "vignette":
            r2 = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
            gain = 1.0 - fx.light_strength * np.clip(r2 / 2.0, 0, 1)
        else:
            gain = 1.0 - fx.light_strength * (xx / W if rng.random() < 0.5 else yy / H)
        out *= gain[..., None]
    out = out * fx.contrast + fx.brightness
    out = np.clip(out, 0, 255)
    if fx.gamma != 1.0:
        out = 255.0 * (out / 255.0) ** fx.gamma
    if fx.blur:
        out = cv2.GaussianBlur(out, (0, 0), fx.blur)
    if fx.noise:
        out = out + np.random.default_rng(rng.randrange(2 ** 32)).normal(0, fx.noise, out.shape)
    out = np.clip(out, 0, 255).astype(np.uint8)
    if fx.jpeg:
        ok, enc = cv2.imencode(".jpg", out, [cv2.IMWRITE_JPEG_QUALITY, int(fx.jpeg)])
        out = cv2.imdecode(enc, cv2.IMREAD_COLOR)
    return out


# ------------------------------------------------------------------------- scoring
CATEGORIES = ["card rank", "card suit", "your cards", "board cards", "shown cards", "face-down card", "cards held",
              "stack", "bet", "button amount", "position", "pot", "your turn", "seat found"]
WHOLE = {"your": "your cards", "board": "board cards"}  # a card is right when its rank and suit both are
SURE_CATS = ("card rank", "card suit", "your cards", "board cards", "shown cards", "stack", "bet")


@dataclass
class Tally:
    right: int = 0
    wrong: int = 0
    missed: int = 0
    made_up: int = 0
    wrong_sure: int = 0
    guessed: int = 0  # missed (not sure enough to use), but the best guess was right

    @property
    def total(self) -> int:
        return self.right + self.wrong + self.missed

    def add(self, other: "Tally") -> None:
        for k in ("right", "wrong", "missed", "made_up", "wrong_sure", "guessed"):
            setattr(self, k, getattr(self, k) + getattr(other, k))


@dataclass
class FrameScore:
    tallies: Dict[str, Tally] = field(default_factory=lambda: defaultdict(Tally))
    failures: List[Tuple[str, str]] = field(default_factory=list)  # (category, what happened)

    def mark(self, cat: str, outcome: str, detail: str = "", sure: bool = False, guessed: bool = False) -> None:
        t = self.tallies[cat]
        setattr(t, outcome, getattr(t, outcome) + 1)
        if outcome == "wrong" and sure:
            t.wrong_sure += 1
        if outcome == "missed" and guessed:
            t.guessed += 1
            return  # not a failure worth a picture: the reader saw it but wasn't sure enough
        if outcome != "right":
            self.failures.append((cat, f"{outcome}{' (sure)' if sure and outcome == 'wrong' else ''}: {detail}"))


def close(a: float, b: float) -> bool:
    return abs(a - b) <= max(0.011, 0.005 * abs(b))


def _match_plates(points: List[Tuple[float, float]], plates) -> Dict[int, int]:
    """Index of each point -> screen seat, by the nearest plate (within its size)."""
    out = {}
    for k, pt in enumerate(points):
        if pt is None:
            continue
        best = min(range(len(plates)), key=lambda i: (plates[i][0] - pt[0]) ** 2 + (plates[i][1] - pt[1]) ** 2)
        x, y, w, h = plates[best]
        if abs(x - pt[0]) < max(w, 2 * h) and abs(y - pt[1]) < 2.0 * h:
            out[k] = best
    return out


def _card_marks(sc: FrameScore, where: str, truth: List[str], got: List[Tuple[Optional[str], bool]]) -> None:
    whole = WHOLE.get(where, "shown cards")
    for k, t in enumerate(truth):
        g, sure = got[k] if k < len(got) else (None, False)
        if g is None:
            sc.mark(whole, "missed", f"{where} card {k + 1}: {t} not read")
        elif g == t:
            sc.mark(whole, "right")
        else:
            sc.mark(whole, "wrong", f"{where} card {k + 1}: read {g}, true {t}", sure)
        for cat, idx in (("card rank", 0), ("card suit", 1)):
            if g is None:
                sc.mark(cat, "missed", f"{where} card {k + 1}: {t} not read")
            elif g[idx] == t[idx]:
                sc.mark(cat, "right")
            else:
                sc.mark(cat, "wrong", f"{where} card {k + 1}: read {g}, true {t}", sure)
    for k in range(len(truth), len(got)):
        if got[k][0] is not None:
            sc.tallies["card rank"].made_up += 1
            sc.failures.append(("card rank", f"made up: {where} card {k + 1} read as {got[k][0]}, none there"))


def _aligned(fields, readings, boxes, k: float) -> List[Tuple[Optional[str], bool]]:
    """The reader's cards in the order they were drawn: each matched to the drawn card its
    picture lies on (a card it missed leaves a gap instead of shifting the others)."""
    out: List[Tuple[Optional[str], bool]] = [(None, False)] * len(boxes)
    extra = []
    for f, r in zip(fields, readings):
        best = (f.value or f.guess), f.known
        if best[0] is None:
            continue
        j = None
        if r is not None:
            cx, cy = r.center
            for idx, (x, y, w, h) in enumerate(boxes):
                if x * k <= cx <= (x + w) * k and y * k <= cy <= (y + h) * k and out[idx][0] is None:
                    j = idx
                    break
        if j is None:
            extra.append(best)
        else:
            out[j] = best
    return out + extra


def _buttons_truth(view: TableView, lay: Layout) -> List[Tuple[str, Optional[float]]]:
    from app.state.model import Action

    out = []
    for label in view.buttons:
        a = Action.parse(label)
        if a is not None:
            out.append((a.kind, a.amount))
    return out


def _amount(cat: str, sc: FrameScore, f, truth: float, who: str) -> None:
    """An amount: right or wrong when the reader is sure of it, missed otherwise (with its guess)."""
    if f.known:
        ok = close(float(f.value), truth)
        sc.mark(cat, "right" if ok else "wrong", f"{who}: read {f.value:g}, true {truth:g}", sure=True)
    else:
        guessed = f.guess is not None and close(float(f.guess), truth)
        sc.mark(cat, "missed", f"{who}: {truth:g} not read"
                + (f" (guess {f.guess:g})" if f.guess is not None else ""), guessed=guessed)


def score(res, view: TableView, lay: Layout, meta: dict) -> FrameScore:
    sc = FrameScore()
    st = res.state
    u = lay.unit
    plates = meta["plates"]
    n = len(view.seats)
    seat_of = _match_plates([(plates[0][0], plates[0][1]) if p.is_hero else p.anchor for p in st.players], plates)
    found = set(seat_of.values())
    for i in range(n):
        sc.mark("seat found", "right" if i in found else "missed", f"seat {i} ({view.seats[i].name}) not found")
    extra = len([p for p in st.players if p.is_hero or p.anchor]) - len(seat_of)
    if extra > 0:
        sc.tallies["seat found"].made_up += extra
        sc.failures.append(("seat found", f"made up: {extra} seat(s) read where none is"))
    lost = "" if len(found) == n else " (a seat was not found)"
    positions = assign_positions(list(range(n)), view.button)
    for k, p in enumerate(st.players):
        i = seat_of.get(k)
        if i is None:
            continue
        s = view.seats[i]
        _amount("stack", sc, p.stack, s.stack * u, s.name)
        if lay.show_bets:
            _amount("bet", sc, p.bet, s.bet * u, s.name)
        if p.position.known:
            sc.mark("position", "right" if p.position.value == positions.get(i) else "wrong",
                    f"{s.name}: read {p.position.value}, true {positions.get(i)}{lost}")
        else:
            sc.mark("position", "missed", f"{s.name}: {positions.get(i)} not read{lost}")
    # your cards and the board, on the best reading (the guess where the reader isn't sure)
    k = lay.scale
    if view.hero_cards:
        _card_marks(sc, "your", view.hero_cards, _aligned(st.hero_cards, res.hero_readings, meta["hero_boxes"], k))
    elif any((f.value or f.guess) for f in st.hero_cards):
        sc.tallies["card rank"].made_up += 1
        sc.failures.append(("card rank", "made up: your cards read where none are"))
    _card_marks(sc, "board", view.board, _aligned(st.board, res.board_readings, meta["board_boxes"], k))
    # the other seats: cards shown face up, face down (backs), or none (folded)
    lay_seats = res.layout.seats
    lay_seat_of = _match_plates([s.center for s in lay_seats], plates)
    others: Dict[int, List] = defaultdict(list)
    drawn = [("board", j, b) for j, b in enumerate(meta["board_boxes"])] + \
            [("your", j, b) for j, b in enumerate(meta["hero_boxes"])]
    for r in res.layout.other_cards:
        cx, cy = r.center
        on = [(where, j) for where, j, (x, y, w, h) in drawn
              if x * k <= cx <= (x + w) * k and y * k <= cy <= (y + h) * k]
        if on:
            # a board card or one of yours, read but not taken as one (already counted missed
            # there): not a seat's card, face down or shown
            where, j = on[0]
            sc.failures.append((f"{where} cards", f"{where} card {j + 1} read as {r.code or r.guess} but not taken "
                                f"as a {'board card' if where == 'board' else 'card of yours'}"))
            continue
        nearest = min(range(n), key=lambda i: (plates[i][0] - cx) ** 2 + (plates[i][1] - cy) ** 2)
        others[nearest].append(r)
    for i in range(1, n):
        s = view.seats[i]
        reads = [(r.code or r.guess, r.code is not None) for r in sorted(others.get(i, []), key=lambda r: r.box[0])]
        if s.shown:
            _card_marks(sc, f"{s.name}'s shown", list(s.shown), reads)
        elif s.has_cards:
            made = [(g, sure) for g, sure in reads if g is not None]
            for g, sure in made:
                sc.failures.append(("face-down card", f"made up: {s.name}'s face-down card read as {g}"
                                    f"{' (sure)' if sure else ' (a guess)'}"))
            sc.tallies["face-down card"].made_up += len(made)
            sc.mark("face-down card", "right" if not made else "wrong", f"{s.name}: face-down cards read as cards")
        elif reads:
            sc.tallies["card rank"].made_up += len(reads)
            sc.failures.append(("card rank", f"made up: {s.name} folded, cards read {[g for g, _ in reads]}"))
        if i not in found:
            continue  # counted under "seat found"
        ls = [lay_seats[k] for k, j in lay_seat_of.items() if j == i]
        held = ls[0].has_cards if ls else None
        truth_held = bool(s.has_cards)
        if held is None:
            sc.mark("cards held", "missed", f"{s.name}: {'holds cards' if truth_held else 'folded'}, not read")
        else:
            sc.mark("cards held", "right" if bool(held) == truth_held else "wrong",
                    f"{s.name}: read {'holds cards' if held else 'no cards'}, true "
                    f"{'holds cards' if truth_held else 'folded'}")
    # the pot: the number in the middle, with or without this round's bets as the reader says.
    # Where no bets are drawn (they go straight into the pot) the number is everything.
    bets = sum(s.bet for s in view.seats) * u
    collected = view.collected * u
    shown_pot = collected if lay.pot_mode == "pot" else collected + bets
    if shown_pot > 0:
        if st.pot.known:
            v = float(st.pot.value)
            ok = (close(v, collected + bets) and (st.pot_includes_bets or not lay.show_bets or bets == 0)) or \
                 (close(v, collected) and not st.pot_includes_bets)
            sc.mark("pot", "right" if ok else "wrong", f"read {v:g} (bets in it: {st.pot_includes_bets}), "
                    f"true {collected:g} before this round's bets, {collected + bets:g} with them")
        else:
            sc.mark("pot", "missed", f"pot {shown_pot:g} not read")
    # the buttons' amounts and whose turn
    read_buttons = [(a.kind, a.amount) for a in (st.available_actions.value or [])] if st.available_actions.known \
        else []
    for kind, amt in _buttons_truth(view, lay):
        hit = [b for b in read_buttons if b[0] == kind]
        if not hit:
            sc.mark("button amount", "missed", f"{kind} {'' if amt is None else f'{amt:g}'} not read")
        elif amt is None or (hit[0][1] is not None and close(float(hit[0][1]), amt)):
            sc.mark("button amount", "right")
        else:
            sc.mark("button amount", "wrong", f"{kind}: read {hit[0][1]}, true {amt:g}")
    yours = view.acting == 0
    said_yours = st.hero_to_act.known and bool(st.hero_to_act.value)
    if yours:
        sc.mark("your turn", "right" if said_yours else "missed", "your turn not read")
    else:
        sc.mark("your turn", "wrong" if said_yours else "right",
                f"read as yours, true {'nobody' if view.acting is None else view.seats[view.acting].name}'s")
    return sc


# ------------------------------------------------------------------------- running
class Bench:
    def __init__(self, out: Optional[str]) -> None:
        cards = CardRecognizer(tempfile.mkdtemp(prefix="reader-bench-"), 0.70, require_learned=False)
        self.ocr = FallbackOcr("auto")
        self.rec = TableRecognizer(cards, self.ocr, 0.70)
        self.out = out
        self.totals: Dict[str, Tally] = defaultdict(Tally)
        self.by: Dict[Tuple[str, str], Dict[str, Tally]] = defaultdict(lambda: defaultdict(Tally))
        self.examples: Dict[str, List[dict]] = defaultdict(list)
        self.frames = 0
        self.seconds = 0.0
        self.log = None
        if out:
            os.makedirs(out, exist_ok=True)
            self.log = open(os.path.join(out, "failures.jsonl"), "w")

    def frame(self, tag: str, img, meta, view, lay, factors: dict) -> None:
        t0 = time.perf_counter()
        res = self.rec.recognize(img)
        self.seconds += time.perf_counter() - t0
        self.frames += 1
        sc = score(res, view, lay, meta)
        for cat, t in sc.tallies.items():
            self.totals[cat].add(t)
            for f, v in factors.items():
                self.by[(f, str(v))][cat].add(t)
        if sc.failures:
            path = None
            if self.out:
                path = os.path.join(self.out, f"{tag}.png")
                cv2.imwrite(path, img)
            for cat, detail in sc.failures:
                if len(self.examples[cat]) < 6:
                    self.examples[cat].append({"frame": tag, "detail": detail, "image": path})
                if self.log:
                    self.log.write(json.dumps({"frame": tag, "category": cat, "detail": detail, "factors": factors},
                                              default=str) + "\n")

    def report(self, title: str, factor_keys: List[str],
               by_cats: Tuple[str, ...] = ("card rank", "card suit", "stack", "bet", "pot", "position")) -> str:
        lines = [f"== {title}: {self.frames} pictures, {self.seconds / max(1, self.frames):.2f} s a picture",
                 f"   {'category':<16}{'right':>7}{'wrong':>7}{'missed':>8}{'(guess right)':>14}{'made up':>9}"
                 f"{'accuracy':>10}{'wrong, sure':>13}"]
        for cat in CATEGORIES:
            t = self.totals.get(cat)
            if t is None or (t.total == 0 and not t.made_up):
                continue
            acc = f"{100 * t.right / t.total:.1f}%" if t.total else "-"
            lines.append(f"   {cat:<16}{t.right:>7}{t.wrong:>7}{t.missed:>8}{t.guessed:>14}{t.made_up:>9}{acc:>10}"
                         + (f"{t.wrong_sure:>13}" if cat in SURE_CATS else ""))
        for f in factor_keys:
            rows = sorted((v, d) for (ff, v), d in self.by.items() if ff == f)
            if len(rows) < 2:
                continue
            lines.append(f"   by {f}:")
            for v, d in rows:
                parts = []
                for cat in by_cats:
                    t = d.get(cat)
                    if t is not None and (t.total or t.made_up):
                        made = f" ({t.made_up} made up)" if t.made_up else ""
                        sure = f" ({t.wrong_sure} wrong, sure)" if t.wrong_sure else ""
                        parts.append(f"{cat} {100 * t.right / max(1, t.total):.0f}% of {t.total}{sure}{made}")
                lines.append(f"      {v:<28} " + ", ".join(parts))
        lines.append("   failures (up to 6 a category):")
        for cat in CATEGORIES:
            for ex in self.examples.get(cat, []):
                img = f"  [{os.path.basename(ex['image'])}]" if ex.get("image") else ""
                lines.append(f"      {cat}: {ex['detail']}{img}")
        return "\n".join(lines)


# ------------------------------------------------------------------------- your cards, one change at a time
# Each condition redraws the same deals with one thing changed, on our 12 layouts (read right
# as they are), so a failure points at the one thing that changed.
HOLE_CONDITIONS: List[Tuple[str, dict, dict]] = [
    ("plain", {}, {}),
    ("overlap 25%", {"hero_card_overlap": 0.25}, {}),
    ("overlap 45%", {"hero_card_overlap": 0.45}, {}),
    ("overlap 60%", {"hero_card_overlap": 0.60}, {}),
    ("fanned 5 deg", {"hero_card_tilt": 5.0}, {}),
    ("fanned 10 deg", {"hero_card_tilt": 10.0}, {}),
    ("fanned 15 deg", {"hero_card_tilt": 15.0}, {}),
    ("fanned 8 deg, overlap 35%", {"hero_card_tilt": 8.0, "hero_card_overlap": 0.35}, {}),
    ("cards x0.75", {"hero_card_scale": 0.75}, {}),
    ("cards x1.6", {"hero_card_scale": 1.6}, {}),
    ("cards x2.2", {"hero_card_scale": 2.2}, {}),
    ("window x0.6", {"scale": 0.6}, {}),
    ("contrast 0.55", {}, {"contrast": 0.55, "brightness": 50.0}),
    ("contrast 1.5", {}, {"contrast": 1.5, "brightness": -60.0}),
    ("dark (gamma 1.6)", {}, {"gamma": 1.6}),
    ("JPEG 45", {}, {"jpeg": 45}),
    ("blur 1.2", {}, {"blur": 1.2}),
    ("lower right covered", {}, {"over_card": True}),
    ("index covered (card 1)", {}, {"over_index": True}),
    ("dimmed after folding 35%", {"folded_card_dim": 0.35}, {"folded": True}),
    ("dimmed after folding 60%", {"folded_card_dim": 0.60}, {"folded": True}),
    ("folded, cards gone", {}, {"folded": True}),
]


def _place(plate, W: int, H: int) -> str:
    x, y = plate[0] / W, plate[1] / H
    row = "top" if y < 0.4 else ("bottom" if y > 0.62 else "middle")
    col = "left" if x < 0.36 else ("right" if x > 0.64 else "centre")
    return f"{row} {col}"


def _live_view(rng: random.Random, n: int, lay: Layout, hand_no: int, street: Optional[str] = None) -> TableView:
    for _ in range(200):
        v = random_view(rng, n, lay, hand_no)
        if v.seats[0].has_cards and v.hero_cards and (street is None or len(v.board) == {"preflop": 0, "flop": 3}.get(
                street, len(v.board))) and not any(s.shown for s in v.seats):
            return v
    raise RuntimeError("no deal with your cards in it")


def run_holecards(deals: int, seed: int, out: Optional[str]) -> Bench:
    from app.tests.demo_table import for_players

    bench = Bench(out)
    for name, lay0 in layouts().items():
        n = min(6, len(lay0.used_slots) if lay0.used_slots is not None else len(lay0.slots))
        lay0 = for_players(lay0, n) or lay0
        for d in range(deals):
            rng = random.Random(f"{seed}-{name}-{d}")
            view = _live_view(rng, n, lay0, d + 1)
            for cond, lay_changes, fx_changes in HOLE_CONDITIONS:
                lay = replace(lay0, **lay_changes)
                fx_args = {k: v for k, v in fx_changes.items() if k != "folded"}
                v = view
                if fx_changes.get("folded"):
                    seats = [replace(view.seats[0], has_cards=False)] + list(view.seats[1:])
                    live = [i for i in range(1, n) if seats[i].has_cards and not seats[i].all_in]
                    v = replace(view, seats=seats, acting=live[0] if live else None, buttons=[],
                                hero_cards=view.hero_cards if lay.folded_card_dim else [])
                img, meta = render(v, lay)
                img = apply_effects(img, meta, lay, Effects(**fx_args), random.Random(1))
                number = HOLE_CONDITIONS.index((cond, lay_changes, fx_changes))
                tag = f"hole-{name}-{d}-{cond.split()[0].replace(',', '')}{number}"
                bench.frame(tag, img, meta, v, lay, {"condition": cond, "layout": name})
            # the cards shown at each seat in turn (a showdown with one player showing), then all at once
            sd_rng = random.Random(f"{seed}-{name}-{d}-sd")
            deck = DECK[:]
            sd_rng.shuffle(deck)
            board = deck[:5]
            img0, meta0 = render(view, lay0)
            H0, W0 = img0.shape[:2]
            for i in list(range(1, n)) + ["all"]:
                seats = []
                for j, s in enumerate(view.seats):
                    show = j > 0 and (i == "all" or j == i)
                    cards = (deck[5 + 2 * j], deck[6 + 2 * j]) if show else None
                    seats.append(replace(s, bet=0.0, has_cards=show or j == 0, shown=cards, all_in=False,
                                         stack=max(s.stack, 1.0)))
                v = replace(view, seats=seats, board=board, acting=None, buttons=[],
                            collected=max(view.collected, 20.0))
                img, meta = render(v, lay0)
                place = "all seats at once" if i == "all" else _place(meta0["plates"][i], W0, H0)
                bench.frame(f"shown-{name}-{d}-{i}", img, meta, v, lay0,
                            {"condition": f"shown: {place}", "layout": name})
            # backs against folded seats: half the others hold cards, half folded
            for t in range(2):
                b_rng = random.Random(f"{seed}-{name}-{d}-backs-{t}")
                seats = [view.seats[0]] + [replace(s, has_cards=b_rng.random() < 0.5, shown=None)
                                           for s in view.seats[1:]]
                v = replace(view, seats=seats)
                img, meta = render(v, lay0)
                bench.frame(f"backs-{name}-{d}-{t}", img, meta, v, lay0, {"condition": "face down or folded",
                                                                       "layout": name})
    return bench


def run_known(per_layout: int, seed: int, out: Optional[str]) -> Bench:
    bench = Bench(out)
    rng = random.Random(seed)
    for name, lay in layouts().items():
        n = len(lay.used_slots) if lay.used_slots is not None else len(lay.slots)
        n = min(n, 6)
        from app.tests.demo_table import for_players
        lay_n = for_players(lay, n) or lay
        for k in range(per_layout):
            view = random_view(rng, n, lay_n, k + 1)
            img, meta = render(view, lay_n)
            bench.frame(f"{name}-{k:03d}", img, meta, view, lay_n, {"layout": name})
    return bench


def face_brightness(img: np.ndarray, meta: dict, lay: Layout) -> Optional[float]:
    """How bright your cards' faces came out in the final picture (HSV value, 0 to 255): the
    darker of the two, each its 75th percentile (the face, not the ink). The card finder only
    takes faces of 175 and over (app/vision/cards.py, LIGHT_V)."""
    k = lay.scale
    vals = []
    for x, y, w, h in meta["hero_boxes"]:
        x0, y0 = max(0, int(x * k)), max(0, int(y * k))
        crop = img[y0:int((y + h) * k), x0:int((x + w) * k)]
        if crop.size:
            vals.append(float(np.percentile(cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)[..., 2], 75)))
    return min(vals) if vals else None


def run_unseen(tables: int, seed: int, out: Optional[str], players: Optional[int]) -> Bench:
    bench = Bench(out)
    for k in range(tables):
        rng = random.Random(seed * 1_000_003 + k)
        n = players or rng.choice([2, 3, 4, 5, 6, 6, 6, 6, 7, 8, 9])
        lay, chosen = random_layout(rng, f"unseen-{seed}-{k}", n)
        view = random_view(rng, n, lay, k + 1)
        fx = random_effects(rng)
        img, meta = render(view, lay)
        img = apply_effects(img, meta, lay, fx, rng)
        factors = dict(chosen)
        v = face_brightness(img, meta, lay)
        factors["your cards"] = ("none" if not view.hero_cards else
                                 "dimmed after a fold" if not view.seats[0].has_cards else "in the hand")
        factors["face brightness"] = ("no cards" if v is None else "under 175" if v < 175 else
                                      "175 to 205" if v < 205 else "205 and over")
        factors.update({"players": n, "lighting": fx.lighting, "jpeg": "none" if not fx.jpeg else
                        ("<75" if fx.jpeg < 75 else ">=75"), "blur": "yes" if fx.blur else "no",
                        "clutter": fx.clutter, "over_card": fx.over_card,
                        "card_h_bucket": ("<70" if chosen["card_h"] < 70 else
                                          "70-95" if chosen["card_h"] < 95 else ">=95"),
                        "scale_bucket": "<0.8" if lay.scale < 0.8 else ("0.8-1.1" if lay.scale <= 1.1 else ">1.1")})
        bench.frame(f"unseen-{seed}-{k:04d}", img, meta, view, lay, factors)
        if bench.log:
            bench.log.write(json.dumps({"frame": f"unseen-{seed}-{k:04d}", "effects": asdict(fx), "layout": chosen},
                                       default=str) + "\n")
    return bench


def main(argv: Optional[List[str]] = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="mode", required=True)
    k = sub.add_parser("known", help="our 12 demo layouts")
    k.add_argument("--per-layout", type=int, default=10)
    k.add_argument("--seed", type=int, default=1)
    k.add_argument("--out", default=None)
    u = sub.add_parser("unseen", help="random layouts nobody drew by hand")
    u.add_argument("--tables", type=int, default=200)
    u.add_argument("--seed", type=int, default=9001)
    u.add_argument("--players", type=int, default=None, help="always this many players (default: 2 to 9)")
    u.add_argument("--out", default=None)
    h = sub.add_parser("holecards", help="your cards and shown cards, one change at a time, on our 12 layouts")
    h.add_argument("--deals", type=int, default=3)
    h.add_argument("--seed", type=int, default=5)
    h.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    if args.mode == "holecards":
        bench = run_holecards(args.deals, args.seed, args.out)
        print(bench.report(f"your cards and shown cards, seed {args.seed}", ["condition", "layout"],
                           by_cats=("your cards", "shown cards", "face-down card", "cards held")))
    elif args.mode == "known":
        bench = run_known(args.per_layout, args.seed, args.out)
        print(bench.report(f"known layouts, seed {args.seed}", ["layout"]))
    else:
        bench = run_unseen(args.tables, args.seed, args.out, args.players)
        print(bench.report(f"unseen layouts, seed {args.seed}",
                           ["your cards", "face brightness", "rank_font", "suit_font", "card_h_bucket", "four_color",
                            "seat_style", "overlap", "tilt", "hero_scale", "scale_bucket", "jpeg", "blur", "lighting",
                            "clutter", "over_card", "currency", "amount_fmt", "pot_mode", "text_font", "players"],
                           by_cats=("your cards", "board cards", "card suit", "stack", "bet", "pot", "position")))
    if args.out:
        print(f"   pictures of the failures and failures.jsonl in {args.out}")


if __name__ == "__main__":
    main()
