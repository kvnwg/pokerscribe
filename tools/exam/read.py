"""The exam's reader: every rule that decides about a version is here, and nowhere else::

    python3 -m tools.exam.read --config F DIR       # DIR holds the job's exam-*.json

The rules (approved on 23 December 2026, ``engine/crates/exam/README.md``, "The rule"). A version
is adopted if it clearly wins question 1 or question 2 and fails nothing.

1. **Does it beat strong players?** One seat among five copies of each strong file, against today's
   best in the same seat on the same cards. Clearly: 2.5 standard errors in test 1 and 2.5 again in
   test 2, on other seeds. The win must also show against **strangers** (files that sort cards
   differently), both tests together: z at least 2.
2. **Does it beat weaker players?** The same at three kinds of weak tables, new players every session.
3. **Is it hard to beat?** What two attackers (LBR6 fcpa6 and wide-T) win from it, minus what they win from
   one fixed file, on the same deals: under 10 and 20 bb/100 at the bar of the look that stops them.
   For a plain file of an unchanged game also BR6: under 5.

It fails something if the lower 97.5% bound, both tests together, isn't above -2 at every single kind
of weak player, above -0.75 among strong files, and above -0.75 among the strangers alone (-3 each time for
a searcher), against today's best and against the fixed file; or if an attacker's bar isn't met.

**Both seatings.** Those tables seat one new among five old. The other way round, one strong file sits alone
among five of the version, and on the same cards among five of today's best and five of the fixed file. It may
not win more from the version by more than the same limits, error included: 0.75 (3 for a searcher), for all
strong files together and for the strangers alone. This can only refuse, never win. The unit is the same: five
seats of F take from one seat of the version, or one seat of F from five of the version, so either way the
figure is what passes between them over the same five pairs of seats, in bb per 100 hands of one table.

**Today's best may be a file with a council on it.** Then it is that whole bot which every version is measured against, in the same
sessions. One exception, for a plain file: it is measured against the plain file under today's best (``best file`` in the config), so its
own row can say that it is the better file, and nothing on top of it can win for it (``docs/research/runs/exam/fourth/PLAN.md``). A new file with
a council on it plays few sessions, and between two files lies a lot of luck. So its row may be read in three steps (``three_steps``): what the council adds to the new
file, plus what that file is worth over today's best file in their many sessions, minus what the council adds to today's best file. Over many exams the average is that of one step.

**The seven old tables** (the simulator's tuning bots) are played and reported while the new ones settle in. They
decide nothing: nothing here reads them but the page and the ledger.

**B0's score.** B0, the project's old rule engine, plays the first sessions of the same weak tables (``b0.py``). The
page sets the version beside it, session by session. It decides nothing, but nobody may say that a version beats
weak players unless it is ahead of B0 at every kind.

**The verdicts.** "adopt"; "ready to adopt, strangers missing" (the same, but the exam has fewer than two
full-size strangers, so nobody is adopted yet); "ready to adopt, only one seating" (an exam without the other
seating, as its own trial was); "don't adopt" (it fails something, or it was measured at
full size and has no clear win); "not yet" (something is missing or was measured with too few hands to say,
or the exam itself is at fault: the known reading didn't repeat, a known bad version got through, the same
file under a second name didn't read exactly 0, somebody played an illegal move).

**Nothing that loosens the rule is typed in.** Whether a version is a plain file or a searcher comes from its
agent's name. Whether BR6 decides about a plain file comes from the betting trees in the files' own headers:
in another tree than the fixed file's BR6 can't be compared, so it is reported and fcpa6 and wide-T decide.

A test counts as full size when its standard error is no larger than planned (``KINDS``), an attacker when it
has its planned deals (``DEALS``). With fewer, a condition can still fail if even its upper bound is past the limit.

The unit is the session of 300 hands, or the attackers' deal. Standard library only."""
from __future__ import annotations

import argparse
import csv
import glob
import io
import json
import math
import os
import re
import sys
from typing import Dict, List, NamedTuple, Optional, Sequence, Tuple

from tools.outside_bot.read import TROUBLE

WIN, STRANGER, Z95 = 2.5, 2.0, 1.96
KINDS = {"file": {"weak": -2.0, "strong": -0.75, "se": 0.22}, "searcher": {"weak": -3.0, "strong": -3.0, "se": 1.25}}
LIMITS = {"fcpa6": 10.0, "wide-t": 20.0}
BR6 = 5.0
# The attackers' looks: a share of the deals, and the z of "under the limit" that ends the reading there.
LOOKS = ((0.03, 3.62), (0.10, 3.19), (0.25, 2.80), (0.50, 2.48), (1.00, 2.06))
DEALS = {"fcpa6": 100000, "wide-t": 22000}      # the attackers' planned deals
RECORD = 0.25       # an attacker that stopped earlier still plays this share, for the record
RANGES = {"tuning": (1316601, 1316700), "judging": (1316701, 1316800), "sealed": (1316801, 1316900)}
PREFIX = "exam-"
OUTSIDE = "outside"     # the agent that is the outside bot (tools/outside_bot/bot.py starts it)
WEAK = ("formula", "amateur", "learned")
OLD = ("mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247")       # never a held-out one
CHECKS = ("strong", "strangers", "weak", "turned", "fcpa6", "wide-t", "br6")      # what can catch a bad version
MUST_CATCH = ("strong", "strangers", "br6")     # every exam has a known bad version for each of these
FULL_STRANGERS = 2      # so many full-size strangers before anybody is adopted
READY = "ready to adopt, strangers missing"
ONE_SEATING = "ready to adopt, only one seating"


class Fig(NamedTuple):
    """bb/100 and its standard error."""
    mean: float
    se: float

    @property
    def z(self) -> float:
        return self.mean / self.se if self.se > 0 else 0.0 if self.mean == 0 else math.copysign(math.inf, self.mean)

    @property
    def low(self) -> float:
        return self.mean - Z95 * self.se

    @property
    def high(self) -> float:
        return self.mean + Z95 * self.se

    def __neg__(self) -> "Fig":
        return Fig(-self.mean, self.se)


def figure(n: int, total: float, squares: float) -> Fig:
    if n < 2:
        return Fig(total / max(n, 1), math.inf)
    mean = total / n
    return Fig(mean, math.sqrt(max(squares - n * mean * mean, 0.0) / (n - 1) / n))


def average_of(xs: Sequence[float]) -> Fig:
    return figure(len(xs), sum(xs), sum(x * x for x in xs))


def average(figs: Sequence[Fig]) -> Fig:
    """The average of independent figures, each table counting the same."""
    return Fig(sum(f.mean for f in figs) / len(figs), math.sqrt(sum(f.se ** 2 for f in figs)) / len(figs))


def minus(line: dict, a: str, b: str) -> Fig:
    """Agent a minus agent b in one played table (a line of ``exam play``, with the arms' names)."""
    names, n = line["names"], line["sessions"]
    if a == b:
        return Fig(0.0, 0.0)
    i, j = names.index(a), names.index(b)
    got = next(m["sums"] for m in line["minus"] if (m["a"], m["b"]) == (min(i, j), max(i, j)))
    f = figure(n, *got)
    return f if i < j else -f


def through(line: dict, other: dict, a: str, b: str, c: str) -> Fig:
    """Agent a minus agent c in two steps: a minus b over the few sessions of ``line``, and b minus c over the many of ``other``, whose
    first sessions are those same ones. It has the same average as a minus c straight from ``line``. Its error counts that the two steps share those
    sessions: with n and N of them, var(a-b)/n + (var(b-c) + 2 cov(a-b, b-c))/N."""
    few, many = line["sessions"], other["sessions"]
    if c == b:
        return minus(line, a, b)
    step, rest, whole, inner = minus(line, a, b), minus(other, b, c), minus(line, a, c), minus(line, b, c)
    shared = few * (whole.se ** 2 - step.se ** 2 - inner.se ** 2)       # twice the covariance of one session
    return Fig(step.mean + rest.mean, math.sqrt(max(0.0, step.se ** 2 + rest.se ** 2 + shared / many)))


def in_two(few: Sequence[float], beside: Sequence[float], rest: Fig, many: int) -> Fig:
    """The same from single sessions or deals: ``few``, what is added on each of them; ``rest``, the second step over its ``many``, whose first ones
    are the same; ``beside``, the second step on those first ones, for what the two have in common."""
    n = len(few)
    step, a, b = figure(n, sum(few), sum(x * x for x in few)), sum(few) / n, sum(beside) / n
    shared = 2 * sum((x - a) * (y - b) for x, y in zip(few, beside)) / (n - 1)
    return Fig(step.mean + rest.mean, math.sqrt(max(0.0, step.se ** 2 + rest.se ** 2 + shared / many)))


def in_three(line: dict, other: dict, a: str, b: str, c: str, d: str) -> Fig:
    """Agent a minus agent c in three steps: a minus b and c minus d over the few sessions of ``line``, and b minus d over the many of ``other``, whose first
    sessions are those same ones: (a - b) + (b - d) - (c - d). It has the same average as a minus c straight from ``line``. Its error comes from the single sessions
    of ``line`` (``kept``), so it counts whatever the three have in common."""
    one, two, three, four = (line["kept"][line["names"].index(x)] for x in (a, b, c, d))
    few = [(p - q) - (r - s) for p, q, r, s in zip(one, two, three, four)]
    return in_two(few, [q - s for q, s in zip(two, four)], minus(other, b, d), other["sessions"])


# --- what was measured ---------------------------------------------------------------------------

def play_name(group: str, test: int, table: str) -> str:
    return f"{PREFIX}play-{group}-{test}-{table}.json"


def part_name(whole: str, part: int) -> str:
    """A part of the table that ``whole`` keeps."""
    return f"{PREFIX}part-{whole[len(PREFIX):-5]}-{part:03d}.json"


def outside(cfg: dict, agent: str) -> bool:
    return cfg["agents"].get(agent) == OUTSIDE


def turned_name(group: str, test: int, table: str) -> str:
    """The other seating: ``table`` alone among five of each arm."""
    return f"{PREFIX}turned-{group}-{test}-{table}.json"


def old_name(group: str, test: int, table: str) -> str:
    """One of the seven old tables."""
    return f"{PREFIX}old-{group}-{test}-{table}.json"


def b0_name(group: str, test: int, table: str) -> str:
    """B0 at the weak table where the group's versions sit (``b0.py``)."""
    return f"{PREFIX}b0-{group}-{test}-{table}.json"


def attack_name(setting: str, agent: str, look: int, known: bool = False) -> str:
    return f"{PREFIX}{'known' if known else 'attack'}-{setting}-{agent}-{look}.json"


def br6_name(agent: str) -> str:
    return f"{PREFIX}br6-{agent}.json"


def look_name(version: str) -> str:
    """The look on paper before a version is played (``look`` in its row)."""
    return f"{PREFIX}look-{version}.json"


def on_paper(spots: Sequence[dict]) -> dict:
    """What a search repairs on paper, bb/100: the spots of ``search quality``, one round of a table of copies from the first deal on. At each of them:
    what the file's own play gives up, less what the search gives up. A hand is the unit, and those without such a spot count as 0."""
    hands = max(s["deal"] for s in spots) + 1
    gains = [(s["file"][0] - s["searcher"][0]) / 100 for s in spots]
    f = figure(hands, sum(gains), sum(g * g for g in gains))
    return {"spots": len(spots), "hands": hands, "gain": 100 * f.mean, "se": 100 * f.se}


def sits(cfg: dict, got: Dict[str, dict]) -> Tuple[dict, Dict[str, str]]:
    """The exam without the versions that aren't played, and why not, by name. A row's ``look`` says how much its search has to repair on paper, ``least``,
    in today's best's own play, before any of its sessions are paid for: with less, the exam couldn't see what it wins. Nobody else changes by it, and
    nothing takes its place."""
    out = {}
    for n, r in cfg["rows"].items():
        x = got.get(look_name(n))
        if r.get("look") and x and x["gain"] < r["look"]["least"]:
            out[n] = f"on paper it repairs only {x['gain']:+.2f} ± {x['se']:.2f} bb/100 ({x['spots']} spots). Fixed beforehand: under {r['look']['least']:.1f} it isn't played"
    return ({**cfg, "rows": {n: r for n, r in cfg["rows"].items() if n not in out}} if out else cfg), out


def load(folder: str) -> Dict[str, dict]:
    """Every result file of the job, by its name."""
    out = {}
    for p in glob.glob(os.path.join(folder, PREFIX + "*.json")):
        with open(p, encoding="utf-8") as f:
            out[os.path.basename(p)] = json.load(f)
    return out


def excess(cfg: dict, got: Dict[str, dict], setting: str, agent: str, fixed: str, looks: int,
           known: bool = False, base: Optional[str] = None, fewer: bool = False) -> Optional[Fig]:
    """What an attacker wins from ``agent`` minus from ``fixed``, deal by deal, over the first looks. ``fewer``: the agent meets only the first of the
    fixed file's deals. ``base``: then in two steps, how much more is won from ``agent`` than from that one on those, and from that one than from ``fixed`` on their many."""
    def deals(who: str) -> Optional[List[float]]:
        lines = [got.get(attack_name(setting, who, k, known)) for k in range(looks)]
        return None if None in lines else [x for line in lines for x in line["deals"]]

    a, b, c = deals(agent), deals(fixed), deals(base) if base else None
    if a is None or b is None or base and (c is None or len(c) != len(b)) or (len(a) > len(b) if fewer else len(a) != len(b)):
        return None
    if not base:
        return average_of([x - y for x, y in zip(a, b)])
    many = [x - y for x, y in zip(c, b)]
    return in_two([x - y for x, y in zip(a, c)], many[:len(a)], average_of(many), len(many))


def stopped(figs: Sequence[Fig], limit: float) -> Tuple[str, Optional[dict]]:
    """The attackers' early stop: ``figs`` is the reading at each look so far. The first bar passed
    decides (holds or fails); at the last look it is decided either way; before that it is open."""
    for f, (share, bar) in zip(figs, LOOKS):
        z = Fig(limit - f.mean, f.se).z
        if abs(z) >= bar or share == LOOKS[-1][0]:
            return "holds" if z >= bar else "fails", {"look": share, "figure": f, "z": z, "bar": bar}
    return "open", None


def deals_of(cfg: dict, setting: str, r: dict) -> int:
    """How many deals an attacker plays against a row's agent: the exam's, or fewer of the same against one that thinks (``deals`` in its row)."""
    return (r["deals"] or {}).get(setting, cfg["attack"][setting])


def attack_steps(cfg: dict, setting: str, r: dict) -> dict:
    """How an attacker's reading of a row is taken: if its agent meets fewer deals than the fixed file, in two steps through the row's own stepping
    stone, or without one straight on those fewer."""
    fewer = deals_of(cfg, setting, r) < cfg["attack"][setting]
    return {"base": r["base"] if fewer else None, "fewer": fewer}


def attack(cfg: dict, got: Dict[str, dict], setting: str, agent: str, fixed: str, base: Optional[str] = None, fewer: bool = False) -> dict:
    """An attacker's reading: where it stopped, what that decided, and the figure for the record. ``base``: see ``excess``."""
    limit, figs = LIMITS[setting], []
    if agent == fixed:
        nothing = Fig(0.0, 0.0)
        return {"limit": limit, "state": "holds", "stop": {"look": 0.0, "figure": nothing, "z": math.inf, "bar": 0.0},
                "record": nothing, "looks": 0, "done": True}
    for k in range(len(LOOKS)):
        f = excess(cfg, got, setting, agent, fixed, k + 1, base=base, fewer=fewer)
        if f is None:
            break
        figs.append(f)
    state, stop = stopped(figs, limit)
    done = len(figs) == len(LOOKS) or (state != "open" and LOOKS[len(figs) - 1][0] >= RECORD)
    if state == "fails" and stop["z"] > -stop["bar"] and cfg["attack"][setting] < DEALS[setting]:
        state = "open"          # not shown to be under the limit, with too few deals to show it
    return {"limit": limit, "state": state, "stop": stop, "record": figs[-1] if figs else None, "looks": len(figs), "done": done}


def plain_file(cfg: dict, agent: str) -> Optional[str]:
    """The file of an agent that plays a file and nothing else; None for any other agent."""
    m = re.fullmatch(r"blueprint:{([a-z0-9-]+)}&map=1", cfg["agents"][agent])
    return m[1] if m else None


def cards_of(cfg: dict, agent: str) -> Optional[str]:
    """The card tables an agent sorts hands by: those of the first file in its name. The outside bot has its own, whether its
    program is asked or its file is read by our reader. None: it plays no file."""
    if outside(cfg, agent):
        return OUTSIDE
    m = re.search(r"{([a-z0-9-]+)", cfg["agents"][agent])
    if m is None:
        return None
    if m[1] in cfg.get("fetched", ()):
        return OUTSIDE
    of = cfg["processed"].get(m[1], {}).get("of", m[1])
    return cfg["files"][of]["cards"] if of in cfg["files"] else of


def row_config(cfg: dict, name: str) -> dict:
    """A version's row with the exam's defaults filled in. Its kind comes from its agent's name. ``strangers``: those of
    the exam's that sort cards differently from this very row (R4 is one to the outside bot's file, and not to R+). The outside bot's
    file doesn't sit among copies of itself: a version that plays it leaves that table out of its ``pool``. ``turned``: the
    strong files that sit alone among five of it. In an exam with both seatings that is every one of them for a
    version and for the file under a second name; a known bad version names its own, if any. ``old``: the old
    tables, in an exam that still reports them. ``through`` and ``base``: see ``measured``. ``three_steps``: the plain file under today's best, if the row is read against that one in
    three steps (``in_three``), and ``seats``: files that take a seat in this row's sessions for that alone. ``measures``: no version, it only sits here
    so that others can be read through it. ``strict``: a searcher
    that may lose no more than a plain file (it can only tighten the rule). ``searches``: it is a searcher, though its name doesn't begin with one. ``deals``: see ``deals_of``. ``look``: see ``sits``.
    ``called``: what the page calls its ``best``, where that isn't today's best itself (``best_called``)."""
    r = {**{"best": cfg["best"], "fixed": cfg["fixed"], "pool": cfg["pool"], "weak": list(WEAK), "bad": None, "same": None,
            "group": name, "turned": [], "beside": [], "through": None, "base": None, "three_steps": None, "seats": [], "measures": None, "strict": None, "look": None, "deals": None, "searches": None, "called": None}, **cfg["rows"][name], "name": name}
    if r["through"] and r["base"] is None:
        r["base"] = cfg["rows"][r["through"]]["agent"]
    searches = r["searches"] or cfg["agents"][r["agent"]].startswith(("search:", "search6:", "over:"))
    mine = cards_of(cfg, r["agent"])
    if not r["bad"]:
        r["pool"] = [t for t in r["pool"] if not mine == cards_of(cfg, t) == OUTSIDE]
        r["turned"] = r["pool"] if cfg.get("both_seatings") else []
    r["old"] = list(OLD) if cfg.get("old_tables") and not (r["bad"] or r["same"]) else []
    r["strangers"] = [t for t in cfg["strangers"] if mine is None or cards_of(cfg, t) != mine]
    return {**r, "kind": "searcher" if searches else "file", "version": not (r["bad"] or r["same"] or r["measures"]),
            "plain": plain_file(cfg, r["agent"]) is not None}


def full_strangers(cfg: dict, strangers: Optional[Sequence[str]] = None) -> List[str]:
    """The strangers (the exam's, or a row's own) that aren't small files of the exam's own."""
    return [s for s in (cfg["strangers"] if strangers is None else strangers) if not set(re.findall(r"{([^}.]*)", cfg["agents"][s])) & set(cfg["trained"])]


def unusable(line: dict) -> int:
    """The outside bot's answers at a table that could not be used. The arena counts each as one illegal move."""
    return line["outside"]["refused"] + line["outside"]["bad_answers"] if "outside" in line else 0


def guest(got: Dict[str, dict]) -> Optional[dict]:
    """The outside bot over the whole exam, by its own run's rule (``tools/outside_bot/read.py``): with more than 1
    in 100,000 answers refused, wrong or illegal, nothing that it played is read."""
    lines = [x for n, x in got.items() if n.startswith((PREFIX + "play-", PREFIX + "turned-")) and "outside" in x]
    if not lines:
        return None
    n = sum(x["outside"]["decisions"] for x in lines)
    bad = sum(unusable(x) + sum(x["illegal"]) for x in lines)
    stored = sum(x["outside"]["sources"].get("blueprint", 0) for x in lines)
    return {"decisions": n, "unusable": sum(unusable(x) for x in lines), "too many": bad > TROUBLE * n,
            "no stored answer": 1 - stored / n if n else 0.0, "examples": [e for x in lines for e in x["outside"]["examples"]][:3]}


def same_tree(cfg: dict, got: Dict[str, dict], a: str, b: str) -> Optional[bool]:
    """Whether two plain files play the same betting tree, by the headers the job has read. None: not known."""
    trees = got.get(PREFIX + "sources.json", {}).get("trees", {})
    x, y = (trees.get(cfg["processed"].get(f, {}).get("of", f)) for f in (plain_file(cfg, a), plain_file(cfg, b)))
    return None if x is None or y is None else x == y


def cards(line: dict) -> tuple:
    return tuple(line[k] for k in ("seed", "stream", "hands"))


def measured(cfg: dict, got: Dict[str, dict], name: str) -> dict:
    """Every figure of a version that is there. A row with ``through`` (another row's name) is read in two steps, table by table and test by
    test (``through``): what it adds to its ``base`` on its own sessions, and how that one does on the other row's many more. The base is that row's own
    agent, or a file that plays there too: today's best, for a version that is built on it. A table where the other row doesn't sit is read in one step, and so is
    everything over a today's best that sits only beside the version itself: a bot that thinks as slowly as it does (``check_config`` allows it for a row that
    only ``measures``). With ``three_steps`` that one is read in three (``in_three``): the file under it plays in the other row's many sessions, and has a seat in these few."""
    r = row_config(cfg, name)
    via = row_config(cfg, r["through"]) if r["through"] else None

    def over(line: dict, other: Optional[dict]) -> Dict[str, Fig]:
        return {who: in_three(line, other, r["agent"], r["base"], r["best"], r["three_steps"]) if other and who == "best" and r["three_steps"] else
                minus(line, r["agent"], r[who]) if other is None or who == "best" and r["best"] not in other["names"] else
                through(line, other, r["agent"], r["base"], r[who]) for who in ("best", "fixed")}

    def whole(line: dict) -> bool:
        """Whether the row sat there, with what its reading needs: in three steps the file under today's best too, and every session by itself."""
        return r["agent"] in line["names"] and (r["three_steps"] is None or r["three_steps"] in line["names"] and [len(x) for x in line.get("kept", ())] == [line["sessions"]] * len(line["names"]))

    out: dict = {"tables": {}, "turned": {}, "old": {}, "b0": {}, "attacks": {}, "br6": None, "same tree": same_tree(cfg, got, r["agent"], r["fixed"]),
                 "illegal": 0, "missing": []}
    for part, tables in (("strong", r["pool"]), ("weak", r["weak"]), ("turned", r["turned"])):
        for t in tables:
            cell, name_of, two = {}, turned_name if part == "turned" else play_name, via and t in via["pool" if part == "strong" else part]
            for test in (1, 2):
                line, other = got.get(name_of(r["group"], test, t)), got.get(name_of(via["group"], test, t)) if two else None
                if line is None or not whole(line) or two and (other is None or cards(line) != cards(other)):
                    out["missing"].append(f"{t}{' alone' if part == 'turned' else ''}, test {test}")
                    continue
                cell[test] = over(line, other)
                cell[test]["hands"] = line["sessions"] * line["hands"]
                out["illegal"] += sum(line["illegal"]) - unusable(line)
            # Turned: what the one strong file wins more from five of the version, so more is worse.
            out["turned" if part == "turned" else "tables"][t] = {"part": part, "stranger": t in r["strangers"], "tests": cell}
    for t in r["old"]:          # reported only: neither missing nor an illegal move there says anything about the exam
        lines = {k: x for k in (1, 2) if (x := got.get(old_name(r["group"], k, t))) and whole(x)}
        two = via and t in via["old"]
        many = {k: got.get(old_name(via["group"], k, t)) if two else None for k in lines}
        out["old"][t] = {"part": "old", "stranger": False, "tests": {
            k: {**over(x, many[k]), "hands": x["sessions"] * x["hands"], "illegal": x["illegal"][x["names"].index(r["agent"])]}
            for k, x in lines.items() if not two or many[k] and cards(x) == cards(many[k])}}
    for t in r["weak"] if r["version"] and cfg.get("b0") else ():
        if cells := [x for k in (1, 2) if (x := beside_b0(cfg, got, r, k, t))]:
            out["b0"][t] = {"sessions": sum(x["sessions"] for x in cells), "tests": len(cells),
                            **{k: average([x[k] for x in cells]) for k in ("version", "b0", "minus")}}
    for s in LIMITS:
        if r["attack"] is True:
            out["attacks"][s] = attack(cfg, got, s, r["agent"], r["fixed"], **attack_steps(cfg, s, r))
    if r["br6"] is True:
        a, b = got.get(br6_name(r["agent"])), got.get(br6_name(r["fixed"]))
        if out["same tree"] is False:
            out["own tree"] = own_tree(a, b)
        elif r["agent"] == r["fixed"]:
            out["br6"] = Fig(0.0, 0.0)
        elif a and b:
            out["br6"] = Fig(a["value"] - b["value"], math.hypot(a["se"], b["se"]))
    return out


def own_tree(a: Optional[dict], b: Optional[dict]) -> dict:
    """What BR6 wins from a file in its own betting tree, beside the fixed file in its: ``figures`` once both are
    there, else ``why`` not. It is the job's last step, and no verdict waits for it or rests on it."""
    if a and b and "value" in a:
        return {"figures": [Fig(x["value"], x["se"]) for x in (a, b)], "why": None}
    return {"figures": None, "why": (a or {}).get("why", "it is the last step, and it isn't done yet")}


def beside_b0(cfg: dict, got: Dict[str, dict], r: dict, test: int, table: str) -> Optional[dict]:
    """A version and B0 at one weak table, over the sessions both have played: each by itself, and the difference."""
    line, b0 = got.get(play_name(r["group"], test, table)), got.get(b0_name(r["group"], test, table))
    if line is None or b0 is None or "kept" not in line or r["agent"] not in line["names"]:
        return None
    if (b0["seed"], b0["stream"], b0["hands"]) != (line["seed"], line["stream"], line["hands"]):
        return None         # not the same cards
    pairs = list(zip(line["kept"][line["names"].index(r["agent"])], b0["bb"]))
    of = {"version": [a for a, _ in pairs], "b0": [b for _, b in pairs], "minus": [a - b for a, b in pairs]}
    return {"sessions": len(pairs), **{k: figure(len(x), sum(x), sum(v * v for v in x)) for k, x in of.items()}}


# --- the rule --------------------------------------------------------------------------------------

def pooled(m: dict, part: str, who: str, tests: Sequence[int], strangers: Optional[bool] = None) -> Optional[Fig]:
    """The average over a part's tables; None if one is missing. ``strangers``: only them, or only the others."""
    tables = [t for t in m.get(part if part in ("turned", "old") else "tables", {}).values()
              if t["part"] == part and strangers in (None, t["stranger"])]
    if not tables or any(k not in t["tests"] for t in tables for k in tests):
        return None
    return average([average([t["tests"][k][who] for k in tests]) for t in tables])


def no_loss(f: Optional[Fig], limit: float, full: bool) -> str:
    if f is None:
        return "open"
    if f.low > limit:
        return "holds"
    return "fails" if full or f.high < limit else "open"


def judge(r: dict, m: dict) -> dict:
    """The rule for one version: every condition with its state (holds, fails or open), and the verdict."""
    limits, conds = {**KINDS[r["kind"]], **({k: KINDS["file"][k] for k in ("weak", "strong")} if r["strict"] else {})}, []

    def cond(check: str, text: str, state: str, fig: Optional[Fig] = None, bar: Optional[float] = None) -> str:
        conds.append({"check": check, "text": text, "state": state, "figure": fig, "bar": bar})
        return state

    # The two questions it can win. The tables of a question are full size when both tests are.
    full, won = {}, {}
    for part in ("strong", "weak"):
        tests = [pooled(m, part, "best", [k]) for k in (1, 2)]
        there = all(f is not None for f in tests)
        full[part] = there and all(f.se <= limits["se"] for f in tests)
        if there and all(f.z >= WIN for f in tests):
            won[part] = "holds"
        else:
            sat = any(t["part"] == part for t in m["tables"].values())
            won[part] = "fails" if full[part] or not sat else "open"        # nobody wins what they don't sit
    s = pooled(m, "strong", "best", (1, 2), strangers=True)
    kin = pooled(m, "strong", "best", (1, 2), strangers=False)
    if s is not None and s.z >= STRANGER:
        strange = "holds"
    elif s is not None and (full["strong"] or (kin and Fig(kin.mean - s.mean, math.hypot(kin.se, s.se)).z >= WIN)):
        strange = "fails"       # measured well enough, or clearly less than it wins from its own kind
    else:
        strange = "open"
    first = "fails" if "fails" in (won["strong"], strange) else "open" if "open" in (won["strong"], strange) else "holds"

    # What it may not fail.
    others = ("best", "fixed") if r["best"] != r["fixed"] else ("best",)
    called = {"best": best_called(r), "fixed": "the fixed file"}
    for who in others:
        for t, cell in m["tables"].items():
            if cell["part"] == "weak":
                f = average([cell["tests"][k][who] for k in (1, 2)]) if len(cell["tests"]) == 2 else None
                cond("weak", f"{t} against {called[who]}", no_loss(f, limits["weak"], full["weak"]), f, limits["weak"])
        if r["pool"]:
            f = pooled(m, "strong", who, (1, 2))
            cond("strong", f"strong files against {called[who]}", no_loss(f, limits["strong"], full["strong"]), f, limits["strong"])
        if any(t["stranger"] for t in m["tables"].values()):        # its own kind can't make up for a loss to strangers
            f = pooled(m, "strong", who, (1, 2), strangers=True)
            cond("strangers", f"strangers alone against {called[who]}", no_loss(f, limits["strong"], full["strong"]), f, limits["strong"])
    # The other seating: one strong file among five of it. A limit only, with the numbers of the first seating.
    if r["turned"]:
        tests = [pooled(m, "turned", "best", [k]) for k in (1, 2)]
        enough = all(f is not None and f.se <= limits["se"] for f in tests)
        for who in others:
            for text, strangers in (("one strong file", None), ("one stranger", True)):
                if strangers is None or any(t["stranger"] for t in m["turned"].values()):
                    f = pooled(m, "turned", who, (1, 2), strangers)
                    cond("turned", f"{text} among five of it, against {called[who]}",
                         no_loss(f and -f, limits["strong"], enough), f, -limits["strong"])
    for name, limit in LIMITS.items():
        if r["attack"] is True:
            a = m["attacks"][name]
            cond(name, f"attacker {name}", a["state"], a["stop"] and a["stop"]["figure"], limit)
        elif r["version"]:
            cond(name, f"attacker {name} can't read it: {r['attack']}", "open")
    # BR6 always has a line. Between two trees it can't be compared: then fcpa6 and wide-T decide.
    f, same = m["br6"], m["same tree"]
    if r["br6"] is True and same is False:
        own = m["own tree"]
        cond("br6", "attacker BR6: the tree is another one, so fcpa6 and wide-T decide. " + (
            f"In its own tree: not read, because {own['why']}" if own["figures"] is None else
            "What BR6 wins in the file's own tree and in the fixed file's: " + " and ".join(show(x) for x in own["figures"])), "reported")
    elif r["br6"] is True:
        cond("br6", "attacker BR6", "open" if f is None or same is None else "holds" if f.mean < BR6 else "fails", f, BR6)
    else:       # a plain file can't talk its way out of it
        must = r["version"] and r["plain"] and same is not False
        cond("br6", f"attacker BR6 can't be left out: {r['br6']}" if must else f"attacker BR6, not asked: {r['br6']}",
             "open" if must else "not asked")

    states = [c["state"] for c in conds]
    if "fails" in states:
        verdict = "don't adopt"
    elif "holds" in (first, won["weak"]):
        verdict = "not yet" if "open" in states else "adopt"
    else:
        verdict = "not yet" if "open" in (first, won["weak"]) else "don't adopt"
    reasons = [c["text"] + ": " + ("over the limit" if c["check"] in (*LIMITS, "br6") else "not shown to be under the limit"
                                   if c["check"] == "turned" else "not shown to be above the limit")
               for c in conds if c["state"] == "fails"]
    reasons += [c["text"] + ("" if ":" in c["text"] else ": not enough yet") for c in conds if c["state"] == "open"]
    if "holds" not in (first, won["weak"]):
        reasons.append("no clear win: " + "; ".join((
            {"fails": "it beats its own kind but not strangers" if won["strong"] == "holds" else "not among strong files",
             "open": "strong files not settled"}[first],
            {"fails": "not at the weak tables", "open": "weak tables not settled"}[won["weak"]])))
    return {"verdict": verdict, "reasons": reasons, "conditions": conds, "fails": states.count("fails"), "won": {"strong": first, "weak": won["weak"]},
            "kin": won["strong"], "own": kin, "strangers": strange, "strangers figure": s, "full": full}


def best_called(r: dict) -> str:
    """What a row's figures are over. A row that only measures may stand beside the fixed file alone, because today's best is a bot that it is itself a part of."""
    return r["called"] or ("the fixed file" if r["measures"] and r["best"] == r["fixed"] else "today's best")


def played(r: dict, m: dict) -> bool:
    """Whether a version has sat everything its row asks for."""
    return not (m["missing"] or any(not a["done"] for a in m["attacks"].values()) or (r["br6"] is True and m["same tree"] is not False and m["br6"] is None))


def failed(j: dict) -> set:
    """The checks a version fails."""
    return {c["check"] for c in j["conditions"] if c["state"] == "fails"}


def caught(r: dict, j: dict) -> bool:
    """Whether a known bad version was refused by the check it is known for."""
    return j["verdict"] == "don't adopt" and r["bad"] in failed(j)


def not_zero(m: dict) -> List[str]:
    """The tables where the same file under a second name didn't read exactly 0 (played, not taken for granted)."""
    cells = [*m["tables"].items(), *((t + " alone", x) for t, x in m["turned"].items())]
    return [t for t, x in cells if any(c["fixed"] != Fig(0.0, 0.0) for c in x["tests"].values())]


def known_reading(cfg: dict, got: Dict[str, dict]) -> Optional[dict]:
    """The first row: a reading made before, again on the same seeds. It must come out the same to the
    last digit written down."""
    k = cfg["known"]
    f = excess(cfg, got, k["setting"], k["agent"], k["fixed"], 1, known=True)
    if f is None:
        return None
    digits = len(k["mean"].partition(".")[2])
    now = [f"{f.mean:+.{digits}f}".replace("-0." + "0" * digits, "+0." + "0" * digits), f"{f.se:.{digits}f}"]
    return {"figure": f, "now": now, "then": [k["mean"], k["se"]], "same": now == [k["mean"], k["se"]]}


def reading(cfg: dict, got: Dict[str, dict]) -> dict:
    """The whole exam: each version's figures and verdict, and whether the exam itself is sound."""
    rows, faults = {}, []
    looks = {n: got[look_name(n)] for n, r in cfg["rows"].items() if r.get("look") and look_name(n) in got}
    cfg, left = sits(cfg, got)
    known = known_reading(cfg, got)
    if known is None:
        faults.append("the known reading hasn't been played")
    elif not known["same"]:
        faults.append(f"the known reading didn't repeat: {' ± '.join(known['now'])}, written down {' ± '.join(known['then'])}")
    for name in cfg["rows"]:
        r = row_config(cfg, name)
        m = measured(cfg, got, name)
        rows[name] = {"config": r, "measured": m, "judged": judge(r, m)}
        if m["illegal"]:
            faults.append(f"{name}: {m['illegal']} illegal moves at its tables")
        if r["bad"]:
            rows[name]["right"] = caught(r, rows[name]["judged"])
            if not rows[name]["right"]:
                faults.append(f"the known bad version {name} " + (f"was not caught by {r['bad']}" if played(r, m) else "hasn't been played"))
        if r["same"]:
            wrong = not_zero(m)
            rows[name]["right"] = played(r, m) and not wrong
            if not rows[name]["right"]:
                faults.append(f"{name}, the same file as {r['same']} under a second name, " + (
                    f"didn't read exactly 0 at {', '.join(wrong)}" if wrong else "hasn't been played"))
    for check in MUST_CATCH:
        if not any(row["config"]["bad"] == check for row in rows.values()):
            faults.append(f"it has no known bad version for the check: {check}")
    if not any(row["config"]["same"] for row in rows.values()):
        faults.append("it has no file under a second name")
    out = guest(got)
    if out and out["too many"]:
        faults.append(f"too many of the outside bot's answers could not be used: {out['unusable']} of {out['decisions']:,}")
    for row in rows.values():       # an unsound exam adopts nobody and refuses nobody
        j, r = row["judged"], row["config"]
        full = full_strangers(cfg, r["strangers"])
        row["verdict"], row["reasons"] = j["verdict"], j["reasons"]
        if r["measures"]:
            row["verdict"], row["reasons"] = "only measures", ["others are read through it, so nobody asks whether it is better"]
        elif r["same"]:
            row["verdict"] = "the same" if row["right"] else "**not the same**"
        elif r["version"] and faults:
            row["verdict"], row["reasons"] = "not yet", ["the exam: " + x for x in faults] + j["reasons"]
        elif row["verdict"] == "adopt" and len(full) < FULL_STRANGERS:
            row["verdict"] = READY
            row["reasons"] = [f"a clear win, and it fails nothing, but the exam has {len(full)} full-size strangers and needs {FULL_STRANGERS}"]
        elif row["verdict"] == "adopt" and not cfg.get("both_seatings"):
            row["verdict"] = ONE_SEATING
            row["reasons"] = ["a clear win, and it fails nothing, but no strong file sat alone among five of it"]
    where = next(k for k, (a, b) in RANGES.items() if a <= cfg["seeds"]["test"][0] <= b)
    return {"name": cfg["name"], "range": where, "rows": rows, "faults": faults, "known": known, "seeds": cfg["seeds"],
            "b0": cfg.get("b0"), "outside": out, "looks": {n: x for n, x in looks.items() if n in rows}, "not played": left}


# --- the page and the ledger ---------------------------------------------------------------------

ASKED = {"holds": "yes", "fails": "no", "open": "not settled"}
CALLED = {"holds": "holds", "fails": "**fails**", "open": "not settled", "reported": "reported only", "not asked": "not asked"}


def show(f: Optional[Fig], digits: int = 2) -> str:
    return "" if f is None else f"{f.mean:+.{digits}f} ± {f.se:.{digits}f}"


BEHIND = "**behind**"


def flag(f: Optional[Fig]) -> str:
    return "" if f is None else BEHIND if f.z < -2 else "ahead" if f.z > 2 else ""


def tables_of(m: dict, part: str, title: str, more: Sequence[Tuple[str, Optional[bool]]]) -> List[str]:
    """A question's table: every opponent by itself, then the averages (each opponent counts the same)."""
    out = [f"| {title} | Hands | Test 1 | Test 2 | Both | Over the fixed file, both | |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for name, t in m["old" if part == "old" else "tables"].items():
        if t["part"] != part:
            continue
        x = t["tests"]
        both, fixed = (average([x[k][w] for k in (1, 2)]) if len(x) == 2 else None for w in ("best", "fixed"))
        hands = sum(c["hands"] for c in x.values())
        out.append(f"| {name}{' (stranger)' if t['stranger'] else ''} | {hands:,} | {show(x[1]['best'] if 1 in x else None)} | "
                   f"{show(x[2]['best'] if 2 in x else None)} | {show(both)} | {show(fixed)} | {flag(both)} |")
    for title, strangers in more:
        f = [pooled(m, part, "best", t, strangers) for t in ((1,), (2,), (1, 2))]
        if any(f):
            out.append(f"| **{title}** | | {' | '.join(show(x) for x in f)} | {show(pooled(m, part, 'fixed', (1, 2), strangers))} | |")
    return out


def turned_of(m: dict) -> List[str]:
    """The other seating's table: every strong file by itself, then the averages."""
    out = ["| Alone among five | Hands | Test 1 | Test 2 | Both | More than from five of the fixed file, both | |",
           "| --- | --- | --- | --- | --- | --- | --- |"]
    for name, t in m["turned"].items():
        x = t["tests"]
        both, fixed = (average([x[k][w] for k in (1, 2)]) if len(x) == 2 else None for w in ("best", "fixed"))
        out.append(f"| {name}{' (stranger)' if t['stranger'] else ''} | {sum(c['hands'] for c in x.values()):,} | "
                   f"{show(x[1]['best'] if 1 in x else None)} | {show(x[2]['best'] if 2 in x else None)} | {show(both)} | {show(fixed)} | "
                   f"{flag(both and -both)} |")
    for title, strangers in (("All strong files", None), ("Strangers only", True)):
        f = [pooled(m, "turned", "best", t, strangers) for t in ((1,), (2,), (1, 2))]
        if any(f):
            out.append(f"| **{title}** | | {' | '.join(show(x) for x in f)} | {show(pooled(m, 'turned', 'fixed', (1, 2), strangers))} | |")
    return out


def beside(r: dict, m: dict) -> List[str]:
    """B0's score beside the version's, and what may be said."""
    out = ["## Beside B0, the old rule engine (reported, it decides nothing)", ""]
    if m["b0"]:
        out += ["| New players every session | Hands | This version | B0 | This version minus B0 | |", "| --- | --- | --- | --- | --- | --- |"]
        out += [f"| {t} | {x['sessions'] * 300:,} | {show(x['version'], 1)} | {show(x['b0'], 1)} | {show(x['minus'], 1)} | {flag(x['minus'])} |"
                for t, x in m["b0"].items()] + [""]
    if any(m["b0"].get(t, {}).get("tests") != 2 for t in r["weak"]):
        return out + ["B0 hasn't sat all of these tables, so **nobody may say that this version beats weak players.**"]
    behind = [t for t, x in m["b0"].items() if flag(x["minus"]) != "ahead"]
    return out + [f"It isn't clearly ahead of B0 at {', '.join(behind)}, so **nobody may say that it beats weak players.**" if behind
                  else "It is ahead of B0 at every kind of weak player."]


def card(got: dict, name: str) -> str:
    """One version's page."""
    row = got["rows"][name]
    r, m, j = row["config"], row["measured"], row["judged"]
    out = [f"# {name}: {row['verdict']}", ""]
    if r["bad"]:
        out += [f"A known bad version. It must be refused by: {r['bad']}. "
                f"{'It was.' if row['right'] else '**It was not, or not yet: this exam can not be trusted.**'}", ""]
    if r["same"]:
        out += [f"The same file as {r['same']} under a second name, really played. Every figure must be exactly 0. "
                f"{'It was.' if row['right'] else '**It was not, or not yet: this exam can not be trusted.**'}", ""]
    else:
        out += ["Why:", ""] + [f"- {x}" for x in row["reasons"] or ["a clear win, and it fails nothing"]]
    behind = [t for t, x in m["tables"].items() if len(x["tests"]) == 2 and flag(average([x["tests"][k]["best"] for k in (1, 2)])) == BEHIND]
    behind += [f"{t} alone among five of it" for t, x in m["turned"].items()
               if len(x["tests"]) == 2 and flag(-average([x["tests"][k]["best"] for k in (1, 2)])) == BEHIND]
    if behind and r["version"]:
        out += [f"- look at {', '.join(behind)}: it is behind there, whatever the averages say"]
    if r["beside"]:         # words from the config, for the page only
        out += ["", "What this exam can't see:", ""] + [f"- {x}" for x in r["beside"]]
    out += ["", f"Fails: {j['fails'] or 'nothing'}. bb/100 over {best_called(r)} ({r['best']}) in the same seat on the same cards, "
            "one standard error after the ±. The fixed file is " + r["fixed"] + ".", ""]
    if r["pool"]:
        out += [f"## 1. Does it beat strong players? {ASKED[j['won']['strong']]}", ""]
        out += tables_of(m, "strong", "Five copies of", (("All strong files", None), ("Strangers only", True)))
        out += ["", f"A clear win is z {WIN} in each test: {ASKED[j['kin']]}. Also against strangers, z {STRANGER:.0f} over both: "
                f"{ASKED[j['strangers']]}.", ""]
    if r["weak"]:
        out += [f"## 2. Does it beat weaker players? {ASKED[j['won']['weak']]}", ""]
        out += tables_of(m, "weak", "New players every session", (("All weak tables", None),))
        out.append("")
        if r["version"] and got["b0"]:
            out += beside(r, m) + [""]
    if r["turned"]:
        out += ["## The other seating: one strong file among five of it", "",
                f"What the one file wins from five of this version, minus what it wins from five of {best_called(r)} on the same cards. "
                "**Less is better.** It can refuse a version and never counts as a win.", ""]
        out += turned_of(m) + [""]
    out += ["## 3. Does it fail anything?", "", "| Check | Figure | Bar | |", "| --- | --- | --- | --- |"]
    for c in j["conditions"]:
        words = "under" if c["check"] in (*LIMITS, "br6") else "upper bound under" if c["check"] == "turned" else "lower bound above"
        bar = "" if c["bar"] is None else f"{words} {c['bar']:g}"
        out.append(f"| {c['text']} | {show(c['figure'])} | {bar} | {CALLED[c['state']]} |")
    for s, a in m["attacks"].items():
        if a["stop"] and a["looks"]:
            out += ["", f"{s}: decided at {100 * a['stop']['look']:.0f}% of its deals (z {a['stop']['z']:.2f}, bar {a['stop']['bar']}). "
                    f"For the record, at {100 * LOOKS[a['looks'] - 1][0]:.0f}%: {show(a['record'])}."]
    if r["old"]:
        out += ["", "## The seven old tables (reported, they decide nothing)", ""]
        out += tables_of(m, "old", "The same five bots every session", (("All seven", None),))
        wrong = sum(c["illegal"] for t in m["old"].values() for c in t["tests"].values())
        out += ["", f"**It made {wrong} illegal moves there.**"] if wrong else []
    if m["missing"]:
        out += ["", "Not played: " + "; ".join(m["missing"]) + "."]
    return "\n".join(out) + "\n"


def page(got: dict) -> str:
    """The scorecards, the versions first, after a few lines on the exam itself."""
    k = got["known"]
    out = [f"# The exam: {got['name']}", ""]
    if got["range"] == "tuning":
        out += ["**Practice, on tuning seeds. It decides nothing.**", ""]
    out += ["| Version | Verdict | Fails | Strong players | Weaker players |", "| --- | --- | --- | --- | --- |"]
    for name, row in got["rows"].items():
        j = row["judged"]
        won = [ASKED[j["won"][k]] if row["config"][t] and not row["config"]["measures"] else "not asked" for k, t in (("strong", "pool"), ("weak", "weak"))]
        what = " (known bad)" if row["config"]["bad"] else " (a second name)" if row["config"]["same"] else ""
        out.append(f"| {name}{what} | {row['verdict']} | {'not asked' if row['config']['measures'] else j['fails'] or 'nothing'} | "
                   f"{won[0]} | {won[1]} |")
    out += [f"| {name} | not played | | | |" for name in got["not played"]]
    out += [line for name, why in got["not played"].items() for line in ("", f"**{name} wasn't played:** {why}.")]
    out += [line for name, x in got["looks"].items() for line in (
        "", f"The look before {name} was played: on paper its search repairs {x['gain']:+.2f} ± {x['se']:.2f} bb/100. That is no result of the exam.")]
    if some := [n for n, row in got["rows"].items() if row["config"]["beside"]]:
        out += ["", f"**With every word about {', '.join(some)}** goes what this exam can't see: the first lines of its card below."]
    out += ["", "**The exam itself.** " + ("It is sound." if not got["faults"] else "It can't be trusted yet: " + "; ".join(got["faults"]) + ".")]
    if k:
        out += ["", f"The known reading: {' ± '.join(k['now'])}, written down {' ± '.join(k['then'])}: {'the same' if k['same'] else '**not the same**'}."]
    if o := got["outside"]:
        out += ["", f"The outside bot decided {o['decisions']:,} times, {100 * o['no stored answer']:.1f}% without a stored answer. "
                f"{o['unusable']} answers could not be used (allowed: 1 in {1 / TROUBLE:,.0f})."]
    s = got["seeds"]
    out += ["", f"Seeds ({got['range']}): tests {s['test'][0]} and {s['test'][1]}, attackers {s['attack']}.", ""]
    order = sorted(got["rows"], key=lambda n: not got["rows"][n]["config"]["version"])
    return "\n".join(out) + "\n" + "\n".join(card(got, n) for n in order)


LEDGER = ("exam", "seeds", "version", "verdict", "fails", "strong", "strong_se", "strangers", "strangers_se", "weak", "weak_se",
          "worst_weak_table", "worst_weak", "fcpa6", "fcpa6_se", "wide_t", "wide_t_se", "br6", "sound", "why", "one_among_five",
          "one_among_five_se", "old_seven", "old_seven_se", "best")


def ledger(got: dict) -> str:
    """One line for each version (the exam's own checks aren't versions), under a header. ``best``: whom its gains are over."""
    def two(f: Optional[Fig]) -> List[str]:
        return ["", ""] if f is None else [f"{f.mean:.2f}", f"{f.se:.2f}"]

    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(LEDGER)
    for name, row in got["rows"].items():
        m, j = row["measured"], row["judged"]
        if not row["config"]["version"]:
            continue
        weak = {t: average([c["tests"][k]["best"] for k in (1, 2)]) for t, c in m["tables"].items()
                if c["part"] == "weak" and len(c["tests"]) == 2}
        worst = min(weak, key=lambda t: weak[t].mean, default=None)
        a = [m["attacks"].get(x, {}).get("record") for x in LIMITS]
        w.writerow([got["name"], got["range"], name, row["verdict"], j["fails"], *two(pooled(m, "strong", "best", (1, 2))),
                    *two(j["strangers figure"]), *two(pooled(m, "weak", "best", (1, 2))), worst or "",
                    f"{weak[worst].mean:.2f}" if worst else "", *two(a[0]), *two(a[1]), two(m["br6"])[0],
                    "no" if got["faults"] else "yes", "; ".join(row["reasons"]), *two(pooled(m, "turned", "best", (1, 2))),
                    *two(pooled(m, "old", "best", (1, 2))), row["config"]["best"]])
    return buf.getvalue()


def plain(x):
    """The reading as JSON can hold it."""
    if isinstance(x, Fig):
        return {"mean": x.mean, "se": x.se if math.isfinite(x.se) else None}
    if isinstance(x, dict):
        return {str(k): plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [plain(v) for v in x]
    return None if isinstance(x, float) and not math.isfinite(x) else x


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.exam.read")
    p.add_argument("--config", required=True)
    p.add_argument("--ledger", help="add each version's line to this file (docs/research/exam_ledger.csv)")
    p.add_argument("dir")
    a = p.parse_args(argv)
    with open(a.config, encoding="utf-8") as f:
        cfg = json.load(f)
    got = reading(cfg, load(os.path.expanduser(a.dir)))
    if a.ledger:
        lines = list(csv.DictReader(io.StringIO(ledger(got))))
        if os.path.exists(a.ledger):        # an older ledger may have fewer columns
            with open(a.ledger, newline="", encoding="utf-8") as f:
                lines = list(csv.DictReader(f)) + lines
        with open(a.ledger, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, LEDGER, restval="", lineterminator="\n")
            w.writeheader()
            w.writerows(lines)
    print(page(got))
    return 0


if __name__ == "__main__":
    sys.exit(main())
