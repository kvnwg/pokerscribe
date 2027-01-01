"""Reads the rows of enemy.sh (README.md here, "What an enemy makes of it").

    python3 -B enemy.py OUTSIDE.jsonl[,MORE.jsonl] SECOND.jsonl[,...] SMALL.jsonl[,...]

One argument for each table, the tables count the same each. A line of `truth attack` for each thousand hands; the ways in it: the plain file, today's thinking, today's thinking told the real hands, and
the leaning ones in the order of FORMS. bb/100 over all hands, errors by whole hands, way against way in the same river."""
import json
import sys

from read import figure, less, mean

FORMS = ["lean 0.5", "lean 0.75"]
WAYS = {"the plain file": 0, "today": 1, **{name: 3 + i for i, name in enumerate(FORMS)}}
WHAT = {
    "from who sits there": lambda r, w: r["values"][w],
    "the enemy, hands as they come": lambda r, w: r["attack"][w][0],
    "the enemy, any hand alike": lambda r, w: r["attack"][w][1],
}


def beside(line, more):
    """The ways that the second run has on the same rivers, put after those of the first.

    What an enemy wins from the shared ways is the same to the digit. What they win from who sits there may differ by a chip or so: lines that no way of a run gets into often are played on
    by the plain file (`rare`), and which these are hangs on all the ways in it. So a way keeps the lead that it had over today's thinking in its own run."""
    assert len(line["rivers"]) == len(more["rivers"]) and line["hands"] == more["hands"], "other hands"
    for r, m in zip(line["rivers"], more["rivers"]):
        same = lambda x: (x["deal"], x["pot"], x["values"][0], x["attack"][:3])
        moved = [a - b for a, b in zip(r["values"][:3], m["values"][:3])]
        assert same(r) == same(m) and max(map(abs, moved)) < 0.02 * r["pot"], "the same river isn't worked out the same"
        r["values"] += [x + moved[1] for x in m["values"][3:]]
        r["attack"] += m["attack"][3:]


def table(paths, more=()):
    """For each thing in WHAT and each way: what it is in bb by river; and the hands, the rivers, and those left out. `more`: a second run over the same rivers."""
    second = {line["number"]: line for path in more for line in map(json.loads, open(path))}
    won, hands, failed, seen = {(k, w): {} for k in WHAT for w in WAYS}, 0, 0, set()
    for path in paths:
        for line in map(json.loads, open(path)):
            assert line["number"] not in seen, f"table number {line['number']} twice"
            seen.add(line["number"])
            if more:
                beside(line, second[line["number"]])
            hands += line["hands"]
            failed += line["failed"]
            for n, r in enumerate(line["rivers"]):
                assert len(r["values"]) == len(r["attack"]) == 3 + len(FORMS), "rows of another kind"
                for (k, w), by in won.items():
                    by[line["number"], n] = WHAT[k](r, WAYS[w]) / 100
    return won, hands, len(won["from who sits there", "today"]), failed


def main(args, more=None):
    """`more`: the same tables of a run with `five` alone (alone.py)."""
    if more:
        FORMS.extend(["lean 0.5 on five alone", "lean 0.75 on five alone", "lean 0.6", "lean 0.4"])
        WAYS.update({name: 3 + i for i, name in enumerate(FORMS)})
    tables = [table(a.split(","), more[i].split(",") if more else ()) for i, a in enumerate(args)]
    cell = lambda f: f"{f[0]:+.2f} ± {f[1]:.2f}"
    print(f"hands {', '.join(str(t[1]) for t in tables)}; rivers {', '.join(str(t[2]) for t in tables)}; not worked out {', '.join(str(t[3]) for t in tables)}")
    head = "".join(f" table {i + 1} |" for i in range(len(tables))) + " together |"
    more = {}
    for k in WHAT:
        print(f"\n{k}: more than with today's thinking (today's row: all of it)\n| way |{head}\n| --- |" + " ---: |" * (len(tables) + 1))
        for w in WAYS:
            each = [figure(won[k, w] if w == "today" else less(won[k, w], won[k, "today"]), hands) for won, hands, _, _ in tables]
            more[k, w] = mean(each)
            print(f"| {w} |" + "".join(f" {cell(f)} |" for f in each) + f" {cell(mean(each))} |")
    print()
    for w in FORMS:
        gain, price = more["from who sits there", w][0], more["the enemy, hands as they come", w][0]
        even = f"; it pays as long as fewer than {100 * gain / (gain + price):.0f} of 100 river opponents are such enemies" if gain > 0 and price > 0 else ""
        print(f"{w}: wins {cell(more['from who sits there', w])} more from who sits there, and gives an enemy {cell(more['the enemy, hands as they come', w])} more{even}")


if __name__ == "__main__":
    main(sys.argv[1:])
