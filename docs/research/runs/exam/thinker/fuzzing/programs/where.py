"""Where a habit wins from our plain file: python3 where.py DETAIL.jsonl HABIT[,HABIT...] [ROWS OF ROUND 2]

DETAIL is what `forks --detail 1` wrote (programs/where.sh), with the habits in this order. Every fork is one decision in which the habit does otherwise than the file. In
bb/100 with one standard error (the unit is a table number): by street, by how many were still in when he did it, and first bet or raise. For a first bet these are the players who
began the street; for a raise somebody may have folded since. With the rows of round 2 it checks that the hands are the same ones."""

import json
import math
import sys

STREETS = ("before the flop", "flop", "turn", "river")


def figures(at, numbers, hands):
    """The mean and its error of what `at` holds by table number, in bb/100 (100 chips are a big blind)."""
    x = [at.get(n, 0.0) / hands for n in numbers]
    mean = sum(x) / len(x)
    return mean, math.sqrt(sum((y - mean) ** 2 for y in x) / (len(x) - 1) / len(x))


def main():
    names = sys.argv[2].split(",")
    detail, sums, hands = {}, {}, None
    for line in open(sys.argv[1], encoding="utf-8"):
        d = json.loads(line)
        if "detail" in d:
            detail[d["number"]] = d["detail"]
        elif "habits" not in d:
            sums[d["number"]] = [a["ways"][2] for a in d["arms"]]
            hands = d["hands"]
    numbers = sorted(sums)
    assert numbers == sorted(detail) and all(len(x) == len(names) for x in detail.values())
    if len(sys.argv) > 3:
        from read import read
        whole = read(sys.argv[3], "ours")[0]
        for k, name in enumerate(names):
            assert abs(figures({n: sums[n][k] for n in numbers}, numbers, hands)[0] - whole[name]["x"]) < 1e-9, name
        print("the same hands as in round 2, to the last digit\n")
    print(f"{len(numbers)} table numbers of {hands} hands\n")
    for k, name in enumerate(names):
        cells, count = {}, {}
        for n in numbers:
            total = 0.0
            for deal, street, players, pot, call, value, *_ in ([f[0], f[1], f[2], f[3], f[4], f[5]] for f in detail[n][k]):
                kind = "raise" if call > 0 else "bet"
                many = "two" if players == 2 else "three or more"
                total += value
                for key in {("all",), (many,), (STREETS[street],), (kind,), (STREETS[street], many), (STREETS[street], many, kind), (many, kind)}:
                    at = cells.setdefault(key, {})
                    at[n] = at.get(n, 0.0) + value
                    count[key] = count.get(key, 0) + 1
            assert abs(total - sums[n][k]) < 0.5 + 0.006 * len(detail[n][k]), (name, n, total, sums[n][k])
        say = lambda key: "{:+.2f} ± {:.2f} ({:.1f})".format(*figures(cells[key], numbers, hands), 100 * count[key] / len(numbers) / hands) if key in cells else "-"
        print(f"**{name}**: {say(('all',))}; two {say(('two',))}, three or more {say(('three or more',))}; bets {say(('bet',))}, raises {say(('raise',))}\n")
        print("| | Two, bet | Two, raise | Three or more, bet | Three or more, raise |\n| --- | --- | --- | --- | --- |")
        for street in STREETS[1:]:
            print(f"| {street} | " + " | ".join(say((street, many, kind)) for many in ("two", "three or more") for kind in ("bet", "raise")) + " |")
        print()


if __name__ == "__main__":
    main()
