"""shut.py same PART PRICES | who SHUT PRICES | remedy SHUT PRICES SETTLE | equal SHUT PRICES READS SETTLE | last SHUT RULE...: WHOM_IT_SHUTS.md. SHUT: what shut.sh wrote, PART/KIND-EVENING.csv and -bits.csv; PRICES: the rows of the braver form as `gut.sh on` left them;
SETTLE: the costume's evenings of settle.sh. A share is of hands x players, by the notes when the hand began; one standard error by evenings.
equal: A and C against the costume's evenings with the silent reader (READS: forms.sh with READER).
last: read once, at the very end: what a remedy gives back at the check people and at `gut`. RULE: floor:RATE, five:RATE or spread:Z, as `remedy` set them.
"""

import csv
import sys
from pathlib import Path

import numpy as np

KINDS, WEAK, MARKS = "GTDRP", ("formula", "amateur", "learned"), (30, 100, 200, 299)
RATES = (0.2, 0.15, 0.1)


class Evening:
    """By hand and player: solid, what he did (7), the bits before the flop of who moved after it (4 kinds), by kind (5) seven numbers after the hand."""

    def __init__(self, path):
        rows = np.array([[float(v) for v in x.split(",")] for x in Path(path).read_text().split()])
        hands = int(rows[:, 1].max()) + 1
        x = rows.reshape(hands, 5, -1)
        assert (x[:, :, 0] == x[0, 0, 0]).all() and x.shape[2] == 15 + 35, path
        x = np.stack([x[h][np.argsort(x[h, :, 2])] for h in range(hands)])
        assert (x[:, :, 2] == [1, 2, 3, 4, 5]).all()
        self.name, self.n = path.name[:-9], hands
        self.solid, self.did, self.first, self.kind = x[0, :, 3], x[:, :, 4:11], x[:, :, 11:15], x[:, :, 15:].reshape(hands, 5, 5, 7)
        self.steps = np.diff(self.kind, axis=0, prepend=np.zeros((1, 5, 5, 7)))
        self.far = self.kind[..., 6]
        self.h = np.arange(hands)[:, None]

    def at_start(self, x):
        """What stood when each hand began."""
        return np.concatenate([np.zeros_like(x[:1]), x[:-1]])


def evenings(folder, kind):
    return [Evening(p) for p in sorted(Path(folder).glob(f"{kind}-*-bits.csv"))]


def floored(steps, floors):
    """The sums, never below 0, when from each hand's step the kind's floor goes. steps: hands x ... x kinds."""
    out, now = np.zeros_like(steps), np.zeros_like(steps[0])
    for h, x in enumerate(steps):
        now = np.maximum(now + x - floors, 0)
        out[h] = now
    return out


def shut(e, rule):
    """hands x players: is the player over the line? rule: ('rate', RATE), ('five', RATE), ('floor', RATE, floors), ('spread', Z)."""
    how, x = rule[0], rule[1]
    if how == "rate":
        far = e.far[..., :4].min(axis=2)
    elif how == "five":
        far = e.far.min(axis=2)
    elif how == "floor":
        far = floored(e.steps[..., :4, 1] + e.steps[..., :4, 4], np.array(rule[2])).min(axis=2)
    else:
        spread = np.sqrt(e.kind[..., :4, 2] + e.kind[..., :4, 5])
        return e.at_start((e.far[..., :4] - x * spread).min(axis=2)) > 10
    return e.at_start(far) > 10 + x * e.h


def mean(x):
    x = np.asarray(x, float)
    return f"{x.mean():.2f} ± {x.std(ddof=1) / len(x) ** 0.5:.2f}"


def price(a, both):
    """What a line takes at this decision of the rows, in big blinds: the door's lock alone, or both locks; by the prices of `gut.sh on`, which begin over 10 + 0.1 (under it, where only another rule shuts, our file played on and the plan has no price). None: by the ruler before."""
    if both is None or a[9] == "0" and float(a[10]) <= 0.1:
        return float(a[7]) if a[9] == "0" else 0.0
    return float(a[15]) if a[9] == "0" or both else 0.0


def cost(e, prices, rule, both=None):
    """bb/100 that the line takes from the braver form on this evening: the prices of the decisions that it shuts."""
    path = Path(prices) / f"{e.name}.csv"
    old, new = ([x.split(",") for x in p.read_text().split()] for p in (path, e.path))
    assert len(old) == len(new)
    over = shut(e, rule)
    return 100 / e.n * sum(price(a, both) for a, b in zip(old, new) if any(over[int(b[1]), p] for p in range(5) if int(b[3]) >> (p + 1) & 1))


def load(folder, kind):
    out = evenings(folder, kind)
    for e in out:
        e.path = Path(folder) / f"{e.name}.csv"
    return out


def same(part, prices):
    """Is every evening the one that was priced? The sums against those written then, the decisions, and on which side of each line they lie."""
    n = edge = 0
    for path in sorted(Path(part).glob("*-bits.csv")):
        e = Evening(path)
        e.path = path.parent / f"{e.name}.csv"
        old = np.array([[float(v) for v in x.split(",")[2:]] for x in (Path(prices) / f"{e.name}-starts.csv").read_text().split()]).reshape(e.n, 5, 3)
        old = np.stack([x[np.argsort(x[:, 0])] for x in old])
        need = np.maximum(e.at_start(e.far[..., :4].min(axis=2)) - 10, 0) / np.maximum(e.h, 1)
        assert np.abs(need - old[..., 1]).max() < 1e-3, f"{path}: other sums"
        rows = [x.split(",") for x in (Path(prices) / f"{e.name}.csv").read_text().split()]
        new = [x.split(",") for x in e.path.read_text().split()]
        assert [(a[0], a[1], a[2], int(a[3]), a[5], a[6]) for a in rows] == [(b[0], b[1], b[2], int(b[3]).bit_count(), b[4], b[5]) for b in new], f"{path}: other decisions"
        for rate in RATES:
            over = shut(e, ("rate", rate))
            for a, b in zip(rows, new):
                here = any(over[int(b[1]), p] for p in range(5) if int(b[3]) >> (p + 1) & 1)
                # The rows have the rate with four digits: who stands exactly on a line there can be a hair over it here.
                on = a[10] == f"{rate:.4f}"
                edge += on and here
                assert on or here == (float(a[10]) > rate), f"{path}: hand {b[1]} is on the other side of 10 + {rate}"
        n += 1
    print(n, f"evenings are the priced ones, every decision on the same side of each line ({edge} a hair over one are written as standing on it)")


def who(shut_, prices):
    at = Path(shut_)
    groups = [("the folk", load(at / "braver", "folk"), None), ("the folk (next)", load(at / "next", "folk"), None)] + [(k, load(at / "braver", k), None) for k in WEAK] + [(f"{k}'s own", load(at / "own", k), i) for i, k in enumerate("GTDR")]
    print("the sum of the kind that fits best, after so many hands: median, nine tenths are under, over the line 10 + 0.2 / 0.15 / 0.1 (share of the players)")
    for name, all_, own in groups:
        if all_:
            print(f"{name:16} {len(all_):3} ev. ", " | ".join(f"{h + 1 if h == 299 else h}: {np.median(x):4.1f} {np.quantile(x, 0.9):5.1f}  " + "/".join(f"{(x > 10 + r * h).mean():.0%}" for r in RATES) for h in MARKS for x in [np.concatenate([e.far[min(h, e.n - 1), :, :4].min(axis=1) for e in all_])]))
    print("\nshare of hands x players over each line, ± by evenings; and with today's line passed but not the tighter one")
    for name, all_, own in groups:
        if all_:
            print(f"{name:16}", " ".join(f"{r:g}: {mean([100 * shut(e, ('rate', r)).mean() for e in all_])}" for r in RATES))
    print("\nbits a 100 hands above what was expected, of the kind that fits best at the end (own people: of their own kind): moves before the flop, moves after it, cards shown; how often which kind fits best")
    for name, all_, own in groups:
        if not all_:
            continue
        rows, best = [], []
        for e in all_:
            for p in range(5):
                k = own if own is not None else int(e.far[-1, p, :4].argmin())
                on, x = e.did[:, p, 3] > 0, e.steps[:, p, k]
                first = np.where(on, e.first[:, p, k], x[:, 1]).sum()
                rows.append([100 / e.n * v for v in (first, x[:, 1].sum() - first, x[:, 4].sum(), x[:, 0].sum(), x[:, 3].sum())])
                best.append(int(e.far[-1, p, :4].argmin()))
        rows = np.array(rows)
        print(f"{name:16} {mean(rows[:, 0])} | {mean(rows[:, 1])} | {mean(rows[:, 2])}   (moves {rows[:, 3].mean():.0f}, shown {rows[:, 4].mean():.1f})   " + " ".join(f"{KINDS[k]} {np.mean(np.array(best) == k):.0%}" for k in range(4)))
    folk = groups[0][1]
    people = []
    for e in folk:
        old, new = ([x.split(",") for x in p.read_text().split()] for p in (Path(prices) / f"{e.name}.csv", e.path))
        over = {r: shut(e, ("rate", r)) for r in RATES}
        lost = np.zeros((5, 4))
        for a, b in zip(old, new):
            for i, r in enumerate(RATES[1:]):
                guilty = [p for p in range(5) if int(b[3]) >> (p + 1) & 1 and over[r][int(b[1]), p]]
                for both in (0, 1) if guilty else ():
                    lost[guilty, 2 * both + i] += 100 / e.n * price(a, both) / len(guilty)
        for p in range(5):
            d = e.did[:, p].sum(axis=0)
            people.append([(e.did[:, p, 1] > 0).mean(), (d[2] + d[4]) / max(d[2] + d[4] + d[5] + (e.did[:, p, 1] > 0).sum(), 1), e.solid[p], *(over[r][:, p].mean() for r in RATES), *lost[p], e.far[-1, p, :4].min()])
    x = np.array(people)
    print(f"\n{len(x)} people of the folk (braver form's evenings). Hands over 10 + 0.2 / 0.15 / 0.1; what the lines 0.15 and 0.1 lose by them, the door's lock alone and then both locks, bb/100 of an evening, summed over the five and averaged over evenings")
    cut = lambda i: np.digitize(x[:, i], np.quantile(x[:, i], [1 / 3, 2 / 3]))
    for name, group in [("tight, middle, loose", cut(0)), ("tame, middle, wild", cut(1)), ("not solid, solid", x[:, 2].astype(int))]:
        for g, word in enumerate(name.split(", ")):
            y = x[group == g]
            print(f"  {word:10} {len(y):3} people, in {y[:, 0].mean():.0%} of the hands: over " + " / ".join(f"{v:.1%}" for v in y[:, 3:6].mean(axis=0)) + f"; lose {y[:, 6].sum() / len(folk):+.2f}, {y[:, 7].sum() / len(folk):+.2f}; {y[:, 8].sum() / len(folk):+.2f}, {y[:, 9].sum() / len(folk):+.2f}")
    most = np.sort(x[:, 5])[::-1]
    print(f"  of all hands over 10 + 0.1 the tenth of the people with the most have {most[:len(x) // 10].sum() / max(most.sum(), 1e-9):.0%}; {np.mean(x[:, 5] == 0):.0%} of the people are never over it")
    for i, name in ((7, "the door's lock alone"), (9, "both locks")):
        order = np.sort(x[:, i])[::-1]
        print(f"  the five people that cost 10 + 0.1 the most, {name}: {order[:5].sum() / len(folk):+.2f} of {x[:, i].sum() / len(folk):+.2f} bb/100")


def costume(settle):
    """The costume's evenings at today's line beside `second`: hands x kinds, his bits before each hand, without a floor."""
    out = []
    for path in sorted(Path(settle).glob("second/*/told/fits_*.csv")):
        by = {}
        for r in csv.DictReader(path.open()):
            by.setdefault(r["session"], []).append([float(r["bits" + k]) for k in "GTDR"])
        out += [np.array(v) for v in by.values()]
    return out


def stood(before, floors=0):
    """What the lock had against him when each hand began. The rows hold the sums without a floor at 0 (`bits` of fill.rs), the lock's never fall below it; `floors` go from each hand's step as in `shut`."""
    return np.concatenate([np.zeros((1, 4)), floored(np.diff(before, axis=0), np.zeros(4) + floors)])


def floors_of(at):
    own = {k: load(at / "own", k) for k in "GTDR"}
    return [np.mean([(e.kind[-1, :, i, 1] + e.kind[-1, :, i, 4]).mean() / e.n for e in own[k]]) for i, k in enumerate("GTDR")]


def last(shut_, *words):
    at = Path(shut_)
    floors = floors_of(at)
    rules = [(w, (w.split(":")[0], float(w.split(":")[1]), floors)) for w in words]
    for name, all_ in (("the check people", load(at / "check", "folk")), ("gut", load(at / "gut", "gut"))):
        s1, s2 = (np.array([100 * shut(e, ("rate", r)).mean() for e in all_]) for r in (0.1, 0.2))
        print(f"{name}, {len(all_)} evenings: shut by 10 + 0.2 {mean(s2)}%, by 10 + 0.1 {mean(s1)}%")
        for word, rule in rules:
            s = np.array([100 * shut(e, rule).mean() for e in all_])
            half = (s1 - s) - 0.5 * (s1 - s2)
            print(f"    {word}: shut {mean(s)}%, gives back {(s1 - s).mean() / (s1 - s2).mean():.0%}, {half.mean() / (half.std(ddof=1) / len(s) ** 0.5 or 1):+.1f} errors over a half")


def remedy(shut_, prices, settle):
    at = Path(shut_)
    folk, weak = load(at / "braver", "folk"), {k: load(at / "braver", k) for k in WEAK}
    floors = floors_of(at)
    print("floors, bits a hand of each kind's own people:", " ".join(f"{k} {f:+.3f}" for k, f in zip("GTDR", floors)))
    him = costume(settle)
    h = np.arange(len(him[0]))
    plain = [stood(x) for x in him]
    door = lambda rate: np.mean([(x.min(axis=1) <= 10 + rate * h).mean() for x in plain])
    target = door(0.1)
    sums = [stood(x, np.array(floors)) for x in him]
    let = lambda rate: np.mean([(x.min(axis=1) <= 10 + rate * h).mean() for x in sums])
    rates = np.arange(-0.1, 0.4, 0.001)
    b = max((r for r in rates if let(r) <= target), default=rates[0])
    print(f"the costume, {len(him)} evenings: under today's line in {door(0.2):.1%} of his hands, under 10 + 0.1 in {target:.1%}; with the floors under 10 + {b:.3f} in {let(b):.1%}")
    share = lambda all_, rule: np.array([100 * shut(e, rule).mean() for e in all_])
    today = share(folk, ("rate", 0.2)).mean()
    like = lambda how, grid: min(grid, key=lambda x: abs(share(folk, (how, x)).mean() - today))
    a, c = like("five", np.arange(-0.03, 0.2, 0.005)), like("spread", np.arange(0, 6, 0.1))
    rules = [("10 + 0.2", ("rate", 0.2)), ("10 + 0.15", ("rate", 0.15)), ("10 + 0.1", ("rate", 0.1)), (f"B, floors, 10 + {b:.3f} (equal terms)", ("floor", b, floors)),
             (f"A, five kinds, 10 + {a:.3f} (as open to the folk as today)", ("five", a)), ("A, five kinds, 10 + 0.1", ("five", 0.1)), (f"C, 10 + {c:.1f} spreads (as open to the folk as today)", ("spread", c))]
    s1, s2 = share(folk, ("rate", 0.1)), share(folk, ("rate", 0.2))
    for name, rule in rules:
        s = share(folk, rule)
        back, over = (s1 - s).mean() / (s1 - s2).mean(), (s1 - s) - 0.25 * (s1 - s2)
        print(f"{name}: the folk shut {mean(s)}%, gives back {back:.0%} ({over.mean() / (over.std(ddof=1) / len(s) ** 0.5 or 1):+.1f} errors over a quarter), costs by the door alone {mean([cost(e, prices, rule, 0) for e in folk])}, by both {mean([cost(e, prices, rule, 1) for e in folk])} bb/100; "
              + ", ".join(f"{k} {mean(share(x, rule))}% ({np.mean([cost(e, prices, rule, 0) for e in x]):+.2f}, {np.mean([cost(e, prices, rule, 1) for e in x]):+.2f})" for k, x in weak.items()))


def equal(shut_, prices, reads, settle):
    """A and C on equal terms: the line under which the costume is in as many of his hands as under 10 + 0.1, on the same evenings, and what that line does at the folk and the weak kinds."""
    at, him = Path(shut_), {}
    for path in sorted(Path(reads).glob("second/*/told/reads.csv")):
        for x in path.read_text().split():
            x = x.split(",")
            him.setdefault(int(x[0]), []).append([float(v) for v in x[2:]] if len(x) > 3 else [0.0] * 25)
    him = {s: np.array(x).reshape(len(x), 5, 5) for s, x in him.items()}
    old, off = {}, 0.0
    for path in sorted(Path(settle).glob("second/*/told/fits_*.csv")):
        for r in csv.DictReader(path.open()):
            old.setdefault(int(r["session"]), []).append([float(r["bits" + k]) for k in "GTDR"])
    before = lambda x: np.concatenate([np.zeros_like(x[:1]), x[:-1]])
    for s, x in him.items():
        off = max(off, np.abs(before(x[..., 4])[:, :4] - stood(np.array(old[s]))).max())
    print(f"{len(him)} evenings of the costume with the silent reader; his sums are {off:.3f} bits at most from those of the old rows")
    if off > 0.01:
        sys.exit("other evenings than the old ones: nothing is read")
    h = np.arange(300)
    # Under the line, hands of him, by evenings.
    four = lambda rate: np.array([(before(x[..., 4])[:, :4].min(axis=1) <= 10 + rate * h).mean() for x in him.values()])
    five = lambda rate: np.array([(before(x[..., 4]).min(axis=1) <= 10 + rate * h).mean() for x in him.values()])
    spread = lambda z: np.array([(before((x[..., 4] - z * np.sqrt(x[..., 1] + x[..., 3]))[:, :4].min(axis=1)) <= 10).mean() for x in him.values()])
    target = four(0.1).mean()
    print(f"he is under 10 + 0.2 in {four(0.2).mean():.1%} of his hands, under 10 + 0.15 in {four(0.15).mean():.1%}, under 10 + 0.1 in {target:.1%}; with five kinds under 10 + 0.1 in {five(0.1).mean():.1%}; spread of D at the end {np.mean([np.sqrt(x[-1, 2, 1] + x[-1, 2, 3]) for x in him.values()]):.1f} bits, his sum there {np.mean([x[-1, 2, 4] for x in him.values()]):.1f}")
    most = lambda f, grid: max((x for x in grid if f(x).mean() <= target), default=grid[0])
    a, z = most(five, np.arange(-0.05, 0.3, 0.001)), most(spread, np.arange(0, 8, 0.02))
    folk, weak = load(at / "braver", "folk"), {k: load(at / "braver", k) for k in WEAK}
    share = lambda all_, rule: np.array([100 * shut(e, rule).mean() for e in all_])
    s1, s2 = share(folk, ("rate", 0.1)), share(folk, ("rate", 0.2))
    for name, rule, his in ((f"A, five kinds, 10 + {a:.3f}", ("five", a), five(a)), (f"C, 10 + {z:.2f} spreads", ("spread", z), spread(z))):
        s = share(folk, rule)
        half, quarter = (s1 - s).mean() / (s1 - s2).mean(), (s1 - s) - 0.25 * (s1 - s2)
        print(f"{name}: he is under it in {his.mean():.1%}; the folk shut {mean(s)}%, gives back {half:.0%} ({quarter.mean() / (quarter.std(ddof=1) / len(s) ** 0.5 or 1):+.1f} errors over a quarter), costs by the door alone {mean([cost(e, prices, rule, 0) for e in folk])}, by both {mean([cost(e, prices, rule, 1) for e in folk])} bb/100; "
              + ", ".join(f"{k} {mean(share(x, rule))}% (10 + 0.1: {share(x, ('rate', 0.1)).mean():.2f}; costs {np.mean([cost(e, prices, rule, 0) for e in x]):+.2f})" for k, x in weak.items()))


if __name__ == "__main__":
    {"same": same, "who": who, "remedy": remedy, "equal": equal, "last": last}[sys.argv[1]](*sys.argv[2:])
