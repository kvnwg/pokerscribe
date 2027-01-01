#!/usr/bin/env python3
"""The reading of README.md: whole evenings of our bot with a remembered crowd beside the same evenings without one. Two looks, each read once: the first when all 17 packs are
there, the second, only if the first says NEITHER, when the 17 packs of the evenings after them are there too.

    python3 -I docs/research/runs/council/crowd/read.py PACK...           the reading. PACK: a folder with the rows of a pack, or its tar; for the second look those of the first as well
    python3 -I docs/research/runs/council/crowd/read.py noise PACK...     only how large the errors are and whether the rows are whole, for practice: no figure of any line, and the evenings may be short

A line's lead at a table: what its priced moves won in an evening less what those of the bot as it is won in the same evening, in bb/100. Only the standard library."""
import csv
import io
import math
import re
import sys
import tarfile
from pathlib import Path

# How many evenings a pack has stands in play.sh.
EVENINGS = int(re.search(r"EVENINGS:-(\d+)", Path(__file__).with_name("play.sh").read_text())[1])
PACKS, HANDS = 17, 300
TABLES = ("formula", "amateur", "learned", "folk", "gut")
LINES = ("as it is", "right crowd's table", "library", "without tonight's crowd", "200 open books")
NOW, RIGHT, LIBRARY, WITHOUT, BOOKS = range(5)
NO_BOOKS = ("folk", "gut")
PARTS = ("whole evening", "first 100 hands", "hands 101 to 200", "hands 201 to 300")


def files(pack):
    """name -> text of the rows in a folder or a tar"""
    path = Path(pack)
    if path.is_dir():
        return {x.name: x.read_text() for x in path.iterdir() if x.suffix in (".csv", ".moves")}
    with tarfile.open(path) as tar:
        return {Path(x.name).name: tar.extractfile(x).read().decode() for x in tar if x.isfile() and x.name.endswith((".csv", ".moves"))}


def line_of(words, table):
    """which line an arm is, by its words; None for the plain file"""
    if words == "plain":
        return None
    if words.startswith("told=answers&by=mean&"):
        return BOOKS
    crowd = [x[len("crowd="):] for x in words.split("&") if x.startswith("crowd=")]
    if not crowd:
        return NOW
    names = tuple(x.removesuffix(".txt") for x in crowd[0].split("+"))
    others = tuple(x for x in TABLES if x != table)
    return {(table,): RIGHT, TABLES: LIBRARY, others: WITHOUT}[names]


def words_of(words):
    """an arm's words without the crowd and the books: every line must play the same council"""
    return "&".join(x for x in words.split("&") if not x.startswith(("crowd=", "told=", "by=")))


def gather(packs, hands=HANDS):
    """table -> evening -> line -> what the priced moves won by part of PARTS, in big blinds; evenings of so many hands, and the same council's words everywhere"""
    got, words = {"hands": hands, **{t: {} for t in TABLES}}, set()
    for pack in packs:
        rows = files(pack)
        for table in TABLES:
            if f"{table}.csv" not in rows:
                raise SystemExit(f"{pack}: no rows of {table}")
            arms, whole = [], {}
            for r in csv.DictReader(io.StringIO(rows[f"{table}.csv"])):
                line = line_of(r["arm"], table)
                evening = int(r["session"])
                if (evening, r["arm"]) in whole or int(r["hands"]) != hands or r["table"] != table:
                    raise SystemExit(f"{pack}: {table}, evening {evening} isn't as planned")
                whole[evening, r["arm"]] = float(r["priced"])
                if r["arm"] not in arms:
                    arms.append(r["arm"])
                if line is not None:
                    words.add(words_of(r["arm"]))
            lines = [line_of(x, table) for x in arms]
            if lines != [None, NOW, RIGHT, LIBRARY, WITHOUT] + ([] if table in NO_BOOKS else [BOOKS]):
                raise SystemExit(f"{pack}: {table} has other lines: {lines}")
            evenings = sorted({e for e, _ in whole})
            new = {e: {line: [whole[e, a], 0.0, 0.0, 0.0] for a, line in zip(arms, lines) if line is not None} for e in evenings}
            for r in rows[f"{table}.moves"].splitlines():
                if r[:1].isdigit():
                    arm, evening, hand, *_, bb = r.split(",")
                    new[int(evening)][lines[int(arm)]][1 + int(hand) // 100] += float(bb)
            for e, by_line in new.items():
                if e in got[table]:
                    raise SystemExit(f"{pack}: {table}, evening {e} is there twice")
                for line, x in by_line.items():
                    if abs(x[0] - sum(x[1:])) > 0.05:
                        raise SystemExit(f"{pack}: {table}, evening {e}, {LINES[line]}: the moves don't add up to the row")
                got[table][e] = by_line
    if len(words) != 1:
        raise SystemExit(f"the lines play {len(words)} different councils")
    return got


def look_of(got):
    """2 as soon as an evening of the second look is there"""
    return 2 if any(e >= PACKS * EVENINGS for t in TABLES for e in got[t]) else 1


def whole(got):
    """every evening of every pack of this look is there, and those of the look before it"""
    want = list(range(look_of(got) * PACKS * EVENINGS))
    missing = [t for t in TABLES if sorted(got[t]) != want]
    if missing:
        raise SystemExit("NOT YET: " + ", ".join(f"{t} has {len(got[t])} of {len(want)} evenings" for t in missing))


def stats(x):
    n, mean = len(x), sum(x) / len(x)
    return mean, math.sqrt(sum((v - mean) ** 2 for v in x) / (n - 1) / n) if n > 1 else math.nan


def leads(got, table, line, part):
    """by evening, in bb/100 of the hands of that part"""
    scale = 1 if part else 100 / got["hands"]
    return {e: (x[line][part] - x[NOW][part]) * scale for e, x in sorted(got[table].items())}


def by_pack(lead):
    """the mean of each pack's evenings: a pack has tables of its own, taught on evenings of its own, and keeps them in the second look"""
    packs = {}
    for e, x in lead.items():
        packs.setdefault(e // EVENINGS % PACKS, []).append(x)
    return {k: sum(x) / len(x) for k, x in packs.items()}


def figure(got, line, part=0, tables=TABLES):
    """by table the lead and its error, and the mean of the tables: the error by evenings or by packs, the larger"""
    one, packs = {}, []
    for t in tables:
        lead = leads(got, t, line, part)
        pack = by_pack(lead)
        packs.append(pack)
        one[t] = (stats(list(lead.values()))[0], max(stats(list(lead.values()))[1], stats(list(pack.values()))[1] if len(pack) > 1 else 0.0))
    mean = sum(x[0] for x in one.values()) / len(tables)
    evenings = math.sqrt(sum(stats(list(leads(got, t, line, part).values()))[1] ** 2 for t in tables)) / len(tables)
    both = [sum(p[k] for p in packs) / len(packs) for k in packs[0]]
    return one, (mean, max(evenings, stats(both)[1] if len(both) > 1 else 0.0))


def verdict(library, mean, without, look=2):
    """the page's rule: the library's leads by table, its figure, and the figure without tonight's crowd. The first look asks for half an error more in both directions"""
    value, error = mean
    ahead, under = {1: (3, 2.5), 2: (2.5, 2)}[look]
    behind = [t for t, (x, se) in library.items() if x + 2 * se < 0]
    if value >= 5 and value >= ahead * error and not behind:
        said = "GOES ON"
    elif value + under * error < 5:
        said = "DEAD"
    else:
        said = "NEITHER" + (f": behind at {', '.join(behind)}" if behind else "")
    return said, "harmless" if without[0] - 2 * without[1] > -2 else "NOT SHOWN to be harmless"


def main(args):
    noise = args[:1] == ["noise"]
    if noise:
        # Practice evenings are as long as their first row says.
        first = next(csv.DictReader(io.StringIO(files(args[1])[f"{TABLES[0]}.csv"])))
        got = gather(args[1:], int(first["hands"]))
        print(f"practice, evenings of {first['hands']} hands, and no figure")
    else:
        got = gather(args)
        whole(got)
    print("evenings a table: " + ", ".join(f"{t} {len(got[t])}" for t in TABLES))
    for line in (RIGHT, LIBRARY, WITHOUT, BOOKS):
        tables = [t for t in TABLES if line != BOOKS or t not in NO_BOOKS]
        print(f"\n{LINES[line]}, less the bot as it is, bb/100")
        for part, name in enumerate(PARTS):
            one, (mean, error) = figure(got, line, part, tables)
            show = (lambda x, se: f"± {se:.1f}") if noise else (lambda x, se: f"{x:+.1f} ± {se:.1f}")
            print(f"  {name:17} " + "  ".join(f"{t} {show(*one[t])}" for t in tables) + f"   mean of {len(tables)}: {show(mean, error)}")
    if noise:
        return
    library, mean = figure(got, LIBRARY)
    _, without = figure(got, WITHOUT)
    look = look_of(got)
    said, harm = verdict(library, mean, without, look)
    if look == 1 and said.startswith("NEITHER"):
        said += ": the second look is played"
    print(f"\nTHE LIBRARY: {said} ({mean[0]:+.2f} ± {mean[1]:.2f}, {mean[0] / mean[1]:.1f} errors). WITHOUT TONIGHT'S CROWD: {harm} ({without[0]:+.2f} ± {without[1]:.2f}).")


if __name__ == "__main__":
    main(sys.argv[1:])
