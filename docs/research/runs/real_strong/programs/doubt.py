#!/usr/bin/env python3
"""Reads the rows of ../DOUBT.md (engine/crates/exam/examples/doubt.rs).

doubt.py ROWS                 every row in the folder ROWS (NAME.jsonl or NAME.jsonl.gz, NAME = C-outside and so on): bb/100 against today's 20%
doubt.py ROWS rule            the two candidates by the rule
doubt.py --spread FILE...     speed and spread of practice rows alone, no figure that decides
doubt.py --bits FILE...       how much nearer to the real hands each share guesses, and nothing about chips: for setting the straying table
"""
import gzip, json, math, os, sys

ARMS = {"C": ["20%", "35%", "50%", "5%"], "D": ["20 / 20 / 20", "20 / 25 / 35", "20 / 20 / 35"]}
TABLES = {"outside": "the outside bot", "small": "our small older stranger", "same": "copies", "strays": "the outside bot, straying"}
HANDS = 30


def load(path):
    """Each table number once, in order."""
    seen = {}
    for line in (gzip.open if path.endswith(".gz") else open)(path, "rt"):
        r = json.loads(line)
        assert r["hands"] == HANDS
        seen[r["number"]] = r
    return [seen[n] for n in sorted(seen)]


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x))


def by_number(rows, arm, part=None, against=0):
    """bb/100 of one searcher over another at each table number. 100 chips are a big blind, so chips a hand are bb/100."""
    return [sum(p["share"] * (p["gains"][arm] - p["gains"][against]) for k in ("turns", "rivers") if part in (None, k) for p in r[k]) / HANDS for r in rows]


def edge(rows, arm, part=None, against=0):
    return mean(by_number(rows, arm, part, against))


def together(tables, arm):
    """The mean over several tables. A table number has the same cards at every table, so the numbers are averaged over the tables first, and the error is that of these averages."""
    assert all([r["number"] for r in rows] == [r["number"] for r in tables[0]] for rows in tables), "the rows aren't whole: they hold different table numbers"
    return mean([sum(x) / len(x) for x in zip(*(by_number(rows, arm) for rows in tables))])


def over_file(rows, arm, part):
    return mean([sum(p["share"] * p["gains"][arm] for p in r[part]) / HANDS for r in rows])


def closer(rows, part, arm):
    """How many bits nearer to the real hands its guess is than 20%, a street, by table number."""
    pairs = [(sum(p["share"] * (p["bits"][0] - p["bits"][arm]) for p in r[part]), sum(p["share"] for p in r[part])) for r in rows]
    a, b = sum(x for x, _ in pairs), sum(y for _, y in pairs)
    if not b:
        return 0.0, 0.0
    return a / b, math.sqrt(sum((x - a / b * y) ** 2 for x, y in pairs)) / b


def show(name, rows):
    bot, table = name.split("-", 1)
    rivers = sum(p["share"] for r in rows for p in r["rivers"])
    turns = sum(len(r["turns"]) for r in rows)
    print(f"\n{bot} among {TABLES.get(table, table)}: {len(rows) * HANDS} hands, {turns} turns, {rivers:.0f} rivers, {sum(r['seconds'] for r in rows) / len(rows) / HANDS:.2f} core seconds a hand")
    print("  | Doubt | Wins over 20% | On the turn | On the river | Bits nearer, turn | Bits nearer, river |")
    cell = lambda x: "%+.2f ± %.2f" % x
    for arm, word in enumerate(ARMS[bot][: len(next(p for r in rows for p in r["rivers"])["gains"])]):
        if arm:
            print("  |", word, "|", " | ".join([cell(edge(rows, arm)), cell(edge(rows, arm, "turns")), cell(edge(rows, arm, "rivers")), "%+.3f ± %.3f" % closer(rows, "turns", arm), "%+.3f ± %.3f" % closer(rows, "rivers", arm)]), "|")
    print("  today's, over the plain file: turn", cell(over_file(rows, 0, "turns")), " river", cell(over_file(rows, 0, "rivers")))


def rule(all_rows):
    for bot, number in (("C", 1), ("D", 2)):
        got = {t: all_rows[f"{bot}-{t}"] for t in ("outside", "small", "same") if f"{bot}-{t}" in all_rows}
        if len(got) < 3:
            print(f"candidate {number}: {3 - len(got)} of its three rows not there yet")
            continue
        a, b, c = (together([got[t] for t in names], 1) for names in (["outside", "small"], ["outside", "small", "same"], ["same"]))
        yes = a[0] >= 2.5 * a[1], b[0] >= 2 * b[1]
        print(f"candidate {number} ({bot}, {ARMS[bot][1]}): strangers {a[0]:+.2f} ± {a[1]:.2f} ({'yes' if yes[0] else 'no'}, 2.5 errors wanted), "
              f"the three strong tables {b[0]:+.2f} ± {b[1]:.2f} ({'yes' if yes[1] else 'no'}, 2 errors wanted): {'YES, if the weak kinds say so too' if all(yes) else 'NO'}. "
              f"The manager's stricter line, not behind among copies: {c[0]:+.2f} ± {c[1]:.2f}, {'held' if c[0] > -2 * c[1] else 'not held'}")


def main(argv):
    if argv[0] == "--spread":
        for f in argv[1:]:
            rows = load(f)
            arms = range(1, len(next(p for r in rows for p in r["rivers"])["gains"]))
            each = [[edge(rows, a, k)[1] * math.sqrt(len(rows) * HANDS) for k in (None, "turns", "rivers")] for a in arms]
            print(f"{os.path.basename(f)}: {len(rows) * HANDS} hands, {sum(r['seconds'] for r in rows) / len(rows) / HANDS:.3f} core seconds a hand; the error of 10,000 hands: " +
                  ", ".join("%.2f (turn %.2f, river %.2f)" % tuple(x / 100 for x in e) for e in each))
        return
    if argv[0] == "--bits":
        for f in argv[1:]:
            rows = load(f)
            arms = range(1, len(next(p for r in rows for p in r["rivers"])["gains"]))
            print(f"{os.path.basename(f)}: bits nearer than 20%, by the order of the shares: " + "; ".join(k + " " + ", ".join("%+.3f ± %.3f" % closer(rows, k, a) for a in arms) for k in ("turns", "rivers") if any(r[k] for r in rows)))
        return
    names = sorted({f.split(".")[0] for f in os.listdir(argv[0]) if ".jsonl" in f and not f.endswith(".part")})
    path = lambda n: next(p for p in (f"{argv[0]}/{n}.jsonl", f"{argv[0]}/{n}.jsonl.gz") if os.path.exists(p))
    all_rows = {n: load(path(n)) for n in names}
    if argv[1:] == ["rule"]:
        return rule(all_rows)
    for n in names:
        show(n, all_rows[n])


if __name__ == "__main__":
    main(sys.argv[1:])
