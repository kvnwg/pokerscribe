"""Reads the 440 sessions of ../EXAM_KINDS_2.md, once, when all have played::

    python3 docs/research/runs/council/next_version/exam_kinds_2/read.py FOLDER_WITH_THE_ROWS

Everything is `priced` (every move that isn't the plain file's, played out 60 times), in bb/100: ``room`` writes a session's big blinds. A difference is
paired by session, its error too. Written on 25 December 2026, 17:05 UTC, before any figure was read. Standard library only."""
import csv
import glob
import importlib.util
import math
import os
import random
import sys
from typing import Dict, List, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
SIZES = {"formula": 120, "amateur": 200, "learned": 120}
CARDS = {"formula": "1318511", "amateur": "1318512", "learned": "1318513"}
PLAYERS = "1316684"
BASE, NEXT = "salt=1&home=seat", "credit=7.5&agree=off&bluffs=agree"
FORMS = {"plain": "plain", "V0": f"{BASE}&pays=0.06&credit=7.5", "V1b 0.15": f"{BASE}&pays=0.15&{NEXT}", "V1b 0.20": f"{BASE}&pays=0.20&{NEXT}",
         "V1b 0.20 with P": f"{BASE}&pays=0.20&{NEXT}&kinds=GTDRP"}
PAIRS = [("V1b 0.15", "V0"), ("V1b 0.20", "V0"), ("V1b 0.20 with P", "V0"), ("V1b 0.20", "V1b 0.15"), ("V1b 0.20 with P", "V1b 0.20"),
         ("V0", "plain"), ("V1b 0.15", "plain"), ("V1b 0.20", "plain"), ("V1b 0.20 with P", "plain")]
Rows = Dict[Tuple[str, int, str], Dict[str, str]]


def rows(folder: str) -> Rows:
    got: Rows = {}
    name = {v: k for k, v in FORMS.items()}
    for path in sorted(glob.glob(os.path.join(folder, "*.csv"))):
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                key = (r["table"], int(r["session"]), name[r["arm"]])
                if key in got:
                    raise SystemExit(f"twice: {key}")
                if (r["tables"], r["seed"], r["hands"]) != (PLAYERS, CARDS[r["table"]], "300"):
                    raise SystemExit(f"not of this plan: {key}")
                got[key] = r
    want = {(k, s, a) for k, n in SIZES.items() for s in range(n) for a in FORMS}
    if set(got) != want:
        raise SystemExit(f"not all have played: {len(want - set(got))} rows are missing, {len(set(got) - want)} aren't planned. Nothing is read.")
    bad = sum(int(r["illegal"]) for r in got.values())
    if bad:
        raise SystemExit(f"{bad} moves against the rules")
    return got


def mean(x: List[float]) -> Tuple[float, float]:
    m = sum(x) / len(x)
    return m, math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x))


def lead(got: Rows, kind: str, a: str, b: str, what: str = "priced") -> Tuple[float, float]:
    """``a`` minus ``b`` at one kind, bb/100, paired by session."""
    def won(s: int, arm: str) -> float:
        r = got[kind, s, arm]
        return float(r[what]) * 100 / int(r["hands"])
    return mean([won(s, a) - won(s, b) for s in range(SIZES[kind])])


def together(figures: List[Tuple[float, float]]) -> Tuple[float, float]:
    """The plain mean over the kinds, each counted once."""
    return sum(m for m, _ in figures) / len(figures), math.sqrt(sum(e * e for _, e in figures)) / len(figures)


def fig(x: Tuple[float, float]) -> str:
    return f"{x[0]:+.1f} ± {x[1]:.1f}"


def chance(figures: Dict[str, Tuple[float, float]], repeats: int = 4000) -> Tuple[float, float]:
    path = os.path.join(HERE, "..", "..", "..", "exam", "fourth", "chances.py")
    spec = importlib.util.spec_from_file_location("exam_chances", path)
    program = importlib.util.module_from_spec(spec)      # type: ignore[arg-type]
    spec.loader.exec_module(program)                     # type: ignore[union-attr]
    return program.by_kind(figures, repeats, random.Random(1))


def main() -> None:
    got = rows(sys.argv[1])
    print("| bb/100, played out, by session | " + " | ".join(SIZES) + " | The three, each counted once |\n| --- |" + " --- |" * 4)
    for a, b in PAIRS:
        x = [lead(got, k, a, b) for k in SIZES]
        print(f"| {a} minus {b} | " + " | ".join(map(fig, x)) + f" | {fig(together(x))} |")
    print("\n| As the cards fell, not played out | " + " | ".join(SIZES) + " | The three |\n| --- |" + " --- |" * 4)
    for a, b in PAIRS[:5]:
        x = [lead(got, k, a, b, "played") for k in SIZES]
        print(f"| {a} minus {b} | " + " | ".join(map(fig, x)) + f" | {fig(together(x))} |")
    print("\n| Moves that aren't the plain file's, of 1,000 | " + " | ".join(SIZES) + " |\n| --- |" + " --- |" * 3)
    for a in list(FORMS)[1:]:
        share = [1000 * sum(int(got[k, s, a]["changed"]) for s in range(n)) / sum(int(got[k, s, a]["moves"]) for s in range(n)) for k, n in SIZES.items()]
        print(f"| {a} | " + " | ".join(f"{x:.0f}" for x in share) + " |")
    print("\n| The chance that the exam adopts it (exam/fourth/chances.py) | If the leads are exactly these | With their errors: rule 4 asks one half |\n| --- | --- | --- |")
    for a in list(FORMS)[2:]:
        exact, unsure = chance({k: lead(got, k, a, "V0") for k in SIZES})
        print(f"| {a} | {exact:.2f} | **{unsure:.2f}** |")


if __name__ == "__main__":
    main()
