"""How sure the third draft's spreads are: the spread of one dealt hand of 'council with search minus council', from the author's rows, with a bootstrap over table numbers (90 of 100): python3 spread.py FOLDER"""
import json, math, sys
import numpy as np
rng = np.random.default_rng(1319417); D = sys.argv[1]
def rows(n): return [json.loads(l) for l in open(f"{D}/{n}.jsonl")]
def sp(x, h): return x.std(ddof=1) * math.sqrt(h)
hands = {}
for t in ("strangers", "formula", "amateur", "learned", "part4-formula", "part4-amateur", "part4-learned"):
    r = rows(t); h = r[0]["hands"]; line = f"{t:14} {len(r) * h:6,} hands"
    for w, nm in ((1, "own"), (2, "all")):
        x = np.array([(q["arms"][1]["ways"][w] - q["arms"][0]["ways"][w]) / h for q in r]) 
        if not x.any(): continue
        b = [sp(x[rng.integers(0, len(x), len(x))], h) for _ in range(4000)]
        line += f" | {nm} {x.mean():+.2f}, spread {sp(x, h)/100*1:.2f} ({np.quantile(b, .05)/100:.2f} to {np.quantile(b, .95)/100:.2f})"
    if r[0].get("each") and r[0]["each"][0] and len(r[0]["each"][0][0]) == 5 and not t.startswith("part4"):
        d = []
        for q in r:
            a = {}
            for sign, e in ((-1, q["each"][0]), (1, q["each"][1])):
                for z in e: a[z[4]] = a.get(z[4], 0) + sign * z[2]
            d += list(a.values()) + [0] * (h - len(a))
        d = np.array(d); hands[t] = d; s = np.sort(d ** 2)[::-1]
        line += f" | by hand: spread {d.std()/100:.2f}, the ten largest hold {100 * s[:10].sum() / s.sum():.0f}%, the largest {abs(d).max()/100:.0f} bb"
    print(line)
