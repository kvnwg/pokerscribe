"""Where B0 folds before the flop facing a bet and the blueprint raises (the first decision
where they part, in B0's first plays): the blueprint's raise, the price, the position, and its
own decisions in its play of the hand. python threebet.py DIR (a diag.py output)."""
import glob
import json
import os
import sys
from collections import Counter, defaultdict
d = sys.argv[1]
run = json.load(open(os.path.join(d, "run.json")))
res = run["resampled"]; n = len(res)
sp = [json.loads(x) for p in glob.glob(os.path.join(d, "split-*.jsonl")) for x in open(p)]
plays = defaultdict(lambda: defaultdict(dict))
for r in sp:
    plays[(r["deck"], r["rot"])][r["j"]][r["who"]] = r
cat = {}
for key, js in plays.items():
    for j in sorted(js):
        p = js[j]
        if "b0" not in p or "bp" not in p: continue
        a, b = p["b0"], p["bp"]
        if (a["action"], round(a["amount"] or 0, 1)) != (b["action"], round(b["amount"] or 0, 1)):
            if a["street"] == 0 and a["to_call"] > 0 and a["action"] == "fold" and b["action"] in ("raise", "all-in"):
                cat[key] = (b, a)
            break
dec = [json.loads(x) for p in glob.glob(os.path.join(d, "dec-*.jsonl")) for x in open(p)]
bykey = defaultdict(list)
for r in dec:
    if r.get("salt") == 0: bykey[(r["deck"], r["rot"])].append(r)
seq = Counter(); size = Counter(); pos = Counter(); live = Counter(); facing = Counter()
for key, (b, a) in cat.items():
    rs = bykey.get(key, [])
    seq[" ".join(f"{['p','','','f','t','r'][r['street']]}{r['kind'][0].upper()}{'*' if r['to_call']>0 else ''}" for r in rs)] += 1
    size[round(b["amount"], 0)] += 1
    pos[b["pos"]] += 1; live[b["live"]] += 1; facing[round(b["to_call"], 1)] += 1
print("hands", len(cat), "their replayed-6 contribution, bb/100 of the table", round(sum(res[k[0]*6+k[1]] for k in cat if k[0]*6+k[1] < n)/n*100, 1))
print("raise to (simulator chips, BB=2; 200 is all in):", size.most_common(8))
print("facing to_call:", facing.most_common(8))
print("pos:", sorted(pos.items()), "live:", sorted(live.items()))
print("blueprint's own decisions in that play (street+move, * facing a bet):")
for s, c in seq.most_common(15): print("  ", c, s)
