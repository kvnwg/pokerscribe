"""Reads the hole finder's rows (`engine/crates/exam/examples/holes.rs`): python3 read.py NAME FILE... [--gain MEAN SE]

All figures are bb/100 of the seat that is looked at, with one standard error over deals. ``--gain``: what the bot wins more than its file among five
copies of the file (`tools/exam`'s forks, way ``own``), needed for a bot that plays otherwise before the street looked at.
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


def ways(spots, odd):
    """The columns of a row that he chooses in, and their names: 2 is the file's play."""
    said = {"0.33": "a third of the pot", "1bb": "one big blind", "min": "the least raise"}
    single = [(3 + i, f"the file's sizes and {said.get(x) or x + ' pots'}") for i, x in enumerate(odd or [])] if spots and len(spots[0][4][0]) > 3 else []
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
    name, paths = args[0], args[1:]
    deals, spots, seconds, odd = look(paths)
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
