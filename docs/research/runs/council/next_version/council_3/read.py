"""The reader of the rented job council-3, written before its first counted hand (README.md, "How it is read")::

    python3 docs/research/runs/council/next_version/council_3/read.py DIR      # DIR: the job's results, after-*

Its first line says for which council the exam is bought: THE EXAM IS FOR T, or V; NOBODY; or NOT YET, and what is missing. Which kinds of weak players are honest hangs on whom the second
file practised with, and that stands in lab.json. bb/100 of our seat, except strikes and prices: big blinds a hand. One standard error after the ±."""
import csv
import glob
import importlib.util
import json
import math
import os
import re
import subprocess
import sys
from collections import defaultdict
from statistics import mean, stdev
from typing import Callable, Dict, List, Optional, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "kit"))

import sums  # noqa: E402


def module(name: str, *where: str):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, *where))
    m = importlib.util.module_from_spec(spec)       # type: ignore[arg-type]
    spec.loader.exec_module(m)                      # type: ignore[union-attr]
    return m


OLD = module("council_2_read", "..", "council_2", "read.py")
show, z, path, speed_lines, Fig = OLD.show, OLD.z, OLD.path, OLD.speed_lines, Tuple[float, float]
TODAY, CALLED = "V0", OLD.CALLED
KINDS, IN_THE_EXAM = ("formula", "amateur", "learned", "folk", "gut"), ("formula", "amateur", "learned")
PLAYED = {"fresh": 240, "strong": 400, "strong-b": 400, "alone": 100000, "seats": 750, "turned": 300, "exam": 1200}      # what kit/play.py plays: with less, nothing is read
CLEAR, LEAD = 2.5, 3.0          # errors, and how far ahead of today's bot at the honest kinds, bb/100
STRONG, LONE = 0.4, 0.06        # what the second file may lose among strong strangers in the hands it plays there, bb/100; and alone among weak players to an attacker, big blinds a hand
ASKED = 10                      # so many things are asked of each form
PRICES = ("lab's P", "lab's c")
HALF = 0.5                      # the chance that buys the exam
STRANGERS = {"strong": "strong strangers", "strong-b": "players with the outside bot's file"}      # the two steps with five of one stranger
POOL = {"strong": 2, "strong-b": 1}     # so many of the exam's four strong tables seat such a one: two with strangers of our own making, one with the outside bot. The fourth seats our own file
SEATS = {"ours": "alone among five of our plain file", "strangers": "alone among five strong strangers", "turned": "five of it, and one such stranger"}
CHANCES = os.path.join(HERE, *[".."] * 3, "exam", "fourth", "chances.py")       # with the exam's own reader
# How far apart two councils lie in one session among strong files, in both seatings, as that program has it without other words (APART there).
USUAL = {"strong": 7.0, "turned": 9.0}
Check = Tuple[str, Optional[bool], str]     # what is asked, whether it holds (None: it isn't there yet), and the figures


def page_of(folder: str, step: str, name: str) -> dict:
    with open(path(folder, step, name), encoding="utf-8") as f:
        return json.load(f)


def fig(x: List[float]) -> Fig:
    return sums.fig(x)


def together(x: List[Fig]) -> Fig:
    """The plain mean."""
    return mean(m for m, _ in x), math.sqrt(sum(e * e for _, e in x)) / len(x)


# --- the parts -----------------------------------------------------------------------------------------------

def tables(folder: str, step: str, kind: str, names: List[str], sessions: int) -> Tuple[Dict[str, Dict[int, dict]], int]:
    """The rows of `room`: by form and session, bb/100. ``more``: all that the form wins more than the plain file, its changes and the switch, both priced."""
    out: Dict[str, Dict[int, dict]] = {n: {} for n in names}
    illegal = 0
    for p in sorted(glob.glob(path(folder, step, f"{kind}-*.csv"))):
        by = defaultdict(list)
        with open(p, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                by[int(r["session"])].append(r)
        for s, x in by.items():
            assert [r["arm"] == "plain" for r in x] == [True] + [False] * len(names) and s not in out[names[0]], f"{p}: other arms, or a session twice"
            illegal += sum(int(r["illegal"]) for r in x)
            for n, r in zip(names, x[1:]):
                scale, hands = 100 / int(r["hands"]), int(r["hands"])
                out[n][s] = {"more": (float(r["priced"]) + float(r["switched"])) * scale, "switch": float(r["switched"]) * scale, "chips": (float(r["played"]) - float(x[0]["played"])) * scale,
                             "second": int(r["second"]) / hands, "open": int(r["open"]) / hands}
    assert all(sorted(v) == list(range(sessions)) for v in out.values()), f"{kind}: {len(out[names[0]])} of {sessions} sessions"
    return out, illegal


def ahead(x: Dict[str, Dict[int, dict]], a: str, b: str = TODAY, what: str = "more") -> Fig:
    return fig([x[a][s][what] - x[b][s][what] for s in sorted(x[a])])


def kept(folder: str, step: str, name: str, arms: int, sessions: int) -> Tuple[List[List[float]], int]:
    """A table of the exam's own program, session by session and arm by arm."""
    x = page_of(folder, step, f"{name}.json")
    assert len(x["kept"]) == arms and all(len(v) == sessions for v in x["kept"]), f"{name}: {len(x['kept'][0])} of {sessions} sessions"
    return x["kept"], sum(x["illegal"])


def minus(a: List[float], b: List[float]) -> List[float]:
    return [x - y for x, y in zip(a, b)]


def pooled(by: Dict[str, Fig]) -> Fig:
    """What the exam's strong question sees: the mean of its four tables. Among five of our plain file nothing is counted: a council takes them for itself and plays the file."""
    return sum(POOL[k] * m for k, (m, _) in by.items()) / 4, math.sqrt(sum((POOL[k] * e) ** 2 for k, (_, e) in by.items())) / 4


def chance(kinds: Dict[str, List[float]], strong: Dict[str, Fig], among: Dict[str, List[float]]) -> Tuple[float, str]:
    """How often the exam would adopt, by the fourth exam's own simulation: the leads of ``exam-kinds``, what is won or lost among strong strangers, and how far the two councils lie
    apart. ``among``: session by session at each table of strong files."""
    weak, strong_ = math.sqrt(mean(stdev(x) ** 2 for x in kinds.values())), pooled(strong)
    # The program widens both seatings of strong files alike, so it gets the one that is wider than usual by more.
    one = math.sqrt((stdev(among["ours"]) ** 2 + POOL["strong"] * stdev(among["strangers"]) ** 2 + POOL["strong-b"] * stdev(among["strong-b"]) ** 2) / 4)
    apart = USUAL["strong"] * max(one / USUAL["strong"], stdev(among["turned"]) / USUAL["turned"])
    words = [*(f"{k}={m:+.3f}±{e:.3f}" for k, (m, e) in ((k, fig(x)) for k, x in kinds.items())), f"strong={strong_[0]:+.3f}±{strong_[1]:.3f}", f"strong-apart={apart:.1f}", f"weak-apart={weak:.1f}"]
    said = subprocess.run([sys.executable, CHANCES, "by-kind", *words], capture_output=True, text=True, check=True).stdout
    return float(next(x for x in said.splitlines() if x.startswith("Adopted, with their errors:")).rsplit(" ", 1)[1]), " ".join(words)


# --- the page ------------------------------------------------------------------------------------------------

class Reader:
    def __init__(self, folder: str, lab: dict, honest: List[str]) -> None:
        self.folder, self.lab, self.honest = folder, lab, honest
        self.out: List[str] = []
        self.missing: List[str] = []
        self.illegal = 0
        self.checks: Dict[str, List[Check]] = {}

    def part(self, title: str, make: Callable[[], List[str]]) -> bool:
        """One part, or a line that says what is missing."""
        try:
            lines = make()
        except (AssertionError, FileNotFoundError, KeyError, IndexError, StopIteration) as e:
            self.missing.append(title)
            self.out += [f"## {title}", "", f"**Not yet:** {str(e).split(':')[-1].strip() or type(e).__name__}.", ""]
            return False
        self.out += [f"## {title}", "", *lines, ""]
        return True

    def ask(self, name: str, what: str, holds: Optional[bool], figures: str) -> None:
        self.checks[name].append((what, holds, figures))

    # --- one after the other ---
    def prices(self) -> List[str]:
        got = page_of(self.folder, "price", "price.json")
        self.price, forms = got, got["forms"]
        self.forms = [n for n, x in forms.items() if n != TODAY and x["c"] is not None]
        self.checks = {n: [] for n in self.forms}
        plan = lambda x: f"{x['middle']:+.1f} in the middle, at most " + " and ".join(f"{top:+.1f} (`{a}`)" for a, (_, top) in x["by"].items())      # noqa: E731
        out = ["| | " + " | ".join(f"A strike of `{a}`: wins, and is booked" for a in sums.OPENERS) + " | P | c | Somebody who plans everything wins | The pair it would need for +5 |", "| --- " * (len(sums.OPENERS) + 5) + "|"]
        for n, x in forms.items():
            pair = x["under the old bar"]
            out.append(f"| {n} | " + " | ".join(f"{show(x['attackers'][a][:2], 3)}, {show(x['attackers'][a][2:], 3)}" for a in sums.OPENERS) + (
                f" | **{x['P']:.2f}** | {'' if x['c'] is None else '**%.2f**' % x['c']} | {plan(x)} | " if x["holds"] else f" | none up to {x['P']:.2f} | {'' if x['c'] is None else 'none'} | | ") + (
                "none" if not pair else f"{pair[0]:.2f}" + ("" if pair[1] is None else f" and {pair[1]:.2f}")) + " |")
        out += ["", f"Strikes are big blinds a hand, more than from five plain files. **The bar is today's bot: {plan(forms[TODAY])}, bb/100.** The lab's prices were {self.lab[PRICES[0]]} and {self.lab[PRICES[1]]}."]
        for n in self.forms:
            x = forms[n]
            self.ask(n, "As safe as today's bot against somebody who plans the whole session", x["holds"], f"{plan(x)}. Today's bot {plan(forms[TODAY])}. At P {x['P']:.2f} and c {x['c']:.2f}" if x["holds"] else
                     f"no pair up to P {x['P']:.2f} and c {x['c']:.2f}")
        return out

    def alone(self) -> List[str]:
        """What the attackers and BR6 win from the second file by itself."""
        x, lone = self.price["alone"], self.price["lone"]
        here = page_of(self.folder, "plain", "books.json")
        out = ["| Against five of the second file, big blinds a hand more than against five of ours | Wins | Is booked |", "| --- | --- | --- |"] + [f"| `{a}` | {show(v[:2], 3)} | {show(v[2:], 3)} |" for a, v in x.items()]
        for n in self.forms:
            more = self.price["forms"][n].get("br6 may win")
            self.ask(n, "BR6 has ended, and it is in that bound", True if self.price["br6"] else None, f"BR6 wins {100 * x['br6'][0]:+.1f} bb/100 more from it" if self.price["br6"] else
                     "BR6 didn't end" + (f". These prices would be enough up to a win of {more:.1f} bb/100 more" if more is not None else ""))
            self.ask(n, f"One of it alone with weak players and an attacker loses at most {LONE} a hand more", all(x[0] <= LONE for x in lone.values()), ", ".join(f"`{a}` {show(x, 3)}" for a, x in lone.items()))
        return out + ["", "One of the second file alone with four weak players and an attacker, what the attacker wins more a hand than from one of ours there: " + ", ".join(f"`{a}` {show(v, 3)}" for a, v in lone.items()) + ".",
                      "", "What the three win is the training's own figure. On fewer deals of this job it was: " + ", ".join(f"`{a}` {show(v['wins more here'], 3)}" for a, v in here.items()) + ". " + (
                          "**That is far from it. Is it the same file?**" if any(abs(z(sums.less(v["wins more here"], x[a][:2]))) > 4 for a, v in here.items()) else "The two fit.")]

    def trick(self) -> List[str]:
        got = page_of(self.folder, "trick", "safe.json")
        out = ["| The best way to act weak first, bb/100 over a session | By its figure | The highest upper bound | The bar | By 100 hands of a short stay, for somebody who then comes back under a new name |", "| --- " * 5 + "|"]
        for n, x in got.items():
            out.append(f"| {n} | {show(x['best'][:2])} ({x['best'][2]}) | {x['bound']:+.1f} | {x['bar']:+.1f} | {x['short'][0]:+.1f} after {x['short'][1]:.0f} hands ({x['short'][2]}) |")
        for n in self.forms:
            if self.price["forms"][n]["holds"]:
                self.ask(n, "The best trick on paper", got[n]["safe"], f"{got[n]['bound']:+.1f}, and {got[n]['bar']:+.1f} are allowed")
        return out + ["", "The last column is a figure, no rule."]

    def fresh(self) -> List[str]:
        names, at = [TODAY, *self.on], {}
        for k in KINDS:
            at[k], bad = tables(self.folder, "fresh", k, names, PLAYED["fresh"])
            self.illegal += bad
        head = "| {} | " + " | ".join(CALLED[k] + ("" if k in self.honest else " (not honest)") for k in KINDS) + " | **The honest ones** |"

        def line(what: str, get: Callable[[str], Fig]) -> str:
            return f"| {what} | " + " | ".join(show(get(k)) for k in KINDS) + f" | **{show(together([get(k) for k in self.honest]))}** |"
        out = [head.format("bb/100 more than the plain file, everything priced"), "| --- " * (len(KINDS) + 2) + "|"] + [line(n, lambda k: fig([v["more"] for v in at[k][n].values()])) for n in names]
        out += ["", head.format("On the same cards"), "| --- " * (len(KINDS) + 2) + "|"]
        self.lead = {}
        for n in self.on:
            out += [line(f"**{n} minus today's bot**", lambda k: ahead(at[k], n)), line(f"{n}: the switch alone", lambda k: fig([v["switch"] for v in at[k][n].values()])), line(f"{n} minus today's bot, in chips", lambda k: ahead(at[k], n, what="chips"))]
            d = {k: ahead(at[k], n) for k in KINDS}
            self.lead[n] = together([d[k] for k in self.honest])
            behind = [CALLED[k] for k in KINDS if z(d[k]) <= -CLEAR]
            self.ask(n, f"At the honest kinds at least {LEAD:g} ahead, and by {CLEAR:g} errors", self.lead[n][0] >= LEAD and z(self.lead[n]) >= CLEAR, f"{show(self.lead[n])}, {z(self.lead[n]):+.1f} errors")
            self.ask(n, f"At no kind {CLEAR:g} errors behind", not behind, f"behind at: {', '.join(behind)}" if behind else "at none")
        if len(self.on) == 2:
            a, b = self.on
            self.apart = together([ahead(at[k], b, a) for k in self.honest])
            out.append(line(f"{b} minus {a}", lambda k: ahead(at[k], b, a)))
        share = lambda n, w: ", ".join(f"{CALLED[k]} {mean(v[w] for v in at[k][n].values()):.0%}" for k in KINDS)      # noqa: E731
        return out + [""] + [f"{n} plays the second file in so many hands: {share(n, 'second')}. A council's gate is open in: {share(n, 'open')}." for n in self.on]

    def strong(self, step: str) -> List[str]:
        """Five of one strong stranger. What the second file loses there is a product, because two councils lie too far apart in chips: in every hand, times the share of hands."""
        names, who = [TODAY, *self.on], STRANGERS[step]
        rows, bad = tables(self.folder, step, "strong", names, PLAYED[step])
        (ours, second), wrong = kept(self.folder, step, "alone", 2, PLAYED["alone"])
        self.illegal += bad + wrong
        every = fig(minus(second, ours))
        out = [f"In every hand the second file wins {show(every, 2)} more than ours among five {who} ({len(ours):,} sessions).", ""]
        for n in self.on:
            share = fig([v["second"] for v in rows[n].values()])
            loss = every[0] * share[0], math.hypot(every[1] * share[0], every[0] * share[1])
            moves = fig([rows[n][s]["more"] - rows[n][s]["switch"] - rows[TODAY][s]["more"] for s in rows[n]])
            self.side[n][step] = loss[0] + moves[0], math.hypot(loss[1], moves[1])
            self.among[n][step] = [rows[n][s]["chips"] - rows[TODAY][s]["chips"] for s in rows[n]]
            self.ask(n, f"Among {who} the second file loses at most {STRONG} in the hands it plays there", -loss[0] <= STRONG, f"{show(loss, 2)}, in {share[0]:.1%} of the hands")
            out.append(f"{n} plays it there in {share[0]:.1%} of the hands, so it costs {show(loss, 2)}. {n}'s changed moves win {show(moves, 2)} more than those of today's bot. Everything in the same {len(rows[n])} sessions: "
                       f"{show(ahead(rows, n), 2)} priced, {show(ahead(rows, n, what='chips'), 1)} in chips.")
        return out

    def seats(self) -> List[str]:
        names = [TODAY, *self.on]
        out = ["| The new form minus today's bot, chips on the same cards | " + " | ".join(SEATS.values()) + " |", "| --- " * (len(SEATS) + 1) + "|"]
        for k in SEATS:
            x, bad = kept(self.folder, "seats", k, len(names), PLAYED["turned" if k == "turned" else "seats"])
            self.illegal += bad
            for n, y in zip(self.on, x[1:]):
                # At the turned tables the figure is the stranger's, so what it wins less is ours.
                self.among[n][k] = minus(x[0], y) if k == "turned" else minus(y, x[0])
        for n, x in self.among.items():
            d = {k: fig(x[k]) for k in SEATS}
            behind = [SEATS[k] for k in SEATS if z(d[k]) <= -CLEAR]
            self.ask(n, f"Among strong files nowhere {CLEAR:g} errors behind", not behind, f"behind {', '.join(behind)}" if behind else "nowhere")
            out.append(f"| {n} | " + " | ".join(f"{show(d[k], 2)}, {stdev(x[k]):.0f} apart in one session" for k in SEATS) + " |")
        return out + ["", "At the last table the figure is the stranger's, turned round: how much less it wins from each of five."]

    def exam(self) -> List[str]:
        names, by = [TODAY, *self.on], {n: {} for n in self.on}
        for k in IN_THE_EXAM:
            x, bad = kept(self.folder, "exam-kinds", k, len(names), PLAYED["exam"])
            self.illegal += bad
            for n, y in zip(self.on, x[1:]):
                by[n][k] = minus(y, x[0])
        out = ["| Minus today's bot, chips on the same cards, every kind of model that a council has | " + " | ".join(IN_THE_EXAM) + " | The mean | Apart in one session | **The exam's chance** |", "| --- " * 7 + "|"]
        self.chance, words = {}, []
        for n, d in by.items():
            self.chance[n], said = chance(d, self.side[n], self.among[n])
            words.append(f"{n}: `chances.py by-kind {said}`.")
            f = {k: fig(x) for k, x in d.items()}
            out.append(f"| {n} | " + " | ".join(show(f[k]) for k in IN_THE_EXAM) + f" | {show(together(list(f.values())))} | " + ", ".join(f"{stdev(x):.0f}" for x in d.values()) + f" | **{self.chance[n]:.2f}** |")
            self.ask(n, "The exam would adopt it with a chance of one half or more", self.chance[n] >= HALF, f"{self.chance[n]:.2f}")
        return out + ["", *words]

    # --- all of it ---
    def verdicts(self) -> Dict[str, Optional[bool]]:
        """One no is enough. Without a no, everything has to be there."""
        return {n: False if any(h is False for _, h, _ in x) else True if len(x) == ASKED and all(h for _, h, _ in x) else None for n, x in self.checks.items()}

    def chosen(self) -> str:
        """Two that pass: the better chance goes, and T if their leads lie within two errors of each other."""
        yes = [n for n, v in self.verdicts().items() if v]
        return yes[0] if len(yes) == 1 or abs(z(self.apart)) < 2 else max(yes, key=self.chance.get)      # type: ignore[arg-type]

    def page(self) -> str:
        if not self.part("The prices", self.prices):
            return "**NOT YET.** The prices aren't there."
        self.part("The second file by itself", self.alone)
        self.part("The best trick on paper", self.trick)
        self.on = [n for n in self.forms if self.price["forms"][n]["holds"] and all(h is not False for w, h, _ in self.checks[n] if w == "The best trick on paper")]
        if self.on:
            self.side: Dict[str, Dict[str, Fig]] = {n: {} for n in self.on}
            self.among: Dict[str, Dict[str, List[float]]] = {n: {} for n in self.on}
            self.part("Fresh weak tables", self.fresh)
            there = [self.part(f"Among {who}", lambda: self.strong(step)) for step, who in STRANGERS.items()]       # noqa: B023  it is called at once
            if self.part("Among strong files, other seats", self.seats) and all(there):
                self.part("Would the exam see it?", self.exam)
            else:
                self.missing.append("Would the exam see it?")
            try:
                self.out += ["## Decision speed", "", "Reported, never a gate.", "", *speed_lines(self.folder, [TODAY, *self.on]), ""]
            except (AssertionError, IndexError, TypeError, ValueError) as e:       # no answer hangs on it
                self.out += [f"The speeds can't be read: {e}.", ""]
        said = self.verdicts()
        rules = ["| | What is asked | Does it hold? | The figures |", "| --- | --- | --- | --- |"] + [f"| {n} | {w} | {'Yes' if h else '**No**' if h is False else 'Not there yet'} | {f} |" for n, x in self.checks.items() for w, h, f in x]
        why = lambda n: "; ".join(w[0].lower() + w[1:] + f" ({f})" for w, h, f in self.checks[n] if h is False)       # noqa: E731
        if self.illegal:
            first = f"**ILLEGAL MOVES: {self.illegal}.** Nothing here counts before that is understood."
        elif None in said.values():
            open_ = [f for n in said if said[n] is None for w, h, f in self.checks[n] if h is None]
            first = f"**NOT YET.** Missing: {'; '.join(dict.fromkeys([*self.missing, *open_]))}."
        elif True in said.values():
            w = self.chosen()
            first = f"**THE EXAM IS FOR {w}** (`{self.price['forms'][w]['words']}`). Its chance there is {self.chance[w]:.2f}, and it is {show(self.lead[w])} ahead of today's bot at the honest kinds."
        else:
            first = "**NOBODY, today's bot stays.** What stopped it: " + ". ".join(f"{n}: {why(n)}" for n in said) + "."
        practised = self.lab.get("practised with", "")
        return "\n".join(["# council-3: the council with two files, on the real files", "", first, "", f"The second file practised with {' and '.join(practised)}, so these kinds are honest: {', '.join(CALLED[k] for k in self.honest)}.", "", *rules, "", *self.out]).rstrip()


def page(folder: str, lab: Optional[dict] = None) -> str:
    if lab is None:
        with open(os.path.join(HERE, "lab.json"), encoding="utf-8") as f:
            lab = json.load(f)
    # Whose makers the second file never met: ``honest`` in prepare.py. Read from there, so that it stands in one place.
    with open(os.path.join(HERE, "prepare.py"), encoding="utf-8") as f:
        related = json.loads(re.search(r"^RELATED = (\{.*\})", f.read(), re.M)[1])      # type: ignore[index]
    return Reader(folder, lab, [k for k in KINDS if not set(related[k]) & set(lab["practised with"])]).page()


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) != 1 or args[0].startswith("-"):
        raise SystemExit(__doc__)
    print(page(os.path.expanduser(args[0])))
