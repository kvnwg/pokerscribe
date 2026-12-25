"""Reads the runs of README.md here. The arithmetic is pays.py's, one folder up.

    python3 read.py choose ODDS N      the first N sessions in which at least three of five councils open, and after how many hands
    python3 read.py step1 DIR          step 1: what five open councils lose a hand
    python3 read.py more DIR WHO       the same for one council, also after its eight more sessions
    python3 read.py open10 ODDS        the first eight sessions in which at least three of five councils are open after ten hands
    python3 read.py caller DIR WHO PRICE     who pays by calling everything, by their chips among five councils
    python3 read.py softer DIR         what five open councils of the softer versions lose, and how much less than the plain average
    python3 read.py second DIR         the second round: what five open councils of each lose, and its safe price
    python3 read.py agreed DIR         V1b, extra bluffs only if every kind agrees (../planner/), beside V1 on the same eight sessions
    python3 read.py versions DIR       the versions of soft.sh with their words and prices, by the rule of README.md
    python3 read.py paper DIR          the best trick of each version, on paper
    python3 read.py weak DIR           what each version wins at the weak tables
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


def strikes(folder, who, attacker, told, base, most=16):
    """By slot: what the attacker wins more a hand than from plain files on the same deals, the share of open councils, its error."""
    out = {}
    for path in sorted(Path(folder, "strikes").glob(f"{who}_{attacker}_*.csv")):
        slot, s, h = map(int, path.stem.split("_")[2:])
        if slot >= most: continue
        x = [v - base[attacker][k] for k, v in P.deals(path).items()]
        councils = told[s, h]; assert len(councils) == 5 and is_open(councils) >= MOST, f"{path.name}: struck at shut councils"
        out[slot] = mean(x), is_open(councils) / 5, P.error(x)
    return out


def loses(folder, who, attacker, told, base, behind, most=16):
    """What five open councils lose a hand to an attacker, more than plain files lose to the better one of the two."""
    rows = strikes(folder, who, attacker, told, base, most)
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
    told, (base, behind), say = P.councils(f"{folder}/odds_small1.txt"), plain(folder), []
    for a in ATTACKERS:
        g, its, rows = loses(folder, who, a, told, base, behind); n = len(rows); assert n in (8, 16), f"{n} sessions"
        say.append("YES" if g - 2 * its > PRICE or n == 16 and g > PRICE else "NO" if g + 2 * its < PRICE or n == 16 else "NOT CLEAR, eight more sessions")
        text = f"{who} {a}: five open councils lose {g:+.3f} ± {its:.3f} a hand, {n} sessions ({'more' if g > PRICE else 'less'} than {PRICE:.2f})"
        if n == 16:
            new, new_its = P.gain([{k: x for k, x in rows.items() if k >= 8}])
            text += f"; the last eight alone {new + behind[a][0]:+.3f} ± {math.hypot(new_its, behind[a][1]):.3f}"
        print(text)
    print("does a strike pay for itself? " + ", ".join(f"{a} {x}" for a, x in zip(ATTACKERS, say)))


def open10(path):
    told = P.councils(path)
    for slot, s in enumerate([s for (s, h) in sorted(told) if h == 10 and is_open(told[s, h]) >= MOST and s < 16][:8]): print(slot, s, 10)


WORDS = "salt=1&home=seat&pays={}&credit=7.5"


SOFTER = {"average": "", "margin": "&margin=2", "nobluff": "&bluffs=off", "nobluffold": "&bluffs=off&folds=off"}
NAMES = {"average": "the average", "margin": "two errors off", "nobluff": "no extra bluffs", "nobluffold": "no extra bluffs, no extra folds"}


# The second round of README.md. `nobluff` has eight more sessions there; the first round's prices stay those of its first eight.
SECOND = {"nobluff": "no extra bluffs, 16 sessions", "nocall": "no extra bluffs, no extra calls", "thin": "no thin bets either", "both": "no extra bluffs, thin bets or calls"}


def lost(folder, whom=("today", *SOFTER), most=8):
    """By council that has its strikes: the larger loss a hand of five open ones, to either attacker, with its error."""
    told, (base, behind) = P.councils(f"{folder}/odds_small1.txt"), plain(folder); out = {}
    for who in whom:
        if not list(Path(folder, "strikes").glob(f"{who}_*.csv")): continue
        both = [loses(folder, who, a, told, base, behind, 16 if who == "today" else most) for a in ATTACKERS]
        assert all(len(x[2]) in (8, 16) for x in both) and both[0][2].keys() == both[1][2].keys(), f"{who}: strikes are missing"
        out[who] = max((x[:2] for x in both), key=lambda x: x[0] + 2 * x[1])
    return out


def safe_price(x, its):
    return math.ceil((x + 2 * its) / 5 * 100) / 100


def second(folder):
    told, (base, behind) = P.councils(f"{folder}/odds_small1.txt"), plain(folder)
    for who, (x, its) in lost(folder, SECOND, 16).items():
        both = [loses(folder, who, a, told, base, behind) for a in ATTACKERS]
        print(f"{SECOND[who]}: " + ", ".join(f"{a} {g:+.3f} ± {e:.3f}" for a, (g, e, _) in zip(ATTACKERS, both)) + f", {len(both[0][2])} sessions; safe price {safe_price(x, its)}")


def agreed(folder):
    told, (base, behind) = P.councils(f"{folder}/odds_small1.txt"), plain(folder)
    for who, name in (("nobluff", "V1, no extra bluffs"), ("v1b", "V1b, only agreed ones")):
        both = [loses(folder, who, a, told, base, behind, 8) for a in ATTACKERS]
        assert all(len(x[2]) == 8 for x in both), f"{who}: strikes are missing"
        x, its = max((x[:2] for x in both), key=lambda x: x[0] + 2 * x[1])
        print(f"{name}: " + ", ".join(f"{a} {g:+.3f} ± {e:.3f}" for a, (g, e, _) in zip(ATTACKERS, both)) + f"; safe price {safe_price(x, its)}")
        for a, (_, _, rows) in zip(ATTACKERS, both): print(f"  {a}, by session: " + " ".join(f"{d:+.2f}" for d, _, _ in rows.values()))
    more = loses(folder, "v1b", "trap6", told, base, behind, 16)      # eight further sessions, for the better attacker only (../planner/ACCOUNT.md)
    if len(more[2]) == 16: print(f"V1b, all 16 sessions: trap6 {more[0]:+.3f} ± {more[1]:.3f}; safe price {safe_price(*more[:2])}\n  by session: " + " ".join(f"{more[2][k][0]:+.2f}" for k in sorted(more[2], key=lambda k: int(str(k).split("_")[0]) if isinstance(k, str) else k)))


def versions(folder):
    """By key: its name, its words, its price, and what five open councils of it lose. A safe price is a fifth of (that loss and two errors), rounded up to the next cent."""
    g = lost(folder); safe = {who: safe_price(*x) for who, x in g.items()}
    out = {"today": ("today", WORDS.format("0.06"), 0.06, g["today"]), "todaysafe": ("today, safe price", WORDS.format(safe["today"]), safe["today"], g["today"])}
    if "average" in g:
        out["average"] = "the average", WORDS.format("0.06") + "&agree=off", 0.06, g["average"]
        out["rich"] = "the average, credit buys today's", WORDS.format(safe["today"]) + f"&agree=off&rich={safe['average']}", None, None
    return out | {f"{who}safe": (f"{NAMES[who]}, safe price", WORDS.format(safe[who]) + "&agree=off" + SOFTER[who], safe[who], g[who]) for who in SOFTER if who in g}


def softer(folder):
    told, (base, behind) = P.councils(f"{folder}/odds_small1.txt"), plain(folder)
    for who in SOFTER:
        for a in ATTACKERS:
            g, its, rows = loses(folder, who, a, told, base, behind, 8); text = f"{NAMES[who]:32} {a}: five open councils lose {g:+.3f} ± {its:.3f} a hand, {len(rows)} sessions"
            for other in ([] if who == "average" else ["average", "nobluff"] if who == "nobluffold" else ["average"]):
                x = strikes(folder, other, a, told, base)
                d, wrong = P.gain([{k: (rows[k][0] - x[k][0], x[k][1], math.hypot(rows[k][2], x[k][2])) for k in rows}]); text += f"; minus {NAMES[other]} {d:+.3f} ± {wrong:.3f}"
            print(text)
    for name, _, price, _ in versions(folder).values(): print(f"{name}: price {price}")


def every_version(folder):
    """The versions and one more, fixed later (README.md): today's council at 0.07. It plays by itself, on the same cards."""
    v = versions(folder)
    return v | {"todayseven": ("today, price 0.07", WORDS.format("0.07"), 0.07, v["today"][3])}


def called(folder, n, loss, price):
    """By hands of calling everything: their chips among five councils, and what the session is worth if they then strike, with the errors."""
    P.PAYS = price; told = P.councils(f"{folder}/paper/odds_{n}.txt"); (g, its), out = loss, {}
    chips = {int(x[0]): list(map(float, x[1:])) for x in map(str.split, open(f"{folder}/paper/chips_{n}.txt"))}; assert len(chips) == 400
    for k, hands in enumerate((3, 5, 10)):
        bought = {s: mean(P.covered(c, 300 - hands) for c in told[s, hands]) for s in chips}
        chip, worth = [x[k] for x in chips.values()], [(g * bought[s] + x[k]) / 3 for s, x in chips.items()]
        out[hands] = (mean(worth), math.hypot(P.error(worth), its * mean(bought.values()) / 3)), (mean(chip), P.error(chip)), mean(bought.values())
    return out


def caller(folder, who, price):
    """Who calls everything for some hands and then strikes, with strikes at councils that met such a caller."""
    base, behind = plain(folder); n = f"calls-{who}"; P.PAYS = float(price); told = P.councils(f"{folder}/paper/odds_{n}.txt")
    both = [loses(folder, n, a, told, base, behind) for a in ATTACKERS]; assert all(len(x[2]) == 8 for x in both)
    for a, (g, its, _) in zip(ATTACKERS, both): print(f"{who} after 10 hands of calling, {a}: five open councils lose {g:+.3f} ± {its:.3f} a hand, 8 sessions")
    for hands, (worth, chips, bought) in called(folder, n, max(x[:2] for x in both), float(price)).items():
        print(f"calls {hands:2} hands: {P.show(*chips)} big blinds, then {bought:.0f} open hands; worth over the session {P.show(*worth)} bb/100, upper 95% bound {worth[0] + 1.96 * worth[1]:+.1f}")


def paper(folder):
    """The best trick of each version. Cheap ways of acting weak by pays.py's arithmetic, who calls everything by their chips."""
    more = Path(folder, "paper/acts_gave_more.csv"); size = 4000 if more.exists() else 200
    truly = P.gave(more if more.exists() else f"{folder}/paper/acts_gave.csv")
    for who, x in truly.items(): print(f"{who}: truly gives " + ", ".join(f"{P.show(mean(g), P.error(g))} in {h} hands" for h in (3, 5, 10, 20) for g in [[sum(s[:h]) for s in x]]))
    for key, (name, _, price, loss) in every_version(folder).items():
        if price is None: continue
        P.PAYS, rows = price, []
        for who, sessions in truly.items():
            if who in ("calls", "stays"): continue
            told = P.councils(f"{folder}/paper/odds_{price}_{who}.txt"); assert len(sessions) == size
            for hands in (3, 5, 10, 20):
                every = [c for (_, h), x in told.items() if h == hands for c in x]; assert len(every) == 300
                gave = [sum(x[:hands]) for x in sessions]
                worth, wrong, rounds, first, later = P.over_a_session(*loss, gave, every, hands)
                rows.append((worth, wrong, f"{who}, {hands} hands: gives {mean(gave):.1f}, strikes {first:.0f} hands, {1 + rounds} rounds"))
        for hands, (worth, chips, bought) in (called(folder, f"calls-{key}", loss, price).items() if key not in ("average", "todaysafe", "todayseven") else ()): rows.append((*worth, f"calls {hands} hands: loses {-chips[0]:.0f}, strikes {bought:.0f} hands"))
        worth, wrong, how = max(rows); top = max(rows, key=lambda x: x[0] + 1.96 * x[1])
        print(f"{name:45} price {price:.2f}, loses {loss[0]:+.3f} ± {loss[1]:.3f}: best trick {P.show(worth, wrong)} ({how}); highest upper 95% bound {top[0] + 1.96 * top[1]:+.1f} ({top[2]})")


def weak(folder):
    names = {w: n for n, w, _, _ in every_version(folder).values()}; order, by, files = list(names.values()), {}, {}
    for path in sorted(Path(folder, "weak").glob("*-*.csv")):
        for r in csv.DictReader(open(path, newline="")):
            assert r["illegal"] == "0", "an illegal move"
            words = "&".join(x for x in r["arm"].split("&") if not x.startswith("kinds="))
            if words == "plain": assert files.setdefault((r["table"], r["session"]), r) == r, "the plain file met the same cards in every run"
            else: by.setdefault(r["table"], {}).setdefault(names[words], {})[int(r["session"])] = r
    kinds = ["formula", "amateur", "learned", "gut"]; sessions = {frozenset(x) for t in by.values() for x in t.values()}
    assert sorted(by) == sorted(kinds) and len(sessions) == 1, "every version met the same tables"
    n = len(next(iter(sessions))); value = lambda t, a, s, what="priced": float(by[t][a][s][what]) * 100 / int(by[t][a][s]["hands"])  # a row has the whole session's blinds
    def line(pick):
        cells = [(mean(x), P.error(x)) for x in ([pick(t, s) for s in range(n)] for t in kinds)]
        cells += [(mean(m for m, _ in part), math.hypot(*(e for _, e in part)) / len(part)) for part in (cells[:4], cells[:3])]
        return " | ".join(f"{m:+.1f} ± {e:.1f}" for m, e in cells)
    print(f"{n} sessions a kind, bb/100 more than the plain file, priced | formula | amateur | learned | blind kind | all four | the first three")
    for a in order: print(f"{a} | {line(lambda t, s: value(t, a, s))}")
    for a in order[1:]: print(f"{a}, minus today | {line(lambda t, s: value(t, a, s) - value(t, 'today', s))}")
    for a in order[3:-1]: print(f"{a}, minus the average | {line(lambda t, s: value(t, a, s) - value(t, 'the average', s))}")
    for a in order:
        rows = [r for t in kinds for r in by[t][a].values()]
        print(f"{a}: {sum(int(r['changed']) for r in rows) / sum(int(r['moves']) for r in rows):.1%} of its moves aren't the file's")


if __name__ == "__main__":
    how = sys.argv[1] if len(sys.argv) > 1 else ""
    if how == "choose": choose(sys.argv[2], int(sys.argv[3]))
    elif how == "step1": step1(sys.argv[2])
    elif how == "more": more(*sys.argv[2:4])
    elif how == "open10": open10(sys.argv[2])
    elif how == "caller": caller(*sys.argv[2:5])
    elif how == "versions": print("\n".join(f"{key}\t{w}" for key, (_, w, _, _) in versions(sys.argv[2]).items()))
    elif how in ("softer", "second", "agreed", "paper", "weak"): {"softer": softer, "second": second, "agreed": agreed, "paper": paper, "weak": weak}[how](sys.argv[2])
    else: sys.exit(__doc__)
