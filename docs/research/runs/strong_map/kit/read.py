"""Reads the kit's rows by the rule of README.md here: python3 -B read.py rows/*.tar.xz (or folders with the .jsonl files)

What our whole bot wins more with a second file asked than without it, in bb/100, plus or minus one standard error over the evenings, for each second file. A second file's figures are
shown only when its own four tables are whole and its error is small enough; until then only how many evenings there are, the errors, and how long it still takes. Machines may have played
with one second file or with both. `--practice` in front, for rows of lab files alone: shows them anyway.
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
AHEAD = 2.5     # so many errors, hand by hand, before a later one goes in the place of an earlier one if both hold
SHARP = 0.5     # the error of all four together has to be this small, for each second file, before anything is read
LEAST = 8       # evenings at each table
ORDER = ("four-flopturn", "near", "several")


def pack(place):
    """The .jsonl files of one machine, by name."""
    if os.path.isdir(place):
        return {n: open(os.path.join(place, n)).read() for n in sorted(os.listdir(place)) if n.endswith(".jsonl")}
    with tarfile.open(place) as tar:
        return {os.path.basename(x.name): tar.extractfile(x).read().decode() for x in tar.getmembers() if x.name.endswith(".jsonl")}


def gather(places):
    """By second file and table {evening: bb/100 in all, on the flop, the turn, the river}, the seconds of its evenings by table, the clock's lines by bot, and who the second files are."""
    out, took, clock, who = {}, {}, {}, {}
    for place in places:
        files = pack(place)
        assert "advisers.jsonl" in files, (place, "doesn't say who its second files are: rows of the first kit?")
        names = [json.loads(line) for line in files.pop("advisers.jsonl").splitlines()]
        for w in names:
            assert who.setdefault(w["name"], w["sha256"]) == w["sha256"], (place, "had another", w["name"])
        for name, text in files.items():
            rows = [json.loads(line) for line in text.splitlines()]
            if name.startswith("clock-"):
                clock.setdefault(name[6:-6], {}).update({(r["hand"], r["at"]): (r["street"], r["ms"], r["solves"]) for r in rows})
                continue
            what = re.sub(r"-\d+\.jsonl$", "", name)
            for r in rows:
                assert len(r["arms"]) == len(names), (place, name)
                assert all(a["odd"] == 0 for a in r["arms"]), (name, r["number"], "the bot says something else when it is asked than when it plays")
                for w, a in zip(names, r["arms"]):
                    # Chips, 100 to the blind, averaged over our own hands and those of the others (`all`), and the same by street.
                    got = [x / r["hands"] for x in (a["ways"][2], *a["streets"][1:])]
                    table = out.setdefault(w["name"], {}).setdefault(what, {})
                    # Two machines may have played the same evening: then to the same figure.
                    assert table.setdefault(r["number"], got) == got, (place, name, r["number"])
                    took.setdefault(w["name"], {}).setdefault(what, {})[r["number"]] = r["seconds"]
    return out, took, clock, who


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
    tables, took, clock, who = gather(places[practice:])
    for name, sha in who.items():
        print(f"{name}: sha256 {sha}")
    names, all_, ready = [n for n in ORDER if n in who], {}, {}
    cell = lambda x, shown: (f"{x[0]:+10.2f}" if shown else f"{'':>10}") + f" ± {x[1]:5.2f}"
    for name in names:
        there = [k for k in TABLES if len(tables[name].get(k, {})) > 1]
        # By table: bb/100 with its error, in all and by street. Every table counts alike.
        by = {k: [mean(x) for x in zip(*tables[name][k].values())] for k in there}
        whole = all_[name] = together([x[0] for x in by.values()]) if by else (0.0, float("inf"))
        missing = [f"{TABLES[k]} has {len(tables[name].get(k, {}))} evenings of {LEAST}" for k in TABLES if len(tables[name].get(k, {})) < LEAST]
        ready[name] = not missing and whole[1] <= SHARP
        shown = practice or ready[name]
        print(f"\n{name + ', five of':<34}{'evenings':>9}{'bb/100':>18}{'flop':>18}{'turn':>18}{'river':>18}")
        for k in there:
            print(f"{TABLES[k]:<34}{len(tables[name][k]):>9}" + "".join(cell(x, shown) for x in by[k]))
        if there:
            print(f"{'all, each table alike':<34}{'':>9}" + "".join(cell(together([x[i] for x in by.values()]), shown) for i in range(4)))
        if len(there) == len(TABLES) and SHARP < whole[1]:
            times = (whole[1] / SHARP) ** 2
            hours = (times - 1) * sum(sum(x.values()) for x in took[name].values()) / 4 / 3600
            print(f"for an error of {SHARP} it takes about {times:.1f} times the evenings that are there: about {hours:.1f} more hours of machines, and half as much again for loading and waiting")
        if missing:
            print(f"{name}: NOT YET: " + "; ".join(missing))
        elif not ready[name]:
            print(f"{name}: NOT YET: the error is {whole[1]:.2f}, and {SHARP} is asked. More evenings, whatever the figure says")
        else:
            behind = [TABLES[k] for k, x in by.items() if x[0][0] < -BEHIND * x[0][1]]
            ready[name] = "YES" if whole[0] >= SURE * whole[1] and not behind else "NO"
            print(f"{name}: {ready[name]}, {whole[0] / whole[1]:+.1f} errors, {SURE} are asked" + (": behind at " + ", ".join(behind) if behind else ""))
    print()
    def apart(one, other):
        """What `one` wins more than `other` on the evenings that both played, each table alike."""
        both = {k: [(tables[other][k][e][0], tables[one][k][e][0]) for e in tables[one].get(k, {}) if e in tables[other].get(k, {})] for k in TABLES}
        parts = [mean([y - x for x, y in v]) for v in both.values() if len(v) > 1]
        return together(parts) if parts else (0.0, float("inf"))

    for i, one in enumerate(names):
        for other in names[:i]:
            print(f"{one} less {other}, on the evenings that both played: {cell(apart(one, other), practice or ready[one] and ready[other])}")
    goes = None
    for name in names:
        if ready[name] == "YES" and (goes is None or (lambda x: x[0] >= AHEAD * x[1])(apart(name, goes))):
            goes = name
    if goes:
        print(f"{goes} goes into the next exam" + ("" if all(ready.values()) else ", unless one that isn't whole yet holds too and is ahead by the rule"))

    keys = set.intersection(*(set(c) for c in clock.values())) if clock else set()
    for street, word in enumerate(["flop", "turn", "river"], 1):
        print(*(f"seconds a move that is thought about, {word}, {name}: middle {quantile(x, 0.5):.2f}, 95 of 100 under {quantile(x, 0.95):.2f}, slowest {max(x):.2f} ({len(x)})"
                for name, c in clock.items() for x in [[c[k][1] / 1000 for k in keys if c[k][2] > 0 and c[k][0] == street]] if x), sep="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
