"""Could the exam see what more training of `big-tree` brings? Made-up exams, judged by the exam's own reader (../../../exam/next/chances.py), with `big-tree` as today's best
(the owner's choice, 25 December 2026) and the plain longer file as the version. $0::

    python3 docs/research/runs/trainer_hands/full_size/longer/chances.py [REPEATS]

A gain is over `big-tree`, the same at every table of its kind. Standard library only."""
import importlib.util
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("exam_next_chances", os.path.join(HERE, *[".."] * 3, "exam", "next", "chances.py"))
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

# `big-tree` over R+ at each table, bb/100, as the third exam measured it (../../../exam/next/RESULTS.md). It takes the place of "R4" there: today's best.
C.R4 = {"ours": 2.05, "stranger": 1.14, "second": 1.36, "bot": 0.96, "formula": 3.70, "amateur": 5.89, "learned": -0.06, "turned": -1.35}
# One session's spread of two files' difference: the errors of `big-tree` less R4 there, times the root of the 30,000 sessions. Two files of one training may differ less.
SPREAD = {"strong": 35, "turned": 36, "formula": 35, "amateur": 43, "learned": 38}
ATTACKERS = {"fcpa6": -1.2, "wide-t": 1.2}      # as measured for `big-tree`


def truth(strong: float, weak: float) -> dict:
    return {**dict.fromkeys(("ours", "stranger", "second", "bot"), strong), **dict.fromkeys(("formula", "amateur", "learned"), weak), "turned": -strong, **ATTACKERS}


def adopted(strong: float, weak: float, repeats: int, times: int = 1, spread: float = 1.0) -> float:
    """How often the plain file is adopted. ``times``: that many times today's sessions among strong files. ``spread``: times the measured one."""
    cfg, rng = C.config(), random.Random(1)
    C.SPREAD = {k: (C.SPREAD[k][0], v * spread) for k, v in SPREAD.items()}
    new = C.P.names(cfg)[0]
    s = cfg["rows"][new]["sessions"]
    cfg["rows"][new]["sessions"] = {**s, **{k: s[k] * times for k in ("strong", "turned")}}
    row = C.R.row_config(cfg, new)
    return sum(C.R.judge(row, C.drawn(cfg, truth(strong, weak), 0.0, 0.0, rng)[0])["verdict"] == "adopt" for _ in range(repeats)) / repeats


def error(times: int = 1) -> float:
    """Of the lead over `big-tree` among strong files, in one of the two tests."""
    cfg = C.config()
    return SPREAD["strong"] / math.sqrt(4 * times * cfg["rows"][C.P.names(cfg)[0]]["sessions"]["strong"])


def main() -> None:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
    print(f"Error of the lead among strong files in one test: {error():.3f}, with four times the sessions {error(4):.3f}\n")
    print("| True gain among strong files | Adopted, today's size | Four times the sessions there | Today's size, if two such files differ a third less |\n| --- | --- | --- | --- |")
    for g in (0, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.45, 0.50):
        print(f"| {g:+.2f} | {adopted(g, 0, n):.2f} | {adopted(g, 0, n, 4):.2f} | {adopted(g, 0, n, 1, 2 / 3):.2f} |")
    print("\n| True gain at the weak tables, with +0.15 among strong files | Adopted, today's size |\n| --- | --- |")
    for w in (0, 0.3, 0.5, 0.6, 0.8):
        print(f"| {w:+.1f} | {adopted(0.15, w, n):.2f} |")


if __name__ == "__main__":
    main()
