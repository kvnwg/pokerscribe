"""Reads the hole finder's rows (`engine/crates/exam/examples/holes.rs`): python3 read.py NAME FILE... [--gain MEAN SE]

All figures are bb/100 of the seat that is looked at, with one standard error over deals. ``--gain``: what the bot wins more than its file among five
copies of the file (`tools/exam`'s forks, way ``own``), needed for a bot that plays otherwise before the street looked at. ``--sizes``: a table of every
size by itself and of the simple tricks, for rows with ``each=yes`` (``PLAIN=1`` in run.sh).
"""
import gzip
import json
import math
import sys

BB = 100  # chips; so chips a hand are bb/100


def rows(paths):
    for path in paths:
        with (gzip.open if path.endswith(".gz") else open)(path, "rt") as f:
            for line in f:
                if line.strip():
                    yield json.loads(line)


class Mean:
    """Over all deals; the deals without a spot count 0."""

    def __init__(self, deals, values):
        self.mean = sum(values) / deals
        self.se = math.sqrt(max(sum(v * v for v in values) / deals - self.mean ** 2, 0) / deals)

    def __str__(self):
        return f"{self.mean:+8.2f} ± {self.se:.2f}"


def look(paths):
    deals, spots, seconds, numbers, odd = 0, [], 0.0, set(), None
    for r in rows(paths):
        assert odd in (None, r.get("odd", [])), "rows with different odd sizes"
        odd = r.get("odd", [])
        assert r["number"] not in numbers, f"table number {r['number']} twice"
        numbers.add(r["number"])
        deals, seconds = deals + r["deals"], seconds + r["seconds"]
        spots += r["spots"]
    return deals, spots, seconds, odd


def size(x):
    said = {"0.25": "a quarter of the pot", "0.33": "a third of the pot", "0.50": "half the pot", "1.00": "the pot", "1bb": "one big blind", "min": "the least raise", "99.00": "all in"}
    return said.get(x) or x.rstrip("0").rstrip(".") + " pots"


def table(name, deals, spots, odd):
    """Every size by itself, bb/100, from the file and from the bot: what it adds to perfect play with the file's sizes, and what it brings somebody who
    plays as the file but for one trick: he bets or raises that size wherever he would check, fold, call, or bet otherwise."""
    n = len(odd)
    own = Mean(deals, [s[4][0][1] - s[4][0][2] for s in spots]), Mean(deals, [s[4][1][1] - s[4][1][2] for s in spots])
    print(f"{name}: {deals} deals, {len(spots)} spots. Perfect with the file's own sizes: from the file {own[0]}, from {name} {own[1]}")
    heads = ["Adds to perfect play", "Instead of every check", "A donk bet instead of every check there", "Instead of every fold", "Instead of every call", "Instead of every other bet or raise"]
    heads = heads[:2 + (len(spots[0][4][0]) - 3 - n) // n]
    print("| Size | " + " | ".join(f"{h}: file | {name}" for h in heads) + " |")
    print("| --- |" + " --- |" * (2 * len(heads)))
    for i, x in enumerate(odd):
        cells = []
        columns = [(3 + i, 1, None), (3 + n + i, 2, None), (3 + n + i, 2, 1)] + [(3 + k * n + i, 2, None) for k in range(2, len(heads) - 1)]
        for col, base, only in columns:
            for who in (0, 1):
                v = [s[4][who][col] - s[4][who][base] if only is None or s[5] == only else 0.0 for s in spots]
                cells.append(str(Mean(deals, v)).strip() if any(v) else "")
        print(f"| {size(x)} | " + " | ".join(cells) + " |")


def ways(spots, odd):
    """The columns of a row that he chooses in, and their names: 2 is the file's play."""
    single = [(3 + i, f"the file's sizes and {size(x)}") for i, x in enumerate(odd or [])] if spots and len(spots[0][4][0]) > 3 else []
    return [(0, "every size"), (1, "the file's sizes"), *single]


def figures(deals, spots, gain=None, odd=None):
    over = lambda f: Mean(deals, [f(s) for s in spots])  # noqa: E731
    out = {}
    out["as_often"] = [over(lambda s: 100 * s[3][i]) for i in (0, 1)]
    same = all(s[3] == [1.0, 1.0] for s in spots)
    for how, name in ways(spots, odd):
        extra = [over(lambda s: s[4][i][how] - s[4][i][2]) for i in (0, 1)]
        more = over(lambda s: (s[4][1][how] - s[4][1][2]) - (s[4][0][how] - s[4][0][2]))
        if same:
            total = over(lambda s: s[4][1][how] - s[4][0][how])
        elif gain:
            total = Mean(1, [0.0])
            total.mean, total.se = more.mean - gain[0], math.hypot(more.se, gain[1])
        else:
            total = None
        out[name] = {"extra": extra, "more": more, "total": total}
    out["same"] = same
    return out


def main(args):
    gain = None
    if "--gain" in args:
        at = args.index("--gain")
        gain, args = (float(args[at + 1]), float(args[at + 2])), args[:at] + args[at + 3:]
    sizes = "--sizes" in args
    args = [a for a in args if a != "--sizes"]
    name, paths = args[0], args[1:]
    deals, spots, seconds, odd = look(paths)
    if sizes:
        return table(name, deals, spots, odd)
    f = figures(deals, spots, gain, odd)
    print(f"{name}: {deals} deals, {len(spots)} spots, {seconds / 3600:.2f} core hours, {seconds / max(len(spots), 1):.2f} s a spot")
    print(f"  spots in 100 hands: file {f['as_often'][0].mean:.2f}, bot {f['as_often'][1].mean:.2f}")
    for _, how in ways(spots, odd):
        x = f[how]
        print(f"  he plays perfectly from here on, {how}:")
        print(f"    wins more than the file would in his place: from the file {x['extra'][0]}, from the bot {x['extra'][1]}, apart {x['more']}")
        if x["total"]:
            t = x["total"]
            print(f"    IN ALL HE WINS MORE FROM THE BOT THAN FROM THE FILE: {t}   (two errors: {t.mean - 2 * t.se:+.2f} to {t.mean + 2 * t.se:+.2f})")
        else:
            print("    in all: needs --gain, the bot plays otherwise before this street")


if __name__ == "__main__":
    main(sys.argv[1:])
