"""Reads the kit's rows by the rule of README.md, "The kit": python3 read.py rows/*.tar.xz (or folders with the .jsonl files)

What our whole bot wins more with the three sizes than without them, in bb/100, plus or minus one standard error over the evenings: from opponents who think about our bets from the turn on
(this decides), and from the same ones as their files read them. No figure is shown before all four tables are whole; until then only how many evenings there are, and the errors.
`--practice` in front, for rows of lab files alone: shows them anyway.
"""
import json
import math
import os
import re
import sys
import tarfile

TABLES = {"bot": "the outside bot", "second": "`second`", "small": "`small`", "think": "five of ours, who think"}
SURE = 2.5      # so many errors over nothing for a yes
BEHIND = 2.0    # and nowhere so many under it
SHARP = 0.09    # the error of all four together has to be this small before anything is read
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
    """By table {evening: [from who thinks, from the files]} in bb/100, and the clock's milliseconds a move: {today or more: {move: ms}}."""
    out, clock = {}, {"today": {}, "more": {}}
    for name, text in lines(places):
        rows = [json.loads(line) for line in text.splitlines()]
        if name.startswith("clock-"):
            for r in rows:
                clock[name[6:-6]][r["hand"], r["at"]] = (r["street"], r["ms"], r["solves"])
            continue
        table = out.setdefault(re.sub(r"-\d+\.jsonl$", "", name), {})
        for r in rows:
            arm = r["arms"][0]
            # Chips, 100 to the blind. Five of ours think anyway: there both are the same.
            got = [x / r["hands"] for x in (arm["thinks"], arm["ways"][2])]
            # Two machines may have played the same evening: then to the same figure.
            assert table.setdefault(r["number"], got) == got, (name, r["number"])
    return out, clock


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
    tables, clock = gather(places[practice:])
    # The tables count alike: as many evenings of each as the one of the first machine's three that has the fewest, the first ones by their number.
    alike = min(len(tables.get(k, {})) for k in TABLES if k != "bot")
    missing = [f"{TABLES[k]} has {len(tables.get(k, {}))} evenings of {max(alike, LEAST)}" for k in TABLES if len(tables.get(k, {})) < max(alike, LEAST)]
    parts = []
    for k in TABLES:
        rows = [r for _, r in sorted(tables.get(k, {}).items())[:alike]]
        if len(rows) > 1:
            parts.append((k, len(rows), [mean([r[0] for r in rows]), mean([r[1] for r in rows]), mean([r[1] - r[0] for r in rows])]))
    every = [together([cells[i] for *_, cells in parts]) for i in range(3)] if parts else [(0.0, float("inf"))] * 3
    shown = practice or (not missing and every[0][1] <= SHARP)
    print(f"{'five of':<28}{'evenings':>9}{'they think':>18}{'as files':>18}{'the files give more':>21}")
    for name, n, cells in [(TABLES[k], n, cells) for k, n, cells in parts] + [("all, each table alike", "", every)]:
        print(f"{name:<28}{n:>9}" + "".join((f"{m:+10.2f}" if shown else f"{'':>10}") + f" ± {e:.2f} " for m, e in cells))

    both = sorted(clock["today"].keys() & clock["more"].keys())
    for street, word in enumerate(["all streets", "flop", "turn", "river"]):
        ms = {w: [clock[w][k][1] / 1000 for k in both if clock[w][k][2] > 0 and street in (0, clock[w][k][0])] for w in clock}
        if ms["today"] and ms["more"]:
            print(f"seconds a move that is thought about, {word}: " + ", ".join(
                f"{name} middle {quantile(x, 0.5):.2f}, 95 of 100 under {quantile(x, 0.95):.2f}, slowest {max(x):.2f} ({len(x)})" for name, x in (("today", ms["today"]), ("with more", ms["more"]))))

    (m, e), (file, by), _ = every
    behind = [TABLES[k] for k, _, cells in parts if cells[0][0] < -BEHIND * cells[0][1]]
    if missing:
        print("NOT YET: " + "; ".join(missing))
    elif e > SHARP:
        print(f"NOT YET: the error is {e:.2f}, and {SHARP} is asked. More evenings, whatever the figure says")
    elif m >= SURE * e and not behind:
        print("YES: into the next exam")
    elif file >= SURE * by:
        print(f"ONLY FROM FILES: {file / by:+.1f} errors there, {m / e:+.1f} where they think. It wins from who misreads small bets, and that is no strength")
    else:
        print("NO" + (": behind at " + ", ".join(behind) if behind else f": {m / e:+.1f} errors, {SURE} are asked"))


if __name__ == "__main__":
    main(sys.argv[1:])
