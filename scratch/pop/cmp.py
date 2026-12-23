"""AUDIT X1: tools/compare.py with extra, audit-only opponents of another functional form.

rec      recreational: plays by what the hand is called (pair, top pair, draw), not by a strength
         score; limps most hands and strong ones too; small bets with one pair, big with two pair or
         better; calls any pair or draw; bluffs missed draws on the river now and then
rec2     the same with other habits (tighter before the flop, raises more, folds weak pairs)
These are not the project's held-out tables and never touch them.
"""
import os, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO); sys.path.insert(0, REPO + "/tools")
os.chdir(REPO)
import simulate as sim
import compare
from app.poker import hands

BB = sim.BB
HIGH = {r: i for i, r in enumerate("23456789TJQKA", 2)}
REC = {
    # play: share of hands by high-card points; raise: share raised; loose: calls raises with
    "rec": dict(limp=0.55, raise_=0.05, call_raise=0.33, three=0.015, pair_calls=True, small=0.35, big=0.9, bluff=0.15, raise_big=0.35),
    "rec2": dict(limp=0.33, raise_=0.14, call_raise=0.20, three=0.04, pair_calls=False, small=0.5, big=1.0, bluff=0.30, raise_big=0.6),
}

def points(cards):
    a, b = sorted((HIGH[c[0]] for c in cards), reverse=True)
    p = a + b * 0.8
    if a == b:
        p += 12
    if cards[0][1] == cards[1][1]:
        p += 2.5
    if a != b and a - b <= 2:
        p += 1.5
    return p

_ORDER = None
def pct(cards):
    """share of hands with more points (0 best)"""
    global _ORDER
    if _ORDER is None:
        deck = [r + s for r in "23456789TJQKA" for s in "cdhs"]
        _ORDER = sorted((points((x, y)) for i, x in enumerate(deck) for y in deck[i + 1:]), reverse=True)
    import bisect
    p = points(cards)
    lo, hi = 0, len(_ORDER)
    while lo < hi:
        m = (lo + hi) // 2
        if _ORDER[m] >= p - 1e-9: lo = m + 1
        else: hi = m
    return lo / len(_ORDER)

def made(cards, board):
    """0 nothing, 1 weak pair, 2 top pair or overpair, 3 two pair or better (using a hole card)"""
    rank = hands.evaluate(cards, board)
    cat = 0
    b = sorted((HIGH[c[0]] for c in board), reverse=True)
    h = [HIGH[c[0]] for c in cards]
    if rank <= 3325:  # two pair or better
        import collections
        n = collections.Counter(b)
        if max(n.values()) >= 2 and not (h[0] in b or h[1] in b or h[0] == h[1]) and rank > 1609:
            return 0
        return 3
    if rank <= 6185:  # one pair
        if h[0] == h[1]:
            return 2 if h[0] > b[0] else 1
        for x in h:
            if x in b:
                return 2 if x == b[0] else 1
        return 0
    return cat

_plain = sim.bot_decide
def decide(h, i, rng):
    s = h.seats[i]
    if s.style not in REC:
        return _plain(h, i, rng)
    k = REC[s.style]
    to_call = h.current - s.bet
    total = s.stack + s.bet
    if not h.board:
        p = pct(s.cards)
        if h.current <= BB:
            if p <= k["raise_"] and rng.random() < 0.7:
                return "raise", min(total, (2.5 + 2.5 * rng.random()) * BB)
            if p <= k["limp"]:
                return ("call", 0.0) if to_call > 0 else ("check", 0.0)
            return ("check", 0.0) if to_call <= 0 else ("fold", 0.0)
        if p <= k["three"]:
            return "raise", min(total, h.current * 3)
        if p <= k["call_raise"] * (0.35 if h.current >= 20 * BB else 1.0):
            return "call", 0.0
        return ("check", 0.0) if to_call <= 0 else ("fold", 0.0)
    m = made(s.cards, h.board)
    draw = bool(hands.draws(s.cards, h.board)) if len(h.board) < 5 else False
    pot = h.pot
    if to_call <= 0:
        if m >= 3 and rng.random() < 0.8:
            return "raise", min(total, h.current + max(BB, k["big"] * pot))
        if m == 2 and rng.random() < 0.6:
            return "raise", min(total, h.current + max(BB, k["small"] * pot))
        if m == 0 and rng.random() < (k["bluff"] if len(h.board) == 5 else k["bluff"] / 2):
            return "raise", min(total, h.current + max(BB, k["small"] * pot))
        return "check", 0.0
    price = to_call / (pot + to_call)
    if m >= 3:
        if rng.random() < k["raise_big"]:
            return "raise", min(total, h.current * 2.8 + pot * 0.3)
        return "call", 0.0
    if m == 2 and price <= 0.40:
        return "call", 0.0
    if m == 1 and price <= (0.34 if k["pair_calls"] else 0.22):
        return "call", 0.0
    if draw and price <= 0.36:
        return "call", 0.0
    return "fold", 0.0

sim.bot_decide = decide
for name in REC:
    sim.HELD_OUT[name] = {"base": (0.3, 0.1, 0.03, 0.8, 0.4, 0.1, 0.5)}
sim.TABLES["recs"] = ["rec"] * 5
sim.TABLES["recmix"] = ["rec", "rec2", "rec", "rec2", "rec"]
import hidden
if hasattr(hidden, "bot_decide"):
    hidden.bot_decide = decide
if __name__ == "__main__":
    if sys.argv[1:2] != ["--each"]:
        compare.main()
        sys.exit()
    # --each PREFIX TABLES ARGS...: one process (the strategies are loaded once), a file and a seed a table
    import contextlib
    prefix, names, rest = sys.argv[2], sys.argv[3].split(","), sys.argv[4:]
    for k, name in enumerate(names):
        out = f"{prefix}-{name}.txt"
        if os.path.exists(out):
            continue
        sys.argv = ["compare.py"] + rest + ["--tables", name, "--seed", str(7700101 + k)]
        with open(out + ".tmp", "w") as f, contextlib.redirect_stdout(f):
            compare.main()
        os.rename(out + ".tmp", out)
