"""The reader of the rented job council-2, written before its first counted hand (README.md, "How it is read")::

    python3 docs/research/runs/council/next_version/council_2/read.py DIR      # DIR: the job's results, after-*

It says which form is chosen, whether that one goes on to the sealed people, and how likely the exam's three weak kinds would show a clear win. It reads a part only when all of it is there.
bb/100 of our seat, except the strikes: big blinds a hand. One standard error after the ±."""
import csv
import glob
import json
import math
import os
import random
import re
import subprocess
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
PLAYED = {"price": 16, "gave": 4000, "acting": 60, "calling": 400, "exam": 600, "weak": 160, "folk": 600, "strong": 2000}      # what kit/play.py plays: with less, nothing is read
PLANNER = "planner's price"
CLEAR, AHEAD = 2.5, 1.0         # errors: over today's council, and of a later new form over V1
STRONG = -1.0                   # what the council adds among strong strangers, less two errors, stays above (the trick's bar: kit/sums.py)
EXAM_SESSIONS = 1800            # a weak kind and test, as the fourth exam has it for two councils (TWO_COUNCILS in tools/exam/make_config.py)
FOURTH = os.path.join(HERE, *[".."] * 4, "exam", "fourth", "chances.py")     # the fourth exam's own sum, with the exam's own reader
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
    out = ["| Five open councils lose a hand, big blinds | " + " | ".join(f"`{a}`" for a in sums.ATTACKERS) + " | An open hand costs a faker | The old safe price | The planner's price | Its price |",
           "| --- " * (len(sums.ATTACKERS) + 5) + "|"]
    for n, x in got.items():
        planner = f"{x[PLANNER]:.2f}" if x[PLANNER] is not None else f"none up to {sums.HIGHEST / 100:.2f}"
        out.append(f"| {n} | " + " | ".join(show(x["attackers"][a]["loses"], 3) for a in sums.ATTACKERS) + f" | {5 * x['price']:.2f} | {x['safe price']:.2f} | {planner} | **{x['price']:.2f}** |")
    out += ["", f"A new form plays at the higher of the two prices, and today's council keeps its own. Notes of its own for the strikes: {', '.join(sorted({x['notes'] for x in got.values()}))}. "
            "The accounts, as (credit, may it go below 0): " + "; ".join(f"{n} ({sums.account(x['words'])[0]:g}, {'yes' if sums.account(x['words'])[1] else 'no'})" for n, x in got.items()) + "."]
    x = got[TODAY]
    paid, (loss, e) = 5 * x["price"], x["loses"]
    out += ["", f"Today's council, on this file: a strike brings {loss:+.3f} ± {e:.3f} and costs {paid:.2f}. " + (
        "**Its price holds by two errors.**" if loss + 2 * e <= paid else "**A strike pays for itself, by two errors.**" if loss - 2 * e > paid else "Its price is inside two errors of what a strike brings, so it neither clearly holds nor clearly fails.")]
    return out


# --- the best trick on paper ----------------------------------------------------------------------------------

def acting(folder: str, form: dict, name: str) -> List[sums.Trick]:
    """Acting weak for a while, and then striking."""
    return sums.tricks(lambda n: path(folder, "trick", n), form, name, PLAYED["gave"], PLAYED["acting"], PLAYED["calling"])


def plans(form: dict) -> List[sums.Trick]:
    """The planner's, at the form's price and with its account, as the machine worked them out."""
    return [tuple(x) for x in form["plans"]]        # type: ignore[misc]


def tricks(folder: str, form: dict, name: str) -> List[sums.Trick]:
    """Every trick on paper, the planner's too."""
    return acting(folder, form, name) + plans(form)


def playing(folder: str, got: Dict[str, dict]) -> List[str]:
    """The forms that the later steps played: today's, and the new ones that neither kind of trick has put out."""
    return [n for n in got if n == TODAY or sums.safe(tricks(folder, got[n], n))]


def trick_lines(all_: Dict[str, List[tuple]], got: Dict[str, dict]) -> List[str]:
    out = []
    for title, by in (("The best way to act weak first, bb/100 over a session", all_), ("Somebody who plans the whole session around the account", {n: plans(got[n]) for n in all_})):
        out += [f"| {title} | By its figure | The highest upper 95% bound | Is the form safe? |", "| --- | --- | --- | --- |"]
        for n, rows in by.items():
            best, top = max(rows), max(rows, key=lambda x: x[0] + sums.Z95 * x[1])
            out.append(f"| {n} | {show(best[:2])} ({best[2]}) | {sums.bound(rows):+.1f} ({top[2]}) | {'Yes' if sums.safe(rows) else '**No**'}, {sums.TRICK:g} is the bar |")
        out.append("")
    return out[:-1]


# --- fresh tables ---------------------------------------------------------------------------------------------

def per_100(r: Dict[str, str], what: str) -> float:
    """A row's figure in bb/100. `lab` writes bb/100; `room` writes the big blinds of the whole session, and beside them those of its three parts."""
    return float(r[what]) * (100 / int(r["hands"]) if f"{what}_1" in r else 1.0)


def rows(files: List[str], names: List[str]) -> Tuple[Rows, int]:
    """The rows of `room` or `lab`: the plain file first, then the forms in their order. All in bb/100."""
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
                out[n][s] = {"played": per_100(r, "played") - per_100(x[0], "played"), "priced": per_100(r, "priced"), "changed": float(r["changed"]) / max(1.0, float(r["moves"]))}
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


def chosen(at: Dict[str, Rows], names: List[str], seen: Optional[Dict[str, float]] = None) -> Tuple[str, str]:
    """``names``: today's, and the new forms that are safe. The first new one, unless a later form's figure is ahead of the chosen one's by an error or more; or unless the exam wouldn't see the chosen one (``seen``, its chance under one half) and would
    see the later one, whose figure isn't behind. And why."""
    best, why = names[1], f"{names[1]} is the first new form that is safe"
    for n in names[2:]:
        d = together(by_table(at, n, best, "priced"), FIGURE)
        if z(d) >= AHEAD:
            why = f"{n}'s figure is {show(d)} ahead of {best}'s, {z(d):.1f} errors, and {AHEAD:g} is asked"
        elif seen and seen[best] < 0.5 <= seen[n] and d[0] >= 0:
            why = f"the exam wouldn't see {best} ({seen[best]:.2f}) and would see {n} ({seen[n]:.2f}), whose figure isn't behind ({show(d)})"
        else:
            why += f"; {n}'s figure is {show(d)} against {best}'s, {z(d):+.1f} errors, and {AHEAD:g} is asked"
            continue
        best = n
    return best, why


def stops(x: Fig) -> bool:
    """**What stops a form at one kind:** it is behind today's council there by 2.5 errors, neither sooner nor later. Rule 1 of V2's own lab test says the same (../../planner/V2_TEST.md)."""
    return z(x) <= -CLEAR


def goes_on(at: Dict[str, Rows], who: str) -> Tuple[bool, List[str]]:
    d = by_table(at, who, TODAY, "priced")
    f = together(d, FIGURE)
    behind = [CALLED[k] for k, x in d.items() if stops(x)]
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
        out += [line(f"{a} minus {b}{said}", by_table(at, a, b, what)) for a, b in [*((n, TODAY) for n in names[1:]), *((n, m) for i, n in enumerate(names) for m in names[1:i])]]
    share = {n: mean(v["changed"] for k in KINDS for v in at[k][n].values()) for n in names}
    return out + ["", "At the four kinds the moves are priced (each move that isn't the file's is played out against it), which is quieter than chips. At the real people it is chips. Moves that aren't the file's, at the four kinds: "
                  + ", ".join(f"{n} {v:.1%}" for n, v in share.items()) + "."]


def stop_lines(at: Dict[str, Rows], names: List[str]) -> List[str]:
    """By kind and new form: is it a stop? For the forms that aren't chosen too, though only the chosen one's answer counts."""
    places = [*KINDS, "folk"]
    out = [f"**What counts as a stop, at each of the five kinds alone: {CLEAR:g} errors or more behind today's council on the same cards.** Less than that is none, however large the figure. It is the bar of rule 1 in V2's own lab test.", "",
           "| Errors ahead of today's council, or behind | " + " | ".join(CALLED[k] for k in places) + f" | The figure that chooses, {CLEAR:g} are asked | Does it hold here? |", "| --- " * 8 + "|"]
    for n in names[1:]:
        d = by_table(at, n, TODAY, "priced")
        out.append(f"| {n} | " + " | ".join(f"{z(d[k]):+.1f}, " + ("**a stop**" if stops(d[k]) else "no stop") for k in places) + f" | {z(together(d, FIGURE)):+.1f} | {'Yes' if goes_on(at, n)[0] else '**No**'} |")
    return out


# --- the chance that the exam sees it ------------------------------------------------------------------------------

def exam_kinds(folder: str, names: List[str]) -> Tuple[Dict[str, Dict[str, List[float]]], int]:
    """Each new form minus today's council at the exam's three weak kinds, played as the exam plays them, session by session."""
    out: Dict[str, Dict[str, List[float]]] = {n: {} for n in names[1:]}
    illegal = 0
    for k in IN_THE_EXAM:
        with open(path(folder, "exam-kinds", f"{k}.json"), encoding="utf-8") as f:
            x = json.load(f)
        assert len(x["kept"]) == len(names) and all(len(v) == PLAYED["exam"] for v in x["kept"]), f"{k}: {len(x['kept'][0])} of {PLAYED['exam']} sessions"
        illegal += sum(x["illegal"])
        for n, ours in zip(names[1:], x["kept"][1:]):
            out[n][k] = [a - b for a, b in zip(ours, x["kept"][0])]
    return out, illegal


def chance(d: Dict[str, List[float]], sessions: int = EXAM_SESSIONS, repeats: int = 40000) -> Tuple[float, float]:
    """What the exam would say of these differences at so many sessions a kind and test: a clear win at the three kinds together, 2.5 errors in each of two tests; and that, **with no
    single kind under the exam's limit**. The truth is drawn kind by kind around what was measured, with its error; the exam's own errors come from the spread of the same sessions."""
    rng, seen = random.Random(1), {k: sums.fig(x) for k, x in d.items()}
    e = {k: stdev(x) / math.sqrt(sessions) for k, x in d.items()}
    whole = math.sqrt(sum(x ** 2 for x in e.values())) / 3
    wins = passes = 0
    for _ in range(repeats):
        true = {k: rng.gauss(*seen[k]) for k in d}
        tests = [{k: rng.gauss(true[k], e[k]) for k in d} for _ in range(2)]
        won = all(mean(t.values()) >= CLEAR * whole for t in tests)
        wins += won
        passes += won and all((tests[0][k] + tests[1][k]) / 2 - Z95 * e[k] / math.sqrt(2) > LIMIT for k in d)
    return wins / repeats, passes / repeats


def by_the_fourth(d: Dict[str, List[float]]) -> Optional[float]:
    """The same chance by the fourth exam's own program, if this checkout has it (claude/exam-four-1): the figures by kind with their errors go through the exam's own reader."""
    if not os.path.isfile(FOURTH):
        return None
    words = [f"{k}={m:+.3f}±{e:.3f}" for k, (m, e) in ((k, sums.fig(x)) for k, x in d.items())]
    said = subprocess.run([sys.executable, FOURTH, "by-kind", *words], capture_output=True, text=True, check=True).stdout
    return float(next(x for x in said.splitlines() if x.startswith("Adopted, with their errors:")).rsplit(" ", 1)[1])


def chances(got: Dict[str, Dict[str, List[float]]]) -> Tuple[Dict[str, float], str]:
    """By form, the chance that decides, and whose sum it is: the fourth exam's own if it is here, else ours."""
    theirs = {n: by_the_fourth(d) for n, d in got.items()}
    if None not in theirs.values():
        return theirs, "by the fourth exam's own program"       # type: ignore[return-value]
    return {n: chance(d)[1] for n, d in got.items()}, "by this page's own sum (the fourth exam's program isn't in this checkout)"


def chance_lines(got: Dict[str, Dict[str, List[float]]], decides: Dict[str, float], whose: str) -> List[str]:
    out = [f"**A chance of one half or more buys the exam,** counted kind by kind, {whose}, at {EXAM_SESSIONS:,} sessions a kind and test.", "",
           f"| Minus today's council, all four kinds of model in each, {PLAYED['exam']} sessions a kind | " + " | ".join(IN_THE_EXAM) + " | The mean of the three | A clear win, by our sum | And no kind under the limit, by our sum | **The chance that decides** |", "| --- " * 8 + "|"]
    for n, d in got.items():
        seen, (wins, passes) = {k: sums.fig(x) for k, x in d.items()}, chance(d)
        out.append(f"| {n} | " + " | ".join(show(seen[k]) for k in IN_THE_EXAM) + f" | {show(together(seen, THREE))} | {wins:.2f} | {passes:.2f} | **{decides[n]:.2f}, {'yes' if decides[n] >= 0.5 else 'no'}** |")
    return out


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


# --- decision speed: reported, never a gate (docs/research/README.md) ---------------------------------------------------

STREETS = ("preflop", "flop", "turn", "river")
Times = Tuple[List[float], str]       # the middle decision, 95%, 99% and the slowest in milliseconds, and what stands behind them


def speeds(said: str, names: List[str]) -> Tuple[str, Dict[str, Dict[str, Times]]]:
    """What `lab` prints: how slow counts as slow, and by form (the plain file first) and street its times. Arms are told by their order."""
    head, by_street = said.split("one decision, in milliseconds:")[1].split("the same by street")
    guard = re.search(r"how many above (\d+)", head)[1]      # type: ignore[index]
    line = re.compile(r"\s(\d+\.\d+)\s+(\d+\.\d+)\s+(\d+\.\d+)\s+(\d+\.\d+)  (.*)$")
    every, streets = ([line.search(x) for x in part.splitlines()[1:] if x.strip()] for part in (head, by_street))
    who = ["plain", *names]
    assert len(every) == len(who) and len(streets) == 4 * len(who), "other arms than forms"
    read_ = lambda m: ([float(m[i]) for i in range(1, 5)], m[5].strip())       # noqa: E731
    return guard, {n: {"all": read_(every[i]), **{s: read_(streets[4 * i + k]) for k, s in enumerate(STREETS)}} for i, n in enumerate(who)}


def speed_lines(folder: str, names: List[str]) -> List[str]:
    files = sorted(glob.glob(path(folder, "strong", "strong-*.txt")))
    if not files:
        return ["The speeds aren't there."]
    got = []
    for p in files:
        with open(p, encoding="utf-8") as f:
            got.append(speeds(f.read(), names))
    guard, blocks = got[0][0], [x for _, x in got]
    out = [f"Milliseconds a decision among strong strangers, on the rented machine with a decision on every one of its threads at once. {len(blocks)} blocks of sessions, each figure the slower block's.", "",
           f"| | The middle one | 95% | 99% | The slowest | Above {guard} ms | The time was up | Decisions |", "| --- " * 8 + "|"]
    for n in ("plain", *names):
        for s in ("all", *STREETS):
            times = [f"{max(b[n][s][0][i] for b in blocks):.{3 if i == 0 else 1}f}" for i in range(4)]
            if s == "all":
                slow, up, of = (sum(int(re.search(r"(\d+) and (\d+) of (\d+)", b[n][s][1])[k]) for b in blocks) for k in (1, 2, 3))      # type: ignore[index]
                more = [f"{slow:,}", f"{up:,}", f"{of:,}"]
            else:
                more = ["", "", f"{sum(int(b[n][s][1]) for b in blocks):,}"]
            out.append(f"| {('The plain file' if n == 'plain' else n) if s == 'all' else '... ' + s} | " + " | ".join([*times, *more]) + " |")
    return out + ["", "No council here has a time limit, so there is no fallback and no deadline to miss. The program doesn't tell pots of two players from larger ones, so that split is left out."]


# --- the page ------------------------------------------------------------------------------------------------------------

def page(folder: str) -> str:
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
    paper = part("The best trick on paper", lambda: (lambda x: (x, trick_lines(x, got)))({n: acting(folder, got[n], n) for n in names}))
    out_of_it = {n: f"the best way to act weak first may be worth more than {sums.TRICK:g} against {n}" for n in names[1:] if paper and not sums.safe(paper[n])}      # type: ignore[index]
    out_of_it = {**{n: f"somebody who plans the whole session may win more than {sums.TRICK:g} from {n}" for n in names[1:] if not sums.safe(plans(got[n]))}, **out_of_it}
    names = [n for n in names if n not in out_of_it]
    no += out_of_it.values() if len(names) == 1 else []
    if len(names) > 1:
        def in_the_exam() -> tuple:
            by_form, wrong = exam_kinds(folder, names)
            decides, whose = chances(by_form)
            return (decides, wrong), chance_lines(by_form, decides, whose)
        kinds = part("Would the exam see it?", in_the_exam)
        illegal += kinds[1] if kinds else 0     # type: ignore[index]
        at = part("Fresh weak tables", lambda: (lambda x: (x, [*fresh_lines(x[0], names), "", *stop_lines(x[0], names)]))(fresh(folder, names)))
        if at:
            illegal += at[1]        # type: ignore[index]
        if at and kinds:
            who, reason = chosen(at[0], names, kinds[0])        # type: ignore[index]
            reason += "".join(f"; {why}, so {n} is out" for n, why in out_of_it.items())
            ok, why = goes_on(at[0], who)       # type: ignore[index]
            no += [] if ok else why
            out += [f"**Chosen: {who}.** Why: {reason}. Does it go on? {'Yes' if ok else 'No'}: {'; '.join(why)}.", ""]
        among = part("Among strong strangers", lambda: (lambda x: (x, strong_lines(x[0], x[1])))(strong(folder, names)))
        if among:
            illegal += among[2]     # type: ignore[index]
            if who and not holds(among[0][who]):        # type: ignore[index]
                no.append(f"{who} doesn't hold among strong strangers")
            try:
                out += ["## Decision speed", "", "Reported, never a gate.", "", *speed_lines(folder, names), ""]
            except (AssertionError, IndexError, TypeError, ValueError) as e:       # no answer hangs on it
                out += [f"The speeds can't be read: {e}.", ""]
    said = (f"**ILLEGAL MOVES: {illegal}.** Nothing here counts before that is understood." if illegal else f"**No answer yet.** Missing: {'; '.join(missing)}." if missing else
            f"**STOP: today's council stays, and the sealed people stay shut.** {'; '.join(no)}." if no else
            f"**GO ON: {who} (`{got[who]['words']}`) passes the price, the trick, the fresh tables and the strong strangers.** The sealed people may be read next. "
            f"The exam would {'see it' if kinds[0][who] >= 0.5 else 'NOT see it often enough to be bought'}, with a chance of {kinds[0][who]:.2f}.")     # type: ignore[index]
    return "\n".join(["# council-2: the next council on the real file", "", said, "", *out]).rstrip()


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) != 1 or args[0].startswith("-"):
        raise SystemExit(__doc__)
    print(page(os.path.expanduser(args[0])))
