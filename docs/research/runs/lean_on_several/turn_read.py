"""Reads the rows of ENDS.md once, when every block is there (turn.sh wrote them).

    python3 -B -I turn_read.py FOLDER [noise] [BLOCKS]

bb/100 over all hands, one turn decision at a time, paid by whoever really sits there; the three tables count the same. In a row `b` is today's mix of moves, `c` the forms' in the order
of FORMS, `v` what each move pays, `leads` how far each of the five files puts every move ahead of today's mix, with the error. `noise`: errors and counts alone, never a mean."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flop_read import LEADS, equal, figure, outright, together  # noqa: E402

TABLES = ["outside", "second", "small"]
FORMS = {"a": "half, today's brake", "b": "half, no brake", "c": "b, and he goes on from the end as our file does", "d": "b, and he goes on from the end as the five files do", "e": "all, and he goes on as the five files do (a look)"}
ASKED = [("b", "a", "no brake"), ("c", "b", "the round's end, the cheap form"), ("d", "b", "the round's end, the dear form"), ("d", "c", "the dear form less the cheap one"), ("equal 0.01", "b", "the books choose among b's moves (EQUALS.md)")]
OWN = {f"files {x}": f"the files' own move, lead at least {x} (a look)" for x in LEADS}
EQUAL = {f"equal {p}": p for p in (0.01, 0.03, 0.1)}      # the books choose among the moves that b makes at least so often
SAYS = {k: f"the books choose among b's moves from {100 * p:g}% on" + ("" if p == 0.01 else " (a look)") for k, p in EQUAL.items()}


def table(folder, name, blocks):
    """By hand with a turn decision: what each form pays, less today's."""
    hands, asked, won = 0, 0, {}
    for k in range(blocks):
        lines = [json.loads(line) for line in open(f"{folder}/{name}-{k}.jsonl")]
        (end,) = [x for x in lines if x.get("done")]
        hands += end["hands"]
        for x in lines:
            if x.get("done"):
                continue
            assert x["street"] == 2 and None not in x["v"] and len(x["c"]) == len(FORMS) and len(x["leads"]) == 5, "rows of another kind"
            asked += 1
            now, its = sum(p * v for p, v in zip(x["b"], x["v"])), won.setdefault((k, x["hand"]), dict.fromkeys([*FORMS, *OWN, *EQUAL], 0.0))
            for least, key in zip(LEADS, OWN):
                m = outright(x, least, range(5))
                its[key] += 0.0 if m is None else x["v"][m] - now
            mixes = [*zip(FORMS, x["c"]), *((key, equal(x, x["c"][list(FORMS).index("b")], chance)) for key, chance in EQUAL.items())]
            for f, mix in mixes:
                its[f] += sum(p * v for p, v in zip(mix, x["v"])) - now
    return hands, asked, list(won.values())


def yes(all_three, each):
    """A question's answer by the page's rule."""
    (m, e), behind = all_three, any(a + 2 * b < 0 for a, b in each)
    if m > 2.5 * e and not behind:
        return "YES"
    return "NO" if behind or m + 2 * e < 0.15 else "NOT SURE"


def brake(all_three, each):
    """Is it free of charge on the turn to have no brake?"""
    m, e = all_three
    if m - 2 * e > -0.2 and not any(a + 2 * b < -0.2 for a, b in each):
        return "IT COSTS NOTHING"
    return "IT COSTS" if m + 2 * e < -0.2 or any(a + 2 * b < -0.2 for a, b in each) else "NOT SURE"


def main(folder, *rest):
    noise, blocks = "noise" in rest, next((int(x) for x in rest if x.isdigit()), 4)
    tables = {t: table(folder, t, blocks) for t in TABLES}
    print("; ".join(f"{t}: {n} hands, {asked} turn decisions" for t, (n, asked, _) in tables.items()))
    cell = (lambda f: f"± {f[1]:.2f}") if noise else (lambda f: f"{f[0]:+.2f} ± {f[1]:.2f}")
    print("\n| less today's thinking | " + " | ".join(TABLES) + " | together |\n| --- |" + " ---: |" * 4)
    for f, name in {**FORMS, **OWN, **SAYS}.items():
        each = [figure([w[f] for w in won], n) for n, _, won in tables.values()]
        print(f"| {f}: {name} | " + " | ".join(map(cell, each)) + f" | {cell(together(each))} |")
    said = {}
    print("\n| question | " + " | ".join(TABLES) + " | together | answer |\n| --- |" + " ---: |" * 4 + " --- |")
    for x, y, what in ASKED:
        each = [figure([w[x] - w[y] for w in won], n) for n, _, won in tables.values()]
        said[x, y] = together(each), yes(together(each), each)
        answer = "" if noise else brake(together(each), each) if x == "b" else said[x, y][1]
        print(f"| {what}: {x} less {y} | " + " | ".join(map(cell, each)) + f" | {cell(together(each))} | {answer} |")
    if not noise:
        good = [x for x in "cd" if said[x, "b"][1] == "YES"]
        print(f"\nInto the whole evenings on the turn: {max(good, key=lambda x: said[x, 'b'][0][0], default='b')}" + (", and the books choose among its moves" if said["equal 0.01", "b"][1] == "YES" else ""))


if __name__ == "__main__":
    main(*sys.argv[1:])
