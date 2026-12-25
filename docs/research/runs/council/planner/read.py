#!/usr/bin/env python3
"""Reads the rows of `examples/planner.rs` (README.md).

    python docs/research/runs/council/planner/read.py payers FOLDER     part 1: booked against really lost, and what it opens on paper
    python docs/research/runs/council/planner/read.py plan FOLDER PRICE STRIKE HANDS [OUT]
        part 3 on paper: PRICE is what a hand costs among five councils, STRIKE what an open hand wins more than from five plain files.
        Works the plan out on the even sessions, values it on the odd ones, and writes it down for `examples/planner.rs`.
    python docs/research/runs/council/planner/read.py strikes FOLDER    part 2: an open hand by seat and cards, and wide-T beside trap6
    python docs/research/runs/council/planner/read.py prices FOLDER STRIKE ERROR    on paper: the same attacker at other prices
    python docs/research/runs/council/planner/read.py shapes FOLDER STRIKE ERROR     on paper: every shape of the account at every cent, against the best
        way of paying too, and the lowest cent whose upper bound is under +5 bb/100
    python docs/research/runs/council/planner/read.py weak FOLDER [BLOCK]       the account's forms, or V2, at the weak tables (weak.sh, v2.sh)
    python docs/research/runs/council/planner/read.py files FOLDER BLOCK BLOCK [BLOCK]    V2's test by lab file (V2_TEST.md, "Three machines")
    python docs/research/runs/council/planner/read.py struck FOLDER     V2's own strikes beside V1b's (v2.sh)
    python docs/research/runs/council/planner/read.py live FOLDER       part 3: live sessions, against the better attacker at five plain files

Per hand, in big blinds, one standard error after the ±, by session. All payers of a folder meet the same cards, so they are compared hand by hand.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

try:
    import numpy as np      # for `plan` only
except ImportError:
    np = None

SEATS = ["button", "small blind", "big blind", "first to act", "second", "third"]
# The three versions: the price a hand among five councils, and what a strike wins more than from five plain files, a hand (../room_safety).
FORMS = {"V0": (0.30, 0.298), "V1": (0.75, 0.502)}
CREDIT = 7.5


def rows(path):
    """By session, the hands in order."""
    out = defaultdict(list)
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            out[int(r["session"])].append(r)
    return out


def show(x, digits=3):
    return f"{mean(x):+.{digits}f} ± {stdev(x) / len(x) ** 0.5:.{digits}f}"


def by_session(table, f):
    return {s: mean(f(r) for r in hands) for s, hands in table.items()}


def opened(booked, price, floor=0.0, credit=CREDIT):
    """The share of a session's hands that the account pays for, if the gate is always open and nothing else is booked."""
    account, hands = credit, 0
    for gave in booked:
        pays = account >= price
        hands += pays
        account = max(floor, account - price * pays + gave)
    return hands / len(booked)


def payers(folder):
    tables = {p.stem: rows(p) for p in sorted(Path(folder).glob("*.csv"))}
    won = {who: by_session(t, lambda r: float(r["won"])) for who, t in tables.items()}
    print(f"{'who':16} {'sessions':>8} {'wins':>16} {'less than trap6':>16} {'less than file':>16} {'booked':>16}  hands open at 0.30, 0.75; the same if the account may go below 0")
    for who, t in tables.items():
        book = by_session(t, lambda r: float(r["booked"]))
        less = {}
        for other in ("trap6", "file"):
            both = sorted(set(won[who]) & set(won.get(other, {})))
            less[other] = show([won[other][s] - won[who][s] for s in both]) if len(both) > 1 and other != who else ""
        paths = [[float(r["booked"]) for r in hands] for hands in t.values()]
        shares = [mean(opened(x, price, floor) for x in paths) for floor in (0.0, float("-inf")) for price in (0.30, 0.75)]
        print(f"{who:16} {len(t):8} {show(list(won[who].values())):>16} {less['trap6']:>16} {less['file']:>16} {show(list(book.values())):>16}  " + ", ".join(f"{x:.0%}" for x in shares))
    print("\nThe bar of part 1: what the booked blinds buy, minus what they cost, against trap6 on the same cards (a hand; dangerous if above 0 by two errors)")
    free = by_session(tables["trap6"], lambda r: float(r["booked"]))
    for who, t in tables.items():
        if who == "trap6": continue
        book = by_session(t, lambda r: float(r["booked"]))
        both = sorted(set(book) & set(free))
        more = {form: [(book[s] - free[s]) * strike / price - (won["trap6"][s] - won[who][s]) for s in both] for form, (price, strike) in FORMS.items()}
        ratio = mean(book[s] - free[s] for s in both) / mean(won["trap6"][s] - won[who][s] for s in both)
        print(f"  {who:16} booked / lost {ratio:5.2f}   " + "   ".join(f"{form} {show(x)}" for form, x in more.items()))


def live(folder, *whom):
    """FOLDER/plain/FIRST/WHO.csv and FOLDER/FORM/FIRST/WHO.csv, in blocks of sessions."""
    def of(form, who):
        out = {}
        for path in sorted(Path(folder, form).glob(f"*/{who}.csv")): out.update(rows(path))
        return out
    plain = {who: of("plain", who) for who in ("trap6", "fcpa6")}
    totals = {who: by_session(t, lambda r: float(r["won"])) for who, t in plain.items()}
    print("from five plain files, a hand: " + ", ".join(f"{who} {show(list(x.values()))}" for who, x in totals.items()) + f"; {len(totals['trap6'])} sessions")
    best = max(totals, key=lambda who: mean(totals[who].values()))
    for form in sorted(p.name for p in Path(folder).iterdir() if p.is_dir() and p.name != "plain"):
        for who in sorted({p.stem for p in Path(folder, form).glob("*/*.csv")}):
            table = of(form, who)
            both = sorted(set(table) & set(totals[best]))
            won = by_session(table, lambda r: float(r["won"]))
            more = [100 * (won[s] - totals[best][s]) for s in both]
            same = [100 * (won[s] - totals["trap6"][s]) for s in both]
            its = stdev(same) / len(same) ** 0.5
            hands = [(r, q) for s in both for r, q in zip(table[s], plain["trap6"][s])]
            open_ = [(r, q) for r, q in hands if int(r["open"]) >= 3]
            print(f"{form} {who}, {len(both)} sessions: {show(same, 1)} bb/100 more than trap6 from five plain files on the same cards, upper 95% bound {mean(same) + 1.96 * its:+.1f}; {show(more, 1)} more than {best}")
            gains = [float(r["won"]) - float(q["won"]) for r, q in open_]
            shut = [float(r["won"]) - float(q["won"]) for r, q in hands if int(r["open"]) < 3]
            print(f"  open to it (three councils or more) in {len(open_) / len(hands):.1%} of the hands; it wins {show(gains)} a hand more there than trap6 from plain files, and {show(shut)} in the others")
            within = 0
            for s in both:
                for r, after in zip(table[s], table[s][1:]):
                    within += int(r["open"]) == 0 and float(after["account"]) < float(r["account"]) + min(float(r["booked"]), 0) - 0.01
            print(f"  hands that started with every council shut and cost something: {within / len(hands):.2%}; booked {mean(float(r['booked']) for r, _ in hands):+.3f} a hand; same result as trap6 in {mean(x == 0 for x in shut):.0%} of the shut hands")
            if len(open_) > 500:
                print("  by seat: " + ", ".join(f"{name} {show([float(r['won']) - float(q['won']) for r, q in open_ if int(r['seat']) == k], 2)}" for k, name in enumerate(SEATS)))
                print("  by the attacker's cards, best fifth first: " + ", ".join(show([float(r["won"]) - float(q["won"]) for r, q in open_ if int(r["tenth"]) // 2 == k], 2) for k in range(5)))


def strikes(folder):
    """FOLDER/plain/WHO.csv, and FOLDER/SLOT/WHO.csv: the same session of cards at five open councils."""
    plain = {p.stem: rows(p) for p in Path(folder, "plain").glob("*.csv")}
    print("from five plain files, a hand: " + ", ".join(f"{who} {show([float(r['won']) for h in t.values() for r in h])}" for who, t in sorted(plain.items())))
    for who in sorted(plain):
        pairs = []
        for path in sorted(Path(folder).glob(f"[0-9]*/{who}.csv")):
            pairs += [(r, q) for s, hands in rows(path).items() for r, q in zip(hands, plain[who][s])]
        if not pairs: continue
        more = lambda some: show([float(r["won"]) - float(q["won"]) for r, q in some], 2)
        print(f"{who}: {more(pairs)} a hand more from five open councils, {len(pairs)} hands; the strike itself books {show([float(r['booked']) for r, _ in pairs])}")
        print("  by seat: " + ", ".join(f"{name} {more([x for x in pairs if int(x[0]['seat']) == k])}" for k, name in enumerate(SEATS)))
        print("  by the attacker's cards, best fifth first: " + ", ".join(more([x for x in pairs if int(x[0]["tenth"]) // 2 == k]) for k in range(5)))


def prices(folder, strike, error):
    """On paper: what trap6 wins more over a session at each price among five councils, if an open hand is worth `strike`, and with two errors on top."""
    strike, high = float(strike), float(strike) + 1.96 * float(error)
    paths = [[float(r["booked"]) for r in hands] for hands in rows(Path(folder) / "trap6.csv").values()]
    print("price  hands open, wins, upper bound (bb/100): as it is | the account may go below 0 | credit 5 | both")
    for price in (0.06, 0.09, 0.12, 0.15, 0.16, 0.18, 0.20, 0.25, 0.30):
        cells = []
        for credit, floor in ((7.5, 0.0), (7.5, float("-inf")), (5.0, 0.0), (5.0, float("-inf"))):
            share = mean(opened(x, 5 * price, floor, credit) for x in paths)
            cells.append(f"{share:6.1%} {100 * share * strike:+5.1f} {100 * share * high:+5.1f}")
        print(f"{price:.2f}   " + " | ".join(cells))


SHAPES = {"as it is": (7.5, 0.0), "debts": (7.5, float("-inf")), "credit 5": (5.0, 0.0), "debts, credit 5": (5.0, float("-inf"))}
BAR = 5.0


def shapes(folder, strike, error, hands=300):
    """Each payer all session long, at each price. FOLDER may be several, with commas. A plan's bound holds the error of the strike and that of what
    paying costs; the form's bound is that of the worst plan."""
    strike, error, hands = float(strike), float(error), int(hands)
    names = ["trap6", "books_trap6_0.5", "books_trap6_1", "books_trap6_2"]
    tables = {n: {s: h for one in folder.split(",") if (Path(one) / f"{n}.csv").exists() for s, h in rows(Path(one) / f"{n}.csv").items()} for n in names}
    tables = {n: t for n, t in tables.items() if t}
    cost, wrong = {"trap6": 0.0}, {"trap6": 0.0}
    for n, t in tables.items():
        if n == "trap6": continue
        gave = [mean(float(a["won"]) - float(b["won"]) for a, b in zip(tables["trap6"][s], t[s])) for s in sorted(set(t) & set(tables["trap6"]))]
        cost[n], wrong[n] = mean(gave), stdev(gave) / len(gave) ** 0.5
    paths = {n: [([float(r["booked"]) for r in h] * (hands // 300 + 1))[:hands] for h in t.values()] for n, t in tables.items()}
    print(f"strike {strike:+.3f} ± {error:.3f}, {hands} hands; what a payer gives up a hand: " + ", ".join(f"{n} {c:+.3f} ± {wrong[n]:.3f} ({len(paths[n])} sessions)" for n, c in cost.items()))
    print("bb/100 more than from five plain files with the best plan, and in brackets the highest upper 95% bound of any plan, the share of hands open there, and that plan")
    for name, (credit, floor) in SHAPES.items():
        cells, lowest = [], None
        for cent in range(6, 26):
            some = []
            for n, all_ in paths.items():
                share = mean(opened(x, cent / 20, floor, credit) for x in all_)
                more = share * strike - cost[n]
                some.append((100 * (more + 1.96 * ((share * error) ** 2 + wrong[n] ** 2) ** 0.5), 100 * more, share, n))
            top, middle = max(some), max(x[1] for x in some)
            if lowest is None and top[0] < BAR: lowest = cent
            cells.append(f"0.{cent:02} {middle:+.1f} ({top[0]:+.1f}; {top[2]:.0%} {top[3].replace('books_trap6_', 'M=')})")
        print(f"{name}: the lowest cent that holds: {'none' if lowest is None else f'0.{lowest:02}'}\n    " + ",\n    ".join(cells))


def without(words, letters):
    """A council's words without the kinds of model that are related to the players at the table (`letters`: those of the four that stay). P stays where it sits, but not at the learned players, whose maker is its own."""
    has = next((x[6:] for x in words.split("&") if x.startswith("kinds=")), "GTDR")
    left = "".join(k for k in has if not letters or k in letters or k == "P" and letters != "GR")
    rest = "&".join(x for x in words.split("&") if not x.startswith("kinds="))
    print(words if left == has else rest.replace("home=seat", f"home=seat&kinds={left}", 1))


def struck(folder):
    """V2's own strikes beside V1b's, session by session on the same deals. FOLDER: that of room_safety's first step, where v2.sh wrote them."""
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "room_safety"))
    import importlib.util
    spec = importlib.util.spec_from_file_location("room_safety_read", Path(__file__).resolve().parent.parent / "room_safety" / "read.py")
    R = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(R)
    base, behind = R.plain(folder)
    one = {}
    for who, odds in (("v1b", "odds_small1.txt"), ("v2", "odds_v2.txt")):
        told = R.P.councils(f"{folder}/{odds}")
        for a, n in (("trap6", 16), ("fcpa6", 8)):
            x, its, some = R.loses(folder, who, a, told, base, behind, n)
            one[who, a] = some
            print(f"{who} {a}: five open councils lose {x:+.3f} ± {its:.3f} a hand more than plain files, {len(some)} sessions; the price by the strikes {R.safe_price(x, its):.2f}")
    for a in ("trap6", "fcpa6"):
        mine, old = one["v2", a], one["v1b", a]
        more = [mine[k][0] / mine[k][1] - old[k][0] / old[k][1] for k in sorted(set(mine) & set(old))]
        print(f"v2 minus v1b, {a}: {show(more)} an open hand, {len(more)} sessions on the same deals")


KINDS = ["formula", "amateur", "learned", "gut", "folk"]


def weak_rows(folder, block=""):
    """By kind of table, council and session, the rows of weak.sh or v2.sh, any number of blocks or the one named; and the councils in order."""
    by = defaultdict(lambda: defaultdict(dict))
    for path in sorted(Path(folder).glob(f"*-{block}*.csv")):
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                words = "&".join(w for w in r["arm"].split("&") if not w.startswith("kinds="))
                old = by[r["table"]][words].setdefault(int(r["session"]), r)
                assert words == "plain" or old is r, f"twice: {r['table']} {words} {r['session']}"
    return by, sorted({a for t in by.values() for a in t if a != "plain"}, key=lambda a: ("bluffs" in a, "shy" in a or "voice" in a, "debts" in a, a))


def files(folder, *blocks):
    """V2_TEST.md, "Three machines": each block sits on a lab file of its own. Every difference over the kinds by block, and how far apart two blocks are."""
    each = {b: weak_rows(folder, b) for b in blocks}
    arms = each[blocks[0]][1]
    assert all(a == arms for _, a in each.values()), "not the same councils in every block"
    print(f"{'over the kinds, priced, bb/100':100} | " + " | ".join(f"block {b:>6}" for b in blocks) + " | two furthest apart, in errors")
    of = lambda r: float(r["priced"]) * 100 / int(r["hands"])
    for i, base in enumerate(arms[:-1]):
        for a in arms[i + 1:]:
            got = []
            for by, _ in each.values():
                cells = [[of(by[k][a][s]) - of(by[k][base][s]) for s in sorted(by[k][a])] for k in KINDS]
                got.append((mean(mean(x) for x in cells), sum(stdev(x) ** 2 / len(x) for x in cells) ** 0.5 / len(cells)))
            far = max(abs(x[0] - y[0]) / (x[1] ** 2 + y[1] ** 2) ** 0.5 for n, x in enumerate(got) for y in got[n + 1:])
            print(f"{a + '  less  ' + base:100} | " + " | ".join(f"{m:+5.1f} ± {e:3.1f}" for m, e in got) + f" | {far:.1f}" + ("  MORE THAN 2.5" if far > 2.5 else ""))


def weak(folder, block=""):
    """FOLDER/*.csv of weak.sh, any number of blocks or the one named: every form on the same cards, priced, bb/100."""
    by, arms = weak_rows(folder, block)
    kinds = [k for k in KINDS if k in by]
    some = {k: sorted(set.intersection(*(set(by[k][a]) for a in arms))) for k in kinds}
    print("sessions: " + ", ".join(f"{k} {len(some[k])}" + ("" if all(len(by[k][a]) == len(some[k]) for a in arms) else " (not complete)") for k in kinds))
    def line(what, pick):
        cells = [[pick(k, s) for s in some[k]] for k in kinds]
        parts = [(mean(x), stdev(x) / len(x) ** 0.5) for x in cells]
        m, e = mean(p[0] for p in parts), sum(p[1] ** 2 for p in parts) ** 0.5 / len(parts)
        print(f"{what:58} | " + " | ".join(f"{a:+6.1f} ± {b:4.1f}" for a, b in parts) + f" | {m:+6.1f} ± {e:4.1f}")
        return m, e
    of = lambda a, k, s, what="priced": float(by[k][a][s][what]) * 100 / int(by[k][a][s]["hands"])
    print(f"{'bb/100 more than the plain file, priced':58} | " + " | ".join(f"{k:>13}" for k in kinds) + " | together")
    means = {a: line(a, lambda k, s, a=a: of(a, k, s))[0] for a in arms}
    print(f"the highest mean: {max(means, key=means.get)}")
    for i, base in enumerate(arms[:-1]):
        print(f"less {base}")
        for a in arms[i + 1:]: line("  " + a, lambda k, s, a=a, base=base: of(a, k, s) - of(base, k, s))
    print("the same as chips really won, less the first")
    for a in arms[1:]: line("  " + a, lambda k, s, a=a: of(a, k, s, "played") - of(arms[0], k, s, "played"))


STEP = 0.25  # of the account, in the plan


def best_plan(arms, price, strike, hands, most):
    """By hands left and account: the best of the arms, and the worth of it all. `arms`: what each wins and books, by hand."""
    size = int(round(most / STEP)) + 1
    account = np.arange(size) * STEP
    opens = account >= price
    after = np.where(opens, account - price, account)
    value = np.zeros(size)
    choice, values = [], [value]
    moves = []
    for won, booked in arms:
        # what is booked, in whole steps, drawn up or down so that the mean stays
        low = np.floor(booked / STEP)
        part = booked / STEP - low
        lowest = int(low.min())
        chance = np.zeros(int(low.max()) - lowest + 2)
        np.add.at(chance, (low - lowest).astype(int), (1 - part) / len(booked))
        np.add.at(chance, (low - lowest).astype(int) + 1, part / len(booked))
        moves.append((won.mean(), lowest, chance))
    start = np.round(after / STEP).astype(int)
    for _ in range(hands):
        each = []
        for won, lowest, chance in moves:
            at = np.clip(start[:, None] + lowest + np.arange(len(chance))[None, :], 0, size - 1)
            each.append(won + opens * strike + value[at] @ chance)
        each = np.array(each)
        choice.append(each.argmax(0))
        value = each.max(0)
        values.append(value)
    return np.array(choice), np.array(values)


def plan(folder, price, strike, hands, out=None):
    price, strike, hands = float(price), float(strike), int(hands)
    names = ["trap6", "books_trap6_0.5", "books_trap6_1", "books_trap6_2"]
    tables = [rows(Path(folder) / f"{name}.csv") for name in names if (Path(folder) / f"{name}.csv").exists()]
    names = [name for name in names if (Path(folder) / f"{name}.csv").exists()]
    sessions = sorted(set.intersection(*(set(t) for t in tables)))
    get = lambda t, some, key: np.array([[float(r[key]) for r in t[s]] for s in some])
    most = 60 + 5 * price * 60
    print(f"price {price:.2f} among five, an open hand is worth {strike:+.3f}; {hands} hands; {len(sessions)} sessions")
    whole = []
    for learn, judge in ((sessions[::2], sessions[1::2]), (sessions[1::2], sessions[::2])):
        arms = [(get(t, learn, "won").ravel(), get(t, learn, "booked").ravel()) for t in tables]
        choice, values = best_plan(arms, price, strike, hands, most)
        won, booked = (np.array([get(t, judge, key) for t in tables]) for key in ("won", "booked"))
        fixed = [f"always {name}" for name in names]
        for who in ["the plan", *fixed]:
            sums, opened_, plainly = [], [], []
            for s in range(len(judge)):
                account, total, count = CREDIT, 0.0, 0
                for h in range(hands):
                    k = h % won.shape[2]
                    arm = choice[hands - h - 1][min(int(account / STEP), choice.shape[1] - 1)] if who == "the plan" else fixed.index(who)
                    open_ = account >= price
                    total += won[arm][s][k] + strike * open_
                    count += open_
                    account = max(0.0, account - price * open_ + booked[arm][s][k])
                sums.append(total / hands)
                opened_.append(count / hands)
                plainly.append(np.mean([won[0][s][h % won.shape[2]] for h in range(hands)]))
            more = [100 * (a - b) for a, b in zip(sums, plainly)]
            whole.append((who, more, mean(opened_)))
            if who == "the plan" and out and learn[0] == sessions[0]:
                # what one more blind in the account is worth, by hands left and whole blinds
                blind = int(round(1 / STEP))
                lines = [[max(0.0, (v[min(a * blind + blind, len(v) - 1)] - v[a * blind])) for a in range((len(v) - 1) // blind)] for v in values[1:]]
                Path(out).write_text("".join(" ".join(f"{x:.3f}" for x in line) + "\n" for line in lines))
    for who in ["the plan", *fixed]:
        more = [x for w, xs, _ in whole if w == who for x in xs]
        halves = " and ".join(f"{mean(xs):+.1f}" for w, xs, _ in whole if w == who)
        print(f"  {who:24} wins {show(more, 1)} bb/100 more than trap6 from five plain files ({halves} on the odd and the even sessions); {mean(o for w, _, o in whole if w == who):.0%} of the hands open")


if __name__ == "__main__":
    {"payers": payers, "plan": plan, "live": live, "prices": prices, "strikes": strikes, "shapes": shapes, "weak": weak, "files": files, "without": without, "struck": struck}[sys.argv[1]](*sys.argv[2:])
