"""Several advisers before the flop. README.md here, "And before the flop?".

    python3 -B voices.py ROWS       the folder with voices-o, voices-a, voices-b and voices-c

Helpers in each row: the strangers who don't sit there, then `near`, the coarse file and ours. bb/100 over the file's own mix, all-ins left out. "Three tables" is half the
outside bot's and a quarter each stranger's. The error: the luck of the draws that pay, and the rare spots that were taken by chance."""
import json
import sys
from math import sqrt

from more import average, same
from read import KEYS, kind

SHARE = {"voices-o": 0.5, "voices-a": 0.25, "voices-b": 0.25}
FORMS = {"**pair: near and ours**": lambda x, n, m: same(x, [n - 3, n - 1], 2, m), "**mean of all**": lambda x, n, m: average(x, range(n), m),
         "mean without the coarse one": lambda x, n, m: average(x, [i for i in range(n) if i != n - 2], m), "mean: near and ours": lambda x, n, m: average(x, [n - 3, n - 1], m),
         "ours alone": lambda x, n, m: average(x, [n - 1], m), "*who knows them (all-ins too)*": lambda x, n, m: x["x"] if x["bot"]["seen"][0] > x["bot"]["seen"][1] else None}


def table(path):
    lines = [json.loads(line) for line in open(path)]
    (end,) = [x for x in lines if x.get("done")]
    return [x for x in lines if not x.get("done") and None not in x["leads"]], end["hands"]


def gain(lines, hands, form, other=None, only=lambda x: True):
    """bb/100 of a form (less another one), its error, and how many of 100 hands it changes."""
    total = noise = often = 0.0
    for x in filter(only, lines):
        moves, n = [m for m, a in enumerate(x["moves"]) if kind(a, x) != "all in"], len(x["leads"])
        a, b = FORMS[form](x, n, moves), FORMS[other](x, n, moves) if other else None
        often += x["k"] * (a is not None)
        if a == b:
            continue
        (v, e), (w, f) = (x["paid"][m] if m is not None else (0.0, 0.0) for m in (a, b))
        total += x["k"] * (v - w)
        noise += x["k"] ** 2 * (e * e + f * f) + (1 - x["came"] / x["k"]) * (x["k"] * (v - w)) ** 2 * (x["came"] < x["k"])
    return 100 * total / hands, 100 * sqrt(noise) / hands, 100 * often / hands


def main(folder):
    tables = {row: table(f"{folder}/{row}.jsonl") for row in [*SHARE, "voices-c"]}
    say = lambda v, e: f"{v:+.2f} ± {e:.2f}"

    def three(form, other=None, only=lambda x: True):
        each = [(s, gain(*tables[r], form, other, only)) for r, s in SHARE.items()]
        return say(sum(s * g[0] for s, g in each), sqrt(sum((s * g[1]) ** 2 for s, g in each))), sum(s * g[2] for s, g in each)

    print("| Asked | in 100 hands | three tables | less the pair | outside bot | stranger A | stranger B | coarse stranger |\n| --- |" + " ---: |" * 7)
    pair = next(iter(FORMS))
    for form in FORMS:
        print(f"| {form} | {three(form)[1]:.1f} | {three(form)[0]} | {three(form, pair)[0]} | " + " | ".join(say(*gain(*tables[r], form)[:2]) for r in [*SHARE, "voices-c"]) + " |")
    print("\n| The mean of all, facing | three tables | coarse stranger | the pair, three tables |\n| --- |" + " ---: |" * 3)
    for name in ("nothing", "a raise", "a second raise", "a third or later"):
        here = lambda x: KEYS["facing"](x) == name
        print(f"| {name} | {three('**mean of all**', None, here)[0]} | {say(*gain(*tables['voices-c'], '**mean of all**', None, here)[:2])} | {three(pair, None, here)[0]} |")


if __name__ == "__main__":
    main(sys.argv[1])
