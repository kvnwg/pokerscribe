"""The sizes, the price and the chances in PLAN.md, by simulation::

    python3 docs/research/runs/exam/fourth/chances.py [REPEATS]

Made-up readings go to the exam's own reader, with the row of the next council from the real config. What the new council truly wins more than today's is put in; the errors come from what is
known: how far the two lie apart in one session (``APART``, the pilot of 25 December 2026), and the third exam's figures for everything about the plain file. The exam's checks on itself
are taken as passed. Standard library only."""
import importlib.util
import math
import os
import random
import sys
from collections import Counter
from typing import Dict, Union

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("exam_fourth_dry", os.path.join(HERE, "dry_run.py"))
dry = importlib.util.module_from_spec(_spec)      # type: ignore[arg-type]
_spec.loader.exec_module(dry)                     # type: ignore[union-attr]
MC, R = dry.MC, dry.R

# bb/100 between the two councils in one session of 300 hands, on the same cards: the weak kinds from the pilot, the strong files from the real exams (PLAN.md, "The pilot").
APART = {"strong": 7, "turned": 9, "formula": 48, "amateur": 44, "learned": 34}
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
            kind, n, tests = t if part == "weak" else part, r["sessions"][part], {}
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


def chances(lead: Union[float, dict], strong: float, repeats: int, rng: random.Random, sessions: dict = {}) -> Counter:
    """How often the new council is adopted, how often it wins clearly at the weak tables, and what stops it."""
    r, said = row(sessions), Counter()
    for _ in range(repeats):
        j = R.judge(r, drawn(r, lead, strong, rng))
        said["adopt"] += j["verdict"] == "adopt"
        said["wins"] += j["won"]["weak"] == "holds"
        said.update({f"stopped: {c['check']}" for c in j["conditions"] if c["state"] in ("fails", "open")})
    return Counter({k: v / repeats for k, v in said.items()})


LEADS, LOSSES = (2, 2.4, 3, 4, 5, 7), (0.0, 0.25, 0.5)


def main() -> None:
    repeats, rng, n = int(sys.argv[1]) if len(sys.argv) > 1 else 2000, random.Random(1), sizes()
    print("| Part, in this order | Minutes | If the councils think 1.3 times as long |\n| --- | --- | --- |")
    usual, slow = minutes(n), minutes(n, 1.3)
    for k in usual:
        print(f"| {k} | {usual[k]:.0f} | {slow[k]:.0f} |")
    print(f"| **The whole run** | **{sum(usual.values()):.0f}, ${sum(usual.values()) / 60 * PRICE:.2f}** | **{sum(slow.values()):.0f}, ${sum(slow.values()) / 60 * PRICE:.2f}** |\n")
    for words, m in (("The new file, without a next council", minutes(n)), ("The new file and the next council", minutes(MC.THREE_COUNCILS, councils=3))):
        t = sum(m.values()) + sum(NEW_FILE.values())
        print(f"{words}: {t:.0f} minutes, ${t / 60 * PRICE:.2f}")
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
    print("| The same mean lead of 4, by kind (formula, amateur, learned) | Adopted | What stops it |\n| --- | --- | --- |")
    for a in (4, 0, -1, -2, -3):
        c = chances({"formula": 12 - a - 4, "amateur": a, "learned": 4}, 0.0, repeats, rng)
        print(f"| {8 - a:+d}, {a:+d}, +4 | {c['adopt']:.2f} | " + (", ".join(f"{k[9:]} {v:.2f}" for k, v in c.most_common() if k.startswith("stopped") and v >= 0.01) or "nothing") + " |")


if __name__ == "__main__":
    main()
