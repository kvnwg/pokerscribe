"""The sizes, the price and the chances in PLAN.md, by simulation::

    python3 docs/research/runs/exam/fourth/chances.py [REPEATS]
    python3 docs/research/runs/exam/fourth/chances.py by-kind formula=+8.8±2.1 amateur=-2.1±2.1 learned=+11.6±2.1     # the launch's rule: is the chance one half or more?
    python3 docs/research/runs/exam/fourth/chances.py by-kind (the three kinds) strong=-0.1±0.1 strong-apart=14 weak-apart=55     # the same for a council that plays further away from today's
    python3 docs/research/runs/exam/fourth/chances.py file [REPEATS]          # a new file of ours: alone, and with today's council in one step and in three (PLAN.md, "Three steps")
    python3 docs/research/runs/exam/fourth/chances.py rows FOLDER             # its spreads, from the third exam's sessions (../next/results/raw.tar.xz, unpacked)

``strong``: what it wins more than today's among strong files. ``strong-apart`` and ``weak-apart``: how far the two lie apart in one session of 300 hands, bb/100 (without the words 7 and 42).

Made-up readings go to the exam's own reader, with the row of the next council from the real config. What the new council truly wins more than today's is put in; the errors come from what is
known: how far the two lie apart in one session (``APART``), and the third exam's figures for everything about the plain file. The exam's checks on itself
are taken as passed. Standard library only."""
import contextlib
import importlib.util
import math
import os
import random
import sys
from collections import Counter
from typing import Callable, Dict, Iterator, List, Tuple, Union

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("exam_fourth_dry", os.path.join(HERE, "dry_run.py"))
dry = importlib.util.module_from_spec(_spec)      # type: ignore[arg-type]
_spec.loader.exec_module(dry)                     # type: ignore[union-attr]
MC, R = dry.MC, dry.R

# bb/100 between the two councils in one session of 300 hands, on the same cards: the weak kinds from the manager's 1,200 sessions (council/next_version/EXAM_KINDS.md; the pilot's 120 said
# 48, 44 and 34), the strong files from the real exams (PLAN.md, "The pilot").
APART = {"strong": 7, "turned": 9, "formula": 42, "amateur": 42, "learned": 42}
# The same between the new council and the plain file.
ON_TOP = {"strong": 7, "turned": 9, "formula": 44, "amateur": 50, "learned": 43}
# What today's council wins more than the plain file, and the plain file more than R+ with its error in both tests together: the third exam (exam/next/RESULTS.md).
TODAY = {"strong": 0.05, "turned": 0.0, "formula": 13.7, "amateur": 14.0, "learned": 10.7}
FILE = {"strong": (1.4, 0.21), "turned": (-1.3, 0.2), "formula": (3.7, 0.24), "amateur": (5.9, 0.29), "learned": (-0.1, 0.27)}
ATTACKS = {"fcpa6": (-1.2, 478), "wide-t": (1.2, 669)}        # more than from R+, and one deal's spread
# Core seconds a session on the rented machine, one council: the third exam's plan, and its run took as long as that plan said.
CORE = {"strong": 4.6, "weak": 5.2, "turned": 26.7}
NEW_THINKS = 1.0        # times as long as today's council (the pilot)
MINUTES = {"Start, build, the known reading, the files (the outside bot's 28 GB too)": 15, "The plain file's tables, and the exam's checks on itself": 9, "The attackers": 5,
           "BR6 against R+, `likeliest` and `cut`": 26}
PRICE = 1.53
# The sealed people first, if that switch is on (PLAN.md): ten blocks of 100 tables one after the other, the folk's program, and the files' checksums once more.
PEOPLE = 10
# What a new plain file adds (PLAN.md, "A new file of ours"): its own tables beside the plain file's, and the attackers on it and on the council that sits on it.
NEW_FILE = {"The new file's own tables": 5, "The attackers on it, alone and with the council": 3}
FETCH = 4       # and up to so much for its 16 GB from the bucket: at 75 MB a second, the slowest that was ever seen here

# A new file (PLAN.md, "Three steps"). bb/100 between two files in one session on the same cards, and between a file with today's council and the file alone: the third exam's own sessions
# (``rows``: `big-tree` and R4, 7,200 sessions in both seatings and 1,000 at each weak kind). And the plain files' error a table and test, with all their sessions there.
FILES_APART = {"strong": 34.9, "turned": 36.2, "formula": 38.6, "amateur": 49.4, "learned": 42.7}
COUNCIL_ADDS = {"strong": 4.2, "turned": 4.0, "formula": 27.1, "amateur": 31.2, "learned": 27.8}
MANY = {"strong": 0.285, "turned": 0.297, "formula": 0.281, "amateur": 0.357, "learned": 0.315}
MADE_UP_FILE = {"sits": "yes", "name": "five", "file": "made-up.bps", "bytes": "1", "sha256": "0" * 64, "run": "made-up", "owner on memory": "made up", "cards": "k200-flopturn"}     # as `five` will be: `big-tree` is a stranger to it
# True leads of the file: among strong files (in the other seating 0.7 of that), at the weak tables. The first three are what the lab leaves likely.
TRUE_LEADS = ((0.8, 0.6), (1.0, 0.6), (1.4, 0.8), (0.0, 0.0), (-1.0, -1.0))


def row(sessions: dict = {}) -> dict:
    cfg = MC.two_councils(made_up=dry.STAND_IN)
    if sessions:
        cfg["rows"][MC.NEW]["sessions"] = sessions
    return R.row_config(cfg, MC.NEW)


def sizes() -> dict:
    return dict(MC.TWO_COUNCILS)


def minutes(n: dict, slower: float = 1.0, councils: int = 2) -> Dict[str, float]:
    tables = {"strong": 4, "weak": 3, "turned": 4}
    ours = sum(2 * tables[p] * n[p] * CORE[p] * (councils - 1 + NEW_THINKS) for p in tables) / 64 / 60
    return {**MINUTES, "The two councils' tables": ours * slower}


def drawn(r: dict, lead: Union[float, dict], strong: float, rng: random.Random) -> dict:
    """One made-up reading of the new council. ``lead``: over today's at the weak kinds. ``strong``: over today's among strong files, in both seatings."""
    out: dict = {"tables": {}, "turned": {}, "old": {}, "b0": {}, "attacks": {}, "br6": None, "same tree": False, "own tree": R.own_tree(None, None), "illegal": 0, "missing": []}
    for part, tables in (("strong", r["pool"]), ("weak", r["weak"]), ("turned", r["turned"])):
        for t in tables:
            kind, n, tests = t if part == "weak" else part, r["sessions"].get(t, r["sessions"][part]), {}
            true = (lead[t] if isinstance(lead, dict) else lead) if part == "weak" else strong if part == "strong" else -strong
            level, error = FILE[kind]
            for k in (1, 2):
                apart, more = APART[kind] / math.sqrt(n), ON_TOP[kind] / math.sqrt(n)
                luck = rng.gauss(0, 1)
                one = math.hypot(error * math.sqrt(2), more)
                tests[k] = {"best": R.Fig(true + apart * luck, apart), "hands": 0,
                            "fixed": R.Fig(true + TODAY[kind] + level + more * luck + rng.gauss(0, error * math.sqrt(2)), one)}
            out["turned" if part == "turned" else "tables"][t] = {"part": part, "stranger": t in r["strangers"], "tests": tests}
    for s, (true, deal) in ATTACKS.items():
        figs, total, n = [], 0.0, 0
        for share, _ in R.LOOKS:
            more = round(share * R.DEALS[s]) - n
            total, n = total + rng.gauss(true * more, deal * math.sqrt(more)), n + more
            figs.append(R.Fig(total / n, deal / math.sqrt(n)))
        state, stop = R.stopped(figs, R.LIMITS[s])
        out["attacks"][s] = {"state": state, "stop": stop}
    return out


def chances(lead: Union[float, dict, Callable[[], dict]], strong: Union[float, Callable[[], float]], repeats: int, rng: random.Random, sessions: dict = {}) -> Counter:
    """How often the new council is adopted, how often it wins clearly at the weak tables, and what stops it. ``lead`` and ``strong`` may be drawn anew for every exam."""
    r, said, draws = row(sessions), Counter(), lead if callable(lead) else lambda: lead
    for _ in range(repeats):
        j = R.judge(r, drawn(r, draws(), strong() if callable(strong) else strong, rng))
        said["adopt"] += j["verdict"] == "adopt"
        said["wins"] += j["won"]["weak"] == "holds"
        said.update({f"stopped: {c['check']}" for c in j["conditions"] if c["state"] in ("fails", "open")})
    return Counter({k: v / repeats for k, v in said.items()})


def kinds_of(words: List[str]) -> Dict[str, Tuple[float, float]]:
    """``formula=+8.8±2.1`` and so on: a lead over today's council at each weak kind, with its error."""
    got = {}
    for w in words:
        k, _, x = w.partition("=")
        mean, _, error = x.replace(" ", "").partition("±")
        got[k] = (float(mean), float(error))
    if set(got) != set(R.WEAK) or len(got) != len(words):
        raise SystemExit(f"each of the three weak kinds once: {', '.join(R.WEAK)}")
    return got


def by_kind(figures: Dict[str, Tuple[float, float]], repeats: int, rng: random.Random, sessions: dict = {}, strong: Tuple[float, float] = (0.0, 0.0)) -> Tuple[float, float]:
    """The chance to be adopted if the leads are truly the figures, and with their errors: then every round draws its own true leads. The launch goes by the second."""
    exact = chances({k: m for k, (m, _) in figures.items()}, strong[0], repeats, rng, sessions)["adopt"]
    return exact, chances(lambda: {k: rng.gauss(m, e) for k, (m, e) in figures.items()}, (lambda: rng.gauss(*strong)) if strong[1] else strong[0], repeats, rng, sessions)["adopt"]


def further(words: List[str]) -> Tuple[List[str], Tuple[float, float], Dict[str, float]]:
    """The kinds' words, the figure among strong files, and the spreads: a council with a second file lies further from today's than two councils on one file do."""
    kinds, strong, apart = [], (0.0, 0.0), {}
    for w in words:
        k, _, x = w.partition("=")
        if k == "strong":
            mean, _, error = x.replace(" ", "").partition("±")
            strong = (float(mean), float(error or 0))
        elif k in ("strong-apart", "weak-apart"):
            apart[k.split("-")[0]] = float(x)
        else:
            kinds.append(w)
    return kinds, strong, apart


def file_drawn(r: dict, strong: float, weak: float, rng: random.Random, how: str) -> dict:
    """One made-up reading of a new file: alone, or with today's council in ``one`` step or in ``three``. The luck in each part is drawn by itself, and a figure over the fixed
    file shares with the one over today's best what the file and its council did."""
    out: dict = {"tables": {}, "turned": {}, "old": {}, "b0": {}, "attacks": {s: {"state": "holds", "stop": {"figure": R.Fig(0.0, 1.0)}} for s in R.LIMITS}, "br6": None, "same tree": False,
                 "own tree": R.own_tree(None, None), "illegal": 0, "missing": []}
    for part, tables in (("strong", r["pool"]), ("weak", r["weak"]), ("turned", r["turned"])):
        for t in tables:
            kind, n, tests = t if part == "weak" else part, r["sessions"].get(t, r["sessions"][part]), {}
            true, few = weak if part == "weak" else strong if part == "strong" else -0.7 * strong, 0.0 if how == "alone" else COUNCIL_ADDS[kind] / math.sqrt(n)
            files = MANY[kind] if how != "one" else FILES_APART[kind] / math.sqrt(n)
            for k in (1, 2):
                own, council, other = rng.gauss(0, files), rng.gauss(0, few), rng.gauss(0, few)
                level = true + FILE[kind][0] + (0.0 if how == "alone" else TODAY[kind])
                tests[k] = {"best": R.Fig(true + own + council - other, math.sqrt(files ** 2 + 2 * few ** 2)), "hands": 0,
                            "fixed": R.Fig(level + MANY[kind] * (0.5 * own / files + math.sqrt(0.75) * rng.gauss(0, 1)) + council, math.hypot(MANY[kind], few))}
            out["turned" if part == "turned" else "tables"][t] = {"part": part, "stranger": t in r["strangers"], "tests": tests}
    return out


def file_chances(strong: float, weak: float, how: str, repeats: int, sessions: dict = {}) -> Counter:
    """How often the exam's judge adopts a new file that is truly so much better, and what stays open or fails when it doesn't. The attackers are taken as passed."""
    cfg = MC.two_councils(file=MADE_UP_FILE)
    name = "five" if how == "alone" else "five-council"
    cfg["rows"][name]["sessions"] = {**cfg["rows"][name]["sessions"], **sessions}
    r, rng, said = R.row_config(cfg, name), random.Random(1), Counter()
    for _ in range(repeats):
        j = R.judge(r, file_drawn(r, strong, weak, rng, how))
        said["adopt"] += j["verdict"] == "adopt"
        said["wins"] += "holds" in j["won"].values()
        said.update({f"stopped: {c}" for c in {x["check"] for x in j["conditions"] if x["state"] in ("fails", "open")}})
    return Counter({k: v / repeats for k, v in said.items()})


def more_weak(n: int) -> float:
    """The minutes that ``n`` sessions a test at every weak kind cost more than the page's, for two councils."""
    return 2 * 3 * (n - sizes()["weak"]) * CORE["weak"] * 2 / 64 / 60


def file_page(repeats: int = 4000) -> None:
    print("| True lead of the file: strong files, weak tables | The file alone | With today's council, in one step | **In three steps** | What stops it then |\n" + "| --- " * 5 + "|")
    for strong, weak in TRUE_LEADS:
        c = {how: file_chances(strong, weak, how, repeats) for how in ("alone", "one", "three")}
        words = ", ".join(f"{k[9:]} {v:.2f}" for k, v in c["three"].most_common() if k.startswith("stopped") and v >= 0.01) or "nothing"
        print(f"| {strong:+g}, {weak:+g} | {c['alone']['adopt']:.2f} | {c['one']['adopt']:.2f} | **{c['three']['adopt']:.2f}** | {words}; no clear win {1 - c['three']['wins']:.2f} |")
    print("\n| Sessions at each weak kind, each test | " + " | ".join(f"Adopted at {a:+g}, {b:+g}" for a, b in TRUE_LEADS[:3]) + " | A weak kind's own limit stays open, at the second | More minutes | More dollars |\n" + "| --- " * 7 + "|")
    for n in (1800, 2700, 3600):
        c, m = [file_chances(a, b, "three", repeats, {"weak": n}) for a, b in TRUE_LEADS[:3]], more_weak(n)
        print(f"| {n:,} | " + " | ".join(f"{x['adopt']:.2f}" for x in c) + f" | {c[1]['stopped: weak']:.2f} | {m:.0f} | ${m / 60 * PRICE:.2f} |")


def file_spreads(folder: str) -> None:
    """The third exam's council sessions, one by one: how far `big-tree` lies from R4, today's council on it from the file alone, and what the two have in common."""
    got = R.load(folder)
    spread = lambda x: R.average_of(x).se * math.sqrt(len(x))       # noqa: E731
    lines: Dict[str, list] = {}
    for name, x in got.items():
        if "big-tree-council" in x.get("names", ()):
            _, part, _, test, *table = name[:-5].split("-")
            t = "-".join(table)
            many = got[(R.turned_name if part == "turned" else R.play_name)("versions", int(test), t)]
            of = dict(zip(x["names"], x["kept"]))
            council, files = [a - b for a, b in zip(of["big-tree-council"], of["big-tree"])], [a - b for a, b in zip(of["big-tree"], of["r4"])]
            both = [a + b for a, b in zip(council, files)]
            share = (spread(both) ** 2 - spread(council) ** 2 - spread(files) ** 2) / 2 / spread(council) / spread(files)
            lines.setdefault("turned" if part == "turned" else t if t in R.WEAK else "strong", []).append((spread(files), spread(council), share, R.minus(many, "big-tree", "r4").se))
    print("| Kind | Two files in one session | The council and its file | How much the two go together | The files' error, all sessions |\n" + "| --- " * 5 + "|")
    for k in FILES_APART:
        a, b, c, d = (sum(v) / len(v) for v in zip(*lines[k]))
        print(f"| {k} | {a:.1f} | {b:.1f} | {c:+.2f} | {d:.3f} |")


@contextlib.contextmanager
def spread(apart: Dict[str, float]) -> Iterator[None]:
    """While it is open, the two councils lie so far apart in one session. Both seatings of strong files grow alike, and so does the distance to the plain file."""
    before = dict(APART), dict(ON_TOP)
    for part, parts in (("strong", ("strong", "turned")), ("weak", R.WEAK)):
        times = apart.get(part, APART[parts[0]]) / APART[parts[0]]
        for k in parts:
            APART[k], ON_TOP[k] = APART[k] * times, ON_TOP[k] * times
    try:
        yield
    finally:
        APART.update(before[0])
        ON_TOP.update(before[1])


def more_at_one_kind(n: int) -> float:
    """The minutes that ``n`` sessions a test at one weak kind cost more than the page's."""
    return 2 * (n - sizes()["weak"]) * CORE["weak"] * (1 + NEW_THINKS) / 64 / 60


LAB = {"formula": (8.8, 2.1), "amateur": (-2.1, 2.1), "learned": (11.6, 2.1)}       # EXAM_KINDS.md, 25 December 2026, on a lab file
LEADS, LOSSES = (2, 2.4, 3, 4, 5, 7), (0.0, 0.25, 0.5)


def launch_rule(words: List[str], repeats: int = 4000) -> None:
    words, strong, apart = further(words)
    figures = kinds_of(words)
    with spread(apart):
        exact, unsure = by_kind(figures, repeats, random.Random(1), {}, strong)
    if apart or strong != (0.0, 0.0):
        print(f"Among strong files {strong[0]:+g} ± {strong[1]:g}. Apart in one session: {apart.get('strong', APART['strong']):g} among strong files, {apart.get('weak', APART['formula']):g} at weak tables.")
    print(f"Adopted, if the leads are truly {', '.join(f'{k} {m:+.1f}' for k, (m, _) in figures.items())}: {exact:.2f}\nAdopted, with their errors: {unsure:.2f}")
    print(f"One half was asked with the errors in it. {'The exam may be bought.' if unsure >= 0.5 else 'THE EXAM IS NOT BOUGHT.'}")


def main() -> None:
    if sys.argv[1:2] == ["by-kind"]:
        return launch_rule(sys.argv[2:])
    if sys.argv[1:2] == ["file"]:
        return file_page(*map(int, sys.argv[2:3]))
    if sys.argv[1:2] == ["rows"]:
        return file_spreads(sys.argv[2])
    repeats, rng, n = int(sys.argv[1]) if len(sys.argv) > 1 else 2000, random.Random(1), sizes()
    print("| Part, in this order | Minutes | If the councils think 1.3 times as long |\n| --- | --- | --- |")
    usual, slow = minutes(n), minutes(n, 1.3)
    for k in usual:
        print(f"| {k} | {usual[k]:.0f} | {slow[k]:.0f} |")
    print(f"| **The whole run** | **{sum(usual.values()):.0f}, ${sum(usual.values()) / 60 * PRICE:.2f}** | **{sum(slow.values()):.0f}, ${sum(slow.values()) / 60 * PRICE:.2f}** |\n")
    for words, m in (("The new file, without a next council", minutes(n)), ("The new file and the next council", minutes(MC.THREE_COUNCILS, councils=3))):
        t = sum(m.values()) + sum(NEW_FILE.values())
        print(f"{words}: {t:.0f} minutes, ${t / 60 * PRICE:.2f}; with a slow bucket {t + FETCH:.0f}, ${(t + FETCH) / 60 * PRICE:.2f}")
    print()
    print("The sealed people first: " + "; ".join(f"{t:.0f} minutes, ${t / 60 * PRICE:.2f}" for t in (sum(usual.values()) + PEOPLE, sum(slow.values()) + 1.2 * PEOPLE)) + "\n")
    error = math.sqrt(sum(APART[k] ** 2 for k in R.WEAK) / n["weak"]) / 3
    print(f"The error of the new council minus today's at the weak tables, each test: {error:.2f}. Sessions a kind for 0.22: {n['weak'] * (error / 0.22) ** 2:,.0f}\n")
    print("| True lead at each weak kind | " + " | ".join(map(str, LEADS)) + " |\n| --- |" + " --- |" * len(LEADS))
    got = [chances(x, 0.0, repeats, rng) for x in LEADS]
    print("| A clear win at the weak tables | " + " | ".join(f"{c['wins']:.2f}" for c in got) + " |\n| **Adopted** | " + " | ".join(f"**{c['adopt']:.2f}**" for c in got) + " |")
    was = {k: (APART[k], ON_TOP[k]) for k in ("strong", "turned")}
    for k in was:
        APART[k], ON_TOP[k] = 1.4 * APART[k], 1.4 * ON_TOP[k]
    print("| Adopted, if the two lie 1.4 times as far apart among strong files | " + " | ".join(f"{chances(x, 0.0, repeats, rng)['adopt']:.2f}" for x in LEADS) + " |\n")
    for k, (a, b) in was.items():
        APART[k], ON_TOP[k] = a, b
    print("| True loss among strong files, with a lead of 5 at the weak tables | " + " | ".join(map(str, LOSSES)) + " |\n| --- |" + " --- |" * len(LOSSES))
    print("| **Not adopted** | " + " | ".join(f"**{1 - chances(5, -x, repeats, rng)['adopt']:.2f}**" for x in LOSSES) + " |\n")
    exact, unsure = by_kind(LAB, repeats, rng)
    print(f"The lab's leads by kind, exactly as read: {exact:.2f}. With their errors: {unsure:.2f}\n")
    print("| The true lead at `amateur`, with +8.8 at `formula` and +11.6 at `learned` | Adopted | What stops it |\n| --- | --- | --- |")
    for a in (2, 1, 0, -0.5, -1, -1.5, -2, -3):
        c = chances({"formula": 8.8, "amateur": a, "learned": 11.6}, 0.0, repeats, rng)
        print(f"| {a:+g} | {c['adopt']:.2f} | " + (", ".join(f"{k[9:]} {v:.2f}" for k, v in c.most_common() if k.startswith("stopped") and v >= 0.01) or "nothing") + " |")
    print("\n| Sessions at `amateur`, each test | A true 0 there | A true -1 | A true -2 | The lab's figures with their errors | More minutes | More dollars |\n" + "| --- " * 7 + "|")
    for x in (1800, 2700, 3600, 5400, 7200):
        size, m = {**n, "amateur": x}, more_at_one_kind(x)
        cells = [chances({"formula": 8.8, "amateur": a, "learned": 11.6}, 0.0, repeats, rng, size)["adopt"] for a in (0, -1, -2)] + [by_kind(LAB, repeats, rng, size)[1]]
        print(f"| {x:,} | " + " | ".join(f"{c:.2f}" for c in cells) + f" | {m:.0f} | ${m / 60 * PRICE:.2f} |")


if __name__ == "__main__":
    main()
