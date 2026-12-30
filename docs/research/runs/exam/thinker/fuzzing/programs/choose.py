"""Who goes on to round 2, by the plan (../README.md): python3 choose.py FOLDER OF ROUND 1. It looks at nothing else, and writes `round-2.txt` and `together.txt`.

For each opponent the ten best by the figure less one error; if more than five of the ten are tiny bets (a fifth of the pot or less), the best five that aren't come along too. And
for each opponent one player with all ten of its habits, in that order: `t-ours`, `t-second`, `t-small`."""

import os
import sys

from read import HERE, habits, read

WHO = ("ours", "second", "small")


def tiny(rule):
    what = rule.split("~")[1]
    try:
        return float(what) <= 0.2
    except ValueError:
        return False


def main():
    text = habits()
    chosen, together = [], []
    for against in WHO:
        out, odd, _ = read(sys.argv[1], against)
        assert odd == 0 and len({x["numbers"] for x in out.values()}) == 1
        order = sorted((n for n in out if n.isdigit()), key=lambda n: out[n]["se"] - out[n]["x"])
        assert len(order) == 180
        ten = order[:10]
        more = [n for n in order[10:] if not tiny(text[n][0])][:5] if sum(tiny(text[n][0]) for n in ten) > 5 else []
        print(against, "ten:", *ten, "| more:", *more)
        chosen += [n for n in ten + more if n not in chosen]
        together.append((f"t-{against}", "+".join("on=" + text[n][0] for n in ten), f"All ten habits together that were best against {against} in round 1, the best first."))
    with open(os.path.join(HERE, "together.txt"), "w", encoding="utf-8") as f:
        f.writelines("\t".join(x) + "\n" for x in together)
    with open(os.path.join(HERE, "round-2.txt"), "w", encoding="utf-8") as f:
        f.writelines(n + "\n" for n in chosen + [x[0] for x in together])
    print(len(chosen), "habits and", len(together), "players with ten")


if __name__ == "__main__":
    main()
