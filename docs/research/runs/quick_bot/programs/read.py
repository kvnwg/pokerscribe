"""Every figure and verdict of ../README.md. python3 -I read.py FOLDER... (folders with rows, or rows.tar.xz)   bb/100, plus or minus one standard error."""
import csv, glob, io, os, sys, tarfile

WEAK = ["formula", "amateur", "learned", "folk"]


def texts(folder):
    for f in glob.glob(os.path.join(folder, "*.csv")):
        yield os.path.basename(f), open(f).read()
    for f in glob.glob(os.path.join(folder, "rows.tar.xz")):
        with tarfile.open(f) as t:
            for m in t.getmembers():
                if m.name.endswith(".csv"):
                    yield os.path.basename(m.name), t.extractfile(m).read().decode()


def load(folders):
    """{(bot, where): {number of the session or deal: bb/100}}; the attackers' rows by all-in equity, as everywhere."""
    out = {}
    for folder in folders:
        for name, text in texts(folder):
            bot, where, _, _ = name.rsplit(".", 3)
            rows = out.setdefault((bot, where), {})
            if where in ("fcpa6", "wide-t") or where.startswith("learned-"):
                new = {int(r["deal"]): float(r["all_in_equity"]) / float(r["hands"]) for r in csv.DictReader(io.StringIO(text))}
            else:
                new = {int(s): float(x) for s, x in (line.split(",") for line in text.split())}
            both = rows.keys() & new.keys()
            assert all(rows[k] == new[k] for k in both), f"{name}: the same rows, other figures"
            rows.update(new)
    return out


def stat(v):
    n = len(v)
    m = sum(v) / n
    return m, (sum((x - m) ** 2 for x in v) / (n - 1) / n) ** 0.5


def say(x):
    return f"{x[0]:+8.2f} ± {x[1]:.2f}"


def paired(a, b):
    keys = a.keys() & b.keys()
    return (*stat([a[k] - b[k] for k in keys]), len(keys)) if len(keys) > 1 else None


def four(rows, a, b):
    """The mean over the four weak tables of a minus b."""
    d = [paired(rows[a, t], rows[b, t]) for t in WEAK if (a, t) in rows and (b, t) in rows]
    return (sum(x[0] for x in d) / 4, sum(x[1] ** 2 for x in d) ** 0.5 / 4) if len(d) == 4 and all(d) else None


def main():
    rows = load(sys.argv[1:])
    bots = sorted({b for b, _ in rows})
    print("## Every figure\n\n| Bot | Where | bb/100 | rows |\n|---|---|---|---|")
    for (bot, where), r in sorted(rows.items(), key=lambda x: (x[0][1], x[0][0])):
        print(f"| {bot} | {where} | {say(stat(list(r.values())))} | {len(r)} |")
    print("\n## What the attackers win more (same deals)\n")
    for how, limit in (("fcpa6", 10), ("wide-t", 20)):
        for a, b in [("sealed-same", "big-tree"), ("sealed", "big-tree"), ("big-tree-cut", "big-tree"), ("big-tree-cut5", "big-tree"), ("big-tree-cut3", "big-tree")] + [(x, y) for y in ("sealed", "again") for x in bots if x not in (y, "sealed-same") and not x.startswith("big-tree")]:
            if (a, how) in rows and (b, how) in rows and (d := paired(rows[a, how], rows[b, how])):
                word = ""
                if b == "big-tree" and (how == "wide-t" or a == "sealed-same"):
                    word = "no more than ours" if d[0] + 2.5 * d[1] <= limit else "FAR MORE than ours" if d[0] - 2.5 * d[1] > limit else "not settled"
                print(f"{how}: from {a} minus from {b} {say(d)} ({d[2]:,} deals) {word}")
    print("\n## What the trained attacker wins (two trainings a bot)\n")
    seeds = sorted({w for _, w in rows if w.startswith("learned-")})
    for a, b in [(x, "big-tree") for x in ("big-tree-cut", "big-tree-cut5", "big-tree-cut3", "again-river", "again-river-0")] + [("again-river", "again-river-0")]:
        d = [paired(rows[a, w], rows[b, w]) for w in seeds if (a, w) in rows and (b, w) in rows]
        if len(d) == 2:
            m, e = (d[0][0] + d[1][0]) / 2, ((d[0][1] ** 2 + d[1][1] ** 2) / 4 + (d[0][0] - d[1][0]) ** 2 / 4) ** 0.5     # the deals' error and the luck of a training
            print(f"from {a} minus from {b}: {m:+.2f} ± {e:.2f}{'  CLEAR' if abs(m) > 2.5 * e else ''}   (each: {say(d[0])}, {say(d[1])})")
    print("\n## Weak tables, all four together (same people and cards)\n")
    for b in ("big-tree", "sealed", "again"):
        for a in bots:
            if a != b and (d := four(rows, a, b)):
                each = ", ".join(f"{t} {say(paired(rows[a, t], rows[b, t]))}" for t in WEAK)
                print(f"{a} minus {b} {say(d)}{'  CLEAR' if abs(d[0]) > 2.5 * d[1] else ''}   ({each})")
    if (d := four(rows, "again", "again-2")):
        print(f"\nTwo trainings of the same recipe: {say(d)}")
        for a in ("no-loose", "no-stretch"):
            x, y = four(rows, a, "again"), four(rows, a, "again-2")
            if x and y:
                m, e = (x[0] + y[0]) / 2, ((x[1] ** 2 + y[1] ** 2) / 4 + d[0] ** 2 / 2) ** 0.5     # errors of the two are taken as independent, the luck of a training from the two
                print(f"{a} minus the two again: {m:+.2f} ± {e:.2f}{'  CLEAR' if abs(m) > 2.5 * e else ''}")
    print("\n## The same rule (question 3) for the attackers and among five of the sealed bot\n")
    for where in ("fcpa6", "wide-t", "five-sealed"):
        if all((b, where) in rows for b in ("again", "again-2")):
            d = paired(rows["again", where], rows["again-2", where])
            print(f"{where}: two trainings of the same recipe {say(d)}")
            for a in (x for x in ("no-loose", "no-stretch") if (x, where) in rows):
                x, y = (paired(rows[a, where], rows[b, where]) for b in ("again", "again-2"))
                m, e = (x[0] + y[0]) / 2, ((x[1] ** 2 + y[1] ** 2) / 4 + d[0] ** 2 / 2) ** 0.5
                print(f"{where}: {a} minus the two again {m:+.2f} ± {e:.2f}{'  CLEAR' if abs(m) > 2.5 * e else ''}   ({x[2]:,} and {y[2]:,} rows)")
    print("\n## Among strong files\n")
    for where in ("five-sealed", "five-big", "five-outside"):
        here = [b for b in bots if (b, where) in rows]
        for a in here:
            print(f"{where}: {a} {say(stat(list(rows[a, where].values())))}")
        for a, b in [(a, b) for b in ("big-tree", "sealed") for a in here if a != b and b in here]:
            print(f"{where}: {a} minus {b} {say(paired(rows[a, where], rows[b, where]))}")


main()
