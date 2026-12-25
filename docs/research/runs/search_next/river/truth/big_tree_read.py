"""Reads the truth test with `big-tree` in the seat by the rule of BIG_TREE.md, from the files that the rented job left in the bucket::

    python3 docs/research/runs/search_next/river/truth/big_tree_read.py DIR

The arithmetic is read.py's beside it. Standard library only."""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("truth_read", os.path.join(HERE, "read.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)

# Name: the step that plays it, its table numbers, what it is called. The first three decide. Fixed on the page before any figure.
TABLES = {"learned": ("river-truth", 1500, "`learned`"), "formula": ("river-truth", 2000, "`formula`"), "b": ("river-truth-b", 2000, "five of B"),
          "amateur": ("river-truth", 750, "`amateur`"), "itself": ("river-truth", 750, "five of `big-tree` itself"), "second": ("river-truth", 750, "five of our second stranger")}
DECIDE = ("learned", "formula", "b")
HANDS, ERRORS, LOST = 30, 2.0, 0.01
TRUTH_GUESS, TRUTH_FILE, GUESS_FILE = range(3)


def rows(folder, name):
    """Its rows, or why they aren't whole."""
    step, numbers, _ = TABLES[name]
    path = os.path.join(folder, f"after-{step}--{name}.jsonl")
    if not os.path.exists(path):
        return None, "isn't there"
    try:
        with open(path, encoding="utf-8") as f:
            got = [json.loads(x) for x in f]
    except ValueError:
        return None, "has a broken line"
    if sorted(r["number"] for r in got) != list(range(numbers)) or any(r["hands"] != HANDS for r in got):
        return None, f"isn't the {numbers:,} table numbers of {HANDS} hands"
    return got, None


def lost(got):
    """The share of the rivers that couldn't be worked out."""
    failed, rivers = sum(r["failed"] for r in got), sum(len(r["rivers"]) for r in got)
    return failed / max(1, failed + rivers)


def answer(have, missing):
    """The rule, word for word on the page: all three at least 2 errors above zero, or search on the river stops here."""
    bad = [n for n in DECIDE if n in have and lost(have[n]) > LOST]
    if bad:
        return "**Nothing is concluded.** More than 1 river in 100 couldn't be worked out at " + ", ".join(TABLES[n][2] for n in bad) + "."
    d = {n: [T.per_100(have[n], T.difference(p)) for p in range(3)] for n in DECIDE if n in have}

    def above(pair):
        return {n: d[n][pair][0] > 0 and d[n][pair][0] >= ERRORS * d[n][pair][1] for n in d}
    no = [n for n, ok in above(TRUTH_FILE).items() if not ok]
    if no:
        return ("**NO: search on the river stops here, and the search project is parked with this fact.** Even with the others' true hands it isn't 2 errors above the plain file at "
                + ", ".join(TABLES[n][2] for n in no) + "." + (f" The rule asks for all three, so {', '.join(TABLES[n][2] for n in DECIDE if n in missing)} can't change it." if missing.keys() & set(DECIDE) else ""))
    if missing.keys() & set(DECIDE):
        return "**The river has no answer yet.** Missing: " + ", ".join(f"{TABLES[n][2]} ({missing[n]})" for n in DECIDE if n in missing) + ". The step may ride along with the next machine."
    if all(above(GUESS_FILE).values()):
        return ("**YES, and today's search gets some of it.** With the true hands and with today's guess the search is 2 errors above the plain file at all three. "
                "A match may be proposed, by its own plan. Nothing is adopted.")
    return ("**YES, but today's guess doesn't get it.** With the others' true hands search is 2 errors above the plain file at all three, with today's guess it isn't. "
            "Only a better guess could win it, tried with this instrument first. Nothing is adopted.")


def page(folder):
    folder, have, missing = os.path.expanduser(folder), {}, {}
    for n in TABLES:
        got, why = rows(folder, n)
        if got is None:
            missing[n] = why
        else:
            have[n] = got
    out = ["# Search on the river with `big-tree` in the seat", "", "By the rule of docs/research/runs/search_next/river/truth/BIG_TREE.md, written before any figure. It adopts nothing.", ""]
    if not have:
        return "\n".join([*out, "Nothing to read yet."])
    out += [answer(have, missing), "", "bb/100 of play money, ± one standard error. The first three tables decide, by the first figure.", "",
            "| `big-tree` and | Rivers | The truth over the plain file: the most to win | Today's search over the plain file | What the wrong guess costs | Not worked out | Moves that said nothing |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for n, got in have.items():
        cells = ["{:+.2f} ± {:.2f}".format(*T.per_100(got, T.difference(p))) for p in (TRUTH_FILE, GUESS_FILE, TRUTH_GUESS)]
        out.append(f"| {TABLES[n][2]} | {sum(len(r['rivers']) for r in got):,} | " + " | ".join(cells) + f" | {lost(got):.1%} | {sum(x['silent'] for r in got for x in r['rivers'])} |")
    if missing:
        out += ["", "Missing: " + ", ".join(f"{TABLES[n][2]} ({why})" for n, why in missing.items()) + "."]
    return "\n".join(out)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    print(page(sys.argv[1]))
