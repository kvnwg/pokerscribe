"""The sums behind PLAN.md's length and price. ``python3 length.py`` prints them; nothing reads its
output."""
import math

SPOT, ORDINARY = 1.445888, 2.42432      # c4a-highcpu-64, us-central1, Google's pages, 24 Dec 2026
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


RATE = SPOT + 0.0025 + DISK
print(f"c4a-highcpu-64: ${RATE:.3f} an hour on Spot, ${ORDINARY + 0.005 + DISK:.3f} ordinary")
V = 754613 * 0.71                       # today's trainer: its first minute on today's tree, times the lab's ratio
for factor in (1.0, 1.2, 1.36):         # the whole training's speed against its first 20 minutes'
    print(f"A, {V * factor:,.0f} iterations a second:")
    table(V * factor * 3600, R4, RATE, (3, 4, 5, 6, 8, 10, 12))
price({"start and builds": 15, "stop and start to fix the lengths": 6, "training": 300, "10 checkpoints": 17,
       "four files": 10, "matches": 10, "last uploads": 15}, RATE, 12)

# B, the new trainer. On 64 threads today's tree went on at 121,234 to 138,782 rounds a second past 18
# million rounds (77,161 to 85,089 before). About 65 million rounds would tie R+, by the trend of its
# failed test (an estimate).
VB = 125000 * 0.71 * 0.9
print(f"B against A for the same training a situation: {65e6 / 138e3 / (1024e6 / 754613):.2f} of the time")
for n in (5e6, 9.2e6, 18.4e6, 36.8e6, 65e6):
    print(f"B, {VB:,.0f} rounds a second, if {n / 1e6:.0f}M rounds tie R+:")
    table(VB * 3600, n * 4 * SITUATIONS, RATE, (2, 3, 4, 5, 6))
price({"start and builds": 15, "stop and start to fix the lengths": 6, "training": 240, "8 checkpoints": 14,
       "four files": 10, "matches": 10, "last uploads": 15}, RATE, 12)
for h in (4, 5):
    its = h * VB * 3600
    k = its / 20.0757e6                 # the ceiling study's last report: 4.47% of the top
    print(f"B, {h} h: {its / 1e9:.2f} billion rounds; the highest number, scale 100: "
          f"{4.47 * 1.5 ** math.log2(k):.0f}% at 1.5 a doubling, {4.47 * k ** .624:.0f}% at its last "
          f"growth, {4.47 * k:.0f}% in a straight line; a quarter of that at 25")
