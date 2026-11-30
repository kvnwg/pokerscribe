"""Make a 200bb-style turn SPOT with DeepStack-style pseudo-random ranges (for timing only)."""
import json, random, sys, itertools
R = "23456789TJQKA"; S = "shdc"
def combo_text(a, b):
    ra, rb = R.index(a[0]), R.index(b[0])
    if ra < rb or (ra == rb and S.index(a[1]) > S.index(b[1])): a, b = b, a
    return a + b
def rng_range(hands, p, rnd, out):
    if len(hands) == 1:
        out[hands[0]] = p; return
    p1 = rnd.uniform(0, p); h = len(hands) // 2
    rng_range(hands[:h], p1, rnd, out); rng_range(hands[h:], p - p1, rnd, out)
def main(seed, spr, out):
    rnd = random.Random(seed)
    deck = [r + s for r in R for s in S]
    board = rnd.sample(deck, 4)
    live = [c for c in deck if c not in board]
    combos = [combo_text(a, b) for a, b in itertools.combinations(live, 2)]
    ranges = {}
    for who in ("oop", "ip"):
        order = combos[:]; rnd.shuffle(order)  # stand-in for the hand-strength order
        w = {}; rng_range(order, 1.0, rnd, w)
        m = max(w.values())
        ranges[who] = {c: max(round(v / m, 6), 1e-6) for c, v in w.items()}
    pot = 100
    spot = {"format": "pokerscribe-spot", "version": 1, "id": "t01", "street": "turn",
            "title": "timing", "tags": [], "board": board, "pot": pot,
            "stacks": [int(spr * pot)] * 2, "spr": spr, "max_raises": 2,
            "sizes": {p: {"bets": [0.33, 0.75, 1.5], "raises": [0.75], "allin": True} for p in ("oop", "ip")},
            "river_sizes": {p: {"bets": [0.75], "raises": [], "allin": True} for p in ("oop", "ip")},
            "range_text": {"oop": "", "ip": ""}, "ranges": ranges}
    json.dump(spot, open(out, "w"))
if __name__ == "__main__": main(int(sys.argv[1]), float(sys.argv[2]), sys.argv[3])
