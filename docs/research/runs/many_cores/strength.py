"""python3 strength.py FOLDER: reads strength.sh's matches. bb/100 with one standard error.

A file's edge over another is half of (it alone among five of the other, minus the other alone among five of it). The rule, written before the
runs: the new way costs strength if it is behind by more than 2.5 errors, over the strangers or in the four matches between the two ways."""
import json
import math
import os
import sys

FILES = ("today-1", "today-2", "new-1", "new-2")


def edge(folder: str, name: str) -> tuple:
    seats = []
    for i in (0, 1):
        with open(os.path.join(folder, f"match-{name}-{i}.json"), encoding="utf-8") as f:
            r = json.loads(f.read().strip().splitlines()[-1])["report"]["results"][i]
        assert r["seats"] == 1 and r["illegal_actions"] == 0, (name, i)
        a = r.get("aivat") or {}
        seats.append((a["bb_per_100"], a["se"]) if "bb_per_100" in a else (r["bb_per_100"], r["se"]))
    return (seats[0][0] - seats[1][0]) / 2, math.hypot(seats[0][1], seats[1][1]) / 2


def mean(x: list) -> tuple:
    return sum(a for a, _ in x) / len(x), math.sqrt(sum(b * b for _, b in x)) / len(x)


def main(folder: str) -> None:
    show = lambda name, x: print(f"{name:34} {x[0]:+6.2f} ± {x[1]:.2f}   ({x[0] / x[1]:+.1f} errors)")      # noqa: E731
    over = {x: edge(folder, f"stranger-{x}") for x in FILES}
    for x in FILES:
        show(f"{x} over the stranger", over[x])
    new, today = (mean([over[f"{w}-{i}"] for i in (1, 2)]) for w in ("new", "today"))
    among = new[0] - today[0], math.hypot(new[1], today[1])
    show("new minus today, by the stranger", among)
    pairs = [edge(folder, f"pair-{i}") for i in range(1, 5)]
    for i, x in enumerate(pairs, 1):
        show(f"new over today, match {i}", x)
    both = mean(pairs)
    show("new over today, all four", both)
    print("The new way costs strength" if min(x / e for x, e in (among, both)) < -2.5 else "No loss seen")
    # The added test, its rule written before it ran: a loss that fades with the changes is 0.05 or less here, one that doesn't stays at 0.19.
    often = [edge(folder, f"often-{i}") for i in range(1, 5)]
    for i, x in enumerate(often, 1):
        show(f"merging every 64, match {i}", x)
    both = mean(often)
    show("merging every 64, all four", both)
    print("The loss fades" if both[0] > -0.12 else "The loss does NOT fade")


if __name__ == "__main__":
    main(sys.argv[1])
