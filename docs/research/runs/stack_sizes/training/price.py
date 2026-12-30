"""What a training of `five`'s tree at another stack takes: places, memory, minutes, dollars. Everything in PLAN.md, part 1, comes from here::

    python3 docs/research/runs/stack_sizes/training/price.py        # prices.txt

Measured: `five`'s own run of 26 December 2026 (rounds a second, minutes before and after, the price paid) and how much faster or slower the same program trains the tree at another
stack (counts/speed.txt: 5 card groups, one core). The rest is reckoned, and says so."""
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 5))
sys.path.insert(0, ROOT)
import tools.full_size as package  # noqa: E402

for name in ("stack_job", "stack_tree"):        # the drafts under the names that they will have
    if not os.path.exists(os.path.join(ROOT, "tools", "full_size", name + ".py")):
        spec = importlib.util.spec_from_file_location("tools.full_size." + name, os.path.join(HERE, "draft", name + ".py"))
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod
        setattr(package, name, mod)
        spec.loader.exec_module(mod)
from tools.cloud import settings as cloud  # noqa: E402
from tools.full_size import stack_tree as T  # noqa: E402

FIVE = {"rounds": 817750000, "raw": 157291, "saves": 148500, "before": 19, "after": 18, "paid": 3.46}       # its run on c4a-highcpu-64
CORE = {50: 6026, 100: 4861, 150: 4675, 200: 4470}      # rounds a second on one core with 5 card groups, the mean of two tries
UP = 0.075              # GB a second into the bucket
LARGE_TREE = 0.9        # a guess: numbers that are spread over 166 GB instead of 66 are slower to reach
SAVES = {50: 0.95, 150: 0.92, 200: 0.93}       # `five`: 0.944, every 30 minutes
OPTIONS = {50: (204.5, 408.75, 817.75), 150: (817.75, 1226.5), 200: (817.75, 1226.5, 1635.5, 1931)}


def speed(stack: int) -> float:
    """Rounds a second on the rented machine, the saves counted in."""
    return FIVE["raw"] * CORE[stack] / CORE[100] * SAVES[stack] * (LARGE_TREE if stack > 100 else 1)


def around(stack: int) -> float:
    """Minutes that aren't training: `five`'s before it, and a minute more for each 50 GB that is written first; then the files, the tables, half of a last saved state on its
    way to the bucket, the last file's own way there, and the small form."""
    ck, file = 12 * T.places(stack) / 1e9, 2 * T.places(stack) / 1e9
    before = FIVE["before"] + max(0, (ck - 66) / 50)
    return before + 3 + (4 if stack < 100 else 7) + ck / 2 / UP / 60 + file / UP / 60 + 2


def visits(stack: int, rounds: float) -> float:
    """How often a place is practised, against `five`. A round visits as many more places as it takes longer: 1 / CORE."""
    return rounds / FIVE["rounds"] * CORE[100] / CORE[stack] * T.places(100) / T.places(stack)


def main() -> None:
    assert abs(FIVE["rounds"] / FIVE["saves"] / 60 - 92) < 1 and T.places(100) == 5496955745
    hour = {st: cloud.load(os.path.join(HERE, f"cloud-stack-{st}-1.env.example"), environ={}, require_file=True).price_per_hour for st in T.AT}
    hour[150] = hour[200]
    print("| Blinds | Places | Memory while it trains | File | Small form | Rounds a second with the saves |")
    print("| ---: | ---: | ---: | ---: | ---: | ---: |")
    for st in sorted(T.ACTIONS):
        p = T.places(st)
        s = FIVE["saves"] if st == 100 else speed(st)
        print(f"| {st} | {p:,} | {12 * p / 1e9 + 14 + (6 if st == 200 else 3 if st == 150 else 0):.0f} GB | {2 * p / 1e9:.1f} GB | {2 * p / 1e9 / 14.66:.2f} GB | {s:,.0f} |")
    print("\n| Blinds | Million rounds | Practice a place against `five` | Training | All of it | Expected |\n| ---: | ---: | ---: | ---: | ---: | ---: |")
    for st, all_rounds in OPTIONS.items():
        for m in all_rounds:
            train = m * 1e6 / speed(st) / 60
            total = train + around(st)
            print(f"| {st} | {m:,} | {visits(st, m * 1e6):.2f} | {train:.0f} min | {total:.0f} min | ${total / 60 * hour[st]:.2f} |")
    for st in T.AT:
        x, minutes = T.AT[st], 60 * T.cap(st) / hour[st]
        expected = (x["at"][-1] * 1e6 / speed(st) / 60 + around(st))
        low = x["slowest"] * 60 * (x["end_by"] - 21)
        print(f"\n{st} blinds: ${hour[st]:.3f} an hour, the cap ${T.cap(st):.2f} buys {minutes:.0f} minutes, {expected:.0f} expected, so {minutes - expected:.0f} to spare. "
              f"Training ends by minute {x['end_by']}. At the slowest speed that goes on ({x['slowest']:,}) the last file has {min(1, low / x['at'][-1] / 1e6):.0%} of its rounds.")
        same = FIVE["rounds"] / visits(st, FIVE["rounds"])
        print(f"As much practice a place as `five`: {same / 1e6:,.0f} million rounds. As many rounds a place: {FIVE['rounds'] * T.places(st) / T.places(100) / 1e6:,.0f} million.")
    # The check of the way of reckoning: `five` itself.
    x = FIVE["before"] + FIVE["rounds"] / FIVE["saves"] / 60 + FIVE["after"]
    print(f"\nThe same sum for `five`: {x:.0f} minutes at $1.607 an hour are ${x / 60 * 1.607:.2f}; ${FIVE['paid']:.2f} was paid.")
    assert math.isclose(x / 60 * 1.607, FIVE["paid"], rel_tol=0.05)


if __name__ == "__main__":
    main()
