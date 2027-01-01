"""Reads the rows of ENDS.md once, when every block is there (turn.sh wrote them).

    python3 -B -I turn_read.py FOLDER [noise] [BLOCKS]

bb/100 over all hands, one turn decision at a time, paid by whoever really sits there; the three tables count the same. In a row `b` is today's mix of moves, `c` the forms' in the order
of FORMS, `v` what each move pays. `noise`: errors and counts alone, never a mean."""
import json
import sys
from math import sqrt

TABLES = ["outside", "second", "small"]
FORMS = {"a": "half, today's brake", "b": "a, and he goes on from the end as our file does", "c": "half, no brake", "d": "three quarters, no brake", "e": "d, and he goes on as our file does", "f": "three quarters, brake inside"}
ASKED = [("b", "a", "the round's end"), ("c", "a", "no brake"), ("d", "c", "more trust"), ("e", "d", "the round's end at more trust"), ("d", "a", "no brake and more trust"), ("e", "a", "all together"), ("f", "d", "the brake inside in place of none")]


def figure(by, hands):
    m = sum(by) / hands
    return 100 * m, 100 * sqrt(max(sum(v * v for v in by) / hands - m * m, 0) / hands)


def together(each):
    return sum(f[0] for f in each) / len(each), sqrt(sum(f[1] ** 2 for f in each)) / len(each)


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
            assert x["street"] == 2 and None not in x["v"] and len(x["c"]) == len(FORMS), "rows of another kind"
            asked += 1
            now, its = sum(p * v for p, v in zip(x["b"], x["v"])), won.setdefault((k, x["hand"]), dict.fromkeys(FORMS, 0.0))
            for f, mix in zip(FORMS, x["c"]):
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
    for f, name in FORMS.items():
        each = [figure([w[f] for w in won], n) for n, _, won in tables.values()]
        print(f"| {f}: {name} | " + " | ".join(map(cell, each)) + f" | {cell(together(each))} |")
    print("\n| question | " + " | ".join(TABLES) + " | together | answer |\n| --- |" + " ---: |" * 4 + " --- |")
    for x, y, what in ASKED:
        each = [figure([w[x] - w[y] for w in won], n) for n, _, won in tables.values()]
        answer = "" if noise else brake(together(each), each) if x == "c" else yes(together(each), each)
        print(f"| {what}: {x} less {y} | " + " | ".join(map(cell, each)) + f" | {cell(together(each))} | {answer} |")


if __name__ == "__main__":
    main(*sys.argv[1:])
