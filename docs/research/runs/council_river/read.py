#!/usr/bin/env python3
"""Reads the rows of `council_river` (README.md): a line for every session of one table, FOLDER/TABLE.jsonl or .jsonl.gz, or shares of it, TABLE-700.jsonl.gz and so on.

    python read.py mixes FOLDER          every way of putting the models' hands together, for the choice on practice sessions
    python read.py rule FOLDER MIX       the rule on README.md, once, with the mix chosen before
    python read.py when FOLDER MIX       the same gain by part of the session, and how often the council was open
    python read.py under FOLDER          what each form of search costs or wins under the council ("Search under the council"), with the tables that are there
    python read.py check FOLDER OLD      FOLDER/formula.jsonl beside the old truth test's rows (OLD.jsonl.gz) of the same rivers

All figures in big blinds per 100 hands, one standard error after the ±, by session.
"""
import gzip
import json
import sys
from pathlib import Path

import numpy as np

KINDS = ["formula", "amateur", "learned"]
DECIDE = ["formula", "amateur"]
BB = 100


def rows(folder, table):
    """The sessions of one table, each once."""
    found = [p for p in (Path(folder, f"{table}.jsonl"), Path(folder, f"{table}.jsonl.gz")) if p.exists()][:1] or sorted(Path(folder).glob(f"{table}-*.jsonl.gz"))
    if not found:
        return []
    out = []
    for path in found:
        with (gzip.open if path.suffix == ".gz" else open)(path, "rt") as f:
            out += [json.loads(line) for line in f if line.strip()]
    if len(found) == 1 and len({r["number"] for r in out}) != len(out):
        raise SystemExit(f"{found[0]}: a session twice")
    once = {}
    for r in out:      # shares of two machines may overlap, as long as both played the same
        was = once.setdefault(r["number"], r)
        if was is not r and (r["ways"], [(x["deal"], x["values"]) for x in r["rivers"]]) != (was["ways"], [(x["deal"], x["values"]) for x in was["rivers"]]):
            raise SystemExit(f"{table}, session {r['number']}: twice, and not the same")
    out = list(once.values())
    if any(r["ways"] != out[0]["ways"] or r["hands"] != out[0]["hands"] for r in out):
        raise SystemExit(f"{found[0]}: sessions of two kinds")
    return sorted(out, key=lambda r: r["number"])


def worth(rows, way, than, take=lambda river, row: True):
    """What `way` wins more than `than` in each session, in bb/100."""
    a, b = rows[0]["ways"].index(way), rows[0]["ways"].index(than)
    return np.array([sum(x["values"][a] - x["values"][b] for x in r["rivers"] if take(x, r)) / BB / r["hands"] * 100 for r in rows])


def mean(x):
    return x.mean(), x.std(ddof=1) / len(x) ** 0.5 if len(x) > 1 else float("nan")


def show(x):
    m, e = mean(x)
    return f"{m:+.2f} ± {e:.2f}"


def whole(rows):
    """Rivers, how many couldn't be worked out, and moves that no hand would make."""
    return sum(len(r["rivers"]) for r in rows), sum(r["failed"] for r in rows), sum(x.get("silent", 0) for r in rows for x in r["rivers"])


def mixes_of(rows):
    ways = rows[0]["ways"]
    return ways[3:ways.index("council")]


def tables(folder):
    return {k: r for k in KINDS + ["same"] if (r := rows(folder, k))}


def mixes(folder):
    print("| Table | Sessions, rivers | Hands from | Search with them where open, more than today's search | The council on top, more than the council with today's search | How far from the truth | The file's |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    for kind, r in tables(folder).items():
        far = np.array([x["apart"] for s in r for x in s["rivers"]])
        for i, mix in enumerate(["truth"] + mixes_of(r)):
            apart = f"{far[:, i].mean():.2f}" if i else "0"
            print(f"| {kind} | {len(r)}, {whole(r)[0]} | {mix} | {show(worth(r, mix + '-open', 'guess'))} | {show(worth(r, 'council+' + mix, 'council+guess'))} | {apart} | {far[:, 0].mean():.2f} |")


def rule(folder, mix):
    t = tables(folder)
    if any(k not in t for k in KINDS):
        raise SystemExit("not all three weak tables are there")
    print("| Table | Sessions | Rivers | Search with the true hands, more than today's search | A third of it | Search with the models' hands where open, more than today's search | More than the third | The council on top, more than the council with today's search |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    third, top, sound = {}, {}, True
    for kind, r in t.items():
        n, failed, silent = whole(r)
        sound &= failed <= 0.01 * (n + failed)
        cost, won = worth(r, "truth", "guess"), worth(r, mix + "-open", "guess")
        third[kind], top[kind] = won - cost / 3, worth(r, "council+" + mix, "council+guess")
        print(f"| {kind} | {len(r)} | {n}{f' ({failed} failed)' if failed else ''} | {show(cost)} | {cost.mean() / 3:+.2f} | {show(won)} | {show(third[kind])} | {show(top[kind])} |")
    pairs = [mean(top[k]) for k in KINDS]
    m, e = sum(x[0] for x in pairs) / 3, sum(x[1] ** 2 for x in pairs) ** 0.5 / 3
    first = all(mean(third[k])[0] >= 2 * mean(third[k])[1] for k in DECIDE)
    second = m >= 2.5 * e
    behind = [k for k, x in zip(KINDS, pairs) if x[0] <= -2.5 * x[1]]
    print()
    print(f"1. A third of what the wrong guess costs, won back by 2 errors at {' and '.join(DECIDE)}: {'yes' if first else 'no'}.")
    print(f"2. The council on top, the mean of the three: {m:+.2f} ± {e:.2f}, {m / e:.1f} errors (2.5 asked): {'yes' if second else 'no'}. Behind by 2.5 errors at: {', '.join(behind) or 'none'}.")
    print("Nothing is concluded: more than 1 river in 100 couldn't be worked out." if not sound else f"**{'Passes' if first and second and not behind else 'Does not pass'}.**")


def when(folder, mix):
    print("| Table | Hands of the session | Rivers | The council open at a decision, share | Search with the models' hands, more than today's | The council on top |")
    print("| --- | --- | --- | --- | --- | --- |")
    for kind, r in tables(folder).items():
        for a, b in ((0, 1 / 3), (1 / 3, 2 / 3), (2 / 3, 1)):
            take = lambda x, s: a <= (x["deal"] - s["number"] * s["hands"]) / s["hands"] < b
            some = [x for s in r for x in s["rivers"] if take(x, s)]
            share = sum(x["open"] for x in some) / max(1, sum(x["asked"] for x in some))
            hands = r[0]["hands"]
            print(f"| {kind} | {round(a * hands)} to {round(b * hands)} | {len(some)} | {share:.2f} | {show(worth(r, mix + '-open', 'guess', take))} | {show(worth(r, 'council+' + mix, 'council+guess', take))} |")


def of_three(cells):
    pairs = [mean(x) for x in cells]
    return sum(x[0] for x in pairs) / len(pairs), sum(x[1] ** 2 for x in pairs) ** 0.5 / len(pairs)


# From the simplest on.
FORMS = {"council+guess": "today's search under the council", "council+rest+guess": "today's search, resting where the council is open",
         "council+known": "`known`", "council+raises": "`raises`", "council+rest+known": "`known`, resting", "council+rest+raises": "`raises`, resting"}


def under(folder):
    """Each form less the council alone. Returns the one to be tried in a bot, or None; that needs all three tables."""
    t = {k: r for k, r in tables(folder).items() if k in KINDS}
    order = [k for k in ("amateur", "formula", "learned") if k in t]
    for k in order:
        n, failed, _ = whole(t[k])
        some = [x for s in t[k] for x in s["rivers"]]
        print(f"{k}: {len(t[k])} sessions, {n} rivers{f', {failed} FAILED' if failed else ''}; the council open at {sum(x['open'] for x in some) / sum(x['asked'] for x in some):.2f} of the decisions")
    print("| More than the council alone | " + " | ".join(order) + (" | Mean |" if len(order) == 3 else " |"))
    print("| --- |" + " --- |" * (len(order) + (len(order) == 3)))
    line = lambda name, cells: print(f"| {name} | " + " | ".join(show(x) for x in cells) + (" | {:+.2f} ± {:.2f} |".format(*of_three(cells)) if len(order) == 3 else " |"))
    good = {}
    for way, name in FORMS.items():
        cells = [worth(t[k], way, "council") for k in order]
        line(name, cells)
        m, e = of_three(cells)
        if len(order) == 3 and m >= 2.5 * e and m > 0 and all(x > -2.5 * y for x, y in map(mean, cells)):
            good[way] = m
    for form in ("guess", "known", "raises"):
        line(f"{form}: its share where the council is open", [worth(t[k], f"council+{form}", f"council+rest+{form}") for k in order])
    line("the council alone, more than the file", [worth(t[k], "council", "file") for k in order])
    for form in ("guess", "known", "raises"):
        line(f"{form} without a council, more than the file", [worth(t[k], form, "file") for k in order])
    if len(order) < 3:
        return print("Not all three tables are there: nothing is chosen.")
    best = max(good, key=good.get) if good else None
    for simple in ("council+guess", "council+rest+guess"):
        if best and simple in good and best != simple:
            m, e = of_three([worth(t[k], best, simple) for k in order])
            if m <= e:
                best = simple
                break
    print(f"**To be tried in a bot: {FORMS[best]}.**" if best else "**None is good enough: the river stays with the council alone.**")
    return best


def check(folder, old):
    """How far this program's file, guess and truth are from the old rows, in chips a river."""
    with gzip.open(old, "rt") as f:
        was = {(r["number"], x["deal"]): x["values"][:3] for r in map(json.loads, f) for x in r["rivers"]}
    r = rows(folder, "formula")
    now = {(s["number"], x["deal"]): x["values"][:3] for s in r for x in s["rivers"]}
    numbers = {s["number"] for s in r}
    missing = {k for k in was if k[0] in numbers} ^ set(now)
    apart = np.array([np.subtract(now[k], was[k]) for k in sorted(now) if k in was]).reshape(-1, 3)
    print(f"{len(apart)} rivers in both, {len(missing)} in one only")
    for i, way in enumerate(("file", "guess", "truth")):
        x = np.abs(apart[:, i])
        print(f"{way}: the same (within 0.001 chips) at {(x < 1e-3).sum()}, the largest difference {x.max():.4f} chips, the mean {apart[:, i].mean():+.4f}")


if __name__ == "__main__":
    what, *rest = sys.argv[1:] or ["?"]
    {"mixes": mixes, "rule": rule, "when": when, "under": under, "check": check}.get(what, lambda *_: sys.exit(__doc__))(*rest)
