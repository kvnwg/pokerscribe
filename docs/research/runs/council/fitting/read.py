"""Reads the runs of PLAN.md here, from the folders that run.sh filled. Standard library only.

    python3 read.py slots ODDS ODDS N       the first N sessions in which at least three of five councils of both open, and after how many hands
    python3 read.py strikes DIR             what five open councils lose a hand with and without the fitting, and what V2F pays for an open hand
    python3 read.py spread DIR DIR          practice: one session's difference between the two, in chips and priced, and the seconds a session (priced, chips)
    python3 read.py tables DIR [DIR ...]    the answer, from the folders of all parts. It shows nothing before every planned session is there

V2F is V2 with `pull=1:1:0.03`. bb/100; the session is the unit of every error. The arithmetic of the strikes is ../room_safety/read.py's and ../pays.py's, the price's
../after_next/bound.py's, from the planner's own table.
"""
import csv
import math
import re
import sys
from pathlib import Path
from statistics import mean, stdev

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "room_safety"), str(HERE.parent / "after_next")]
import bound as B  # noqa: E402
import read as R  # noqa: E402  (room_safety's: this folder comes later in the path)

P = R.P
KINDS = ("formula", "amateur", "learned", "gut", "folk")
LETTERS = {"formula": "TDR", "amateur": "GTD", "learned": "GR"}
V2 = {"salt=1", "home=seat", "pays=0.20", "credit=5", "agree=off", "bluffs=agree"}
FITTED = "pull=1:1:0.03"
PAYS, BAR = 0.20, 2.5
ASKED = 0.23  # V2F's price at the tables: step 1's answer, readings/strikes.txt
# Which figure chooses, and how many sessions a kind each part plays: fixed in PLAN.md before the first counted hand.
CHOOSES, ROUND, ROUNDS = "priced", {"formula": 24, "amateur": 24, "learned": 14, "gut": 30, "folk": 18}, {1: 3, 2: 12}
PLANNED = {part: {kind: n * rounds for kind, n in ROUND.items()} for part, rounds in ROUNDS.items()}
STRIKES = (("small1", "fcpa6", 16), ("small1", "trap6", 16), ("gives6", "trap6", 8))


def slots(one, other, n):
    """Both councils are struck in the same sessions after the same number of hands."""
    a, b, first = P.councils(one), P.councils(other), {}
    for s, h in sorted(set(a) & set(b)):
        if h in R.COUNTS and s not in first and min(R.is_open(a[s, h]), R.is_open(b[s, h])) >= R.MOST:
            first[s] = h
    return list(first.items())[:n]


def cents(strike, error, table=HERE.parent / "planner/reading-shapes.txt"):
    """The lowest price at which nobody who plans a session wins +5 bb/100 more, by the upper 95% bound, with a credit of 5 blinds.
    The planner's table ends at 0.25. Beyond it the shares follow bound.py's own lines, and a strike that no price up to 1.00 holds stops the reading."""
    by = B.shares(Path(table).read_text(), [c / 100 for c in range(26, 101)])["credit 5"]
    tops = {p: max(B.bound(s, w, strike, error) for w, s in x.items()) for p, x in by.items()}
    holds = [p for p in tops if all(tops[q] < 5 for q in tops if q >= p)]
    assert holds, f"no price up to {max(tops):.2f} holds a strike of {strike:+.3f} ± {error:.3f}"
    return holds[0]


def strikes(folder):
    """By reading (how they acted weak, the attacker): each council's loss a hand with its error, and the difference on the same deals with its own."""
    base, behind = R.plain(folder)
    out = {}
    for act, who, sessions in STRIKES:
        rows = {}
        for v in ("V2", "V2F"):
            told = P.councils(f"{folder}/odds_{v}-{act}.txt")
            loss, its, rows[v] = R.loses(folder, f"{v}-{act}", who, told, base, behind)
            assert len(rows[v]) == sessions, f"{v} {act} {who}: {len(rows[v])} of {sessions} sessions"
            out.setdefault((act, who), {})[v] = loss, its
        d = [rows["V2F"][k][0] / rows["V2F"][k][1] - rows["V2"][k][0] / rows["V2"][k][1] for k in rows["V2"]]
        out[act, who]["more"] = mean(d), P.error(d)
    return out


def price(read, cents=cents):
    """V2's price, and what V2F's worst strike asks for beyond V2's worst one, if V2F loses more there by one error or more."""
    worst = {v: max(read, key=lambda k: read[k][v][0] + 2 * read[k][v][1]) for v in ("V2", "V2F")}
    needs = {v: cents(*read[worst[v]][v]) for v in worst}
    more, its = read[worst["V2F"]]["more"]
    extra = max(0.0, needs["V2F"] - needs["V2"]) if more >= its else 0.0
    return round(PAYS + extra, 2), worst, needs


def arms(kind, pays=PAYS):
    own = {f"kinds={LETTERS[kind]}"} if kind in LETTERS else set()
    return V2 | own, (V2 - {"pays=0.20"}) | {f"pays={pays:.2f}", FITTED} | own


def tables(folders):
    """By kind: {(cards, session): (V2 over the plain file, V2F over it)}, each as (chips, priced), bb/100. And what V2F paid."""
    out, paid = {kind: {} for kind in KINDS}, set()
    for path in sorted(p for f in folders for p in Path(f, "chips").glob("*.csv")):
        kind, sessions = path.name.split("-")[0], {}
        for r in csv.DictReader(open(path, newline="")):
            sessions.setdefault((r["seed"], int(r["session"])), []).append(r)
        for key, rows in sessions.items():
            plain, *both = rows
            pays = next(x for x in both[1]["arm"].split("&") if x.startswith("pays="))
            paid.add(pays)
            want = arms(kind, float(pays[5:]))
            assert plain["arm"] == "plain" and [set(r["arm"].split("&")) for r in both] == list(want), f"{path}: {[r['arm'] for r in both]}"
            assert all(r["illegal"] == "0" for r in rows) and key not in out[kind], f"{path}: {key}"
            per = 100 / int(plain["hands"])
            out[kind][key] = [((float(r["played"]) - float(plain["played"])) * per, float(r["priced"]) * per) for r in both]
    assert len(paid) == 1, f"V2F at one price only: {paid}"
    return out, paid.pop()


def cell(x):
    return mean(x), stdev(x) / len(x) ** 0.5


def together(cells):
    return mean(c[0] for c in cells), math.hypot(*(c[1] for c in cells)) / len(cells)


def answer(cells):
    """The rule: ahead by 2.5 errors over the five kinds, each counted once, and behind by 2.5 at none."""
    lead, its = together([cells[k] for k in KINDS])
    if lead < BAR * its:
        return "no: V2 without the fitting stays"
    behind = [k for k in KINDS if cells[k][0] <= -BAR * cells[k][1]]
    return f"no: it is behind at {', '.join(behind)}" if behind else "YES: the council's version after the next one starts from V2 with the fitting"


def show(c):
    return f"{c[0]:+6.2f} ± {c[1]:4.2f}"


def read_tables(folders):
    by, paid = tables(folders)
    assert paid == f"pays={ASKED:.2f}", f"V2F's price is {ASKED:.2f}, and these tables were played at {paid}: they are never read"
    have, want = {k: len(x) for k, x in by.items()}, {k: sum(part[k] for part in PLANNED.values()) for k in KINDS}
    assert have == want, f"sessions {have}, and {want} are planned: nothing is read"
    print(f"sessions: {have}; V2F at {paid}\n\n{'bb/100':34} | " + " | ".join(f"{k:>13}" for k in KINDS) + f" | {'the five':>13} | the exam's 3")
    line = lambda name, cells: print(f"{name:34} | " + " | ".join(show(cells[k]) for k in KINDS) + f" | {show(together(list(cells.values())))} | {show(together([cells[k] for k in KINDS[:3]]))}")
    chosen = None
    for k, how in ((0, "chips"), (1, "priced")):
        if not any(x[1][k] for x in by["gut"].values()):
            continue
        for i, name in enumerate(("V2 over the plain file", "V2F over the plain file")):
            line(f"{name}, {how}", {kind: cell([x[i][k] for x in by[kind].values()]) for kind in KINDS})
        more = {kind: cell([x[1][k] - x[0][k] for x in by[kind].values()]) for kind in KINDS}
        line(f"V2F less V2, {how}", more)
        chosen = more if how == CHOOSES else chosen
    lead, its = together(list(chosen.values()))
    print(f"\nin errors: {lead / its:+.2f}; 95% from {lead - 1.96 * its:+.1f} to {lead + 1.96 * its:+.1f}; by kind " + ", ".join(f"{k} {c[0] / c[1]:+.1f}" for k, c in chosen.items()))
    print(f"\nTHE ANSWER: {answer(chosen)}")


def spread(priced, chips):
    by, _ = tables([priced])
    seconds = lambda folder, kind: mean(float(re.search(r"(\d+) sessions.*, (\d+) s", t)[2]) / float(re.search(r"(\d+) sessions", t)[1]) for t in (p.read_text() for p in Path(folder, "chips").glob(f"{kind}-*.txt")))
    for k, how, folder in ((1, "priced", priced), (0, "chips", chips)):
        sd = {kind: stdev([x[1][k] - x[0][k] for x in by[kind].values()]) for kind in KINDS}
        took = {kind: seconds(folder, kind) for kind in KINDS}
        print(f"{how:6}: " + ", ".join(f"{kind} {sd[kind]:.0f} ({took[kind]:.1f} s)" for kind in KINDS))
        # the sizes that need the fewest seconds for one error of the mean of five
        hours = sum(sd[x] * took[x] ** 0.5 for x in KINDS) ** 2 / 25 / 3600
        print(f"        an error of 1.0 takes {hours:.1f} hours; sessions " + ", ".join(f"{x} {sd[x] / took[x] ** 0.5 * sum(sd[y] * took[y] ** 0.5 for y in KINDS) / 25:.0f}" for x in KINDS))


if __name__ == "__main__":
    how, args = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if how == "slots":
        for slot, (s, h) in enumerate(slots(args[0], args[1], int(args[2]))):
            print(slot, s, h)
    elif how == "strikes":
        read = strikes(args[0])
        for (act, who), x in read.items():
            print(f"acted {act:6}, {who}: five open councils lose a hand: V2 {x['V2'][0]:+.3f} ± {x['V2'][1]:.3f}, V2F {x['V2F'][0]:+.3f} ± {x['V2F'][1]:.3f}; V2F less V2, by deals {x['more'][0]:+.3f} ± {x['more'][1]:.3f}")
        paid, worst, needs = price(read)
        print("the worst strike: " + ", ".join(f"{v} {' '.join(worst[v])}, by the planner's bound {needs[v]:.2f}" for v in worst) + f"\nV2F PAYS {paid:.2f}")
    elif how == "spread":
        spread(*args)
    elif how == "tables":
        read_tables(args)
    else:
        sys.exit(__doc__)
