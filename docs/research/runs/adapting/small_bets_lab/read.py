"""Reads small_bets_lab.sh's rows once: the file with `small-bets` minus the same file without it, on the same cards. The rule stands in that script.
  python3 read.py FOLDER ...     every machine's folder of rows; those with today's tree first, the bigger tree's after a lone word `bigger`
bb/100, one standard error after the ±."""
import csv, json, math, os, sys

STRANGERS = [f"{a}-{w}" for w in ("b", "third", "lean") for a in ("five", "in")]
WEAK = ["formula", "amateur", "learned", "folk"]


def mean(v):
    m = sum(v) / len(v)
    return m, math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))


def rows(folder, table):
    got = {}
    for line in open(f"{folder}/{table}.jsonl"):
        r = json.loads(line)
        assert r["illegal"] == 0, (folder, table, r["arm"], "an illegal move")
        got[r["arm"]] = r
    assert got["plain"]["seed"] == got["small"]["seed"] and len(got["plain"]["rows"]) == len(got["small"]["rows"]), (folder, table)
    return got


def gaps(folder, table):
    got = rows(folder, table)
    return [a - b for a, b in zip(got["small"]["rows"], got["plain"]["rows"])]


def together(folder, tables):
    """The plain mean of tables that share their cards, block by block."""
    each = [gaps(folder, t) for t in tables]
    n = min(map(len, each)); assert n == max(map(len, each)), (folder, tables)
    return mean([sum(x) / len(x) for x in zip(*each)])


def weak(folder):
    kinds, folk = together(folder, WEAK[:3]), mean(gaps(folder, "folk"))
    return (folk[0] + 3 * kinds[0]) / 4, math.hypot(folk[1], 3 * kinds[1]) / 4


def attacker(folder, who):
    a, b = ({int(r["deal"]): float(r["a6"]) for r in csv.DictReader(open(f"{folder}/{who}-{x}.csv"))} for x in ("small", "plain"))
    assert a.keys() == b.keys()
    return mean([(a[k] - b[k]) / 6 for k in a]), mean([v / 6 for v in b.values()])


def over(each):
    """The mean of machines with their own files and cards: the larger of the cards' luck and how far they lie apart."""
    m, apart = (each[0][0], 0.0) if len(each) == 1 else mean([x[0] for x in each])
    return m, max(apart, math.sqrt(sum(x[1] ** 2 for x in each)) / len(each))


def show(x): return f"{x[0]:+.2f} ± {x[1]:.2f}"


def figures(folders):
    d = {"strangers, six tables": over([together(f, STRANGERS) for f in folders]), "weak tables, four kinds": over([weak(f) for f in folders])}
    d.update({t: over([mean(gaps(f, t)) for f in folders]) for t in STRANGERS + ["five-odd"] + WEAK})
    for who in ("fcpa6", "wide-t"):
        each = [attacker(f, who) for f in folders]
        d[f"{who} wins more"] = over([x[0] for x in each]); d[f"{who} outright from the plain file"] = over([x[1] for x in each])
    return d


if __name__ == "__main__":
    args = sys.argv[1:]; cut = args.index("bigger") if "bigger" in args else len(args)
    today, bigger = args[:cut], args[cut + 1:]
    d = figures(today); e = figures(bigger) if bigger else {}
    print("| small-bets minus the plain reading | Today's tree | The bigger tree |\n| --- | --- | --- |")
    for k in d: print(f"| {k} | {show(d[k])} | {show(e[k]) if e else ''} |")
    s, w = d["strangers, six tables"], d["weak tables, four kinds"]; single = {k: d[k] for k in STRANGERS + ["five-odd"] + WEAK}
    one = s[0] > -2.5 * s[1] and s[0] - 2 * s[1] > -0.25
    two = w[0] > -2.5 * w[1] and w[0] - 2 * w[1] > -0.5 and all(x[1] == 0 or x[0] > -2.5 * x[1] for x in single.values())
    three = all(d[f"{a} wins more"][0] < 2 * d[f"{a} wins more"][1] or d[f"{a} wins more"][1] == 0 for a in ("fcpa6", "wide-t"))
    print(f"\n1. strangers {'yes' if one else 'NO'}; 2. weak tables {'yes' if two else 'NO'}; 3. attackers {'yes' if three else 'NO'}: it costs {'nothing we can see' if one and two and three else 'SOMETHING, or the test is too small'}")
