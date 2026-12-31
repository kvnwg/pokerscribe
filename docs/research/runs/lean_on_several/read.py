"""Reads the rows of LEANING ON SEVERAL FILES (README.md here).

    python3 -B read.py [--street 3] [--share 0.5] OUTSIDE.jsonl[,MORE.jsonl] SECOND.jsonl[,...] SMALL.jsonl[,...]

One argument for each table, its files of rows with a comma between them; the tables count the same each. Rows of `strong_map --leads yes`: the helpers are the files that are leaned on, ours last;
`c` holds the leaning solves in the order of FORMS. bb/100 over all hands, one decision at a time, paid by whoever really sits there."""
import json
import sys
from math import sqrt

FORMS = ["lean 0.25", "lean 0.5", "lean 0.5 on five alone", "lean 0.75 (a look)"]
STEP, SHARES = "the step by the mean", FORMS[:2]
TURN = FORMS[1:]  # the turn: no 0.25, and one share alone decides, the one that the river's repeat preferred
FLOP = [TURN[0], "lean 0.75 on five alone", TURN[2]]  # the same, the control at the share that decides


def rows(paths, street):
    out, hands = [], 0
    for n, path in enumerate(paths):
        lines = [json.loads(line) for line in open(path)]
        (end,) = [x for x in lines if x.get("done")]
        hands += end["hands"]
        out += [(n, x) for x in lines if not x.get("done") and x["street"] == street]
    return out, hands


def all_in(x, m):
    move = x["moves"][m]
    return move[0] == "r" and x["behind"] * 100 <= float(move[1:]) + 0.01


def step(x, who):
    """The adviser's rule (`adviser-form=mean`): of all moves but all in the one with the largest mean lead over the bot's mix, if that is over one error of its own. `None`: the bot's mix stands."""
    if None in x["leads"]:
        return None
    lead = {m: sum(x["leads"][i][m][0] for i in who) / len(who) for m in range(len(x["moves"])) if not all_in(x, m)}
    best = max(lead, key=lead.get, default=None)
    return best if best is not None and lead[best] > sqrt(sum(x["leads"][i][best][1] ** 2 for i in who)) / len(who) else None


def table(paths, street):
    lines, hands = rows(paths, street)
    won, moved = {}, {}
    for n, x in lines:
        assert None not in x["v"] and len(x["c"]) == len(FORMS), "rows of another kind"
        now = sum(p * v for p, v in zip(x["b"], x["v"]))
        n_files = len(x["leads"])
        got = {}
        for name, who in ((STEP, range(n_files)), ("the step by five alone", [n_files - 1])):
            m = step(x, who)
            got[name] = (0.0, 0.0) if m is None else (x["v"][m] - now, 1 - x["b"][m])
        for name, mix in zip(FORMS, x["c"]):
            got[name] = (sum(p * v for p, v in zip(mix, x["v"])) - now, sum(abs(p - q) for p, q in zip(mix, x["b"])) / 2)
        for name, (gain, other) in got.items():
            its = won.setdefault(name, {})
            its[n, x["hand"]] = its.get((n, x["hand"]), 0.0) + gain
            moved[name] = moved.get(name, 0.0) + other
    return won, moved, hands, len(lines)


def figure(by, hands):
    m = sum(by.values()) / hands
    return 100 * m, 100 * sqrt(max(sum(v * v for v in by.values()) / hands - m * m, 0) / hands)


def less(a, b):
    return {k: a[k] - b[k] for k in a}


def mean(figures):
    return sum(f[0] for f in figures) / len(figures), sqrt(sum(f[1] ** 2 for f in figures)) / len(figures)


def main(args):
    global FORMS, SHARES
    street = 3
    if args[0] == "--street":
        street, args = int(args[1]), args[2:]
    if street < 3:
        FORMS = FLOP if street == 1 else TURN
        SHARES = FORMS[:1]
    if args[0] == "--share":
        SHARES, args = [f for f in FORMS if f.split()[1] == args[1] and "five" not in f], args[2:]
        assert SHARES, "no such share"
    tables = [table(a.split(","), street) for a in args]
    cell = lambda f: f"{f[0]:+.2f} ± {f[1]:.2f}"
    print(f"hands {', '.join(str(t[2]) for t in tables)}; decisions in 100 hands {', '.join(f'{100 * t[3] / t[2]:.1f}' for t in tables)}\n")
    head = "| form | plays otherwise, of 100 decisions |" + "".join(f" table {i + 1} |" for i in range(len(tables))) + " together | less the step |"
    print(head + "\n| --- |" + " ---: |" * (len(tables) + 3))
    said = {}
    for name in tables[0][0]:
        each = [figure(won[name], hands) for won, _, hands, _ in tables]
        apart = [figure(less(won[name], won[STEP]), hands) for won, _, hands, _ in tables]
        said[name] = each, mean(each), mean(apart)
        print(f"| {name} | {100 * sum(t[1][name] / t[3] for t in tables) / len(tables):.1f} |" + "".join(f" {cell(f)} |" for f in each) + f" {cell(mean(each))} | {cell(mean(apart))} |")
    print()
    for name in SHARES:
        each, _, (d, e) = said[name]
        better, as_good = d > 2 * e, abs(d) <= e or d > 0
        behind = [i + 1 for i, f in enumerate(each) if f[0] < 0]
        print(f"{name}: {'YES, better than the step by 2 errors' if better else 'YES, as good as the step and at no table behind today' if as_good and not behind else 'NO'}"
              f" (less the step {cell((d, e))}; behind today at table {behind or 'none'})")
    # The second question of the repeat: is 0.75 over 2 errors better than 0.5 at the three tables together, and at no table behind it?
    far, half = (next(f for f in FORMS if f.split()[1] == share and "five" not in f) for share in ("0.75", "0.5"))
    each = [figure(less(won[far], won[half]), hands) for won, _, hands, _ in tables]
    d, e = mean(each)
    print(f"0.75 less 0.5: {', '.join(cell(f) for f in each)}; together {cell((d, e))}: {'0.75 IS BETTER' if d > 2 * e and min(f[0] for f in each) >= 0 else 'NOT SHOWN'}")

if __name__ == "__main__":
    main(sys.argv[1:])
