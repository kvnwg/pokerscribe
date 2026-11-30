"""Make a river SPOT with DeepStack-style pseudo-random ranges, pruned as the search prunes (timing only)."""
import itertools, json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mkspot import combo_text, rng_range, R, S
def main(seed, spr, out):
    rnd = random.Random(seed)
    deck = [r + s for r in R for s in S]
    board = rnd.sample(deck, 5)
    live = [c for c in deck if c not in board]
    combos = [combo_text(a, b) for a, b in itertools.combinations(live, 2)]
    ranges = {}
    for who in ("oop", "ip"):
        order = combos[:]; rnd.shuffle(order); w = {}; rng_range(order, 1.0, rnd, w); m = max(w.values())
        ranges[who] = {c: round(v / m, 6) for c, v in w.items() if v >= 0.001 * m}
    spot = {"format": "pokerscribe-spot", "version": 1, "id": "r01", "street": "river", "title": "timing",
            "tags": [], "board": board, "pot": 100, "stacks": [int(spr * 100)] * 2, "spr": spr, "max_raises": 2,
            "sizes": {p: {"bets": [0.33, 0.75, 1.5], "raises": [0.75], "allin": True} for p in ("oop", "ip")},
            "range_text": {"oop": "", "ip": ""}, "ranges": ranges}
    json.dump(spot, open(out, "w"))
main(int(sys.argv[1]), float(sys.argv[2]), sys.argv[3])
