"""X32's final reading, by the rule written before the run. final.py FILE...   (lines.jsonl of every machine)
All deals of a side count the same. The plain figure decides, AIVAT stands beside it."""
import json, math, sys

def add(t, x):
    t["n"] = t.get("n", 0) + x["deals"]
    for w in ("main", "aivat", "main base", "aivat base"):
        v = t.setdefault(w, [0.0, 0.0]); v[0] += x[w][0]; v[1] += x[w][1]
    for w in ("searched", "decisions", "fallback", "unsolved", "illegal"):
        t[w] = t.get(w, 0) + x.get(w, 0)
def stat(t, w):
    n, (s, q) = t["n"], t[w]; m = s / n
    return m, math.sqrt(max(q / n - m * m, 0) / (n - 1))
seen, kinds, side = set(), {}, {"strangers": {}, "copies": {}}
for p in sys.argv[1:]:
    for l in open(p):
        if not l.strip(): continue
        x = json.loads(l); key = (x["among"], x["seed"])
        if key in seen: print("TWICE, second one left out:", key); continue
        seen.add(key)
        s = "copies" if "cop" in x["among"].lower() else "strangers"
        add(kinds.setdefault((s, x["among"]), {}), x); add(side[s], x)
show = lambda t, w: "%+.2f ± %.2f" % stat(t, w)
for (s, k), t in sorted(kinds.items()) + [((s, "ALL"), t) for s, t in side.items() if t]:
    print(f"{s:9} {k:12} {t['n']:6} deals | search minus file {show(t,'main')} (aivat {show(t,'aivat')}) | the file {show(t,'main base')} | searched {t['searched']}, fallback {t['fallback']}, unsolved {t['unsolved']}, illegal {t['illegal']}")
if side["strangers"] and side["copies"]:
    (g, e), (c, f) = stat(side["strangers"], "main"), stat(side["copies"], "main")
    z, d, j = g / e, c - g, math.hypot(e, f)
    v = "CARRIES OVER" if z >= 2 else "MOSTLY KNOWLEDGE OF ITS OWN FILE" if d >= 2 * j else "NOT SETTLED"
    print(f"strangers z {z:+.2f}; copies minus strangers {d:+.2f} ± {j:.2f} (z {d/j:+.2f})  ->  {v}")
