"""The reader of the rented job council-1, written before its first counted hand (README.md, "How it is read")::

    python3 docs/research/runs/council/next_version/council_1/read.py DIR [--exam-sessions 1000]      # DIR: the job's results, after-*

It says which form is chosen, whether that one goes on to the sealed people, and how likely the exam's three weak kinds would show a clear win. It reads a part only when all of it is there.
bb/100 of our seat, except the strikes: big blinds a hand. One standard error after the ±."""
import csv
import glob
import json
import math
import os
import random
import sys
from collections import defaultdict
from statistics import mean, stdev
from typing import Dict, List, Optional, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "kit"))

import sums  # noqa: E402

Fig = Tuple[float, float]
Rows = Dict[str, Dict[int, Dict[str, float]]]       # by form, by session: played, priced (both minus the plain file on the same cards)
TODAY = "V0"
KINDS = ("formula", "amateur", "learned", "gut")
IN_THE_EXAM = KINDS[:3]
CALLED = {"formula": "formula", "amateur": "amateur", "learned": "learned", "gut": "blind kind", "folk": "real people"}
PLAYED = {"price": 16, "gave": 4000, "acting": 60, "calling": 400, "weak": 160, "folk": 600, "strong": 2000}      # what kit/play.py plays: with less, nothing is read
CLEAR, AHEAD = 2.5, 1.0         # errors: over today's council, and of V2 over V1
TRICK, STRONG = 5.0, -1.0       # the upper 95% bound of the best trick stays below; what the council adds among strong strangers, less two errors, stays above
EXAM_SESSIONS = 1000            # a weak kind and test, as a council had in its own exam read in one step (COUNCIL_SESSIONS in tools/exam/make_config.py)
LIMIT, Z95 = -2.0, 1.96         # the exam: at no single weak kind may the lower bound of both tests together be under it


def show(x: Fig, n: int = 1) -> str:
    return f"{x[0]:+.{n}f} ± {x[1]:.{n}f}"


def z(x: Fig) -> float:
    return x[0] / x[1] if x[1] else 0.0


def path(folder: str, step: str, name: str) -> str:
    return os.path.join(folder, f"after-{step}--{name}")


# --- step 1 -------------------------------------------------------------------------------------------------

def prices(folder: str) -> Optional[Dict[str, dict]]:
    at = path(folder, "price", "price.json")
    if not os.path.exists(at):
        return None
    with open(at, encoding="utf-8") as f:
        return json.load(f)


def price_lines(got: Dict[str, dict]) -> List[str]:
    out = ["| Five open councils lose a hand, big blinds | " + " | ".join(f"`{a}`" for a in sums.ATTACKERS) + " | An open hand costs a faker | The safe price | Its price |", "| --- " * (len(sums.ATTACKERS) + 4) + "|"]
    for n, x in got.items():
        out.append(f"| {n} | " + " | ".join(show(x["attackers"][a]["loses"], 3) for a in sums.ATTACKERS) + f" | {5 * x['price']:.2f} | {x['safe price']:.2f} | **{x['price']:.2f}** |")
    x = got[TODAY]
    paid, (loss, e) = 5 * x["price"], x["loses"]
    out += ["", f"Today's council, on this file: a strike brings {loss:+.3f} ± {e:.3f} and costs {paid:.2f}. " + (
        "**Its price holds by two errors.**" if loss + 2 * e <= paid else "**A strike pays for itself, by two errors.**" if loss - 2 * e > paid else "Its price is inside two errors of what a strike brings, so it neither clearly holds nor clearly fails.")]
    return out


# --- the best trick on paper ----------------------------------------------------------------------------------

def tricks(folder: str, form: dict, name: str) -> List[Tuple[float, float, str]]:
    """Every way of acting weak against a form at its price: what it is worth over a session, its error, and how."""
    truly: Dict[str, Dict[str, List[float]]] = defaultdict(lambda: defaultdict(list))
    with open(path(folder, "trick", "gave.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            truly[r["who"].replace(":", "")][r["session"]].append(float(r["gift"]))
    out, loss, pays = [], tuple(form["loses"]), form["price"]
    for who, by in truly.items():
        assert len(by) == PLAYED["gave"], f"{who}: {len(by)} sessions"
        told = sums.councils(path(folder, "trick", f"odds-{name}-{who}.txt"), pays)
        for hands in (3, 5, 10, 20):
            every = [c for (_, h), x in told.items() if h == hands for c in x]
            assert len(every) == 5 * PLAYED["acting"], f"{who}: {len(every)} councils"
            gave = [sum(x[:hands]) for x in by.values()]
            worth, wrong, rounds, first, _ = sums.over_a_session(loss, gave, every, hands)     # type: ignore[arg-type]
            out.append((worth, wrong, f"{who[:-1]} {who[-1]}, {hands} hands, {rounds} rounds, the first buys {first:.0f} open hands"))
    told = sums.councils(path(folder, "trick", f"odds-{name}-calls.txt"), pays)
    with open(path(folder, "trick", f"chips-{name}.txt"), encoding="utf-8") as f:
        chips = {int(x[0]): list(map(float, x[1:])) for x in map(str.split, f)}
    assert len(chips) == PLAYED["calling"], f"{len(chips)} sessions of calling"
    for k, hands in enumerate((3, 5, 10)):
        bought = {s: mean(sums.covered(c, sums.HANDS - hands) for c in told[s, hands]) for s in chips}
        worth = [(loss[0] * bought[s] + x[k]) / 3 for s, x in chips.items()]
        out.append((mean(worth), math.hypot(sums.error(worth), loss[1] * mean(bought.values()) / 3), f"calls everything for {hands} hands, which buys {mean(bought.values()):.0f} open hands"))
    return out


def trick_lines(all_: Dict[str, List[tuple]]) -> List[str]:
    out = ["| The best trick on paper, bb/100 over a session | By its figure | The highest upper 95% bound | Is the form safe? |", "| --- | --- | --- | --- |"]
    for n, rows in all_.items():
        best, top = max(rows), max(rows, key=lambda x: x[0] + Z95 * x[1])
        out.append(f"| {n} | {show(best[:2])} ({best[2]}) | {bound(rows):+.1f} ({top[2]}) | {'Yes' if bound(rows) < TRICK else '**No**'}, {TRICK:g} is the bar |")
    return out


def bound(rows: List[tuple]) -> float:
    return max(m + Z95 * e for m, e, _ in rows)


# --- fresh tables ---------------------------------------------------------------------------------------------

def rows(files: List[str], names: List[str]) -> Tuple[Rows, int]:
    """The rows of `room` or `lab`: the plain file first, then the forms in their order."""
    out: Rows = {n: {} for n in names}
    illegal = 0
    for p in files:
        with open(p, newline="", encoding="utf-8") as f:
            by = defaultdict(list)
            for r in csv.DictReader(f):
                by[int(r["session"])].append(r)
        for s, x in by.items():
            assert [r["arm"] == "plain" for r in x] == [True] + [False] * len(names) and s not in out[names[0]], f"{p}: other arms, or a session twice"
            illegal += sum(int(r["illegal"]) for r in x)
            for n, r in zip(names, x[1:]):
                out[n][s] = {"played": float(r["played"]) - float(x[0]["played"]), "priced": float(r["priced"]), "changed": float(r["changed"]) / max(1.0, float(r["moves"]))}
    return out, illegal


def folk(files: List[str], names: List[str]) -> Tuple[Rows, int]:
    out: Rows = {n: {} for n in names}
    illegal = 0
    for p in files:
        with open(p, encoding="utf-8") as f:
            for x in map(json.loads, f):
                *ours, plain = x["bb_per_100"]
                assert len(ours) == len(names) and x["session"] not in out[names[0]], f"{p}: other arms, or a table twice"
                illegal += sum(x["illegal"])
                for n, v in zip(names, ours):
                    out[n][x["session"]] = {"played": v - plain}
    return out, illegal


def fresh(folder: str, names: List[str]) -> Tuple[Dict[str, Rows], int]:
    """By place. Priced where the program can price (the four kinds), chips at the real people."""
    got = {k: rows(glob.glob(path(folder, "fresh", f"{k}.csv")), names) for k in KINDS}
    got["folk"] = folk(sorted(glob.glob(path(folder, "fresh", "folk-*.jsonl"))), names)
    for k, (x, _) in got.items():
        n = PLAYED["folk" if k == "folk" else "weak"]
        assert all(sorted(v) == list(range(n)) for v in x.values()), f"{k}: {len(x[names[0]])} of {n} tables"
    return {k: x for k, (x, _) in got.items()}, sum(i for _, i in got.values())


def by_table(at: Dict[str, Rows], a: str, b: Optional[str], what: str) -> Dict[str, Fig]:
    """At each place: a form minus another (or minus the plain file), table by table."""
    w = {k: "played" if k == "folk" else what for k in at}
    return {k: sums.fig([x[a][s][w[k]] - (x[b][s][w[k]] if b else 0.0) for s in sorted(x[a])]) for k, x in at.items()}


def together(x: Dict[str, Fig], share: Dict[str, float]) -> Fig:
    return sum(share[k] * x[k][0] for k in share), math.sqrt(sum((share[k] * x[k][1]) ** 2 for k in share))


FIGURE = {**{k: 1 / 8 for k in KINDS}, "folk": 1 / 2}       # **the figure that chooses:** half the plain mean of the four kinds, half the real people
FOUR, THREE = {k: 1 / 4 for k in KINDS}, {k: 1 / 3 for k in IN_THE_EXAM}


def chosen(at: Dict[str, Rows], names: List[str]) -> str:
    """V1, unless a later form's figure is ahead of the chosen one's by an error or more: fewer parts are better."""
    best = names[1]
    for n in names[2:]:
        if z(together(by_table(at, n, best, "priced"), FIGURE)) >= AHEAD:
            best = n
    return best


def goes_on(at: Dict[str, Rows], who: str) -> Tuple[bool, List[str]]:
    d = by_table(at, who, TODAY, "priced")
    f = together(d, FIGURE)
    behind = [CALLED[k] for k, x in d.items() if z(x) <= -CLEAR]
    why = [f"its figure is {show(f)} ahead of today's council, {z(f):+.1f} errors, and {CLEAR:g} are asked"] + ([f"it is behind today's council by {CLEAR:g} errors or more at: {', '.join(behind)}"] if behind else ["at none of the five places it is behind today's council by 2.5 errors"])
    return z(f) >= CLEAR and not behind, why


def fresh_lines(at: Dict[str, Rows], names: List[str]) -> List[str]:
    places = [*KINDS, "folk"]
    head = "| {} | " + " | ".join(CALLED[k] for k in places) + " | **The figure that chooses** | The four kinds | The exam's three |"

    def line(what: str, x: Dict[str, Fig]) -> str:
        f = together(x, FIGURE)
        return f"| {what} | " + " | ".join(show(x[k]) for k in places) + f" | **{show(f)}** | {show(together(x, FOUR))} | {show(together(x, THREE))} |"
    out = [head.format("bb/100 more than the plain file"), "| --- " * 9 + "|"] + [line(n, by_table(at, n, None, "priced")) for n in names]
    out += ["", head.format("On the same cards"), "| --- " * 9 + "|"]
    for what, said in (("priced", ""), ("played", ", all in chips")):
        out += [line(f"{a} minus {b}{said}", by_table(at, a, b, what)) for a, b in [*((n, TODAY) for n in names[1:]), *((n, names[1]) for n in names[2:])]]
    share = {n: mean(v["changed"] for k in KINDS for v in at[k][n].values()) for n in names}
    return out + ["", "At the four kinds the moves are priced (each move that isn't the file's is played out against it), which is quieter than chips. At the real people it is chips. Moves that aren't the file's, at the four kinds: "
                  + ", ".join(f"{n} {v:.1%}" for n, v in share.items()) + "."]


# --- the chance that the exam sees it ------------------------------------------------------------------------------

def chance(at: Dict[str, Rows], who: str, sessions: int, repeats: int = 40000) -> Tuple[float, float]:
    """What the exam would say about ``who`` against today's council on the same file: a clear win at its three weak kinds together, 2.5 errors in each of two tests; and that, with no
    single kind under the exam's limit. The truth is drawn around what was measured here, with its error; the exam's errors come from the spread of its own unit, a session's chips."""
    d, rng = by_table(at, who, TODAY, "priced"), random.Random(1)
    e = {k: stdev([at[k][who][s]["played"] - at[k][TODAY][s]["played"] for s in at[k][who]]) / math.sqrt(sessions) for k in IN_THE_EXAM}
    whole = math.sqrt(sum(x ** 2 for x in e.values())) / 3
    wins = passes = 0
    for _ in range(repeats):
        true = {k: rng.gauss(*d[k]) for k in IN_THE_EXAM}
        tests = [{k: rng.gauss(true[k], e[k]) for k in IN_THE_EXAM} for _ in range(2)]
        won = all(mean(t.values()) >= CLEAR * whole for t in tests)
        wins += won
        passes += won and all((tests[0][k] + tests[1][k]) / 2 - Z95 * e[k] / math.sqrt(2) > LIMIT for k in IN_THE_EXAM)
    return wins / repeats, passes / repeats


def chance_lines(at: Dict[str, Rows], who: str, sessions: int) -> Tuple[float, List[str]]:
    sizes = sorted({500, 1000, 2000, 4000, sessions})
    got = {n: chance(at, who, n) for n in sizes}
    p = got[sessions][0]
    out = [f"**The exam's three weak kinds would show a clear win of {who} over today's council with a chance of {p:.2f}** at {sessions:,} sessions a kind and test. " + (
        "The rule asks for one half, so the exam may be bought." if p >= 0.5 else "The rule asks for one half, so the exam isn't bought at that size, and the owner gets the question about real people as a fourth kind."), "",
        "| Sessions a kind and test | " + " | ".join(f"{n:,}" for n in sizes) + " |", "| --- " * (len(sizes) + 1) + "|", "| A clear win in both tests | " + " | ".join(f"{got[n][0]:.2f}" for n in sizes) + " |",
        "| The same, and no single kind under the exam's limit | " + " | ".join(f"{got[n][1]:.2f}" for n in sizes) + " |"]
    return p, out


# --- strong strangers -----------------------------------------------------------------------------------------------

def strong(folder: str, names: List[str]) -> Tuple[Dict[str, Dict[str, Fig]], Dict[str, float], int]:
    got, illegal = rows(sorted(glob.glob(path(folder, "strong", "strong-*.csv"))), names)
    assert all(sorted(v) == list(range(PLAYED["strong"])) for v in got.values()), f"strong strangers: {len(got[names[0]])} of {PLAYED['strong']} sessions"
    return {n: {w: sums.fig([v[s][w] for s in sorted(v)]) for w in ("played", "priced")} for n, v in got.items()}, {n: mean(x["changed"] for x in v.values()) for n, v in got.items()}, illegal


def holds(x: Dict[str, Fig]) -> bool:
    return all(m - 2 * e > STRONG for m, e in x.values())


def strong_lines(got: Dict[str, Dict[str, Fig]], changed: Dict[str, float]) -> List[str]:
    out = [f"| The council minus the plain file among five strong strangers, {PLAYED['strong']:,} sessions | Chips | Priced | The lower of the two, less two errors | Its moves that aren't the file's | Does it hold? |", "| --- " * 6 + "|"]
    return out + [f"| {n} | {show(x['played'], 2)} | {show(x['priced'], 2)} | {min(m - 2 * e for m, e in x.values()):+.2f} | {changed[n]:.2%} | {'Yes' if holds(x) else '**No**'}, {STRONG:g} is the bar |" for n, x in got.items()]


# --- the page ------------------------------------------------------------------------------------------------------------

def page(folder: str, sessions: int = EXAM_SESSIONS) -> str:
    got = prices(folder)
    if got is None:
        return "**Nothing to read yet:** the price isn't there."
    names, illegal, out, missing, who = list(got), 0, [], [], None
    no: List[str] = []

    def part(title: str, make) -> object:
        """One part, or a line that says what is missing."""
        try:
            x, lines = make()
        except (AssertionError, FileNotFoundError, KeyError, IndexError) as e:
            missing.append(title)
            out.extend([f"## {title}", "", f"**Not yet:** {str(e).split(':')[-1].strip() or type(e).__name__}.", ""])
            return None
        out.extend([f"## {title}", "", *lines, ""])
        return x
    part("What an open hand brings, and the price", lambda: (None, price_lines(got)))
    paper = part("The best trick on paper", lambda: (lambda x: (x, trick_lines(x)))({n: tricks(folder, got[n], n) for n in names}))
    at = part("Fresh weak tables", lambda: (lambda x: (x, fresh_lines(x[0], names)))(fresh(folder, names)))
    if at:
        illegal += at[1]        # type: ignore[index]
        safe = [names[0], *(n for n in names[1:] if not paper or bound(paper[n]) < TRICK)]      # type: ignore[index]
        if len(safe) > 1:
            who = chosen(at[0], safe)       # type: ignore[index]
            ok, why = goes_on(at[0], who)       # type: ignore[index]
            no += [] if ok else why
            out += [f"**Chosen: {who}.** Does it go on? {'Yes' if ok else 'No'}: {'; '.join(why)}.", ""]
            _, lines = chance_lines(at[0], who, sessions)       # type: ignore[index]
            out += ["## Would the exam see it?", "", *lines, ""]
        else:
            no.append("no new form is safe on paper")
    among = part("Among strong strangers", lambda: (lambda x: (x, strong_lines(x[0], x[1])))(strong(folder, names)))
    if among:
        illegal += among[2]     # type: ignore[index]
        if who and not holds(among[0][who]):        # type: ignore[index]
            no.append(f"{who} doesn't hold among strong strangers")
    said = (f"**ILLEGAL MOVES: {illegal}.** Nothing here counts before that is understood." if illegal else f"**No answer yet.** Missing: {'; '.join(missing)}." if missing else
            f"**STOP: today's council stays, and the sealed people stay shut.** {'; '.join(no)}." if no else
            f"**GO ON: {who} (`{got[who]['words']}`) passes the price, the trick, the fresh tables and the strong strangers.** The sealed people may be read next.")     # type: ignore[index]
    return "\n".join(["# council-1: the next council on the real file", "", said, "", *out]).rstrip()


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0].startswith("-"):
        raise SystemExit(__doc__)
    print(page(os.path.expanduser(args[0]), int(args[2]) if len(args) == 3 and args[1] == "--exam-sessions" else EXAM_SESSIONS))
