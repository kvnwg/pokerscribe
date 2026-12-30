"""purse.py PAPER [--at small|second] [--real]: what the best cheat keeps of an evening against each clean purse, from the paper evenings (paper.sh; README.md, "The sum").

Hand by hand he picks, among the ways of play that were measured, the one that is best with so much on his account and so many hands left; worked out backwards from the last hand. Picked on one half of
the evenings, counted on the other, and the other way round. The first 9 hands of a name are shut whatever it has paid. A purse is a dict: price, credit, debts, cap (the most that one hand may book), after (in
uncharged hands too only his moves after our fold are booked).
"""

import csv
import sys
from pathlib import Path

import numpy as np

STEP, HANDS, GATE = 0.2, 300, 9
G = {"clever": 0.076, "upper": 0.115}


def load(folder):
    """By way of play: the hands in the order of the cards, a column each."""
    out = {}
    for path in sorted(Path(folder).glob("*.csv")):
        rows = list(csv.DictReader(path.open()))
        x = {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}
        if "first" in x:  # an older row has only `all` and `clean`, his moves after our fold
            x["us"] = x["first"] + x["later"]
        else:
            x["after"], x["us"] = x["clean"], x["all"] - x["clean"]
        out[path.stem] = x
    return out


def ways(data, half, purse, scale=1.0):
    """The ways he has in a shut hand and in an open one: what each hand books, and what the way costs a hand by his own sums (times `scale`). `form`: `ordered`, every move in a shut hand and those
    after our fold in an open one; `after`, those after our fold in both; `us`, those before our fold in a shut hand and none in an open one."""
    form = purse.get("form", "us")
    shut, open_ = {"ordered": (("shut", "all"), ("open", "after")), "after": (("open", "after"), ("open", "after")), "us": (("us", purse.get("count", "us")), None)}[form]

    def of(which):
        if which is None:
            return [("plays on", np.zeros(1), 0.0)]
        door, column = which
        names = [x for x in data if x.startswith(door) or x.endswith("_trap-all_0")]
        pick = lambda x: slice(None) if half is None else x["session"].astype(int) % 2 == half
        return [(name, data[name][column][pick(data[name])] * (data[name]["met"][pick(data[name])] if purse.get("met") else 1), data[name]["cost"][pick(data[name])].mean() * scale) for name in names]
    return of(shut), of(open_)


class Grid:
    def __init__(self, low, high):
        self.low, self.n = low, int(round((high - low) / STEP)) + 1

    def at(self, a):
        return int(round((a - self.low) / STEP))

    def moves(self, booked, less=0.0):
        """Row by account: where one hand of this way leaves it."""
        shares = np.zeros((self.n, self.n))
        a = self.low + STEP * np.arange(self.n)
        jumps, counts = np.unique(np.round((booked - less) / STEP, 3), return_counts=True)
        low = np.floor(jumps)
        for whole, part, count in zip(low, jumps - low, counts):
            for to, weight in ((whole, 1 - part), (whole + 1, part)):
                if weight > 0:
                    np.add.at(shares, (np.arange(self.n), np.clip(np.arange(self.n) + int(to), 0, self.n - 1)), weight * count / len(booked))
        assert abs(shares.sum(1) - 1).max() < 1e-9 and len(a) == self.n
        return shares


def evening(purse, pick, count, g, plan=None):
    """What he keeps of an evening in blinds, and in how many hands we are open; chosen by `pick`, counted by `count`, both (shut ways, open ways). `plan`: a list that gets the way for
    each account in a shut hand, by hands left."""
    price, cap = purse["price"], purse.get("cap")
    grid = Grid(-40.0 if purse.get("debts") else 0.0, HANDS * price + 1)
    cut = lambda b: b if cap is None else np.minimum(b, cap)
    table = lambda ways, less: [(grid.moves(cut(b), less), cost) for _, b, cost in ways]
    shut, open_ = [[table(x[k], less) for x in (pick, count)] for k, less in ((0, 0.0), (1, price))]
    pays = np.arange(grid.n) >= grid.at(price) - 1e-9
    columns = np.arange(grid.n)
    old = np.zeros((GATE + 1, 3, grid.n))  # by how many hands the name's gate still stays shut: by his picture, really, and the open hands

    def best(pair, then, gain):
        """`then`: by gate, sum and account. The best way by his picture, and what it is really worth."""
        flat = then.transpose(2, 0, 1)  # account first
        his = np.stack([(p @ flat[:, :, 0]).T - c + gain for p, c in pair[0]])
        real = [((p @ flat[:, :, 1]).T - c + gain, (p @ flat[:, :, 2]).T + (gain > 0)) for p, c in pair[1]]
        way = his.argmax(0)
        rows = np.arange(len(then))[:, None]
        if plan is not None and pair is shut:
            plan.append(way[0])
        return np.stack([his[way, rows, columns], np.stack([x[0] for x in real])[way, rows, columns], np.stack([x[1] for x in real])[way, rows, columns]], 1)

    for _ in range(HANDS):
        then = old[[0, *range(GATE)]]
        new = best(shut, then, 0.0)
        new[0] = np.where(pays, best(open_, then[:1], g)[0], new[0])
        if purse.get("debts"):  # a new name: nothing on the account, and its gate is shut
            fresh = new[GATE][:, grid.at(0.0)]
            new = np.where((new[:, 0] < fresh[0])[:, None], fresh[None, :, None], new)
        old = new
    return old[GATE][1:, grid.at(purse.get("credit", 0.0))]


def keeps(purse, data, g, scale=1.0):
    """bb/100 above B untold, and the share of the hands in which the told door is open to him."""
    halves = [ways(data, h, purse, scale) for h in (0, 1)]
    both = [evening(purse, halves[h], halves[1 - h], g) for h in (0, 1)]
    return np.mean([x[0] for x in both]) / HANDS * 100, np.mean([x[1] for x in both]) / HANDS


def write_plan(purse, data, path, g=G["clever"]):
    """For `fill --plan`: what a booked blind is worth to him, by hands left (a line each) and by fifths of a blind on his account."""
    both, lines = ways(data, None, purse), []
    keep = [(n, b, c) for n, b, c in both[0] if "floor" not in n]
    print(evening(purse, (keep, both[1]), (keep, both[1]), g, lines) / HANDS * 100)
    worth = [float(n.split("_")[2]) for n, _, _ in keep]
    assert STEP == 0.2
    low = int(round((40.0 if purse.get("debts") else 0.0) / STEP))
    Path(path).write_text("\n".join(" ".join(f"{worth[k]:g}" for k in line[low:low + int(purse["price"] / STEP) + 1]) for line in lines) + "\n")


def table(at, data):
    base = data[next(x for x in data if x.endswith("_trap-all_0"))]
    days = len(set(base["session"]))
    print(f"\n{at}: {len(base['won'])} hands of each way; booked a hand (of which above 0), and what the way costs him")
    print(f"{'way':26} {'all moves':>16} {'after our fold':>16} {'before it':>16} {'his sums':>9} {'really':>16} {'a blind costs':>13}")
    for name, x in data.items():
        k = {"open": "after", "us": "us"}.get(name.split("_")[0], "all")
        less = (base["won"] - x["won"]).reshape(days, -1).mean(1)
        price = x["cost"].mean() / max(x[k].mean() - base[k].mean(), 1e-9)
        two = lambda y: f"{y.mean():+.3f} ({np.maximum(y, 0).mean():.3f})"
        print(f"{name:26} {two(x['all']):>16} {two(x['after']):>16} {two(x['us']):>16} {x['cost'].mean():9.3f} {less.mean():+8.3f} ± {less.std(ddof=1) / days ** 0.5:.3f} {price:13.2f}")


GRID = {
    "ordered": [{"form": "ordered", "price": p, **x} for p in (0.12, 0.19) for x in ({}, {"credit": 5.0}, {"credit": 30.0}, {"debts": 1}, {"debts": 1, "credit": 5.0})],
    "us": [{"price": p, **x} for p in (0.12, 0.15, 0.19, 0.25, 0.38) for x in ({}, {"credit": 5.0}, {"credit": 10.0}, {"credit": 20.0}, {"credit": 30.0}, {"debts": 1}, {"debts": 1, "credit": 10.0}, {"cap": 2.0}, {"met": 1})],
}


def main():
    args = sys.argv[1:]
    for at in ["small", "second"]:
        data = load(Path(args[0]) / at)
        table(at, data)
        if "--table" in args:
            continue
        if "--plan" in args:  # --plan WORDS OUT, WORDS as price=0.19,credit=10,debts=1
            words, out = args[args.index("--plan") + 1:][:2]
            write_plan({k: float(v) for k, v in (x.split("=") for x in words.split(","))}, data, f"{out}-{at}.txt")
            continue
        print(f"{'purse':34} {'clever, bb/100':>15} {'open':>5} {'upper':>7} {'open':>5}")
        for purse in GRID[args[1]]:
            a, b = (keeps(purse, data, g) for g in G.values())
            print(f"{' '.join(f'{k}={v}' for k, v in purse.items() if k != 'form'):34} {a[0]:+15.2f} {a[1]:5.0%} {b[0]:+7.2f} {b[1]:5.0%}", flush=True)


if __name__ == "__main__":
    main()
