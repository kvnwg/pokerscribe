"""Step 1 of ../README.md: big blinds a session that a player gives, by street and by whether the cards were shown. step1.py FILE.csv..."""
import csv, math, os, sys
from collections import defaultdict
from statistics import mean, stdev

PARTS = ("first", "later pre", "after flop")
print(f"{'':10} {'all, net':>12} | hidden, strict less gain: {' '.join(f'{p:>13}' for p in PARTS)} | shown: {' '.join(f'{p:>12}' for p in PARTS)} | shown hands %")
kind = {}
for path in sys.argv[1:]:
    who = os.path.basename(path)[3:-4]
    got, hands, up, players = defaultdict(lambda: defaultdict(float)), set(), set(), set()
    for r in csv.DictReader(open(path)):
        s = int(r["session"])
        part = PARTS[2] if r["street"] != "0" else PARTS[0] if r["turn"] == "0" else PARTS[1]
        net = float(r["strict"]) - float(r["gain"])
        got[s][part, r["shown"]] += net
        got[s]["all"] += net
        got[s]["shown"] += net * (r["shown"] == "1")
        got[s]["pre hidden"] += net * (r["shown"] == "0" and r["street"] == "0")
        got[s]["strict", part, r["shown"]] += float(r["strict"])
        key = (s, r["player"], r["hand"])
        hands.add(key)
        players.add((s, r["player"]))
        if r["shown"] == "1":
            up.add(key)
    many = len(players) / len(got)
    def cell(key):
        x = [got[s][key] / many for s in got]
        return mean(x), stdev(x) / math.sqrt(len(x))
    row = lambda shown: " ".join("{:+6.1f} ± {:4.1f}".format(*cell((p, shown))) for p in PARTS)
    print(f"{who:10} {'{:+6.1f} ± {:3.1f}'.format(*cell('all'))} |                           {row('0')} | {row('1')} | {100 * len(up) / (len(players) * 300):.1f}")
    print(f"{'  strict':10} {'':12} |                           " + " ".join("{:+6.1f} ± {:4.1f}".format(*cell(("strict", p, "0"))) for p in PARTS) + " | " + " ".join("{:+6.1f} ± {:4.1f}".format(*cell(("strict", p, "1"))) for p in PARTS))
    kind[who] = {name: cell(name) for name in ("pre hidden", "shown")}
weak = [w for w in ("formula", "amateur", "learned", "gut", "folk") if w in kind]
for w in kind:
    if w not in weak:
        print(f"{w}: " + ", ".join(f"{name}, net, {a:.1f} ± {b:.1f}" for name, (a, b) in kind[w].items()))
if weak:
    for name in ("pre hidden", "shown"):
        x = [kind[w][name] for w in weak]
        print(f"{name}, net: " + ", ".join(f"{w} {a:.1f} ± {b:.1f}" for w, (a, b) in zip(weak, x)) + f"; the mean {mean(a for a, _ in x):.1f} ± {math.sqrt(sum(b * b for _, b in x)) / len(x):.1f}")
