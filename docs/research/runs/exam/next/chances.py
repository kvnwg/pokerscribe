"""The chances in PLAN.md, by simulation::

    python3 docs/research/runs/exam/next/chances.py [REPEATS]

What is expected of the new file is its training's own plan (docs/research/runs/trainer_hands/full_size/PLAN.md, "What the money buys"). Made-up
readings around it go to the exam's own reader, for both versions, at the sizes and with the tables of the next exam's real config: R4 is today's
best and sits at the strong tables, R+ is the fixed file. The version with the council is read in two steps: the plain file's figure, with its luck,
and on top of it what the council adds. The exam's checks on itself are taken as passed. Standard library only."""
import importlib.util
import math
import os
import random
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("exam_next_prepare", os.path.join(HERE, "prepare.py"))
P = importlib.util.module_from_spec(_spec)      # type: ignore[arg-type]
_spec.loader.exec_module(P)                     # type: ignore[union-attr]
MC, R = P.MC, P.R

# bb/100 over R+ in the same seat. "ours": at the table of our own strong file. It was R+'s in the first exam and is R4's now, so its figures
# stand in for it. "turned": what one strong file wins more from five of them.
R4 = {"ours": 1.42, "stranger": 1.02, "bot": 0.84, "second": 1.15, "formula": 0.37, "amateur": 2.40, "learned": -0.51, "turned": -1.00}
# What the new file wins more than R4. The three kinds stand to each other as they did for L4096, the full-size file with limps (the first exam: +4.98, +3.56, +1.47).
LIMPS = {"formula": 1.64, "amateur": 0.22, "learned": -1.87}


def file(strong: float, weak: float, fcpa6: float, bot: float = -1.0) -> dict:
    """``strong``, ``weak``: over R4, on average. ``bot``: at the outside bot's own table, one of the four. ``fcpa6``: what the attacker wins more than from R+; wide-T's
    limit was never near. What a strong file wins from five of it: for R4 it was the same thing seen from the other side (+1.11 and -1.00 over R+), for L4096 0.7 better than that
    (0.25 behind R4 one way, 0.58 ahead the other). Half of that lead is taken here."""
    others = (4 * strong - bot) / 3
    return {"ours": others, "stranger": others, "second": others, "bot": bot, **{k: weak + v for k, v in LIMPS.items()}, "turned": -strong - 0.35, "fcpa6": fcpa6, "wide-t": -15.0}


# What the council adds: the smaller of two measurements at each kind, on the outside bot's file in the second exam and on the bigger tree's lab files (../../trainer_hands/pairs/COUNCIL.md).
COUNCIL = {"strong": 0.0, "formula": 11.1, "amateur": 11.2, "learned": 8.1}
CASES = {
    "1. The middle of what is expected": (file(-0.2, 2.4, 3.0), 1.0, 0.0),
    "2. The best of it": (file(0.0, 3.3, 1.0), 1.0, 0.0),
    "3. The worst of it": (file(-0.5, 1.4, 5.0), 1.0, 0.0),
    "4. As 1, and the council adds only a third": (file(-0.2, 2.4, 3.0), 1 / 3, 0.0),
    "5. As 1, and the council loses 0.5 among strong files": (file(-0.2, 2.4, 3.0), 1.0, -0.5),
    "6. As 1, and the council does nothing at all": (file(-0.2, 2.4, 3.0), 0.0, 0.0),
    "7. The file wins nothing at the weak tables, the council works": (file(-0.2, 0.0, 3.0), 1.0, 0.0),
}
# One session's spread against R+ and against R4: L4096's errors in the first exam, times the root of its sessions. And one attacker's deal.
SPREAD = {"strong": (42, 39), "turned": (44, 41), "formula": (44, 44), "amateur": (55, 55), "learned": (51, 51)}
DEAL = {"fcpa6": 478, "wide-t": 669}
SHARED = 0.5        # how much the two differences go together: the new file's luck is in both
# One session's spread of what the council adds on the same cards: the second exam's own, on the outside bot's file (4 to 10, 6 to 12, and 21 to 28).
ON_TOP = {"strong": 7, "turned": 8.5, "formula": 22, "amateur": 28, "learned": 22}


def drawn(cfg: dict, true: dict, gain: float, strong: float, rng: random.Random) -> tuple:
    """One made-up exam: what was measured of the plain file, and of the same file with the council."""
    new, top = P.names(cfg)
    empty = {"old": {}, "b0": {}, "br6": None, "same tree": False, "own tree": R.own_tree(None, None), "illegal": 0, "missing": []}
    plain, council = ({"tables": {}, "turned": {}, "attacks": {}, **empty} for _ in range(2))
    r, few = R.row_config(cfg, new), R.row_config(cfg, top)["sessions"]
    for part, tables in (("strong", r["pool"]), ("weak", r["weak"]), ("turned", r["turned"])):
        for t in tables:
            key, where = "turned" if part == "turned" else "ours" if t == cfg["best"] else t, "turned" if part == "turned" else "tables"
            kind = t if part == "weak" else part
            root, tests, over = math.sqrt(r["sessions"].get(t, r["sessions"][part])), {}, {}
            fixed, best = (x / root for x in SPREAD[kind])
            adds = COUNCIL[t] * gain if part == "weak" else strong if part == "strong" else -strong
            more = ON_TOP[kind] / math.sqrt(few.get(t, few[part]))
            for k in (1, 2):
                a = rng.gauss(0, 1)
                b = SHARED * a + math.sqrt(1 - SHARED ** 2) * rng.gauss(0, 1)
                tests[k] = {"fixed": R.Fig(true[key] + R4[key] + fixed * a, fixed), "best": R.Fig(true[key] + best * b, best), "hands": 0}
                c = rng.gauss(adds, more)
                over[k] = {"hands": 0, **{who: R.Fig(tests[k][who].mean + c, math.hypot(tests[k][who].se, more)) for who in ("fixed", "best")}}
            for out, x in ((plain, tests), (council, over)):
                out[where][t] = {"part": part, "stranger": t in cfg["strangers"], "tests": x}
    for s, limit in R.LIMITS.items():
        figs, total, n = [], 0.0, 0
        for share, _ in R.LOOKS:
            more = round(share * cfg["attack"][s]) - n
            total, n = total + rng.gauss(true[s] * more, DEAL[s] * math.sqrt(more)), n + more
            figs.append(R.Fig(total / n, DEAL[s] / math.sqrt(n)))
        state, stop = R.stopped(figs, limit)
        # They meet the council with empty notes, and then it plays the file: one reading for both.
        plain["attacks"][s] = council["attacks"][s] = {"state": state, "stop": stop}
    return plain, council


def config() -> dict:
    return MC.version("new", "new.bps", 1, "0" * 64, 1316601, reader=True, council=MC.next_settings(dict.fromkeys(("council", "council's code", "free tests", "owner on memory", "owner on two steps"), "yes")))


def chances(case: tuple, repeats: int, rng: random.Random) -> Counter:
    """How often each version gets which answer, by the plan's rule for the pair: ``plain yes``, ``council yes``, ``both yes``, and so on."""
    cfg, said = config(), Counter()
    rows = [R.row_config(cfg, n) for n in P.names(cfg)]
    word = {"adopt": "yes", "don't adopt": "no"}
    for _ in range(repeats):
        a, b = (R.judge(r, m) for r, m in zip(rows, drawn(cfg, *case, rng)))
        plain, council = (word.get(j["verdict"], "open") for j in (a, b))
        if plain == "no" and R.failed(a) & set(P.ABOUT_THE_FILE):
            council = "no"
        said.update([f"plain {plain}", f"council {council}", f"pair {plain}/{council}", *(f"plain fails {c}" for c in R.failed(a)), *(f"council fails {c}" for c in R.failed(b))])
        said.update(f"plain wins {k}" for k, v in a["won"].items() if v == "holds")
    return Counter({k: v / repeats for k, v in said.items()})


def main() -> None:
    repeats, rng = int(sys.argv[1]) if len(sys.argv) > 1 else 4000, random.Random(1)
    print("| The truth | The plain file: adopted | What stops it | With the council: adopted | Not settled | What stops it | Neither |\n| --- | --- | --- | --- | --- | --- | --- |")
    for name, case in CASES.items():
        c = chances(case, repeats, rng)
        stops = [", ".join(f"{k[len(w):]} {v:.2f}" for k, v in c.most_common() if k.startswith(w) and v >= 0.005) or "nothing" for w in ("plain fails ", "council fails ")]
        neither = sum(v for k, v in c.items() if k.startswith("pair ") and "yes" not in k)
        print(f"| {name} | **{c['plain yes']:.2f}** | {stops[0]} | **{c['council yes']:.2f}** | {c['council open']:.2f} | {stops[1]} | {neither:.2f} |")
    print("\nBy what the file truly loses to R4 among strong files, the rest as in case 1: plain adopted, with the council adopted")
    print(", ".join(f"{x:+.2f}: {c['plain yes']:.2f} and {c['council yes']:.2f}" for x in (0.0, -0.25, -0.5, -0.75, -1.0) for c in [chances((file(x, 2.4, 3.0), 1.0, 0.0), repeats, rng)]))
    print("\nBy what fcpa6 truly wins more from it than from R+, the same two")
    print(", ".join(f"{x:+d}: {c['plain yes']:.2f} and {c['council yes']:.2f}" for x in (1, 3, 5, 6, 7, 8, 9) for c in [chances((file(-0.2, 2.4, x), 1.0, 0.0), repeats, rng)]))


if __name__ == "__main__":
    main()
