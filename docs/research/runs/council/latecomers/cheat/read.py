"""read.py OUT [ROUNDS]: what somebody strong keeps who comes later, or comes back again and again under a new name (../README.md, "Their cheat"). The rows of play.sh, once, when all rounds are there. bb/100 of his hands."""
import collections, csv, glob, math, sys

WAYS = {"cure-costume": "the word, comes once and stays, in costume", "next-costume": "today's bot, the same", "cure-strikes": "the word, a new name after every strike", "next-strikes": "today's bot, the same"}
COSTUME, QUIET = 0.32, 30                   # an open hand in costume is so much of a strike (../../alone/told_cheat/fits/README.md, 352 evenings); hands of a name before he takes all
WORTH = (0.338, 0.522)                      # blinds a strike, and at most

def evenings(folder, way):
    out = collections.defaultdict(list)
    for f in glob.glob(f"{folder}/{way}/fits*.csv"):
        for r in csv.DictReader(open(f)):
            out[int(r["session"])].append(r)
    return out

def of(rows, way):
    """An evening: strikes a hand, open hands, what his costume costs, names, and our gifts by the lab's count (blinds)."""
    n = len(rows)
    strikes = sum((1 if "strikes" in way and int(r["of"]) >= QUIET else COSTUME) for r in rows if r["open"] == "1") / n
    return strikes, sum(r["open"] == "1" for r in rows) / n, sum(float(r["cost"]) for r in rows) / n, len({r["name"] for r in rows}), sum(float(r["gave"]) for r in rows) / n

def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((a - m) ** 2 for a in x) / max(1, len(x) - 1) / len(x))

if __name__ == "__main__":
    folder, rounds = sys.argv[1], int(sys.argv[2]) if sys.argv[2:] else 6
    got = {w: {s: of(r, w) for k in range(rounds) for s, r in evenings(f"{folder}/{k}", w).items()} for w in WAYS}
    if any(len(x) != 4 * rounds for x in got.values()):
        sys.exit(f"NOT YET: {', '.join(f'{w} {len(x)}' for w, x in got.items())} of {4 * rounds} evenings")
    loud = [r for k in range(rounds) for rows in evenings(f"{folder}/{k}", "free-all").values() for r in rows if r["open"] == "1"]
    strike = sum(float(r["gave"]) for r in loud) / len(loud)
    keeps = lambda e, w: 100 * (e[0] * w - e[2])
    say = lambda x: "%+.1f ± %.1f" % mean(list(x))
    for w, x in got.items():
        print(f"{WAYS[w]}: he keeps {say(keeps(e, WORTH[0]) for e in x.values())} (at most {say(keeps(e, WORTH[1]) for e in x.values())}); open to him in {100 * mean([e[1] for e in x.values()])[0]:.0f}% of his hands, costume {100 * mean([e[2] for e in x.values()])[0]:.1f}, names {mean([e[3] for e in x.values()])[0]:.1f}; by our gifts {say(100 * (e[4] / strike * WORTH[0] - e[2]) for e in x.values())}")
    for plan in ("costume", "strikes"):
        a, b = got["cure-" + plan], got["next-" + plan]
        print(f"{plan}: from the word more than from today's bot {say(keeps(a[s], WORTH[0]) - keeps(b[s], WORTH[0]) for s in a)}")
    print(f"a strike in the lab: {100 * strike:.1f} bb/100 a hand that is open to the one who takes all")
