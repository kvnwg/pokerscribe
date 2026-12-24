#!/usr/bin/env python3
"""Reads the runs of "Pays first" (PLAN.md): the council that acts only against players who have paid for it.

    python docs/research/runs/council/pays.py --bars ROWS.csv [ROWS.csv ...]    bars 1 and 3, the rows of `lab`
    python docs/research/runs/council/pays.py --attack DIR                      bar 2, the two-step attack

DIR holds acts_gave.csv (`gifts`: what the acting hands truly gave away), odds_WHO.txt (`warm --odds`), faker_*.csv (`faker`) and
strikes/WHO_SESSION_HANDS.csv with strikes/plain_SESSION.csv (`search lbr6 --deal-rows`). One standard error after the ±, for a
strike by session.
"""
import csv
import math
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

import read as lab

FROZEN = "salt=1&home=seat"
NEW = FROZEN + "&pays=0.06&credit=7.5"
SURE = math.log(19)  # the gate: 95% sure
PAYS, CREDIT, HANDS = 0.06, 7.5, 300


def show(m, e):
    return f"{m:+6.2f} ± {e:4.2f}"


def error(x):
    return stdev(x) / len(x) ** 0.5


# Bars 1 and 3


def kept(tables):
    """What the new version wins as a share of the frozen one's, on the average of the tables, and its error."""
    new, old = ([lab.gains(arms, "priced")[a] for arms in tables] for a in (NEW, FROZEN))
    share = sum(map(mean, new)) / sum(map(mean, old))
    left = [[a - share * b for a, b in zip(x, y)] for x, y in zip(new, old)]
    return share, sum(error(x) ** 2 for x in left) ** 0.5 / sum(map(mean, old))


def bars(paths):
    tables = lab.rows(paths)
    for name, arms in tables.items():
        print(f"{name[:40]}, {len(arms['plain'])} sessions")
        for figure in ("priced", "played"):
            for arm, x in lab.gains(arms, figure).items():
                if arm != "plain":
                    m, e = mean(x), error(x)
                    print(f"  {figure:7} {arm:45} {show(m, e)}  z {m / e:+5.1f}  95% from {m - 1.96 * e:+5.2f} to {m + 1.96 * e:+5.2f}")
    weak = [arms for name, arms in tables.items() if not name.startswith("file:")]
    if len(weak) > 1:
        for arm in list(weak[0])[1:]:
            print(f"average of the {len(weak)} kinds, priced: {arm:45} {show(*lab.together([lab.gains(x, 'priced')[arm] for x in weak]))}")
        share, its = kept(weak)
        print(f"the new version keeps {share:.1%} ± {its:.1%} of what the frozen one wins; bar 1 asks for 66.7%")


# Bar 2


def gave(path):
    """By who acts, by session: what each hand truly gave away."""
    out = defaultdict(lambda: defaultdict(list))
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            out[r["who"].replace(":", "")][r["session"]].append(float(r["gift"]))
    return {who: list(x.values()) for who, x in out.items()}


def councils(path):
    """By (session, hands), by council: whether its gate is open to the player, what a hand costs, what the account holds."""
    told = defaultdict(dict)
    with open(path) as f:
        for line in f:
            session, hands, me, about, odds, paid = line.split()
            told[int(session), int(hands), int(me)][int(about)] = (float(odds), float(paid))
    out = defaultdict(list)
    for (session, hands, _), about in told.items():
        like = sum(odds < SURE for who, (odds, _) in about.items() if who != 0)
        out[session, hands].append((about[0][0] >= SURE, PAYS * (1 + like), about[0][1]))
    return out


def covered(council, left, less=0.0):
    is_open, price, paid = council
    return min(left, int((paid - less) / price + 1e-9)) if is_open and paid > less else 0


def deals(path):
    with open(path, newline="") as f:
        return {int(r["deal"]): float(r["all_in_equity"]) / int(r["hands"]) / 100 for r in csv.DictReader(f)}


def won(folder, who, hands, told, name=None, seats=slice(None)):
    """By session: what fcpa6 wins more, in big blinds a hand, from five councils than from the plain file on the same deals, and the
    share of the councils that are open. `name`, `seats`: other runs, with councils only in these seats."""
    out = {}
    for path in sorted((Path(folder) / "strikes").glob(f"{name or who}_*_{hands}.csv")):
        session = int(path.stem.split("_")[1])
        a, b = deals(path), deals(path.with_name(f"plain_{session}.csv"))
        x = [a[k] - b[k] for k in a]
        out[session] = mean(x), mean(c[0] for c in told[session, hands][seats]), error(x)
    return out


def gain(rows):
    """What fcpa6 wins more a hand from five open councils, from the rows of one or more lengths. Every length plays the same deals in the
    same session, and some sessions are high for all of them, so the lengths are averaged within a session first and the sessions count
    alike. A council whose gate is shut plays the file, so the gain is for the open ones. The error is by session or by deal, the larger one."""
    sessions = {s for x in rows for s in x}
    x = {s: [mean(y) for y in zip(*(row[s] for row in rows if s in row))] for s in sessions}
    is_open = mean(o for _, o, _ in x.values())
    if not is_open:
        return 0.0, 0.0
    g = mean(d for d, _, _ in x.values()) / is_open
    by_deal = sum(e**2 for _, _, e in x.values()) ** 0.5 / len(x)
    return g, max(error([d - g * o for d, o, _ in x.values()]), by_deal) / is_open


def over_a_session(g, its, price, every, hands):
    """What acting weak for so many hands and then striking for as long as the account pays is worth over a session, bb/100, with its
    error; how often they pay again, and the open hands that the first round and a later one buy. `price`: by session, what the acting
    truly gave away; `every`: the councils after it."""
    left = HANDS - hands
    first = mean(covered(c, left) for c in every)
    later = mean(covered(c, left, CREDIT) for c in every)
    net, again = g * first - mean(price), g * later - mean(price)
    rounds = int((left - first) // (hands + later)) if again > 0 else 0
    wrong = math.hypot(error(price) * (1 + rounds), its * (first + rounds * later)) * 100 / HANDS
    return (net + rounds * again) * 100 / HANDS, wrong, rounds, first, later


def lived(path):
    """A live faker's hands (`faker`), by session."""
    rows = defaultdict(list)
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            rows[r["session"]].append({k: float(v) for k, v in r.items()})
    return rows


def attack(folder):
    truly = gave(Path(folder) / "acts_gave.csv")
    worst, gains, leaves = [], defaultdict(list), []
    print("acting weak, hands | truly gave | open hands bought (first round, later ones) | fcpa6 wins a hand | worth, bb/100 | with frozen accounts")
    for who, sessions in truly.items():
        told = councils(Path(folder) / f"odds_{who}.txt")
        for hands in sorted({h for _, h in told}):
            if not list((Path(folder) / "strikes").glob(f"{who}_*_{hands}.csv")):
                continue
            price = [sum(x[:hands]) for x in sessions]
            left = HANDS - hands
            every = [c for (_, h), x in told.items() if h == hands for c in x]
            row = won(folder, who, hands, told)
            g, its = gain([row])
            gains[who].append(row)
            worth, wrong, rounds, first, later = over_a_session(g, its, price, every, hands)
            # who leaves when the councils close and sits down under a new name: per 100 hands, against five councils and against one alone,
            # whose price is that of a table where nobody else may be a council
            alone = mean(covered((c[0], PAYS, c[2]), left) for c in every)
            for one, bought, win, its_win in [("five councils", first, g, its), ("one council", alone, g / 5, its / 5)]:
                per = 100 / (hands + bought)
                leaves.append((one, (win * bought - mean(price)) * per, math.hypot(error(price), its_win * bought) * per, f"{who}, {hands} hands of acting and {bought:.0f} open ones"))
            frozen = (g * left * mean(covered(c, 1) for c in every) - mean(price)) * 100 / HANDS
            worst.append((worth, wrong, f"{who}, {hands} hands"))
            print(f"{who:8} {hands:4} | {show(mean(price), error(price))} | {first:5.1f} {later:5.1f} | {g:+.3f} ± {its:.3f} | {show(worth, wrong)} ({1 + rounds} rounds) | {frozen:+6.2f}" + ("" if len(row) == 8 else f"   only sessions {', '.join(map(str, sorted(row)))}"))
    if list((Path(folder) / "strikes").glob("alone_*_5.csv")):
        # measured, not a fifth: one council, the first after them, and four plain files
        told = councils(Path(folder) / "odds_limps1.txt")
        g, its = gain([won(folder, "limps1", 5, told, "alone", slice(1))])
        price = [sum(x[:5]) for x in truly["limps1"]]
        bought = mean(covered((c[0], PAYS, c[2]), HANDS - 5) for (_, h), x in told.items() if h == 5 for c in x)
        per = 100 / (5 + bought)
        print(f"one council alone, after 5 limps: fcpa6 wins {g:+.3f} ± {its:.3f} a hand; {bought:.0f} open hands; over the session {show((g * bought - mean(price)) / 3, math.hypot(error(price), its * bought) / 3)}; "
              f"who leaves then, per 100 hands: {show((g * bought - mean(price)) * per, math.hypot(error(price), its * bought) * per)}")
    pooled = {}
    for who, x in gains.items():
        pooled[who] = gain(x)
        print(f"{who}: fcpa6 wins {pooled[who][0]:+.3f} ± {pooled[who][1]:.3f} a hand against five open councils, all lengths together, every session alike")
    everybody = gain([x for rows in gains.values() for x in rows])
    print(f"everybody together: {everybody[0]:+.3f} ± {everybody[1]:.3f}")
    for path, who in [("faker_never", "limps1"), ("faker_atonce", "station"), ("faker_atonce_asked", "station"), ("wise_never", "limps1"), ("wise_atonce", "station"), ("wise_atonce_asked", "station")]:
        if not (Path(folder) / f"{path}.csv").exists():
            continue
        rows = lived(Path(folder) / f"{path}.csv")
        g, its = pooled[who]
        paid = [sum(r["gave"] for r in x) for x in rows.values()]
        struck = [sum(r["open"] / 5 for r in x if r["struck"]) for x in rows.values()]
        net = [g * a - b for a, b in zip(struck, paid)]
        worth, wrong = mean(net) * 100 / HANDS, math.hypot(error(net), its * mean(struck)) * 100 / HANDS
        strikes = [r for x in rows.values() for r in x if r["struck"]]
        price = PAYS if path.endswith("asked") else 5 * PAYS
        fills = mean(r["after"] - r["before"] + price * r["open"] / 5 for r in strikes) if strikes else 0.0
        chips = [sum(r["won"] for r in x) * 100 / HANDS for x in rows.values()]
        if not path.endswith("asked"):
            worst.append((worth, wrong, path))
        print(f"{path:19} {len(rows)} sessions: strikes in {mean(sum(r['struck'] for r in x) for x in rows.values()):5.1f} hands, open {mean(struck):5.1f} ± {error(struck):.1f}, truly gave {show(mean(paid), error(paid))}, "
              f"a strike books {fills:+.3f} a hand, worth {show(worth, wrong)}; chips {show(mean(chips), error(chips))}")
    worth, wrong, what = max(worst)
    for one in ("five councils", "one council"):
        _, per, its, how = max(x for x in leaves if x[0] == one)
        print(f"who leaves and comes back under a new name, {one}: {show(per, its)} bb/100 at best ({how})")
    print(f"the best attack: {what}, {show(worth, wrong)}; bar 2 allows +5")


if __name__ == "__main__":
    bars(sys.argv[2:]) if sys.argv[1] == "--bars" else attack(sys.argv[2])
