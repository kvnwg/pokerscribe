"""Which files help as advisers, and what a coarse stranger does to them. README.md here, "Which files?".

    python3 -B kinds.py ROWS        the folder with leads-ROW.jsonl and kinds-ROW.jsonl for two-o2, two-a2, two-b2 and two-c

"Three tables" is half the outside bot's and a quarter each stranger's. bb/100, all-ins left out, hand by hand."""
import sys
from math import sqrt

from more import average, figure, rows, same
from read import kind

# S: the lab's strangers who don't sit there, N: near, O: ours, R: older (our cards, other bet sizes), T: twin (other cards, our bet sizes), C: coarse (12 card groups)
PAIRS = {"pair: near": "NO", "pair: twin": "TO", "pair: older (our cards)": "RO"}
MEANS = {"mean: near": "NO", "mean: near, twin": "TNO", "mean: near, older": "RNO", "mean: near, coarse": "CNO", "mean: near, strangers": "SNO", "mean: near, strangers, coarse": "SCNO"}
SHARE = {"two-o2": 0.5, "two-a2": 0.25, "two-b2": 0.25}
STREETS = {6: "flop", 8: "turn", 10: "river"}


def table(folder, row):
    old, hands = rows(f"{folder}/leads-{row}.jsonl")
    new, again = rows(f"{folder}/kinds-{row}.jsonl")
    assert hands == again and len(old) == len(new)
    won, often = {}, {}
    for x, y in zip(old, new):
        assert (x["hand"], x["at"], x["moves"], x["v"]) == (y["hand"], y["at"], y["moves"], y["v"])
        if None in x["leads"] or None in y["leads"] or None in x["v"]:
            continue
        n = len(x["leads"])
        x["leads"], x["y"] = x["leads"] + y["leads"], x["y"] + y["y"]
        who = {"S": list(range(n - 2)), "N": [n - 2], "O": [n - 1], "R": [n], "T": [n + 1], "C": [n + 2]}
        now = sum(p * v for p, v in zip(x["b"], x["v"]))
        moves = [m for m, a in enumerate(x["moves"]) if kind(a, x) != "all in"]
        for name, letters in (PAIRS | MEANS).items():
            files = [i for c in letters for i in who[c]]
            m = same(x, files, 2, moves) if name in PAIRS else average(x, files, moves)
            for street in ("all", STREETS[len(x["board"])]):
                by = won.setdefault((name, street), {})
                by[x["hand"]] = by.get(x["hand"], 0.0) + (0.0 if m is None else x["v"][m] - now)
            often[name] = often.get(name, 0) + (m is not None)
    return won, often, hands


def main(folder):
    tables = {row: table(folder, row) for row in [*SHARE, "two-c"]}

    def cell(a, less=None, street="all", only=None):
        es = []
        for row, share in ({only: 1.0} if only else SHARE).items():
            won, _, hands = tables[row]
            by, base = won[a, street], won[less, street] if less else {}
            es.append((share, figure({h: by.get(h, 0.0) - base.get(h, 0.0) for h in by.keys() | base.keys()}, hands)))
        return f"{sum(s * e[0] for s, e in es):+.2f} ± {sqrt(sum((s * e[1]) ** 2 for s, e in es)):.2f}"

    for title, only in (("The three tables together", None), ("The coarse stranger's table", "two-c")):
        print(f"\n{title}\n\n| Files | in 100 hands | over today's thinking | less today's pair | less mean: near | flop | turn | river |\n| --- |" + " ---: |" * 7)
        for name in [*PAIRS, *MEANS]:
            played = sum(100 * s * tables[r][1][name] / tables[r][2] for r, s in ({only: 1.0} if only else SHARE).items())
            print(f"| {name} | {played:.1f} | {cell(name, None, 'all', only)} | {cell(name, 'pair: near', 'all', only)} | {cell(name, 'mean: near', 'all', only)} | " + " | ".join(cell(name, None, s, only) for s in STREETS.values()) + " |")
        print("\nthe coarse one beside near and the strangers: " + cell("mean: near, strangers, coarse", "mean: near, strangers", "all", only))
    print("\n| Less today's pair at | outside bot | stranger A | stranger B |\n| --- | ---: | ---: | ---: |")
    for name in MEANS:
        print(f"| {name} | " + " | ".join(cell(name, "pair: near", "all", r) for r in SHARE) + " |")


if __name__ == "__main__":
    main(sys.argv[1])
