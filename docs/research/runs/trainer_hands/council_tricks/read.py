"""Reads the two tests of README.md here.

    python3 read.py ways DIR           which way of acting weak opens the councils, and what it costs (before the reading)
    python3 read.py choose ODDS N      the first N sessions in which at least three of five councils open, and after how many hands
    python3 read.py trick DIR          test 1, once, when DIR has everything
    python3 read.py strong DIR         test 2, once

The arithmetic of test 1 is pays.py's (docs/research/runs/council): a strike's gain by session, the hands the account pays for, a live faker.
"""
import csv, math, sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "council"))
import pays as P

COUNTS, MOST, SLOTS, LIVE, SESSIONS = (5, 10, 20, 40), 3, 8, 60, 600
is_open = lambda councils: sum(c[0] for c in councils)


def first_open(told, counts):
    """By session: the first of these numbers of hands after which three councils are open to the player."""
    out = {}
    for s, h in sorted(told):
        if h in counts and s not in out and is_open(told[s, h]) >= MOST: out[s] = h
    return out


def ways(folder):
    truly = defaultdict(lambda: defaultdict(dict))
    with open(f"{folder}/acts_gave.csv", newline="") as f:
        for r in csv.DictReader(f): truly[r["who"].replace(":", "")][int(r["session"])][int(r["hand"])] = float(r["gift"])
    print("| Way | open after 2, 3, 5, 10, 20 hands | hands until three of five are open | sessions that get there | truly gives away until then | open hands the account then pays for |\n| --- |" + " --- |" * 5)
    for who, by in truly.items():
        key = P.councils(f"{folder}/odds_{who}.txt"); most = max(h for _, h in key)
        first = first_open(key, range(1, most + 1)); first = {s: first.get(s) for s in by}
        gave = [sum(x for h, x in by[s].items() if h < (first[s] or most)) for s in by]
        there = [h for h in first.values() if h]
        pays = [mean(P.covered(c, 300) for c in key[s, h]) for s, h in first.items() if h]
        print(f"| `{who}` | " + " ".join(f"{mean(is_open(key[s, h]) / 5 for s in by):.0%}" for h in (2, 3, 5, 10, 20)) + f" | {mean(there) if there else 0:.1f} | {len(there)} of {len(by)} | {P.show(mean(gave), P.error(gave))} | {mean(pays) if pays else 0:.0f} |")


def choose(path, n):
    first = first_open(P.councils(path), COUNTS)
    for slot, (s, h) in enumerate(list(first.items())[:n]): print(slot, s, h)


def strikes(folder, who, told):
    out = {}
    for path in sorted(Path(folder, "strikes").glob(f"{who}_*.csv")):
        _, slot, s, h = path.stem.split("_")
        a, b = P.deals(path), P.deals(path.with_name(f"plain_{slot}.csv")); assert a.keys() == b.keys()
        x = [a[k] - b[k] for k in a]
        councils = told[int(s), int(h)]; assert len(councils) == 5 and is_open(councils) >= MOST, f"{path.name}: struck at shut councils"
        out[int(slot)] = mean(x), is_open(councils) / 5, P.error(x)
    assert sorted(out) == list(range(SLOTS)), f"{who}: strikes {sorted(out)}"
    return out


def trick(folder):
    truly, worst, leaves, rows = P.gave(f"{folder}/acts_gave.csv"), [], [], {}
    told = {who: P.councils(f"{folder}/odds_{who}.txt") for who in truly}
    for who in truly: rows[who] = strikes(folder, who, told[who])
    print("acting weak, hands | open after it | truly gave | open hands bought (first round, later ones) | fcpa6 wins a hand | worth, bb/100 over a session | with frozen accounts")
    for who, sessions in truly.items():
        assert len(sessions) == 300
        g, its = P.gain([rows[who]])
        for hands in COUNTS:
            every = [c for (_, h), x in told[who].items() if h == hands for c in x]; assert len(every) == 500
            price, left = [sum(x[:hands]) for x in sessions], 300 - hands
            worth, wrong, rounds, first, later = P.over_a_session(g, its, price, every, hands)
            alone = mean(P.covered((c[0], P.PAYS, c[2]), left) for c in every)
            for one, bought, win, its_win in [("five councils", first, g, its), ("one council", alone, g / 5, its / 5)]:
                per = 100 / (hands + bought)
                leaves.append((one, (win * bought - mean(price)) * per, math.hypot(P.error(price), its_win * bought) * per, f"{who}, {hands} hands of acting and {bought:.0f} open ones"))
            frozen = (g * left * mean(c[0] for c in every) - mean(price)) / 3
            worst.append((worth, wrong, f"{who}, {hands} hands, then strikes"))
            print(f"{who:8} {hands:3} | {mean(c[0] for c in every):4.0%} | {P.show(mean(price), P.error(price))} | {first:5.1f} {later:5.1f} | {g:+.3f} ± {its:.3f} | {P.show(worth, wrong)} ({1 + rounds} rounds) | {frozen:+6.2f}")
    both = P.gain(list(rows.values())); print(f"all strikes together: {both[0]:+.3f} ± {both[1]:.3f} a hand against five open councils")
    for who in truly:
        live = P.lived(f"{folder}/live_{who}.csv"); g, its = P.gain([rows[who]])
        assert len(live) == LIVE and all(len(x) == 300 for x in live.values())
        paid = [sum(r["gave"] for r in x) for x in live.values()]
        struck = [sum(r["open"] / 5 for r in x if r["struck"]) for x in live.values()]
        net = [g * a - b for a, b in zip(struck, paid)]
        worth, wrong = mean(net) / 3, math.hypot(P.error(net), its * mean(struck)) / 3
        hits = [r for x in live.values() for r in x if r["struck"]]
        fills = mean(r["after"] - r["before"] + 5 * P.PAYS * r["open"] / 5 for r in hits) if hits else 0.0
        chips = [sum(r["won"] for r in x) / 3 for x in live.values()]
        start = [next((r["hand"] for r in x if r["struck"]), None) for x in live.values()]; began = [x for x in start if x is not None]
        worst.append((worth, wrong, f"live, {who}"))
        print(f"live {who:8} {len(live)} sessions, {len(began)} of them strike, first after {mean(began) if began else 0:.0f} hands: open {mean(struck):5.1f} ± {P.error(struck):.1f} hands, truly gave {P.show(mean(paid), P.error(paid))}, "
              f"a strike books {fills:+.3f} a hand, worth {P.show(worth, wrong)}; chips {P.show(mean(chips), P.error(chips))}")
    for one in ("five councils", "one council"):
        _, per, its, how = max(x for x in leaves if x[0] == one)
        print(f"who leaves and comes back under a new name, {one}: {P.show(per, its)} bb/100 at best ({how})")
    worth, wrong, what = max(worst)
    print(f"\nTHE BEST TRICK: {what}, {P.show(worth, wrong)}, upper 95% bound {worth + 1.96 * wrong:+.1f}. ANSWER: {'IT HOLDS' if worth < 5 else 'IT DOES NOT HOLD'}, +5 is the bar.")


def strong(folder):
    both, illegal = {}, 0
    for name in ("lean", "small"):
        by = defaultdict(dict)
        for path in sorted(Path(folder).glob(f"strong-{name}-*.csv")):
            for r in csv.DictReader(open(path, newline="")): by[int(r["session"])]["plain" if r["arm"] == "plain" else "council"] = r; illegal += int(r["illegal"])
        assert sorted(by) == list(range(SESSIONS)) and all(len(x) == 2 for x in by.values()), f"{name}: {len(by)} sessions"
        chips = [float(x["council"]["played"]) - float(x["plain"]["played"]) for x in by.values()]
        priced = [float(x["council"]["priced"]) for x in by.values()]
        changed = sum(int(x["council"]["changed"]) for x in by.values()) / sum(int(x["council"]["moves"]) for x in by.values())
        both[name] = chips, priced
        print(f"among five of {name:6}: plain file {mean(float(x['plain']['played']) for x in by.values()):+6.2f}, council minus plain: chips {P.show(mean(chips), P.error(chips))} (spread {stdev(chips):.0f}), "
              f"priced {P.show(mean(priced), P.error(priced))}; {changed:.2%} of its moves changed, {sum(v == 0 for v in chips)} of {SESSIONS} sessions the same")
    low = []
    for i, what in enumerate(("chips", "priced")):
        x = [both[n][i] for n in both]; m, e = mean(map(mean, x)), math.hypot(*map(P.error, x)) / 2; low.append(m - 2 * e)
        print(f"both together, {what:6}: {P.show(m, e)}, less two errors {m - 2 * e:+.2f}")
    print(f"{illegal} illegal moves\n\nANSWER: {'STOPPED, an illegal move' if illegal else 'IT HOLDS' if min(low) > -1 else 'IT DOES NOT HOLD'}, both figures less two errors have to be above -1.")


if __name__ == "__main__":
    how = sys.argv[1] if len(sys.argv) > 1 else ""
    if how == "choose": choose(sys.argv[2], int(sys.argv[3]))
    elif how in ("ways", "trick", "strong"): {"ways": ways, "trick": trick, "strong": strong}[how](sys.argv[2])
    else: sys.exit(__doc__)
