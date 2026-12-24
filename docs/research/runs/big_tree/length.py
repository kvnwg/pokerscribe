"""The sums behind the plan's length and price (PLAN.md, DETAILS.md). ``python3 length.py`` prints them; nothing reads its
output."""
import math

SPOT, ORDINARY = 1.445888, 2.42432      # c4a-highcpu-64, us-central1, Google's pages, 24 Dec 2026
DISK = (520 * 0.08 + (4000 - 3000) * 0.005 + (1000 - 140 * 1.048576) * 0.04) / 730
SITUATIONS, ROUTE_L = 2.81, 2.49        # the bigger tree's and Route L's, against today's
R4 = 4.096e9 * SITUATIONS               # iterations that give this tree R4's training a situation

# What more training buys. Today's trainer: 256M to 1,024M gave +3.45. 1,024M to 4,096M (R4 over R+) gave +1.23 in the exam's
# trial and +1.11 in the first real exam (24 Dec 2026), so 1.17. A doubling is worth r times the one before it, and `first`
# is the last one before R4.
MORE = (1.23 + 1.11) / 2
r = (MORE / 3.45) ** 0.5
first = MORE / (1 + 1 / r)
whole = first * r / (1 - r)             # everything still to be had past R4


def past(times: float) -> float:
    """The gain of so many times R4's training (below 0: of less than R4's)."""
    return whole * (1 - r ** math.log2(times))


def table(hour: float, need: float, rate: float, hours) -> None:
    """Two readings: training counts by the situation (the trees' sizes matter), or by the iteration
    (they don't). By the first, Route L's file (4.1 billion iterations on a tree 2.49 times as big) would be 0.6 behind
    R4 among strong files, by the second level with it. The first real exam read 0.25 ± 0.12 behind: in between."""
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
V = 636694 * 0.71                       # today's trainer on today's tree, the second half of a real training
# (../exam/strangers/second/RESULTS.md; its first half ran at 646,750), times the lab's ratio
print(f"by situations L4096 would be {past(1 / ROUTE_L):+.2f} from R4, by iterations 0.00")
print(f"A, {V:,.0f} iterations a second:")
table(V * 3600, R4, RATE, (2, 3, 4, 5, 6, 7, 8))
price({"start and builds": 15, "stop and start to fix the lengths": 6, "training": 300, "10 checkpoints": 17,
       "four files": 10, "matches": 10, "last uploads": 15}, RATE, 12)

# C, more training for L4096 from its checkpoint at 4,096 million. An iteration of its tree costs as much as one of A's.
VC = V
print(f"C, {VC:,.0f} iterations a second:")
for h in (2, 3, 4, 5):
    t = 1 + h * 3600 * VC / 4.096e9     # times L4096's training, a situation as well as an iteration
    a = [((past(x) - past(1 / d)), (past(x) - past(y)) / RATE) for d in (ROUTE_L, 1)
         for x, y in [(t / d, (t - 3600 * VC / 4.096e9) / d)]]
    print(f"  {h} h: {h * 3600 * VC / 1e9:.1f} billion more, {t:.1f} times L4096's in all; {a[0][0]:+.2f} (situations) or "
          f"{a[1][0]:+.2f} (iterations); the last hour {a[0][1]:.3f} or {a[1][1]:.3f} a $")
price({"start and builds": 15, "fetching the checkpoint": 20, "training": 240, "8 checkpoints": 13,
       "three files": 7, "matches": 10, "last uploads": 15}, RATE, 12)
