"""After the fact, 24 Dec: MWI against M in the bigger tree's check (results/bigtree/), which its reader doesn't print. No rule uses it.
   python3 -I after_bigtree.py FOLDER       bb/100, MWI minus M, the same cards; the SE counts the cards only."""
import json
import math
import sys

SEVEN = ["mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247"]
THREE = ["formula", "amateur", "learned"]
gap = {}
for t in SEVEN + THREE + ["raise"]:
    x, s = json.load(open(f"{sys.argv[1]}/free-{t}.json"))["minus"]["M minus MWI"]
    gap[t] = (-x, s)
    print(f"{t:10s} {-x:+.2f} ± {s:.2f}")
for name, ts in (("all ten", SEVEN + THREE), ("the seven tuning tables", SEVEN), ("the exam's three kinds", THREE),
                 ("the seven without fish247", SEVEN[:-1])):
    x, s = sum(gap[t][0] for t in ts) / len(ts), math.sqrt(sum(gap[t][1] ** 2 for t in ts)) / len(ts)
    print(f"{name:26s} {x:+.2f} ± {s:.2f} (z {x / s:+.1f})")
