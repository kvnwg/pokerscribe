"""The sums behind the plan's length and price (PLAN.md, DETAILS.md). ``python3 length.py`` prints them; nothing reads its
output."""
import math

SPOT, ORDINARY = 1.445888, 2.42432      # c4a-highcpu-64, us-central1, Google's pages, 24 Dec 2026
DISK = (520 * 0.08 + (4000 - 3000) * 0.005 + (1000 - 140 * 1.048576) * 0.04) / 730
SITUATIONS, ROUTE_L = 2.81, 2.49        # the bigger tree's and Route L's, against today's
R4 = 4.096e9 * SITUATIONS               # iterations that give this tree R4's training a situation

# What more training buys. Today's trainer: 256M to 1,024M gave +3.45, and 1,024M to 4,096M +1.23 (the
# exam's trial, 24 Dec 2026). So a doubling is worth r times the one before it, and `first` is the last
# one before R4.
r = (1.23 / 3.45) ** 0.5
first = 1.23 / (1 + 1 / r)
whole = first * r / (1 - r)             # everything still to be had past R4


def past(times: float) -> float:
    """The gain of so many times R4's training (below 0: of less than R4's)."""
    return whole * (1 - r ** math.log2(times))


def table(hour: float, need: float, rate: float, hours) -> None:
    """Two readings: training counts by the situation (the trees' sizes matter), or by the iteration
    (they don't). The exam's trial says the truth is nearer the second: Route L's file, 4.1 billion
    iterations on a tree 2.49 times as big, was ahead of R4 already."""
    for h in hours:
        n, m = h * hour / need, (h - 1) * hour / need
        s = SITUATIONS
        print(f"  {h:2d} h: {h * hour / 1e9:5.2f} billion, {n * ROUTE_L:4.1f} times L4096's a situation; more than L4096's by "
              f"{past(n) - past(1 / ROUTE_L):+.2f} (situations) or {past(n * s):+.2f} (iterations); the last hour "
              f"{(past(n) - past(m)) / rate:.3f} or {(past(n * s) - past(m * s)) / rate:.3f} a $")


def price(minutes: dict, rate: float, cap: float) -> None:
    total = sum(minutes.values())
    print(f"  {total} min = {total / 60:.1f} h = ${total / 60 * rate:.2f}; ${cap} buys {cap / rate:.1f} h; "
          f"a Spot stop costs at most 70 min = ${70 / 60 * rate:.2f}")


RATE = SPOT + 0.0025 + DISK
print(f"c4a-highcpu-64: ${RATE:.3f} an hour on Spot, ${ORDINARY + 0.005 + DISK:.3f} ordinary")
V = 754613 * 0.71                       # today's trainer: its first minute on today's tree, times the lab's ratio
for factor in (1.0, 1.2, 1.36):         # the whole training's speed against its first 20 minutes'
    print(f"A, {V * factor:,.0f} iterations a second:")
    table(V * factor * 3600, R4, RATE, (2, 3, 4, 5, 6, 8, 10))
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

# C, more training for L4096 from its checkpoint at 4,096 million. Its speed: Route L's at its end
# (318,572 before the speed-ups) times their 1.71, on the same 64 cores.
VC = 318572 * 1.71
print(f"C, {VC:,.0f} iterations a second:")
for h in (2, 3, 4, 5):
    t = 1 + h * 3600 * VC / 4.096e9     # times L4096's training, a situation as well as an iteration
    a = [((past(x) - past(1 / d)), (past(x) - past(y)) / RATE) for d in (ROUTE_L, 1)
         for x, y in [(t / d, (t - 3600 * VC / 4.096e9) / d)]]
    print(f"  {h} h: {h * 3600 * VC / 1e9:.1f} billion more, {t:.1f} times L4096's in all; {a[0][0]:+.2f} (situations) or "
          f"{a[1][0]:+.2f} (iterations); the last hour {a[0][1]:.3f} or {a[1][1]:.3f} a $")
price({"start and builds": 15, "fetching the checkpoint": 20, "training": 240, "8 checkpoints": 13,
       "three files": 7, "matches": 10, "last uploads": 15}, RATE, 12)
