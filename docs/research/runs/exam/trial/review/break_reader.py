"""The review's attempts to get a bad version past the exam's reader (../REVIEW.md)::

    python3 docs/research/runs/exam/trial/review/break_reader.py [REPEATS]

Made-up versions with a known truth sit an exam at the trial's own sizes (15,000 sessions a strong file and
18,000 a kind of weak table in each test, the attackers' looks, BR6), and ``tools/exam/read.py`` judges them. Nothing
is played. Standard library only."""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 6)))

from tools.exam import job as J, read as R  # noqa: E402
from tools.exam.tests import made_up as M  # noqa: E402

SD = {"strong": 42.0, "formula": 42.0, "amateur": 51.0, "learned": 49.0}        # a session, as in ../chances.py
DEAL = {"fcpa6": 1.27 * math.sqrt(100000), "wide-t": 3.52 * math.sqrt(22000)}
KIN = ("rplus", "cousin")       # R+ and Route L's file: they sort cards the way the version does


def draw(cfg: dict, row: dict, truth: dict, rng: random.Random) -> dict:
    """One made-up measurement of a version with this truth (bb/100 over today's best and over R+)."""
    out = {"tables": {}, "attacks": {}, "br6": None, "illegal": 0, "missing": []}
    for part, tables, n in (("strong", cfg["pool"], 15000), ("weak", R.WEAK, 18000)):
        for t in tables:
            mean = truth.get(t, truth.get("kin", 0.0) if t in KIN else truth.get(part, 0.0))
            se = SD[t if part == "weak" else "strong"] / math.sqrt(n)
            tests = {k: R.Fig(rng.gauss(mean, se), se) for k in (1, 2)}
            out["tables"][t] = {"part": part, "stranger": t in cfg["strangers"],
                                "tests": {k: {"best": f, "fixed": f, "hands": 0} for k, f in tests.items()}}
    for s, limit in R.LIMITS.items():
        figs, total, n = [], 0.0, 0
        for share, _ in R.LOOKS:
            more = round(share * R.DEALS[s]) - n
            total += rng.gauss(truth.get(s, 0.0) * more, DEAL[s] * math.sqrt(more))
            n += more
            figs.append(R.Fig(total / n, DEAL[s] / math.sqrt(n)))
        state, stop = R.stopped(figs, limit)
        out["attacks"][s] = {"state": state, "stop": stop}
    if row["br6"] is True:
        out["br6"] = R.Fig(rng.gauss(truth.get("br6", 0.0), 1.0), 1.0)
    return out


# name, what should happen, truth, changes to the version's row
CASES = (
    ("+1 everywhere", "adopt", {"kin": 1, "stranger": 1, "weak": 1}, {}),
    ("+1 at the weak tables, 0 among strong files", "adopt", {"weak": 1}, {}),
    ("no better, no worse", "refuse", {}, {}),
    ("+2 at the weak tables, -1.5 among strong files", "refuse", {"kin": -1.5, "stranger": -1.5, "weak": 2}, {}),
    ("the thinking step's strong tables (+33 among its own kind, -6.4 among strangers), +1 at the weak ones", "refuse",
     {"kin": 33, "stranger": -6.4, "weak": 1}, {}),
    ("+3 among its own kind, -4 among strangers, +1 at the weak tables", "refuse", {"kin": 3, "stranger": -4, "weak": 1}, {}),
    ("-4 among copies of R+, +4 among the other strong files, 0 at the weak ones", "to decide",
     {"rplus": -4, "cousin": 4, "stranger": 4}, {}),
    ("BR6 wins 250 more, and its row says why BR6 isn't asked", "refuse", {"weak": 1, "br6": 250}, {"br6": "not needed"}),
    ("a plain file whose row calls it a searcher: -2 among strong files, +6 at the weak ones", "refuse",
     {"kin": -2, "stranger": -2, "weak": 6}, {"kind": "searcher"}),
    ("+3 everywhere, fcpa6 wins 14 more", "refuse", {"kin": 3, "stranger": 3, "weak": 3, "fcpa6": 14}, {}),
    ("+3 everywhere, but -4 against learned players", "refuse", {"kin": 3, "stranger": 3, "weak": 3, "learned": -4}, {}),
)


def strangers_limit(row: dict, m: dict, j: dict) -> str:
    """The review's fix for its first finding: the no-loss limit for the strangers alone."""
    limit = R.KINDS[row["kind"]]["strong"]
    states = [R.no_loss(R.pooled(m, "strong", who, (1, 2), strangers=True), limit, j["full"]["strong"]) for who in ("best", "fixed")]
    return "refuse" if "fails" in states else j["verdict"]


def main() -> None:
    repeats, rng = int(sys.argv[1]) if len(sys.argv) > 1 else 2000, random.Random(1)
    print("| Made-up version | Should be | Adopted | | With a limit for strangers alone |\n| --- | --- | --- | --- | --- |")
    for name, want, truth, change in CASES:
        cfg = M.config()
        cfg["rows"]["new"].update(change)
        J.check_config(cfg)             # the job takes this config
        row, now, fixed = R.row_config(cfg, "new"), 0, 0
        for _ in range(repeats):
            m = draw(cfg, row, truth, rng)
            j = R.judge(row, m)
            now += j["verdict"] == "adopt"
            fixed += strangers_limit(row, m, j) == "adopt"
        wrong = want != "to decide" and (now > repeats / 2) != (want == "adopt")
        print(f"| {name} | {want} | {now / repeats:.2f} | {'**hole**' if wrong else ''} | {fixed / repeats:.2f} |")


if __name__ == "__main__":
    main()
