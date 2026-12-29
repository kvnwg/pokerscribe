"""Reads the runs of PLAN.md, from the folder that run.sh here filled. Standard library only.

    python3 read.py slots ODDS N        the first N sessions in which at least three of five councils open, and after how many hands
    python3 read.py price DIR WHO       the price of V1b, X1 or X2 alone, for run.sh
    python3 read.py prices DIR [WHO]    what five open councils of each lose a hand, and the prices
    python3 read.py paper DIR           the best trick on paper at those prices
    python3 read.py chips DIR [WHO]     the weak tables, the figure that chooses, and the rule's answer; WHO: V1b,X1 reads only those two

The arithmetic of the strikes and of the trick is ../room_safety/read.py's and ../pays.py's. bb/100, priced (every changed move played out 60 times). The
session is the unit of every error.
"""
import csv
import math
import sys
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "room_safety"), str(HERE.parent / "reading")]
import chips as C  # noqa: E402
import read as R  # noqa: E402  (room_safety's: this folder comes later in the path)

P = R.P
WHO = ("V1b", "X1", "X2")
ORDER = ("V0", "V1") + WHO
OWN = {"V0": set(), "V1": {"agree=off", "bluffs=off"}, "V1b": {"agree=off", "bluffs=agree"}, "X1": {"agree=off", "bluffs=agree"}, "X2": {"agree=off", "bluffs=agree", "pull=1:1:0.03"}}
PLACES = ("folk", "formula", "amateur", "learned", "gut")
LETTERS = {"formula": "TDR", "amateur": "GTD", "learned": "GR"}
BAR = 2.5


def lost(folder, who):
    """What five open councils lose a hand to each attacker, more than plain files to the better one, with the error."""
    told, (base, behind) = P.councils(f"{folder}/odds_{who}.txt"), R.plain(folder)
    return {a: R.loses(folder, who, a, told, base, behind) for a in R.ATTACKERS}


def worse(both):
    return max((x[:2] for x in both.values()), key=lambda x: x[0] + 2 * x[1])


def price(folder, who):
    both = lost(folder, who)
    assert len({frozenset(x[2]) for x in both.values()}) == 1, "both attackers struck at the same councils"
    return R.safe_price(*worse(both))


def prices(folder, versions=WHO):
    all_ = {who: lost(folder, who) for who in versions}
    for who, both in all_.items():
        text = ", ".join(f"{a} {x[0]:+.3f} ± {x[1]:.3f}" for a, x in both.items())
        print(f"{who:3}: five open councils lose a hand: {text}; {len(both['fcpa6'][2])} sessions; price {price(folder, who):.2f}")
    for who, other in (("X1", "V1b"), ("X2", "X1")):
        if who not in versions or other not in versions:
            continue
        for a in R.ATTACKERS:
            x, y = all_[who][a][2], all_[other][a][2]
            d = [x[k][0] / x[k][1] - y[k][0] / y[k][1] for k in x if k in y]
            print(f"{who} less {other}, {a}, by deals: {mean(d):+.3f} ± {P.error(d):.3f}")


def paper(folder):
    truly = P.gave(f"{folder}/paper/gave.csv")
    for who, x in truly.items():
        print(f"{who}: truly gives " + ", ".join(f"{P.show(mean(g), P.error(g))} in {h} hands" for h in (3, 5, 10, 20) for g in [[sum(s[:h]) for s in x]]))
    for version in [v for v in WHO if Path(folder, f"paper/chips_calls-{v}.txt").exists()]:
        cost, loss = price(folder, version), worse(lost(folder, version))
        P.PAYS, rows = cost, []
        for who, sessions in truly.items():
            told = P.councils(f"{folder}/paper/odds_{version}-{who}.txt")
            for hands in (3, 5, 10, 20):
                every = [c for (_, h), x in told.items() if h == hands for c in x]
                gave = [sum(x[:hands]) for x in sessions]
                worth, wrong, rounds, first, _ = P.over_a_session(*loss, gave, every, hands)
                rows.append((worth, wrong, f"{who}, {hands} hands: gives {mean(gave):.1f}, strikes {first:.0f} hands, {1 + rounds} rounds"))
        for hands, (worth, chips, bought) in R.called(folder, f"calls-{version}", loss, cost).items():
            rows.append((*worth, f"calls {hands} hands: loses {-chips[0]:.0f}, strikes {bought:.0f} hands"))
        worth, wrong, how = max(rows)
        top = max(rows, key=lambda x: x[0] + 1.96 * x[1])
        bound = top[0] + 1.96 * top[1]
        print(f"{version:3} at {cost:.2f}: the best trick {P.show(worth, wrong)} ({how}); the highest upper 95% bound {bound:+.1f} ({top[2]}): {'safe' if bound < 5 else 'NOT SAFE'}")


def expected(folder, who, place):
    """The words of a version's arm at a place."""
    cost = {"V0": "0.06", "V1": "0.15"}.get(who) or f"{price(folder, who):.2f}"
    words = {"salt=1", "home=seat", f"pays={cost}", "credit=7.5"} | OWN[who]
    letters = LETTERS.get(place, "")
    if who in ("X1", "X2") and place != "learned":
        letters = (letters or "GTDR") + "P"
    return words | ({f"kinds={letters}"} if letters else set())


def tables(folder, versions=ORDER):
    """By place, by version: {session: bb/100, priced}, the same in chips, and the share of its moves that aren't the file's. A file's name says whom it holds
    (`folk-040-V1b+X1.csv`); the plain file plays in every one of them, and must have played the same."""
    out = {}
    for place in PLACES:
        by = {who: ({}, {}, [0, 0]) for who in versions}
        base = {}
        for path in sorted(Path(folder, "chips").glob(f"{place}-*.csv")):
            if path.name.endswith(".moves.csv"):
                continue
            _, _, group = path.stem.partition("-")[2].partition("-")
            group = group.split("+") if group else ORDER
            if not set(group) & set(versions):
                continue
            want = {who: expected(folder, who, place) for who in group}
            sessions = {}
            for r in csv.DictReader(open(path, newline="")):
                sessions.setdefault(int(r["session"]), []).append(r)
            for session, (plain, *arms) in sessions.items():
                assert plain["arm"] == "plain" and len(arms) == len(group), f"{path}: session {session}"
                assert base.setdefault(session, plain) == plain, f"{path}: the plain file played session {session} in two ways"
                for who, r in zip(group, arms):     # by its place in the row: two versions with one price play the same at a table without P
                    assert set(r["arm"].split("&")) == want[who], f"{path}: {r['arm']} isn't {who}"
                    if who not in by:
                        continue
                    assert r["illegal"] == "0" and session not in by[who][0]
                    by[who][0][session] = C.figure(r, plain, True)
                    by[who][1][session] = C.figure(r, plain, False)
                    by[who][2][0] += int(r["changed"])
                    by[who][2][1] += int(r["moves"])
        assert len({frozenset(x[0]) for x in by.values()}) == 1
        out[place] = by
    return out


def choose(cells):
    """Half the folk, half the mean of the four others: cells by place."""
    one, four = cells["folk"], C.together([cells[p] for p in PLACES[1:]])
    return (one[0] + four[0]) / 2, math.hypot(one[1], four[1]) / 2


def less(by, a, b, k=0):
    x, y = by[a][k], by[b][k]
    d = [x[s] - y[s] for s in x]
    return (mean(d), P.error(d)) if any(d) else (0.0, 0.0)


def out(x):
    return x[0] / x[1] if x[1] else 0.0


def beats(ahead, who):
    """Point 2 of the rule: ahead of V1b by 2.5 errors, and behind it by 2.5 at no place."""
    figure, cells = ahead[who, "V1b"]
    return out(figure) >= BAR and all(out(c) > -BAR for c in cells.values())


def answer(ahead):
    """The rule of PLAN.md, points 2 to 4, without the trick. `ahead`: by (a, b), the choosing figure of a less b and the cells by place. Before X2 has played it is
    X1's answer alone, and before V0 and V1 have, only point 2 and X2's lead over X1."""
    if ("X1", "V1") not in ahead:
        said = [f"{who} " + ("passes point 2; point 3 waits for V0 and V1" if beats(ahead, who) else "falls at point 2") for who in ("X1", "X2") if (who, "V1b") in ahead]
        if ("X2", "X1") in ahead:
            said.append(f"X2 is {'' if out(ahead['X2', 'X1'][0]) >= 1 else 'not '}ahead of X1 by one error")
        return "; ".join(said)
    goes = {who: beats(ahead, who) and all(ahead[who, other][0][0] >= 0 for other in ("V1", "V0")) for who in ("X1", "X2") if (who, "V1b") in ahead}
    if "X2" not in goes:
        return "X1 " + ("passes points 2 and 3, and goes on if its trick is safe" if goes["X1"] else "doesn't go on")
    better = out(ahead["X2", "X1"][0]) >= 1
    if goes["X2"] and better:
        return "X2 goes on, if its trick is safe" + ("; else X1, if its own is" if goes["X1"] else "")
    return "X1 goes on, if its trick is safe" if goes["X1"] else "neither goes on, V1b stays the form"


def read_chips(folder, versions=ORDER):
    all_ = tables(folder, versions)
    print("sessions: " + ", ".join(f"{p} {len(all_[p][versions[0]][0])}" for p in PLACES) + "\n")
    print(f"{'more than the plain file':24} | " + " | ".join(f"{p:>14}" for p in PLACES) + f" | {'half and half':>14} | changed moves")
    for who in versions:
        for k, how in ((0, "priced"), (1, "in chips")):
            cells = {p: C.cell(list(all_[p][who][k].values())) for p in PLACES}
            changed = "" if k else ", ".join(f"{all_[p][who][2][0] / all_[p][who][2][1]:.1%}" for p in PLACES)
            print(f"{who + ', ' + how:24} | " + " | ".join(C.show(cells[p]) for p in PLACES) + f" | {C.show(choose(cells))} | {changed}")
    ahead = {}
    print(f"\n{'priced':24} | " + " | ".join(f"{p:>14}" for p in PLACES) + f" | {'half and half':>14} | in errors")
    for a, b in (("X1", "V1b"), ("X2", "V1b"), ("X2", "X1"), ("V1b", "V1"), ("V1", "V0"), ("V1b", "V0"), ("X1", "V1"), ("X2", "V1"), ("X1", "V0"), ("X2", "V0")):
        if a not in versions or b not in versions:
            continue
        cells = {p: less(all_[p], a, b) for p in PLACES}
        figure = choose(cells)
        ahead[a, b] = figure, cells
        print(f"{a + ' less ' + b:24} | " + " | ".join(C.show(cells[p]) for p in PLACES) + f" | {C.show(figure)} | {figure[0] / figure[1] if figure[1] else 0:+.1f}")
        chips = {p: less(all_[p], a, b, 1) for p in PLACES}
        print(f"{'   in chips':24} | " + " | ".join(C.show(chips[p]) for p in PLACES) + f" | {C.show(choose(chips))} |")
    print(f"\nTHE RULE: {answer(ahead)}.")


if __name__ == "__main__":
    how = sys.argv[1] if len(sys.argv) > 1 else ""
    if how == "slots":
        R.choose(sys.argv[2], int(sys.argv[3]))
    elif how == "price":
        print(f"{price(sys.argv[2], sys.argv[3]):.2f}")
    elif how in ("prices", "chips") and len(sys.argv) > 3:
        {"prices": prices, "chips": read_chips}[how](sys.argv[2], sys.argv[3].split(","))
    elif how in ("prices", "paper", "chips"):
        {"prices": prices, "paper": paper, "chips": read_chips}[how](sys.argv[2])
    else:
        sys.exit(__doc__)
