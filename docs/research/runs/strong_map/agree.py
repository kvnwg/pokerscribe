"""What the moves win that two files agree on, each ahead of our bot's own by more than one error, with and without the all-ins (README.md here, "Where two files agree").

    python3 agree.py [--bot] [--by KEY[,KEY...]] [--of 1,2] ROWS.jsonl [ROWS.jsonl...]      several tables count the same each; --of: which helpers (else the last two)

bb/100 over all hands, one decision at a time, paid by the others at the table on draws that picked nothing."""
import sys
from math import sqrt

from read import KEYS, Table, kind


def main(args):
    bot, by, of, files = False, ["all", "street"], None, []
    while args:
        a = args.pop(0)
        if a == "--bot":
            bot = True
        elif a == "--by":
            by = args.pop(0).split(",")
        elif a == "--of":
            of = [int(i) for i in args.pop(0).split(",")]
        else:
            files.append(a)
    tables = [Table(f, bot) for f in files]
    cell = lambda es: f"{sum(e[0] for e in es) / len(es):+.2f} ± {sqrt(sum(e[1] ** 2 for e in es)) / len(es):.2f}"
    names = [f.split("/")[-1].removesuffix(".jsonl") for f in files]
    print("| what | in 100 hands | no all-ins | " + " | ".join(names) + " | with the all-ins | " + " | ".join(names) + " |\n| --- |" + " ---: |" * (3 + 2 * len(files)))
    for key in by:
        for value in sorted({KEYS[key](l[0]) for t in tables for l in t.lines}):
            cells, often = [], 0
            for every in (False, True):
                def pick(l):
                    gains = l[2][1:]
                    two = [gains[i - 1] for i in of] if of else gains[-2:]
                    if KEYS[key](l[0]) != value or two[0][2] is None or any(g[2] != two[0][2] for g in two) or not every and kind(l[0]["moves"][two[0][2]], l[0]) == "all in":
                        return 0.0, 0.0
                    return two[-1][:2]

                if not every:
                    often = sum(100 * sum(l[1] for l in t.lines if pick(l) != (0.0, 0.0)) / t.n for t in tables) / len(tables)
                each = [t.sums(pick) for t in tables]
                cells += [cell(each), *(cell([e]) for e in each)]
            print(f"| {key}: {value} | {often:.1f} | " + " | ".join(cells) + " |")


main(sys.argv[1:])
