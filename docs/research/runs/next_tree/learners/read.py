"""Reads what learners.sh left (README.md here): python3 read.py OUT. bb/100, ± one error. `wide` less `mwi` on the same cards, by session."""
import csv, math, os, sys

OUT, SEEDS = sys.argv[1], ("1319711", "1319712")


def mean(x):
    m = sum(x) / len(x); return m, (sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x)) ** .5


def show(x): return f"{x[0]:+.1f} ± {x[1]:.1f}"


def judged(name, seed):
    rows = list(csv.DictReader(open(f"{OUT}/judged-{name}-{seed}.csv"))); assert all(int(r["illegal"]) == 0 for r in rows)
    return {int(r["session"]): r for r in rows}


def seeds(each):
    """Two trainings' figures by session: their mean, with the larger of the cards' error and the trainings'."""
    both = [mean(x) for x in each]; cards = mean([sum(v) / len(v) for v in zip(*each)]); apart = mean([m for m, _ in both])[1]
    return cards[0], max(cards[1], apart)


if os.path.exists(f"{OUT}/people.csv"):
    p = {}
    for r in csv.DictReader(open(f"{OUT}/people.csv")):
        assert int(r["illegal"]) == 0; p.setdefault((r["bot"], r["who"]), {})[int(r["session"])] = 100 * float(r["bot_won"]) / float(r["hands"])
    bots, whos = (sorted({k[i] for k in p}, key=[k[i] for k in p].index) for i in (0, 1)); ids = sorted(p[bots[0], whos[0]])
    minus = lambda a, b: show(mean([p[a][s] - p[b][s] for s in ids]))
    print(f"PEOPLE, {len(ids)} sessions of 1,000 hands: what the file wins\n| File | " + " | ".join(whos) + " | " + " | ".join(f"{w} costs" for w in whos[1:]) + " |\n|" + " --- |" * (2 * len(whos)))
    for b in bots: print(f"| {b} | " + " | ".join(show(mean([p[b, w][s] for s in ids])) for w in whos) + " | " + " | ".join(minus((b, w), (b, "still")) for w in whos[1:]) + " |")
    for a, b in (("wide", "mwi"), ("mwi-check", "mwi"), ("wide-check", "wide"), ("wide-check", "mwi-check")): print(f"  {a} minus {b}: " + ", ".join(f"{w} {minus((a, w), (b, w))}" for w in whos))
for rule in ("", "-check"):
    if not all(os.path.exists(f"{OUT}/judged-{x}{rule}-{s}.csv") for x in ("mwi", "wide") for s in SEEDS): continue
    d = {(x, s): judged(x + rule, s) for x in ("mwi", "wide") for s in SEEDS}; ids = sorted(d["mwi", SEEDS[0]])
    print(f"\nLEARNERS{', with the reading rule tiny-check' if rule else ''}, {len(ids)} sessions of 1,000 hands: what the learner wins from five\n| | mwi | wide | wide minus mwi |\n| --- | --- | --- | --- |")
    for s in SEEDS: print(f"| Training {s} | " + " | ".join(show(mean([float(d[x, s][i]["learner"]) for i in ids])) for x in ("mwi", "wide")) + " | " + show(mean([float(d["wide", s][i]["learner"]) - float(d["mwi", s][i]["learner"]) for i in ids])) + " |")
    for k in ("learner", "before_flop", "checked_down", "flop", "turn", "river"):
        v = {x: seeds([[float(d[x, s][i][k]) for i in ids] for s in SEEDS]) for x in ("mwi", "wide")}; gap = seeds([[float(d["wide", s][i][k]) - float(d["mwi", s][i][k]) for i in ids] for s in SEEDS])
        print(f"| {'**Both**' if k == 'learner' else k} | {show(v['mwi'])} | {show(v['wide'])} | {show(gap)} |")
