"""Reads what gain.sh left (GAIN.md): gain.py OUT. What the learner wins from five of each file, bb/100, ± one error, and `five` less `six` on the same cards."""
import csv, math, os, sys

OUT, FILES, SEEDS = sys.argv[1], ("six", "five"), os.environ.get("TRAIN", "1319089 1319090").split()


def mean(x):
    m = sum(x) / len(x); return m, math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x))


def both(each):
    """The trainings' figures by session: their mean, with the larger of the cards' error and the trainings'."""
    cards = mean([sum(v) / len(v) for v in zip(*each)]); return cards[0], max(cards[1], mean([mean(x)[0] for x in each])[1]) if len(each) > 1 else cards[1]


def show(x): return f"{x[0]:+.1f} ± {x[1]:.1f}"


def rows(name):
    r = list(csv.DictReader(open(f"{OUT}/judged-{name}.csv"))); assert all(int(x["illegal"]) == 0 for x in r), name
    return {int(x["session"]): x for x in r}


for rule in ("small-bets", "none"):
    if not all(os.path.exists(f"{OUT}/judged-{x}-{rule}-{s}.csv") for x in FILES for s in SEEDS): continue
    d = {(x, s): rows(f"{x}-{rule}-{s}") for x in FILES for s in SEEDS}; ids = sorted(d["six", SEEDS[0]]); assert all(sorted(v) == ids for v in d.values())
    of = lambda x, s, k: [float(d[x, s][i][k]) for i in ids]
    print(f"\n{'With the free rules for small bets' if rule != 'none' else 'As the files stand'}, {len(ids)} sessions of 1,000 hands: what the learner wins from five\n\n| | `five` | `six` | `five` less `six` |\n| --- | --- | --- | --- |")
    for s in SEEDS: print(f"| Training {s} | " + " | ".join(show(mean(of(x, s, "learner"))) for x in ("five", "six")) + " | " + show(mean([a - b for a, b in zip(of("five", s, "learner"), of("six", s, "learner"))])) + " |")
    for k in ("learner", "before_flop", "checked_down", "flop", "turn", "river"):
        print(f"| {'**Both**' if k == 'learner' else k} | " + " | ".join(show(both([of(x, s, k) for s in SEEDS])) for x in ("five", "six")) + " | " + show(both([[a - b for a, b in zip(of("five", s, k), of("six", s, k))] for s in SEEDS])) + " |")
