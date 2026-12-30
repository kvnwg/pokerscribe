"""What each book would take off the price, on the recorded depths. python3 -I worth.py [2]   (reads players.json; 2: the tables with two players instead of 3 to 6)
A model: the price of a book at another depth than its own is P x (doublings between them) ** 2. P among strangers with the thinking on: one doubling too deep 3.58 +- 0.84 (measured at 50, probably too high:
2.5 is the training plan's guess), one too shallow 5.76 +- 2.27 (at 200). The square and not the plan's 1.5, because at 75 and 150 the lab counted less than 1.5 gives (../README.md of claude/stack-sizes-1):
plain, the square gives 0.8, 2.0, 2.0 and 0.8 where 0.7, 1.2, 1.8 and 0.6 were counted (errors 0.5 to 0.7)."""
import json, math, os, sys
d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "players.json")))
total = sum(d["hands"].values()); print("hands", total, {k: round(100 * v / total, 1) for k, v in d["hands"].items()})
WHO = "2" if sys.argv[1:] == ["2"] else "3456"
w = {}
for n in WHO:
    for x, c in d["depth"][n].items(): w[int(x)] = w.get(int(x), 0) + c
share = sum(d["hands"][n] for n in WHO) / total
def left(S, short, deep, crowd=0, power=2):
    t = 0; c = 0
    for x, n in w.items():
        if x < crowd: continue
        x = max(x, 5); i = min(S, key=lambda s: abs(math.log(x / s))); t += n * (short if x < i else deep) * abs(math.log2(x / i)) ** power; c += n
    return t / c
def part(a, b): return 100 * sum(n for x, n in w.items() if a <= x < b) / sum(w.values())
if __name__ == "__main__":
    print(f"players {WHO}: {100 * share:.0f}% of the hands. Depths:", {f"{a}-{b}": round(part(a, b), 1) for a, b in ((0, 25), (25, 35), (35, 39), (39, 71), (71, 87), (87, 122), (122, 141), (141, 225), (225, 999))})
    HOW = ((3.58, 5.76), (2.5, 4.0), (2.5, 4.0, 20), (2.5, 4.0, 35), (3.58, 5.76, 0, 1.5))
    print("what is left, bb/100: prices as measured | the lower guess, 2.5 and 4.0 | the same from 20 blinds up | from 35 up | as measured, the power 1.5 of the plan")
    for S in ((100,), (50, 100), (20, 50, 100), (25, 50, 100), (30, 50, 100), (50, 75, 100), (50, 100, 150), (50, 100, 200), (25, 50, 100, 200), (25, 50, 100, 150)):
        print("+".join(map(str, S)).ljust(16), *(f"{left(S, *a):6.2f}" for a in HOW))
