"""What each choice of depths would leave of the price, on the recorded tables' depths. python3 -I worth.py d5.json
The price of a file at another depth than its own: P * (doublings between them) ** POWER; P from the lab, 3.58 at 50 with the thinking; deep side the same share."""
import json, math, sys
d = json.load(open(sys.argv[1])); fine = {int(k): v for k, v in d["fine"]["first"].items()}
print({k: v for k, v in d["hands"].items()})
e = d["edges"]
for k in ("own", "first", "decision", "money"):
    s = sum(d[k]); print(k, " ".join(f"{a}:{100*x/s:.1f}" for a, x in zip(e, d[k])))
def loss(w, S, power, short=3.58, deep=4.25):
    t = 0
    for x, n in w.items():
        x = max(x, 5); i = min(S, key=lambda s: abs(math.log(x/s))); r = abs(math.log2(x/i)); t += n * (short if x < i else deep) * r ** power
    return t / sum(w.values())
sets = [(100,), (50,100), (40,100), (30,100), (25,100), (100,200), (100,150), (40,60,100), (50,75,100), (25,50,100), (30,55,100), (50,100,150), (50,100,200), (40,100,200), (30,100,200), (25,50,100,200), (25,50,100,150), (30,60,100,200), (50,100,150,250)]
for lo, hi, what in ((0, 9999, "everybody"), (20, 9999, "20 up"), (35, 9999, "35 up"), (0, 122, "up to 122")):
    w = {x: n for x, n in fine.items() if lo <= x <= hi}
    print(what, f"{100*sum(w.values())/sum(fine.values()):.0f}% of the players' hands")
    for S in sets: print("  ", "+".join(map(str, S)).ljust(16), *(f"{loss(w, S, p):6.2f}" for p in (1, 1.5, 2)))
print("more sets, everybody / 20 up / 35 up, power 1.5")
for S in [(100,), (50,100), (25,50,100), (30,50,100), (30,60,100), (25,100), (30,100), (35,100), (20,50,100), (25,50,100,150), (30,50,100,150), (30,50,100,175), (30,50,100,200), (50,100,150), (50,100,200)]:
    print("  ", "+".join(map(str, S)).ljust(16), *(f"{loss({x: n for x, n in fine.items() if x >= lo}, S, 1.5):6.2f}" for lo in (0, 20, 35)))
