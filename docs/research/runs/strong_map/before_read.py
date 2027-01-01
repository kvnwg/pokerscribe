"""Several files asked before the flop, with our best bot's own file at the three real strangers' tables. BEFORE.md here.

    python3 -B -I before_read.py FOLDER [noise]        before-outside.jsonl, before-second.jsonl, before-small.jsonl; `noise`: only the errors, without a figure

Helpers in each row: near, elder, other, coarse, five. bb/100 over the file's own mix, all-ins left out. The error: the luck of the draws that pay, and the rare spots that were taken by chance."""
import json
import pathlib
import sys
from math import sqrt

TABLES = ("outside", "second", "small")
FILES = ("near", "elder", "other", "coarse", "five")
OURS = FILES.index("five")


def all_in(move, x):
    return move[0] not in "fxc" and (float(move[1:]) >= 9999 or x["behind"] * 100 <= float(move[1:]))


def mean(x, who, least=0.0):
    """The move with the largest mean lead over the files in `who`, or None: the file's own mix. As `average` in more.py, which the lab's reader uses. `least`: only a lead of so many blinds."""
    lead = {m: sum(x["leads"][i][m][0] for i in who) / len(who) for m, a in enumerate(x["moves"]) if not all_in(a, x)}
    best = max(lead, key=lead.get, default=None)
    return best if best is not None and lead[best] >= least and lead[best] > sqrt(sum(x["leads"][i][best][1] ** 2 for i in who)) / len(who) else None


FORMS = {
    "all": lambda x: mean(x, range(len(FILES))),
    "raised": lambda x: mean(x, range(len(FILES))) if x["raises"] else None,
    "five alone": lambda x: mean(x, [OURS]),
    "the four without five": lambda x: mean(x, [i for i in range(len(FILES)) if i != OURS]),
    **{f"raised, with a lead of {least} blinds": lambda x, least=least: mean(x, range(len(FILES)), least) if x["raises"] else None for least in (0.1, 0.25, 0.5)},
    "who knows the table by heart (all-ins too)": lambda x: x["x"] if x["bot"]["seen"][0] > x["bot"]["seen"][1] else None,
}


def table(path):
    lines = [json.loads(line) for line in open(path)]
    (end,) = [x for x in lines if x.get("done")]
    rows = [x for x in lines if not x.get("done") and None not in x["leads"]]
    assert all(len(x["leads"]) == len(FILES) for x in rows), path
    return rows, end["hands"]


def gain(rows, hands, form, other=None, only=lambda x: True):
    """bb/100 of a form (less another one), its error, and in how many of 100 hands it may move otherwise than the file."""
    total = noise = often = 0.0
    for x in filter(only, rows):
        a, b = FORMS[form](x), FORMS[other](x) if other else None
        often += x["k"] * (a is not None)
        if a == b:
            continue
        (v, e), (w, f) = (x["paid"][m] if m is not None else (0.0, 0.0) for m in (a, b))
        total += x["k"] * (v - w)
        noise += x["k"] ** 2 * (e * e + f * f) + (1 - x["came"] / x["k"]) * (x["k"] * (v - w)) ** 2 * (x["came"] < x["k"])
    return 100 * total / hands, 100 * sqrt(noise) / hands, 100 * often / hands


def together(each):
    return sum(v for v, e, *_ in each) / len(each), sqrt(sum(e * e for v, e, *_ in each)) / len(each)


def goes(whole, each):
    """A form's line of the rule: YES, NO or NOT SURE."""
    (v, e), behind = whole, any(x[0] + 2 * x[1] < 0 for x in each)
    if behind or v + 2 * e < 0.5:
        return "NO"
    return "YES" if v > 2.5 * e and v >= 0.5 else "NOT SURE"


def verdict(each):
    """The rule of BEFORE.md, from {form: [(gain, error) by table]} with the difference under "all less raised"."""
    said = {form: goes(together(each[form]), each[form]) for form in ("all", "raised")}
    yes = [form for form in said if said[form] == "YES"]
    v, e = together(each["all less raised"])
    if len(yes) == 2:
        return f"{'all' if v > 2 * e else 'raised'} GOES ON", said
    return f"{yes[0]} GOES ON" if yes else "NOTHING GOES ON" if set(said.values()) == {"NO"} else "NOT SURE: 2,000,000 fresh hands a table more", said


def main(folder, noise=False):
    tables = {t: table(pathlib.Path(folder) / f"before-{t}.jsonl") for t in TABLES}
    say = lambda v, e: f"± {e:.2f}" if noise else f"{v:+.2f} ± {e:.2f}"
    each = {form: [gain(*tables[t], form)[:2] for t in TABLES] for form in FORMS}
    each["all less raised"] = [gain(*tables[t], "all", "raised")[:2] for t in TABLES]
    print("| Asked | otherwise in 100 hands | the three alike | " + " | ".join(TABLES) + " |\n| --- |" + " ---: |" * (2 + len(TABLES)))
    for form, rows in each.items():
        often = sum(gain(*tables[t], form)[2] for t in TABLES) / len(TABLES) if form in FORMS else 0
        print(f"| {form} | {f'{often:.1f}' if often else ''} | {say(*together(rows))} | " + " | ".join(say(*x) for x in rows) + " |")
    print("\n| `all`, facing | the three alike | " + " | ".join(TABLES) + " |\n| --- |" + " ---: |" * (1 + len(TABLES)))
    for name, here in (("nothing", lambda n: n == 0), ("a raise", lambda n: n == 1), ("a second raise", lambda n: n == 2), ("a third or later", lambda n: n > 2)):
        rows = [gain(*tables[t], "all", None, lambda x: here(x["raises"]))[:2] for t in TABLES]
        print(f"| {name} | {say(*together(rows))} | " + " | ".join(say(*x) for x in rows) + " |")
    print(f"\nHands: {', '.join(f'{t} {tables[t][1]:,} ({len(tables[t][0]):,} spots judged)' for t in TABLES)}")
    if not noise:
        said, lines = verdict(each)
        print(f"{said}. By its own line: {', '.join(f'{f} {s}' for f, s in lines.items())}.")


if __name__ == "__main__":
    main(sys.argv[1], "noise" in sys.argv[2:])
