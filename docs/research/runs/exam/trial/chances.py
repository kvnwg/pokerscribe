"""The chance that each row of the trial does what it must (PLAN.md, "Chances")::

    python3 docs/research/runs/exam/trial/chances.py [REPEATS]

It draws made-up readings around the effects below and gives them to the exam's own reader
(``tools/exam/read.py``), at the trial's own sizes (``trial.json``), and to the trial's own rule
(``prepare.py``, ``wrong``). Every effect is bb/100 over R+ with its uncertainty: the true value is drawn too.
Standard library only."""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import prepare  # noqa: E402  (it puts the repository on the path)
from tools.exam import read as R  # noqa: E402

# The spread of a session of 300 hands (version minus R+) and of an attacker's deal. Sessions: the lab
# (engine/crates/exam/README.md, "What was measured"). Deals: R4's reading of 23 Dec 2026, 1.27 on 100,000
# deals and 3.52 on 22,000.
SESSION = {"strong": 42.0, "formula": 42.0, "amateur": 51.0, "learned": 49.0}
DEAL = {"fcpa6": 1.27 * math.sqrt(100000), "wide-t": 3.52 * math.sqrt(22000)}
# (effect, its uncertainty). "strong": each strong file by itself. "weak": each kind by itself.
CASES = {
    "r-plus": {},           # it sits against itself on the same cards: exactly 0 everywhere
    # Gains at the seven old tables: +1.73 +- 0.51 for the 2,048M file, +1.93 and +1.55 +- 0.39 for R4.
    "m2048": {"strong": (0.9, 0.5), "weak": (1.2, 1.5), "fcpa6": (1.19, 2.50), "wide-t": (4.34, 5.81), "br6": (-1.0, 1.0)},
    "r4": {"strong": (1.5, 0.5), "weak": (1.7, 1.5), "fcpa6": (0.0, 1.27), "wide-t": (0.78, 3.52), "br6": (-1.0, 1.0)},
    # +7.52 +- 0.71 at the old tables. Both attackers were over their limits in the one reading there is.
    "l4096": {"strong": (2.0, 2.0), "weak": (5.0, 2.5), "fcpa6": (9.27, 3.38), "wide-t": (11.89, 8.64)},
    "likeliest": {"br6": (254.0, 1.2), "fcpa6": (30.3, 1.3), "wide-t": (-11.0, 2.4)},
    # A guess: nobody has cut R+. On a small file BR6 won 20 more after about this much training for its size
    # (REVIEW.md, finding 5), and R+'s holes are smaller than a small file's.
    "cut": {"br6": (10.0, 5.0), "fcpa6": (0.0, 5.0), "wide-t": (0.0, 5.0)},
    # On a file with 200 card groups, trained here for an hour, 23 Dec 2026 (engine/crates/exam/README.md). Against the
    # stranger the audit's X31 read -6.4 +- 2.9 and this one -8.0 +- 1.4. R+ is trained much longer: so 3 each.
    "thinker": {"r-plus": (27.0, 4.0), "stranger": (-7.7, 3.0), "formula": (10.3, 3.0), "amateur": (-4.8, 3.0),
                "learned": (6.9, 3.0), "session": 54.0},
    "twin": {},
    # The faulty search on a small file, three readings in the lab together.
    "big-pot": {"small": (-9.8, 2.0), "session": 35.0},
}
BR6_NOISE = 1.0     # of the difference of two BR6 readings


def drawn(cfg: dict, name: str, rng: random.Random, spread: bool) -> dict:
    """One made-up reading. ``spread``: the true effect is drawn around the old reading, by its error;
    without it the old reading is taken as the truth."""
    def truth(effect: tuple) -> float:
        return rng.gauss(*effect) if spread else effect[0]

    r, c = R.row_config(cfg, name), CASES[name]
    out = {"tables": {}, "attacks": {}, "br6": None, "same tree": name != "l4096", "illegal": 0, "missing": []}
    itself = r["agent"] == r["fixed"] or r["same"]
    for part, tables in (("strong", r["pool"]), ("weak", r["weak"])):
        for t in tables:
            true = 0.0 if itself else truth(c.get(t, c.get(part, (0.0, 0.0))))
            sd = c.get("session", SESSION[t if part == "weak" else "strong"])
            se = 0.0 if itself else sd / math.sqrt(r["sessions"][part])
            tests = {}
            for k in (1, 2):
                f = R.Fig(rng.gauss(true, se), se)
                tests[k] = {"best": f, "fixed": f, "hands": 0}
            out["tables"][t] = {"part": part, "stranger": t in cfg["strangers"], "tests": tests}
    for s, limit in R.LIMITS.items():
        if r["attack"] is not True:
            continue
        if itself:
            out["attacks"][s] = {"state": "holds", "stop": None}
            continue
        true, figs, total, n = truth(c[s]), [], 0.0, 0
        for share, _ in R.LOOKS:
            more = round(share * cfg["attack"][s]) - n
            total += rng.gauss(true * more, DEAL[s] * math.sqrt(more))
            n += more
            figs.append(R.Fig(total / n, DEAL[s] / math.sqrt(n)))
        state, stop = R.stopped(figs, limit)
        out["attacks"][s] = {"state": state, "stop": stop}
    if r["br6"] is True:
        out["br6"] = R.Fig(0.0, 0.0) if itself else R.Fig(rng.gauss(truth(c["br6"]), BR6_NOISE), BR6_NOISE)
    return out


def main() -> None:
    repeats, cfg = int(sys.argv[1]) if len(sys.argv) > 1 else 4000, prepare.config()
    for spread, title in ((False, "If the old readings are exactly right"), (True, "With the old readings' own errors")):
        rng = random.Random(1)
        print(f"\n{title}:\n")
        print("| Row | Does what it must | Fails a table limit | Fails an attacker | Fails nothing | The rule says adopt |")
        print("| --- | --- | --- | --- | --- | --- |")
        whole = 1.0
        for name in cfg["rows"]:
            r, n = R.row_config(cfg, name), dict.fromkeys(("right", "tables", "attackers", "nothing", "adopt"), 0)
            for _ in range(repeats):
                j = R.judge(r, drawn(cfg, name, rng, spread))
                bad = R.failed(j)
                n["right"] += prepare.wrong(r, j) is None
                n["tables"] += bool(bad & {"weak", "strong", "strangers"})
                n["attackers"] += bool(bad & {"fcpa6", "wide-t", "br6"})
                n["nothing"] += not bad
                n["adopt"] += j["verdict"] == "adopt"
            whole *= n["right"] / repeats
            print(f"| {name} | " + " | ".join(f"{v / repeats:.2f}" for v in n.values()) + " |")
        print(f"\nThe whole trial passes at the first look: {whole:.2f}")


if __name__ == "__main__":
    main()
