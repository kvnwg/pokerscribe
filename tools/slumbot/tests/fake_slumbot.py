"""A stand-in for the Slumbot API in the job's tests: a transport (``post(path, body)``) that deals
hands from a seed, plays Slumbot's seat with a simple policy (it checks or calls, and sometimes
raises to an off-menu size before the flop), and scores the hands with a small evaluator.

``fail`` lists request numbers (1-based) that fail as a network error would, ``reject`` the ones
whose action is refused, and ``on_request`` is called with each request's number first (a test
sends its SIGTERM from there).
"""
from __future__ import annotations

import itertools
import random
import urllib.error

from tools.slumbot.protocol import chips_won, parse_action

RANKS = "23456789TJQKA"
DECK = [r + s for r in RANKS for s in "cdhs"]


def score5(cards):
    ranks = sorted((RANKS.index(c[0]) for c in cards), reverse=True)
    counts = sorted(((ranks.count(r), r) for r in set(ranks)), reverse=True)
    flush = len({c[1] for c in cards}) == 1
    uniq = sorted(set(ranks), reverse=True)
    straight = None
    if len(uniq) == 5 and uniq[0] - uniq[4] == 4:
        straight = uniq[0]
    elif uniq == [12, 3, 2, 1, 0]:
        straight = 3
    if straight is not None and flush:
        return (8, straight)
    if counts[0][0] == 4:
        return (7, counts[0][1], counts[1][1])
    if counts[0][0] == 3 and counts[1][0] == 2:
        return (6, counts[0][1], counts[1][1])
    if flush:
        return (5, *ranks)
    if straight is not None:
        return (4, straight)
    if counts[0][0] == 3:
        return (3, counts[0][1], *[r for c, r in counts[1:]])
    if counts[0][0] == 2 and counts[1][0] == 2:
        return (2, counts[0][1], counts[1][1], counts[2][1])
    if counts[0][0] == 2:
        return (1, counts[0][1], *[r for c, r in counts[1:]])
    return (0, *ranks)


def rank7(cards) -> int:
    """Lower is better, as treys ranks."""
    best = max(score5(c) for c in itertools.combinations(cards, 5))
    value = 0
    for x in best + (0,) * (6 - len(best)):
        value = value * 16 + x
    return 16 ** 6 - value


def append(action: str, token: str) -> str:
    before = parse_action(action)
    s = action + token
    h = parse_action(s)
    if h.over and h.all_in:
        s += "/" * (3 - before.street)
    elif not h.over and h.street > before.street:
        s += "/"
    return s


class FakeSlumbot:
    TOKEN = "fake-secret-token-123"

    def __init__(self, seed: int = 1, fail=(), reject=(), on_request=None):
        self.rng = random.Random(seed)
        self.fail = set(fail)
        self.reject = set(reject)
        self.on_request = on_request
        self.requests = 0
        self.hands = 0
        self.pos = 1
        self.hand = None

    def post(self, path: str, body: dict) -> dict:
        self.requests += 1
        if self.on_request:
            self.on_request(self.requests)
        if self.requests in self.fail:
            raise urllib.error.URLError("fake outage")
        if path.endswith("/new_hand"):
            return self.new_hand(body)
        if path.endswith("/act"):
            if body.get("token") != self.TOKEN:
                return {"error_msg": "bad token"}
            if self.requests in self.reject:
                return {"error_msg": "fake rejection"}
            return self.act(body["incr"])
        return {"error_msg": f"unknown path {path}"}

    def new_hand(self, body):
        self.hands += 1
        self.pos = 1 - self.pos
        deck = DECK[:]
        self.rng.shuffle(deck)
        self.hand = {"ours": deck[:2], "bots": deck[2:4], "board": deck[4:9], "action": ""}
        old = ""
        self.slumbot_moves()
        r = self.state(old)
        if not body.get("token"):
            r["token"] = self.TOKEN
        return r

    def act(self, incr):
        h = self.hand
        old = h["action"]
        try:
            h["action"] = append(old, incr)
        except ValueError as e:
            return {"error_msg": f"illegal action: {e}"}
        self.slumbot_moves()
        return self.state(old)

    def slumbot_moves(self):
        h = self.hand
        while True:
            hist = parse_action(h["action"])
            if hist.over or hist.to_act == self.pos:
                return
            b = hist.raise_bounds()
            if hist.street == 0 and b and not hist.actions and self.hands % 3 == 0:
                tok = f"b{min(b[0] + 50, b[1])}"           # off the blueprint's menu
            elif hist.can_check():
                tok = "k"
            else:
                tok = "c"
            h["action"] = append(h["action"], tok)

    def state(self, old):
        h = self.hand
        hist = parse_action(h["action"])
        shown = hist.board_cards_needed()
        r = {"old_action": old, "action": h["action"], "client_pos": self.pos,
             "hole_cards": h["ours"], "board": h["board"][:shown]}
        if hist.over:
            if hist.folded is not None:
                won = chips_won(hist, self.pos)
            else:
                won = chips_won(hist, self.pos, rank7(h["ours"] + h["board"]),
                                rank7(h["bots"] + h["board"]))
                r["bot_hole_cards"] = h["bots"]
            r.update(winnings=won, baseline_winnings=won // 2, won_pot=won,
                     session_num_hands=self.hands)
        return r
