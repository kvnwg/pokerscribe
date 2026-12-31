"""read.py OUT [ROUNDS]: what somebody strong keeps who comes later, or comes back again and again under a new name (../README.md, "Their cheat"). The rows of play.sh, once, when all rounds are there. bb/100 of his hands."""
import collections, csv, glob, math, sys

FORMS = {"cure": "the word", "next": "today's bot", "before": "the bot before"}
WAYS = {"costume": "comes once and stays, in costume", "strikes": "a new name after every strike"}
COSTUME, QUIET = 0.32, 30                   # an open hand in costume is so much of a strike (../../alone/told_cheat/fits/README.md, 352 evenings); hands of a name before he takes all
WORTH = ((0.338, 0.196), (0.522, 0.380))    # blinds a strike on the real file, where our council plans ahead against him and where it doesn't (and both at most)
FREE, RATE, LATE = 10, 0.2, 30              # until when it plans against him (trust=10:0.2), and from which hand of a name on

def evenings(folder, way):
    out = collections.defaultdict(list)
    for f in glob.glob(f"{folder}/{way}/fits*.csv"):
        for r in csv.DictReader(open(f)):
            out[int(r["session"])].append(r)
    return out

def of(rows, way):
    """An evening: what our open hands are worth to him in the middle and at most, less what his costume costs, by our gifts in the lab, how often it is open, his costume and his names. All a hand."""
    n, form, plan = len(rows), *way.split("-")
    worth, sums, before = [0.0, 0.0], [0.0] * 4, [0.0] * 4
    for r in rows:
        h, bits = int(r["of"]), [float(r["bits" + k]) for k in "GTDR"]
        # As the lock counts: by kind, never under 0, anew for every name.
        sums, before = ([0.0] * 4, [0.0] * 4) if h == 0 else ([max(0.0, s + x - y) for s, x, y in zip(sums, bits, before)], bits)
        if r["open"] == "1":
            plans = form != "before" and h >= LATE and min(sums) <= FREE + RATE * h
            worth = [w + (1 if plan == "strikes" and h >= QUIET else COSTUME) * WORTH[i][0 if plans else 1] for i, w in enumerate(worth)]
    cost = sum(float(r["cost"]) for r in rows) / n
    return worth[0] / n - cost, worth[1] / n - cost, sum(float(r["gave"]) for r in rows) / n, sum(r["open"] == "1" for r in rows) / n, cost, len({r["name"] for r in rows})

def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((a - m) ** 2 for a in x) / max(1, len(x) - 1) / len(x))

if __name__ == "__main__":
    folder, rounds = sys.argv[1], int(sys.argv[2]) if sys.argv[2:] else 6
    got = {f"{f}-{w}": {s: of(r, f"{f}-{w}") for k in range(rounds) for s, r in evenings(f"{folder}/{k}", f"{f}-{w}").items()} for w in WAYS for f in FORMS}
    if any(len(x) != 4 * rounds for x in got.values()):
        sys.exit(f"NOT YET: {', '.join(f'{w} {len(x)}' for w, x in got.items())} of {4 * rounds} evenings")
    loud = [float(r["gave"]) for k in range(rounds) for rows in evenings(f"{folder}/{k}", "free-all").values() for r in rows if r["open"] == "1"]
    say = lambda x: "%+.1f ± %.1f" % mean([100 * y for y in x])
    for w, name in WAYS.items():
        print(name)
        for f, bot in FORMS.items():
            x = list(got[f"{f}-{w}"].values())
            print(f"  from {bot:15} he keeps {say(e[0] for e in x)} (at most {say(e[1] for e in x)}); open to him in {100 * mean([e[3] for e in x])[0]:.0f}% of his hands, costume {100 * mean([e[4] for e in x])[0]:.1f}, names {mean([e[5] for e in x])[0]:.1f}; gifts in the lab {say(e[2] for e in x)}")
        for a, b in (("cure", "next"), ("next", "before")):
            print(f"  from {FORMS[a]} more than from {FORMS[b]}: {say(got[f'{a}-{w}'][s][0] - got[f'{b}-{w}'][s][0] for s in got[f'{a}-{w}'])}")
    print(f"a strike in the lab: {100 * sum(loud) / len(loud):.1f} bb/100 in a hand that is open to the one who takes all")
