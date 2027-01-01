"""Reads the rows of "Our own file alone" (README.md here). bb/100 over all hands, the tables count the same each.

    python3 -B alone.py river OUTSIDE.jsonl[,MORE.jsonl] SECOND.jsonl[,...] SMALL.jsonl[,...]      RUN=alone, with the yes-rule
    python3 -B alone.py turn  the same of RUN=turn, then the same of RUN=turn-alone                 the same decisions, row beside row
    python3 -B alone.py enemy the same of RUN=enemy, then the same of RUN=enemy-alone               the same rivers, row beside row"""
import json
import sys

import enemy
from read import TURN, figure, less, mean, rows

ALONE = "lean 0.75 on five alone"
RIVER = [ALONE, "lean 0.75", "lean 1 on five alone (a look)"]
cell = lambda f: f"{f[0]:+.2f} ± {f[1]:.2f}"


def won(lines, forms, mix):
    """What each form wins more than today's thinking, by hand."""
    out, moved = {f: {} for f in forms}, dict.fromkeys(forms, 0.0)
    for n, x in lines:
        assert None not in x["v"], "a move without a price"
        now = sum(p * v for p, v in zip(x["b"], x["v"]))
        assert len(mix(x)) == len(forms), "rows of another kind"
        for f, m in zip(forms, mix(x)):
            out[f][n, x["hand"]] = out[f].get((n, x["hand"]), 0.0) + sum(p * v for p, v in zip(m, x["v"])) - now
            moved[f] += sum(abs(p - q) for p, q in zip(m, x["b"])) / 2
    return out, {f: 100 * m / len(lines) for f, m in moved.items()}


def show(tables, against):
    """`tables`: for each what the forms won by hand, how often they play otherwise, and the hands."""
    print(f"hands {', '.join(str(t[2]) for t in tables)}\n\n| form | plays otherwise, of 100 decisions |" + "".join(f" table {i + 1} |" for i in range(len(tables))) + " together |\n| --- |" + " ---: |" * (len(tables) + 2))
    said = {}
    for f in tables[0][0]:
        said[f] = [figure(t[0][f], t[2]) for t in tables]
        print(f"| {f} | {sum(t[1][f] for t in tables) / len(tables):.1f} |" + "".join(f" {cell(x)} |" for x in said[f]) + f" {cell(mean(said[f]))} |")
    print()
    for a, b in against:
        apart = [figure(less(t[0][a], t[0][b]), t[2]) for t in tables]
        print(f"{a} less {b}: {', '.join(map(cell, apart))}; together {cell(mean(apart))}")
    return said


def rule(each):
    m, e = mean(each)
    behind = [i + 1 for i, f in enumerate(each) if f[0] < 0]
    print(f"{ALONE}: {'YES' if m > 3 * e and not behind else 'NO'} ({cell((m, e))} over today's thinking, {m / e:.1f} errors; behind today at table {behind or 'none'})")


def beside(first, second, street):
    """The rows of two runs over the same decisions: the forms of the second put after those of the first."""
    (a, hands), (b, more) = rows(first, street), rows(second, street)
    key = lambda x: (x["hand"], x["line"])
    its = {key(x): x for _, x in b}
    assert hands == more and len(its) == len(b) == len(a), "other hands"
    for _, x in a:
        y = its[key(x)]
        assert (y["v"], y["b"], y["moves"]) == (x["v"], x["b"], x["moves"]), "the same decision isn't priced the same"
        x["c"] = x["c"] + y["c"]
    return a, hands


def main(what, args):
    args = [a.split(",") for a in args]
    if what == "river":
        tables = [(*won(lines, RIVER, lambda x: x["c"]), hands) for lines, hands in (rows(a, 3) for a in args)]
        rule(show(tables, [(RIVER[1], ALONE), (RIVER[2], ALONE)])[ALONE])
    elif what == "turn":
        half = len(args) // 2
        tables = [(*won(lines, TURN + [ALONE], lambda x: x["c"]), hands) for lines, hands in (beside(a, b, 2) for a, b in zip(args[:half], args[half:]))]
        show(tables, [(TURN[2], ALONE)])
    elif what == "enemy":
        half = len(args) // 2
        enemy.main([",".join(a) for a in args[:half]], [",".join(a) for a in args[half:]])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
