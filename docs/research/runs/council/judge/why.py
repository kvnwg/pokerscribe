#!/usr/bin/env python3
"""Why the judges of `fit.py` don't beat the average (README.md, "Why"). Describes the fitting data, chooses nothing.

    python3 why.py DIR
    python3 why.py DIR all        after the fact, not one of the two judges planned: all 27 numbers set by what the moves win, a table left out
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import fit as F
import log as L


def all_numbers(tables):
    """From the average's rule on, each of the 27 numbers and the margin is moved a little for as long as that wins more on these tables."""
    now = {**dict.fromkeys(tables[0].names, 0.0), "mean": 1.0, "error": -1.0, "margin": 0.0}
    x = np.concatenate([t.x[t.screened] for t in tables])
    size = dict(zip(tables[0].names, x.std(0)), margin=x[:, tables[0].names.index("mean")].std())
    # Steps are parts of the mean's own spread, so that every number is moved alike.
    unit = {name: size["mean"] / (s + 1e-9) for name, s in size.items()}
    unit["margin"] = 1.0
    worth = lambda n: np.mean([t.value(F.expects(t, n)).mean() for t in tables])
    best = worth(now)
    for step in (0.3, 0.1, 0.03):
        for _ in range(2):
            for name in now:
                for sign in (1, -1):
                    while True:
                        other = {**now, name: now[name] + sign * step * unit[name]}
                        value = worth(other)
                        if value <= best + 0.02:
                            break
                        best, now = value, other
    return now


def left_out(name):
    tables = F.load(sys.argv[1])
    made = all_numbers([t for t in tables if t.name != name])
    t = next((t for t in tables if t.name == name), None)
    if t:
        return t.value(F.expects(t, made)) - t.value(t.simple["average"])
    return [t.value(F.expects(t, made)) - t.value(t.simple["average"]) for t in tables]


def after_the_fact():
    tables = F.load(sys.argv[1])
    print("%-30s" % "" + " ".join("%13s" % t.name for t in tables) + "     together")
    with ProcessPoolExecutor(4) as pool:
        *out, own = pool.map(left_out, [t.name for t in tables] + ["nobody"])
    print(F.line("all 27, table left out", {t.name: v for t, v in zip(tables, out)}, tables))
    print(F.line("all 27, on its own data", {t.name: v for t, v in zip(tables, own)}, tables))


def main():
    if sys.argv[2:] == ["all"]:
        return after_the_fact()
    tables = F.load(sys.argv[1])
    print("%-44s" % "" + " ".join("%13s" % t.name for t in tables) + "     together")
    row = lambda name, values: print(F.line(name, {t.name: v for t, v in zip(tables, values)}, tables)) if np.ndim(values[0]) else print("%-44s" % name + " ".join("%13.2f" % v for v in values))
    average = [t.value(t.simple["average"]) for t in tables]
    row("average", average)
    for name, make in F.FORMS.items():
        whole = make(tables)
        row(f"{name} on its own data, less average", [t.value(F.expects(t, whole)) - a for t, a in zip(tables, average)])
        row(f"{name} for each table alone", [t.value(F.expects(t, make([t]))) - a for t, a in zip(tables, average)])
    # What a big blind promised by the average is worth in truth: the slope through 0, over the candidates the first look lets through.
    column = lambda t, name: t.x[:, t.names.index(name)]
    slope = lambda t, which: (t.w * t.y * column(t, "mean"))[which].sum() / (t.w * column(t, "mean") ** 2)[which].sum()
    row("truth for 1 promised: every candidate", [slope(t, t.w > 0) for t in tables])
    for name in tables[0].kinds:
        row(f"  {name}", [slope(t, t.kinds[name] & (t.w > 0)) for t in tables])
    for name, places in {"  the kinds less surprised by the player": (0, 1 / 3), "  in the middle": (1 / 3, 2 / 3), "  more surprised": (2 / 3, 1)}.items():
        def part(t):
            odd = np.nanmean(t.log.known[:, L.KNOWN.index("moves_bits")] / (t.log.known[:, L.KNOWN.index("moves")] + F.MOVES), 1)[t.log.of]
            low, high = np.quantile(odd[t.w > 0], places)
            return slope(t, (t.w > 0) & (odd >= low) & (odd <= high))
        row(name, [part(t) for t in tables])
    row("surprise a move, bits, the kinds' mean", [np.nanmean(t.log.known[:, L.KNOWN.index("moves_bits")].sum(0) / t.log.known[:, L.KNOWN.index("moves")].sum(0)) for t in tables])
    # Chips the average's own choices promised, and what they brought.
    for name, of in {"promised": lambda t: t.log.average(1)[0], "brought": lambda t: t.y}.items():
        picks = [t.log.picks(np.where(t.screened, t.simple["average"], -1.0)) for t in tables]
        row(f"the average's choices: {name}, big blinds each", [of(t)[p[p >= 0]].mean() for t, p in zip(tables, picks)])


if __name__ == "__main__":
    main()
