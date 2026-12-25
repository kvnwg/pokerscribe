"""The reader of ../ON_B.md, written before the first counted table.  python3 -I read.py FOLDER FIRST END
bb/100 of our seat; a session is a table of 300 hands. Differences are by session, one standard error."""
import json, math, sys

NAMES = ("B alone", "today's safer council, price 0.06", "the average, price 0.24", "the average, price 0.06 (not safe)")
PAIRS = ((2, 1), (3, 1), (3, 2), (1, 0), (2, 0), (3, 0))


def mean(v):
    m = sum(v) / len(v)
    return m, math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))


def show(v):
    return "%+.1f ± %.1f" % mean(v)


def main(folder, first, end):
    rows = {}
    for part in range(first, end, 200):
        for line in open(f"{folder}/part-{part}.jsonl"):
            r = json.loads(line)
            if "session" in r:
                assert r["session"] not in rows and len(r["bb_per_100"]) == len(NAMES)
                rows[r["session"]] = r
    assert sorted(rows) == list(range(first, end)), "a session is missing"
    print(f"Sessions {first} to {end - 1}, illegal moves {sum(sum(r['illegal']) for r in rows.values())}")
    won = [[rows[s]["bb_per_100"][a] for s in range(first, end)] for a in range(len(NAMES))]
    blocks = range(0, end - first, 200)
    print("Wins (and by blocks of 200)")
    for name, v in zip(NAMES, won):
        print(f"  {name}: {show(v)}   " + ", ".join(show(v[b:b + 200]) for b in blocks))
    print("Differences by session (and by blocks of 200)")
    for a, b in PAIRS:
        d = [x - y for x, y in zip(won[a], won[b])]
        m, e = mean(d)
        print(f"  {NAMES[a]} minus {NAMES[b]}: {show(d)}, {m / e:+.1f} errors   " + ", ".join(show(d[b:b + 200]) for b in blocks))
    if (first, end) == (0, 1000):
        # as claude/folk-on-b-1 read them, to the last digit. Added one by one as there: sum() rounds less since Python 3.12.
        for a, was in ((0, 18.06801549181479), (1, 34.10207473474374)):
            now = 0.0
            for x in won[a]:
                now += x
            now /= len(won[a])
            print(f"  {NAMES[a]}: {now!r}, before {was!r}: {'THE SAME' if now == was else 'NOT THE SAME'}")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
