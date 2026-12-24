"""The sums behind PLAN.md's length and price. ``python3 length.py`` prints them; nothing reads its
output."""
import math

# us-central1, Google's pages, 24 Dec 2026: Spot, ordinary.
MACHINES = {"A: c4a-highcpu-64": (1.445888, 2.42432), "B: c4a-standard-32": (0.857088, 1.4368)}
DISK = (500 * 0.08 + (4000 - 3000) * 0.005 + (1000 - 140 * 1.048576) * 0.04) / 730
SITUATIONS = 2.81                       # the bigger tree's against today's
R4 = 4.096e9 * SITUATIONS               # iterations that give this tree R4's training a situation

# What more training buys. Today's trainer: 256M to 1,024M gave +3.45, each further step of 4 times
# 2.4 times less. So a doubling is worth r times the one before it, and `first` is the last one before R4.
r = 2.4 ** -0.5
first = 3.45 / 2.4 / (1 + 1 / r)
whole = first * r / (1 - r)             # everything still to be had past R4


def past(k: float) -> float:
    """The gain k doublings past R4's training a situation (below 0: before it)."""
    return whole * (1 - r ** k)


def table(hour: float, need: float, rate: float, hours) -> None:
    for h in hours:
        k, before = math.log2(h * hour / need), math.log2((h - 1) * hour / need)
        print(f"  {h:2d} h: {h * hour / 1e9:5.2f} billion, {2 ** k:4.2f} times R4's; beside R4's strength "
              f"{past(k):+.2f}; the last hour {(past(k) - past(before)) / rate:.3f} a $")


def price(minutes: dict, rate: float, cap: float) -> None:
    total = sum(minutes.values())
    print(f"  {total} min = {total / 60:.1f} h = ${total / 60 * rate:.2f}; ${cap} buys {cap / rate:.1f} h; "
          f"a Spot stop costs at most 70 min = ${70 / 60 * rate:.2f}")


rates = {k: spot + 0.0025 + DISK for k, (spot, _) in MACHINES.items()}
for k, (spot, ordinary) in MACHINES.items():
    print(f"{k}: ${rates[k]:.3f} an hour on Spot, ${ordinary + 0.005 + DISK:.3f} ordinary")

a, b = rates.values()
V = 754613 * 0.71                       # today's trainer: its first minute on today's tree, times the lab's ratio
for factor in (1.0, 1.2, 1.36):         # the whole training's speed against its first 20 minutes'
    print(f"A, {V * factor:,.0f} iterations a second:")
    table(V * factor * 3600, R4, a, (3, 4, 5, 6, 8, 10, 12))
price({"start and builds": 15, "stop and start to fix the lengths": 6, "training": 300, "10 checkpoints": 17,
       "four files": 10, "matches": 10, "last uploads": 15}, a, 12)

for n in (9.2e6, 18.4e6, 36.8e6, 65e6):     # B: rounds of the new trainer that tie R+ on today's tree
    print(f"B, if {n / 1e6:.0f}M rounds tie R+:")
    table(77000 * 0.71 * 0.9 * 3600, n * 4 * SITUATIONS, b, (4, 6, 8))
