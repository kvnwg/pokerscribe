"""Reads the rows of BIG POTS by the rule of README.md here: python3 -B read.py rows/test/*.tar.xz (folders with the .jsonl files do too)

What our best bot wins more when it asks other files of ours with three or more in, in bb/100, plus or minus one standard error over the evenings. A figure is shown only when the set is
whole: every evening of every table. Until then only how many there are, the errors, and how long it still takes. `--lab` in front, for rows of lab files or of practice alone: shows them anyway.
"""
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("panel_read", os.path.join(HERE, "..", "panel", "read.py"))
panel = importlib.util.module_from_spec(spec)
spec.loader.exec_module(panel)

SURE, STRANGE, BEHIND = 2.5, 1.5, 2.0       # so many errors over nothing at all four tables together, at the three strangers' together, and nowhere so many under it at a single table
AIM = 0.3
WAITING = 1.5       # machines' hours for each hour of playing


def names():
    with open(os.path.join(HERE, "arms.txt")) as text:
        return dict(line.split()[:2] for line in text if line.strip() and not line.startswith("#"))


def answer(rows):
    """YES or NO by the rule, and why. `rows`: table -> {evening: figures}."""
    by = {k: panel.mean([x[0] for x in t.values()]) for k, t in rows.items()}
    all_four, strangers = panel.together(list(by.values())), panel.together([by[k] for k in panel.STRANGERS])
    under = [k for k, (m, e) in by.items() if m < -BEHIND * e]
    points = {
        "at least {} errors over nothing at all four tables together".format(SURE): all_four[0] >= SURE * all_four[1],
        "at least {} errors over nothing at the three strangers' together".format(STRANGE): strangers[0] >= STRANGE * strangers[1],
        "at no table {:.0f} errors behind".format(BEHIND): not under,
    }
    return all(points.values()), points, by, all_four, strangers


def main(places, lab):
    panel.letters = names
    how, name, plan, rows, took, clock, who, made, steps = panel.gather(places)
    for arm, tables in rows.items():
        print("\n{} ({}), set {}, {} evenings a table planned".format(arm, how[arm], name, plan))
        for files, packs in who[arm].items():
            print("  asked in {} packs: {}".format(packs, ", ".join(x.split("=")[0] + " " + x.split("=")[1][:8] for x in files.split("+"))))
        whole = set(tables) == set(panel.TABLES) and all(set(t) == set(range(panel.FIRST, panel.FIRST + plan)) for t in tables.values())
        for k in panel.TABLES:
            t = tables.get(k, {})
            if len(t) < 2:
                print("  {}: {} evenings".format(panel.TABLES[k], len(t)))
                continue
            m, e = panel.mean([x[0] for x in t.values()])
            seconds = [s for of in took.values() for s in of.get(k, {}).values()]
            figure = "{:+.2f} ± {:.2f}".format(m, e) if whole or lab else "error {:.2f}".format(e)
            print("  {}: {} evenings, {}, noise of one evening {:.1f}, {:.0f} seconds of one core each".format(panel.TABLES[k], len(t), figure, e * math.sqrt(len(t)), sum(seconds) / len(seconds)))
        errors = [panel.mean([x[0] for x in t.values()])[1] for t in tables.values() if len(t) > 1]
        if len(errors) == 4:
            now = math.sqrt(sum(e * e for e in errors)) / 4
            count = min(len(t) for t in tables.values())
            cost = sum(sum(s for of in took.values() for s in of[k].values()) / sum(len(of[k]) for of in took.values()) for k in tables)
            need = 4 * math.ceil(count * (now / AIM) ** 2 / 4)
            print("  all four tables together: error {:.2f} now; {} evenings a table for {}, about {:.1f} hours of machines (4 cores)".format(now, need, AIM, need * cost / 4 / 3600 * WAITING))
        if not whole and not lab:
            print("  NOT WHOLE: no figure is shown")
            continue
        if set(tables) == set(panel.TABLES):
            yes, points, by, all_four, strangers = answer(tables)
            print("  all four together {:+.2f} ± {:.2f}, the three strangers' {:+.2f} ± {:.2f}".format(*all_four, *strangers))
            for point, holds in points.items():
                print("    {}: {}".format("yes" if holds else "NO ", point))
            print("  " + ("YES" if yes else "NO") + (" (lab or practice, it says nothing)" if lab else ""))
        for k, t in tables.items():
            streets = [panel.mean([x[i] for x in t.values()]) for i in (1, 2, 3)]
            print("  {}: flop {:+.2f} ± {:.2f}, turn {:+.2f} ± {:.2f}, river {:+.2f} ± {:.2f}".format(panel.TABLES[k], *[x for s in streets for x in s]))
        for k, seen in steps.get(arm, {}).items():
            parts = [panel.mean([x[i] for x in seen.values()]) for i in range(4)]
            print("  {}: steps that our bot makes less than once in 100: folds {:+.2f} ± {:.2f}, raises {:+.2f} ± {:.2f}, checks and calls {:+.2f} ± {:.2f}; the other steps {:+.2f} ± {:.2f}".format(panel.TABLES[k], *[x for s in parts for x in s]))
    for who_, its in clock.items():
        ms = [x[1] for x in its.values()]
        if ms:
            print("  the clock, {}: {} decisions, half under {:.0f} ms, 95 in 100 under {:.0f}, longest {:.0f}".format(who_, len(ms), panel.quantile(ms, 0.5), panel.quantile(ms, 0.95), max(ms)))


if __name__ == "__main__":
    main([a for a in sys.argv[1:] if a != "--lab"], "--lab" in sys.argv)
