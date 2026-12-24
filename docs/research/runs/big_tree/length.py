"""The sums behind PLAN.md's length, price and number scale. ``python3 length.py`` prints them; nothing
reads its output."""
import math

SPOT, ON_DEMAND = 0.857088, 1.4368      # c4a-standard-32, us-central1, Google's pages, 24 Dec 2026
DISK = (500 * 0.08 + (4000 - 3000) * 0.005 + (1000 - 140 * 1.048576) * 0.04) / 730
RATE = SPOT + 0.0025 + DISK
V = 77000                               # rounds a second, today's tree, once warm (run fast64)
SLOWER, MARGIN = 0.71, 0.9              # the bigger tree against today's (lab); the job's own margin
HOUR = V * SLOWER * MARGIN * 3600       # planned rounds an hour
print(f"an hour: ${RATE:.3f} on Spot, ${RATE - SPOT - 0.0025 + ON_DEMAND + 0.005:.3f} ordinary; "
      f"{HOUR / 1e6:.0f}M rounds")

# What more training buys. Today's trainer: 256M to 1,024M gave +3.45, each further step of 4 times
# 2.4 times less. So a doubling is worth r times the one before it, and `first` is the last one before R4.
r = 2.4 ** -0.5
first = 3.45 / 2.4 / (1 + 1 / r)
whole = first * r / (1 - r)             # everything still to be had past R4


def past(k: float) -> float:
    """The gain k doublings past R4."""
    return whole * (1 - r ** k)


# R4 is 4 times R+'s training; this tree has 2.81 times the situations.
print("N = rounds that tie R+ on today's tree")
for n in (4.6e6, 9.2e6, 13e6, 18.4e6, 36.8e6):
    need = n * 4 * 2.81
    print(f"N {n / 1e6:4.1f}M: R4's strength after {need / HOUR * 60:3.0f} min;", end=" ")
    for h in (4, 6, 8):
        k, before = math.log2(h * HOUR / need), math.log2((h - 1) * HOUR / need)
        print(f"{h} h = {2 ** k:4.1f}x, past R4 {past(k):+.2f}, last hour "
              f"{(past(k) - past(before)) / RATE:.3f} a $;", end=" ")
    print()

for h in (4, 6, 8):
    its = h * HOUR
    k = its / 20.0757e6                 # the ceiling study's last report: 4.47% of the top
    print(f"{h} h: {its / 1e9:.2f} billion rounds; the highest number, scale 100: "
          f"{4.47 * 1.5 ** math.log2(k):.0f}% at 1.5 a doubling, {4.47 * k ** .624:.0f}% at its last "
          f"growth, {4.47 * k:.0f}% in a straight line; a quarter of that at 25")

minutes = {"start and builds": 18, "stop and start to fix the lengths": 6, "training": 360, "12 checkpoints": 20, "four files": 10,
           "matches": 16, "last uploads": 15}
total = sum(minutes.values())
print(f"{total} min = {total / 60:.1f} h = ${total / 60 * RATE:.2f}; $10 buys {10 / RATE:.1f} h, "
      f"a Spot stop costs at most 70 min = ${70 / 60 * RATE:.2f}")
