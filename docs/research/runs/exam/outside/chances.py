"""The chances in PLAN.md, by simulation::

    python3 docs/research/runs/exam/outside/chances.py [REPEATS]

As the council's page does it (``../council/chances.py``, whose program this uses): made-up readings around a true effect go to the exam's own
reader, at the sizes and with the tables of this exam's real config. The exam's checks on itself are taken as passed. Standard library only."""
import importlib.util
import math
import os
import random
import sys
from collections import Counter
from typing import Optional

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("council_chances", os.path.join(HERE, "..", "council", "chances.py"))
K = importlib.util.module_from_spec(_spec)      # type: ignore[arg-type]
_spec.loader.exec_module(K)                     # type: ignore[union-attr]
MC, R = K.MC, K.R

OPTIONS = K.MADE_UP["options"]
SETTINGS = {"versions": {"b": "yes", "b-council": {k: v for k, v in K.MADE_UP.items() if k != "owner on memory"}, **{n: {
                "options": o, "frozen in": "0000000", "label": "made up", "speed": "made up", "attackers": "made up"} for n, o in (
                    ("b-river", "streets=river&iters=300/1000&blind=0.2"), ("r4-river", "streets=river"))}, MC.FIFTH: MC.OUT},
            "judging seeds": next(iter(MC.GUEST_SEEDS)), "no stored answer": MC.OWN_RULE, "owner on the file": "made up", "owner on memory": "made up", "owner on two steps": "made up"}
ONE_STEP = {**SETTINGS, "versions": {**SETTINGS["versions"], "b-river": MC.OUT}, "owner on two steps": ""}
K.R4["bot"] = K.R4["outside"]
# B over R4, bb/100 (docs/research/runs/outside_bot/). "ours": B among five of R4, the paid match (full_size/RESULTS.md). "strangers": B never met
# these two files; taken as its lead over R4 in that whole match. The weak kinds: AS_BASE.md, part 1, and their errors. "turned": what R4, and then
# another file, wins more from five of B than from five of R4: the paid match again. The attackers haven't tried B: 0 more than from R+.
B = {"ours": 1.25, "strangers": 1.41, "formula": -0.36, "amateur": -0.23, "learned": -1.45, "turned": (-1.57, -1.41)}
WEAK_ERROR = {"formula": 0.50, "amateur": 0.58, "learned": 0.58}
# What the council adds. At the weak kinds: measured on B itself (../../outside_bot/COUNCIL_ON_B.md, section 4: +14.3 ± 0.9). The rest is measured on R4 only
# (../council/chances.py, its case 1): 0.5 lost to strangers.
COUNCIL = {**{k: v for k, v in K.LAB.items() if k not in ("fcpa6", "wide-t")}, "formula": 14.8, "amateur": 16.0, "learned": 12.0}
# One session's spread, what the council adds. "strong" and "turned": measured with B's real file and the repair of the council's draw (PLAN.md, "The small whole run"):
# 10 to 14, and 15 where five of it sit. The weak kinds are from R4 (../council/chances.py), and on B they were smaller: 20 to 27.
COUNCIL_SPREAD = {**K.SPREAD, "strong": 14, "turned": 15}
# One session's spread of B against one of our files, measured with B's real file (dry_run.py; the weak kinds agree with AS_BASE.md's errors), and one
# attacker's deal, B against R+.
SPREAD = {"strong": 58, "turned": 58, "formula": 55, "amateur": 64, "learned": 63, "fcpa6": 540, "wide-t": 840}
# The council's page adds R4's own spread against R+ to an attacker's. Here that is already in it.
SPREAD.update({k: math.sqrt(SPREAD[k] ** 2 - K.R4_SPREAD[k] ** 2) for k in ("fcpa6", "wide-t")})
ON_TOP = {k: (SPREAD[k] ** 2 + COUNCIL_SPREAD[k] ** 2) ** 0.5 for k in SPREAD}
# R4 with search on the river, one session against R4 in the same seat: a lab file with and without it (PLAN.md, "The small whole run"), and the search
# session's own match, 23 among strangers and 17 to 22 at the weak kinds. An attacker's deal, against R4: nobody has measured it, a guess.
RIVER_SPREAD = {"strong": 27, "turned": 25, "formula": 22, "amateur": 26, "learned": 24, "fcpa6": 200, "wide-t": 300}
# What one session's result differs by, against R4 in the same seat, read in one step. And what each adds to the file that it sits on.
ALONE = {"b": SPREAD, "b-council": ON_TOP, "b-river": {k: math.hypot(SPREAD[k], RIVER_SPREAD[k]) for k in SPREAD}, "r4-river": RIVER_SPREAD}
ADDS = {"b-council": COUNCIL_SPREAD, "b-river": RIVER_SPREAD, "r4-river": RIVER_SPREAD}
# What the attackers win more from B than from R+, and how sure that is (../../outside_bot/ATTACKERS.md). fcpa6: two readings against a lab file of ours, +2.46 ± 1.61 and
# +5.67 ± 1.72, and +2.0 ± 1.9 against R+ on other deals. So around 4, give or take 2.
ATTACKERS = {"fcpa6": (4.0, 2.0), "wide-t": (-120.0, 13.0)}


def truth(over: dict, fcpa6: float = 0.0, wide: float = 0.0) -> dict:
    """``fcpa6``, ``wide``: what the attacker wins more from B than from R+."""
    return {**over, "fcpa6": fcpa6 - K.R4["fcpa6"], "wide-t": wide - K.R4["wide-t"]}


def with_council(b: dict, gain: float = 1.0, strong: float = 1.0) -> dict:
    """``gain``: this share of what the council adds at the weak kinds. ``strong``: of what it does among strong files."""
    out = {k: b[k] + COUNCIL[k] * (gain if k in R.WEAK else strong) for k in b if k != "turned"}
    return {**out, "turned": tuple(x + y for x, y in zip(b["turned"], COUNCIL["turned"]))}


def river(gain: float, weak: float = 0.0, turned: Optional[float] = None, attackers: float = 0.0) -> dict:
    """R4 with search on the river, over R4: at every strong table, at the weak tables, what a strong file wins more from five of it (by itself: what
    it wins from five of us, the five win from it, so ``-gain``; B's two seatings agree like that, 1.25 and -1.57), and what the attackers win more
    from it than from R4."""
    turned = -gain if turned is None else turned
    return {"ours": gain, "strangers": gain, **dict.fromkeys(R.WEAK, weak), "turned": (turned, turned), "fcpa6": attackers, "wide-t": attackers}


def searched(gain: float, weak: float = 0.0) -> dict:
    """The outside bot's file with search on the river: ``gain`` more than that file among strong files, ``weak`` more at the weak kinds."""
    return {**{k: B[k] + (weak if k in R.WEAK else gain) for k in B if k != "turned"}, "turned": tuple(x - gain for x in B["turned"])}


def in_two_steps(cfg: dict, name: str) -> tuple:
    """The spreads of one session that give the errors of the two-step reading at a version's own sessions: what it adds on those, and the outside
    bot's file on its many more. R4 with search is read straight against R4, and only R4 against R+ comes from the many (not at the outside bot's own
    table, one of its four). That the first sessions are the same ones is left out: what is added has little to do with that file's own luck."""
    n, many = (R.row_config(cfg, x)["sessions"] for x in (name, "b"))
    on, base = dict(ALONE[name]), dict(K.R4_SPREAD)
    for k in ("strong", "turned", *R.WEAK):
        few, all_ = (x.get(k, x["weak" if k in R.WEAK else k]) for x in (n, many))
        if name == "r4-river":
            base[k] *= math.sqrt(few / all_ if k in R.WEAK else (3 * few / all_ + 1) / 4)
        else:
            on[k], base[k] = math.hypot(ADDS[name][k], SPREAD[k] * math.sqrt(few / all_)), K.R4_SPREAD[k] * math.sqrt(few / all_)
    for s in R.LIMITS:
        on[s] = math.hypot(ADDS[name][s] * thinner(cfg, name, s), 0 if name == "r4-river" else SPREAD[s])
    return on, base


def thinner(cfg: dict, name: str, setting: str) -> float:
    """An attacker's deal against one that thinks counts so much more in the error, because that one meets only the first of the many deals."""
    return math.sqrt(cfg["attack"][setting] / R.deals_of(cfg, setting, R.row_config(cfg, name)))


def chances(name: str, true, repeats: int, rng: random.Random, two: bool = False) -> Counter:
    """``true``: the truth, or a program that draws one for every exam. ``two``: the row is read in two steps."""
    cfg = MC.outside(made_up=SETTINGS if two else ONE_STEP)
    row, said = R.row_config(cfg, name), Counter()
    spread, base = in_two_steps(cfg, name) if two and name != "b" else ({k: v * (thinner(cfg, name, k) if k in R.LIMITS else 1) for k, v in x.items()}
                                                                       for x in (ALONE[name], K.R4_SPREAD))
    for _ in range(repeats):
        j = R.judge(row, K.drawn(row, cfg, true() if callable(true) else true, spread, rng, base))
        said.update([j["verdict"], *(k for k, v in j["won"].items() if v == "holds")] + [f"fails {c}" for c in R.failed(j)])
        if j["verdict"] == "not yet":
            said.update({f"open {c['check']}" for c in j["conditions"] if c["state"] == "open"})
    return Counter({k: v / repeats for k, v in said.items()})


def refused_for(kind: str, true: float, sessions: int, repeats: int, rng: random.Random) -> float:
    """How often B alone is refused for one weak kind, if it is truly ``true`` over R4 there and that table has so many sessions a test."""
    cfg = MC.outside(made_up=SETTINGS)
    row = R.row_config(cfg, "b")
    row, no = {**row, "sessions": {**row["sessions"], kind: sessions}}, 0
    for _ in range(repeats):
        j = R.judge(row, K.drawn(row, cfg, truth({**B, kind: true}), SPREAD, rng))
        no += any(c["state"] == "fails" and c["text"].startswith(kind) for c in j["conditions"])
    return no / repeats


def main() -> None:
    repeats, rng = int(sys.argv[1]) if len(sys.argv) > 1 else 4000, random.Random(1)
    plain = {"strangers": "strangers", "turned": "the other seating", "strong": "strong files", "wide-t": "wide-T", "weak": "a weak kind"}

    def unsure() -> dict:
        return {**B, **{k: rng.gauss(B[k], WEAK_ERROR[k]) for k in R.WEAK}}

    def seen(over: dict) -> dict:
        """With the attackers as read twice, over what that leaves open."""
        return truth(over, *(rng.gauss(*ATTACKERS[k]) for k in ("fcpa6", "wide-t")))
    cases = [
        ("B alone, exactly as measured", "b", lambda: seen(B)),
        ("B alone, over what the weak tables leave open", "b", lambda: seen(unsure())),
        *((f"{who}{read}", "b-council", lambda gain=gain, strong=strong: seen(with_council(unsure(), gain, strong)), two)
          for two, read in ((False, "; read in one step"), (True, "; **in two steps**")) for who, gain, strong in (
              ("B with the council, as measured on B at the weak kinds", 1.0, 1.0), ("The same, but it loses nothing among strong files", 1.0, 0.0),
              ("B with the safer council (\"pays first\"): two thirds of the gain", 2 / 3, 1.0), ("The same, but it loses nothing among strong files", 2 / 3, 0.0),
              ("The safer council, if a third of the gain is left on B", 1 / 3, 1.0), ("The council, if it wins nothing at all on B", 0.0, 0.0))),
        *((f"B with search on the river: {gain:+} among strong files, {weak:+} at every weak kind; **in two steps**", "b-river",
           lambda gain=gain, weak=weak: seen({**searched(gain, weak), **{k: rng.gauss(B[k], WEAK_ERROR[k]) + weak for k in R.WEAK}}), True)
          for gain, weak in ((1, 0), (1, 0.5), (1, 1), (1, 2), (2, 2))),
    ]
    print("| The truth, with the attackers as read twice | Adopted | Refused | Not yet | What stops it | What leaves it open |\n| --- | --- | --- | --- | --- | --- |")
    for name, who, true, *two in cases:
        c = chances(who, true, repeats, rng, *two)
        stops, opens = (", ".join(f"{plain.get(w, w)} {v:.2f}" for k, v in c.most_common() if v >= 0.005 and (w := k[len(how):]) and k.startswith(how)) or "nothing"
                        for how in ("fails ", "open "))
        print(f"| {name} | **{c['adopt']:.2f}** | {c['don' + chr(39) + 't adopt']:.2f} | {c['not yet']:.2f} | {stops} | {opens} |")
    for what, steps in (("fcpa6", (0, 2, 4, 5.7, 7, 8, 9, 10, 12)), ("wide-T", (0, 5, 10, 15, 20, 30))):
        print(f"\nIf {what} really wins so much more from B than from R+: how often the attackers let B through")
        print(", ".join(f"+{x}: {1 - chances('b', truth(B, **({'fcpa6': x} if what == 'fcpa6' else {'wide': x})), repeats, rng)['fails ' + what.lower()]:.2f}" for x in steps))
    print("\nR4 with search on the river, by what it truly wins more than R4 at the strong tables; nothing lost anywhere else\n| It truly wins | "
          "Read in two steps: adopted | Refused | Not yet | In one step: adopted | Refused | Not yet |\n| --- | --- | --- | --- | --- | --- | --- |")
    for x in (0, 0.5, 1, 1.5, 2, 3):
        c = [chances("r4-river", river(x), repeats, rng, two) for two in (True, False)]
        print(f"| {x:+} | " + " | ".join(f"{y[k]:.2f}" for y in c for k in ("adopt", "don't adopt", "not yet")) + " |")
    print("\nIf it wins at the weak kinds too (adopted, in two steps and in one)")
    for gain, weak in ((0.45, 0.3), (0.9, 0.65), (1.8, 1.3)):       # the last: what the lab files say (../../search_next/river/RESULTS.md)
        print(f"{gain:+} among strong files, {weak:+} at every weak kind: " + ", ".join(f"{chances('r4-river', river(gain, weak), repeats, rng, two)['adopt']:.2f}" for two in (True, False)))
    print("\nThe same at +2, in two steps, if something else gets worse")
    for what, more in (("1 lost at every weak kind", {"weak": -1.0}), ("a strong file wins as much from five of it as from five of R4", {"turned": 0.0}), ("the attackers win 5 more", {"attackers": 5.0}),
                       ("the attackers win 10 more", {"attackers": 10.0})):
        c = chances("r4-river", river(2.0, **more), repeats, rng, True)
        print(f"{what}: {c['adopt']:.2f}", {k[6:]: round(v, 2) for k, v in c.items() if k.startswith("fails ")}, {k[5:]: round(v, 2) for k, v in c.items() if k.startswith("open ")})
    steps = (-0.5, -1.0, -1.25, -1.45, -1.75)
    print("\nHow often B alone is refused for the learned players, by what it truly is behind R4 there\n| Sessions a test | " + " | ".join(map(str, steps)) + " |")
    print("| --- |" + " --- |" * len(steps))
    for n in (18000, 36000, 72000, 144000, 288000):
        print(f"| {n:,} | " + " | ".join(f"{refused_for('learned', x, n, repeats // 2, rng):.2f}" for x in steps) + " |")


if __name__ == "__main__":
    main()
