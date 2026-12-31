"""Round 2 as the plan reads it (../README.md): python3 answer.py FOLDER. A habit holds if its figure is more than three errors above nothing; against our own file more than 5 is a hole,
less a leak; a weapon holds against a stranger and not against us. `honest` is our own file that folds to a small bet only as often as its price asks."""

import os
import sys

from read import HERE, habits, read


def main():
    text = habits()
    chosen = open(os.path.join(HERE, "round-2.txt"), encoding="utf-8").read().split()
    who = ("ours", "second", "small", "honest")
    r = {}
    for a in who:
        r[a], odd, seconds = read(sys.argv[1], a)
        assert odd == 0 and set(r[a]) == set(chosen) and {x["numbers"] for x in r[a].values()} == {120}
        print(f"{a}: {len(chosen)} habits, 120 table numbers each, answers that don't agree with themselves {odd}, {seconds:.0f} thread seconds, largest error {max(x['se'] for x in r[a].values()):.2f}")
    print("\n| Habit | " + " | ".join(who) + " | Read as |\n| --- | --- | --- | --- | --- | --- |")
    for n in sorted(chosen, key=lambda n: -r["ours"][n]["x"]):
        at = {a: r[a][n] for a in who}
        holds = {a: x["x"] > 3 * x["se"] for a, x in at.items()}
        word = ("HOLE" if at["ours"]["x"] > 5 else "leak") if holds["ours"] else "weapon" if holds["second"] or holds["small"] else "nothing"
        print(f"| {n} `{text[n][0] if n.isdigit() else 'its ten'}` | " + " | ".join(f"{x['x']:+.2f} ± {x['se']:.2f}" for x in at.values()) + f" | {word} |")
    print("\nBy street (before the flop, flop, turn, river) against " + ", ".join(who))
    for n in chosen:
        print(n, *("[" + " ".join(f"{y:+.2f}" for y in r[a][n]["streets"]) + "]" for a in who), " ".join(f"{r[a][n]['forks']:.1f}" for a in who))


if __name__ == "__main__":
    main()
