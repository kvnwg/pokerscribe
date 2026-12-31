"""Which files help as advisers: the mean form with other files beside `near` and ours. README.md here, "Which files?".

    python3 -B kinds.py ROWS        the folder with leads-ROW.jsonl and kinds-ROW.jsonl for two-o2, two-a2 and two-b2

Half of each figure is the outside bot's table, a quarter each stranger's. bb/100, all-ins left out, hand by hand."""
import sys
from math import sqrt

from more import average, figure, rows, same
from read import kind

SETS = {"near, ours": "NO", "+ twin": "TNO", "+ older": "RNO", "+ both (like the real four)": "RTNO", "+ the lab's strangers who don't sit there": "SNO", "all of them": "SRTNO"}
SHARE = {"two-o2": 0.5, "two-a2": 0.25, "two-b2": 0.25}


def table(folder, row):
    old, hands = rows(f"{folder}/leads-{row}.jsonl")
    new, again = rows(f"{folder}/kinds-{row}.jsonl")
    assert hands == again and len(old) == len(new)
    won = {k: {} for k in ["pair", *SETS]}
    often = dict.fromkeys(won, 0)
    for x, y in zip(old, new):
        assert (x["hand"], x["at"], x["moves"], x["v"]) == (y["hand"], y["at"], y["moves"], y["v"])
        if None in x["leads"] or None in y["leads"] or None in x["v"]:
            continue
        n = len(x["leads"])
        x["leads"] = x["leads"] + y["leads"]  # strangers, near, ours, older, twin
        who = {"S": list(range(n - 2)), "N": [n - 2], "O": [n - 1], "R": [n], "T": [n + 1]}
        now = sum(p * v for p, v in zip(x["b"], x["v"]))
        moves = [m for m, a in enumerate(x["moves"]) if kind(a, x) != "all in"]
        for name in won:
            m = same(x, [n - 2, n - 1], 2, moves) if name == "pair" else average(x, [i for c in SETS[name] for i in who[c]], moves)
            won[name][x["hand"]] = won[name].get(x["hand"], 0.0) + (0.0 if m is None else x["v"][m] - now)
            often[name] += m is not None
    return won, often, hands


def main(folder):
    tables = {row: table(folder, row) for row in SHARE}
    less = lambda a, b: {k: v - b.get(k, 0.0) for k, v in a.items()}

    def cell(f, only=None):
        es = [(1.0 if only else SHARE[r], figure(f(t[0]), t[2])) for r, t in tables.items() if only in (None, r)]
        return f"{sum(s * e[0] for s, e in es):+.2f} ± {sqrt(sum((s * e[1]) ** 2 for s, e in es)):.2f}"

    print("| Files | in 100 hands | over today's thinking | **less the pair** | less near, ours | outside bot, less the pair | stranger A | stranger B |")
    print("| --- |" + " ---: |" * 7)
    for name in ["pair", *SETS]:
        gap = lambda w: less(w[name], w["pair"])
        print(f"| {name} | {sum(100 * SHARE[r] * t[1][name] / t[2] for r, t in tables.items()):.1f} | {cell(lambda w: w[name])} | {cell(gap)} | {cell(lambda w: less(w[name], w['near, ours']))} | " + " | ".join(cell(gap, r) for r in tables) + " |")
    print(f"\n+ older less + twin: {cell(lambda w: less(w['+ older'], w['+ twin']))}")


if __name__ == "__main__":
    main(sys.argv[1])
