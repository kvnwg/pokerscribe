"""Reads the kit's rows by the rule of README.md here: python3 -B read.py rows/*.tar.xz (or folders with the .jsonl files)

What our whole bot wins more with a second file asked than without it, in bb/100, plus or minus one standard error over the evenings, for each second file. No figure is shown before all
four tables are whole and every error is small enough; until then only how many evenings there are, the errors, and how long it still takes. `--practice` in front, for rows of lab files
alone: shows them anyway.
"""
import json
import math
import os
import re
import sys
import tarfile

TABLES = {"bot": "the outside bot", "second": "`second`", "small": "`small`", "think": "five of ours, who think"}
SURE = 2.8      # so many errors over nothing for a yes: there are two second files, so two chances
BEHIND = 2.0    # and nowhere so many under it
AHEAD = 2.5     # so many errors, hand by hand, before `near` goes in the place of four-flopturn if both hold
SHARP = 0.5     # the error of all four together has to be this small, for each second file, before anything is read
LEAST = 8       # evenings at each table


def lines(places):
    for place in places:
        if os.path.isdir(place):
            for name in sorted(os.listdir(place)):
                if name.endswith(".jsonl"):
                    with open(os.path.join(place, name)) as f:
                        yield name, f.read()
        else:
            with tarfile.open(place) as tar:
                for x in tar.getmembers():
                    if x.name.endswith(".jsonl"):
                        yield os.path.basename(x.name), tar.extractfile(x).read().decode()


def gather(places):
    """By table {evening: for each second file bb/100 in all, on the flop, the turn, the river}, the seconds of an evening by table, the clock's lines by bot, and who the second files are."""
    out, took, clock, who = {}, {}, {}, None
    for name, text in lines(places):
        rows = [json.loads(line) for line in text.splitlines()]
        if name == "advisers.jsonl":
            assert who in (None, rows), "the machines had other second files"
            who = rows
            continue
        if name.startswith("clock-"):
            clock.setdefault(name[6:-6], {}).update({(r["hand"], r["at"]): (r["street"], r["ms"], r["solves"]) for r in rows})
            continue
        what = re.sub(r"-\d+\.jsonl$", "", name)
        table = out.setdefault(what, {})
        for r in rows:
            assert all(a["odd"] == 0 for a in r["arms"]), (name, r["number"], "the bot says something else when it is asked than when it plays")
            # Chips, 100 to the blind, averaged over our own hands and those of the others (`all`), and the same by street.
            got = [[x / r["hands"] for x in (a["ways"][2], *a["streets"][1:])] for a in r["arms"]]
            # Two machines may have played the same evening: then to the same figure.
            assert table.setdefault(r["number"], got) == got, (name, r["number"])
            took.setdefault(what, []).append(r["seconds"])
    return out, took, clock, [w["name"] for w in who], who


def mean(values):
    n = len(values)
    m = sum(values) / n
    return m, math.sqrt(sum((x - m) ** 2 for x in values) / (n - 1) / n) if n > 1 else float("inf")


def together(parts):
    return sum(m for m, _ in parts) / len(parts), math.sqrt(sum(e * e for _, e in parts)) / len(parts)


def quantile(values, q):
    return sorted(values)[min(len(values) - 1, int(q * len(values)))]


def main(places):
    practice = places[0] == "--practice"
    tables, took, clock, names, who = gather(places[practice:])
    for w in who:
        print(f"{w['name']}: sha256 {w['sha256']}")
    missing = [f"{TABLES[k]} has {len(tables.get(k, {}))} evenings of {LEAST}" for k in TABLES if len(tables.get(k, {})) < LEAST]
    there = [k for k in TABLES if len(tables.get(k, {})) > 1]
    # By second file and table: bb/100 with its error, in all and by street. Every table counts alike.
    by = [{k: [mean(x) for x in zip(*(r[a] for r in tables[k].values()))] for k in there} for a in range(len(names))]
    whole = [together([x[0] for x in t.values()]) if t else (0.0, float("inf")) for t in by]
    worst = max(e for _, e in whole)
    shown = practice or (not missing and worst <= SHARP)
    cell = lambda x: (f"{x[0]:+10.2f}" if shown else f"{'':>10}") + f" ± {x[1]:5.2f}"
    for a, name in enumerate(names):
        print(f"\n{name + ', five of':<34}{'evenings':>9}{'bb/100':>18}{'flop':>18}{'turn':>18}{'river':>18}")
        for k in there:
            print(f"{TABLES[k]:<34}{len(tables[k]):>9}" + "".join(map(cell, by[a][k])))
        if there:
            print(f"{'all, each table alike':<34}{'':>9}" + "".join(cell(together([x[i] for x in by[a].values()])) for i in range(4)))
    apart = None
    if len(names) > 1 and there:
        apart = together([mean([r[1][0] - r[0][0] for r in tables[k].values()]) for k in there])
        print(f"{names[1] + ' less ' + names[0]:<43}{cell(apart)}")
    print()
    if len(there) == len(TABLES) and SHARP < worst < float("inf"):
        times = (worst / SHARP) ** 2
        hours = (times - 1) * sum(sum(x) for x in took.values()) / 4 / 3600
        print(f"for an error of {SHARP} it takes about {times:.1f} times the evenings that are there: {hours:.1f} more hours of one such machine")

    keys = set.intersection(*(set(c) for c in clock.values())) if clock else set()
    for street, word in enumerate(["flop", "turn", "river"], 1):
        print(*(f"seconds a move that is thought about, {word}, {name}: middle {quantile(x, 0.5):.2f}, 95 of 100 under {quantile(x, 0.95):.2f}, slowest {max(x):.2f} ({len(x)})"
                for name, c in clock.items() for x in [[c[k][1] / 1000 for k in keys if c[k][2] > 0 and c[k][0] == street]] if x), sep="\n")

    if missing:
        return print("NOT YET: " + "; ".join(missing))
    if worst > SHARP:
        return print(f"NOT YET: the error is {worst:.2f}, and {SHARP} is asked. More evenings, whatever the figure says")
    good = []
    for a, name in enumerate(names):
        behind = [TABLES[k] for k, x in by[a].items() if x[0][0] < -BEHIND * x[0][1]]
        good.append(whole[a][0] >= SURE * whole[a][1] and not behind)
        print(f"{name}: {'YES' if good[-1] else 'NO'}, {whole[a][0] / whole[a][1]:+.1f} errors, {SURE} are asked" + (": behind at " + ", ".join(behind) if behind else ""))
    if all(good) and len(good) > 1:
        print(f"both hold: {names[1] if apart[0] >= AHEAD * apart[1] else names[0]} goes into the next exam")
    elif any(good):
        print(f"{names[good.index(True)]} goes into the next exam")


if __name__ == "__main__":
    main(sys.argv[1:])
