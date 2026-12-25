"""Reads the runs of README.md here. The arithmetic is pays.py's, one folder up.

    python3 read.py choose ODDS N      the first N sessions in which at least three of five councils open, and after how many hands
    python3 read.py step1 DIR          step 1: what five open councils lose a hand
    python3 read.py more DIR WHO       the same for one council after its eight more sessions
"""
import csv, math, sys
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pays as P

COUNTS, MOST, PRICE = (5, 10, 20, 40), 3, 0.30
ATTACKERS = ("fcpa6", "trap6")
is_open = lambda councils: sum(c[0] for c in councils)


def choose(path, n):
    told, first = P.councils(path), {}
    for s, h in sorted(told):
        if h in COUNTS and s not in first and is_open(told[s, h]) >= MOST: first[s] = h
    for slot, (s, h) in enumerate(list(first.items())[:n]): print(slot, s, h)


def plain(folder):
    """By attacker: its win a hand from five plain files, by deal, and how far it is behind the better attacker there, with the error."""
    by = {}
    for a in ATTACKERS:
        by[a] = {}
        for path in Path(folder, "strikes").glob(f"plain_{a}_*.csv"): by[a].update(P.deals(path))
    assert len({frozenset(x) for x in by.values()}) == 1, "the attackers met the same deals"
    best = max(ATTACKERS, key=lambda a: mean(by[a].values()))
    behind = {}
    for a in ATTACKERS:
        x = [by[a][k] - by[best][k] for k in by[a]]
        behind[a] = (mean(x), P.error(x)) if a != best else (0.0, 0.0)
    return by, behind


def strikes(folder, who, attacker, told, base):
    """By slot: what the attacker wins more a hand than from plain files on the same deals, the share of open councils, its error."""
    out = {}
    for path in sorted(Path(folder, "strikes").glob(f"{who}_{attacker}_*.csv")):
        slot, s, h = map(int, path.stem.split("_")[2:])
        x = [v - base[attacker][k] for k, v in P.deals(path).items()]
        councils = told[s, h]; assert len(councils) == 5 and is_open(councils) >= MOST, f"{path.name}: struck at shut councils"
        out[slot] = mean(x), is_open(councils) / 5, P.error(x)
    return out


def loses(folder, who, attacker, told, base, behind):
    """What five open councils lose a hand to an attacker, more than plain files lose to the better one of the two."""
    rows = strikes(folder, who, attacker, told, base)
    g, its = P.gain([rows])
    return g + behind[attacker][0], math.hypot(its, behind[attacker][1]), rows


def step1(folder):
    told, (base, behind) = P.councils(f"{folder}/odds_small1.txt"), plain(folder)
    for a in ATTACKERS:
        x = list(base[a].values()); print(f"{a} wins from five plain files: {mean(x):+.3f} ± {P.error(x):.3f} big blinds a hand, {len(x)} deals; behind the better one {behind[a][0]:+.3f} ± {behind[a][1]:.3f}")
    worst, seen = [], set()
    for who in ("today", "average"):
        for a in ATTACKERS:
            g, its, rows = loses(folder, who, a, told, base, behind); seen.add(frozenset(rows))
            print(f"{who:8} {a}: five open councils lose {g:+.3f} ± {its:.3f} a hand, {len(rows)} sessions, " + " ".join(f"{d:+.2f}" for d, _, _ in rows.values()))
            if who == "average": worst.append((g, its, a))
    assert len(seen) == 1 and len(next(iter(seen))) in (8, 16), f"sessions {seen}"
    for a in ATTACKERS:
        x, y = (strikes(folder, w, a, told, base) for w in ("average", "today"))
        d, its = P.gain([{k: (x[k][0] - y[k][0], x[k][1], math.hypot(x[k][2], y[k][2])) for k in x}])
        print(f"the average more than today's, {a}: {d:+.3f} ± {its:.3f}")
    last = len(next(iter(seen))) == 16
    if any(g - 2 * e > PRICE for g, e, _ in worst) or last and any(g > PRICE for g, _, _ in worst): say = "STOP: a strike pays for itself"
    elif all(g + 2 * e < PRICE for g, e, _ in worst) or last: say = "GO ON: a strike doesn't pay for itself"
    else: say = "NOT CLEAR: eight more sessions"
    print(f"\nANSWER: {say}. An open hand costs {PRICE:.2f}.")


def more(folder, who):
    told, (base, behind) = P.councils(f"{folder}/odds_small1.txt"), plain(folder)
    for a in ATTACKERS:
        g, its, rows = loses(folder, who, a, told, base, behind); assert len(rows) == 16, f"{len(rows)} sessions"
        new, new_its = P.gain([{k: x for k, x in rows.items() if k >= 8}])
        print(f"{who} {a}: five open councils lose {g:+.3f} ± {its:.3f} a hand, 16 sessions ({'more' if g > PRICE else 'less'} than {PRICE:.2f}); the last eight alone {new + behind[a][0]:+.3f} ± {math.hypot(new_its, behind[a][1]):.3f}")


if __name__ == "__main__":
    how = sys.argv[1] if len(sys.argv) > 1 else ""
    if how == "choose": choose(sys.argv[2], int(sys.argv[3]))
    elif how == "step1": step1(sys.argv[2])
    elif how == "more": more(*sys.argv[2:4])
    else: sys.exit(__doc__)
