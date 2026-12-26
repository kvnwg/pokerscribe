"""Reads what both.sh wrote, all machines together: python3 both.py river | turn [ROWS_FOLDER] [NAME NAME]

For `full` and D, and the difference D minus `full` on the same deals: what a perfect opponent wins more in all from the bot than from its file, bb/100 with one
standard error, and what the limit in README.md says to it. It refuses a street that isn't whole. The gain among copies counts too, so it is read first.
"""
import glob
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import importlib.util  # noqa: E402


def module(path):
    at = os.path.join(os.path.dirname(os.path.abspath(__file__)), path)
    spec = importlib.util.spec_from_file_location(path.replace("/", "_").replace(".py", ""), at)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


holes, forks = module("read.py"), module("../read.py")
NEEDS = {"river": 80, "turn": 80, "gain": 100}
WAY = 2  # all hands averaged


def verdict(m, e):
    return "NO HOLE" if m + 2 * e <= 0 else "A HOLE" if m - 2 * e > 0 else "BETWEEN: more deals, once"


def say(what, m, e):
    return f"{what}: {m:+.2f} ± {e:.2f} (two errors: {m - 2 * e:+.2f} to {m + 2 * e:+.2f})"


def spots(paths, needs):
    """What every deal says, by (table number, place in it), for the two ways to choose; the deals without a spot say 0 and are only counted."""
    out, deals, numbers, often = {}, 0, set(), [0.0, 0.0]
    for r in holes.rows(paths):
        assert r["number"] not in numbers, f"table number {r['number']} twice"
        numbers.add(r["number"])
        deals += r["deals"]
        seen = {}
        for s in r["spots"]:
            k = seen[s[0]] = seen.get(s[0], -1) + 1
            extra = [[s[4][i][how] - s[4][i][2] for how in (0, 1)] for i in (0, 1)]
            out[(r["number"], s[0], k)] = extra
            often = [often[i] + 100 * s[3][i] for i in (0, 1)]
    assert len(numbers) == needs, f"{len(numbers)} of {needs} table numbers: the street isn't whole, so nobody reads it"
    return out, deals, numbers, [x / deals for x in often]


def main(street, folder, names):
    find = lambda name, step: sorted(glob.glob(os.path.join(folder, f"{name}-{step}-*.jsonl")))  # noqa: E731
    gains = []
    for name in names:
        rows = forks.rows_of(find(name, "gain")) if find(name, "gain") else []
        # NEEDS=N in the environment: a trial with N table numbers, of bots that may play as their file before the street and then have no gain.
        assert len(rows) == NEEDS["gain"] or "NEEDS" in os.environ, f"{name}: {len(rows)} of {NEEDS['gain']} table numbers of the gain"
        gains.append(rows)
    gain = lambda get: forks.read(get[0], get[1])[:2] if get[0] else (0.0, 0.0)  # noqa: E731
    looked = [spots(find(name, street), int(os.environ.get("NEEDS", NEEDS[street]))) for name in names]
    assert looked[0][1:3] == looked[1][1:3], "not the same deals"
    deals = looked[0][1]
    arm = [len(g[0]["arms"]) - 1 if g else 0 for g in gains]
    print(f"{street}: {deals:,} deals a bot, {len(looked[0][2])} table numbers; the gain: {len(gains[0]) * gains[0][0]['hands'] if gains[0] else 0:,} hands a bot")
    for how, said in ((0, "every size"), (1, "the file's sizes")):
        print(f"  {said}")
        for i, name in enumerate(names):
            e = [holes.Mean(deals, [x[who][how] for x in looked[i][0].values()]) for who in (0, 1)]
            more = holes.Mean(deals, [x[1][how] - x[0][how] for x in looked[i][0].values()])
            g = gain((gains[i], lambda r, a=arm[i]: r["arms"][a]["ways"][WAY]))
            m, err = more.mean - g[0], math.hypot(more.se, g[1])
            print(f"    {name}: his perfect play brings {str(e[0]).strip()} from the file, {str(e[1]).strip()} from the bot, apart {str(more).strip()}; the bot's gain {g[0]:+.2f} ± {g[1]:.2f}")
            print("      " + say("WINS MORE IN ALL", m, err) + f"   {verdict(m, err)}")
        a, b = looked[0][0], looked[1][0]
        none = [[0.0, 0.0], [0.0, 0.0]]
        apart = lambda x: x[1][how] - x[0][how]  # noqa: E731
        d = holes.Mean(deals, [apart(b.get(k, none)) - apart(a.get(k, none)) for k in a.keys() | b.keys()])
        g = (0.0, 0.0)
        if gains[0] and gains[1]:
            merged = [{"hands": x["hands"], "d": y["arms"][arm[1]]["ways"][WAY] - x["arms"][arm[0]]["ways"][WAY]} for x, y in zip(gains[0], gains[1]) if x["number"] == y["number"]]
            assert len(merged) == len(gains[0]), "not the same hands"
            g = forks.read(merged, lambda r: r["d"])[:2]
        print("      " + say(f"{names[1]} minus {names[0]}, the same deals", d.mean - g[0], math.hypot(d.se, g[1])) + "   told, not judged")


if __name__ == "__main__":
    args = sys.argv[1:]
    main(args[0], args[1] if len(args) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "rows"), args[2:4] or ["full", "D"])
