"""Reads the sessions of ../EXAM_KINDS_2.md, once, when all have played::

    python3 docs/research/runs/council/next_version/exam_kinds_2/read.py FOLDER_WITH_ROWS... [V2='WORDS'] [V2P='WORDS'] [rounds=30]
    python3 docs/research/runs/council/next_version/exam_kinds_2/read.py same OLD_FOLDER NEW_FOLDER     # V0 and the plain file in both, to the last digit; prints no figure

V2 and V2P play in runs of their own on the same cards. ``rounds``: ten a machine, 440 sessions; every machine has a lab file of its own. Everything is `priced` (every move that isn't the plain file's, played out 60 times), in bb/100:
``room`` writes a session's big blinds. A difference is paired by session, its error too. Written on 25 December 2026 before any figure was read (17:01 UTC;
the forms of the second start 17:22). Standard library only."""
import csv
import glob
import importlib.util
import math
import os
import random
import sys
from typing import Dict, List, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
A_ROUND = {"formula": 12, "amateur": 20, "learned": 12}
SIZES = {k: 10 * n for k, n in A_ROUND.items()}
CARDS = {"formula": "1318511", "amateur": "1318512", "learned": "1318513"}
PLAYERS = "1316684"
FORMS = {"plain": "plain", "V0": "salt=1&home=seat&pays=0.06&credit=7.5", "V1b 0.20": "salt=1&home=seat&pays=0.20&credit=7.5&agree=off&bluffs=agree"}
Rows = Dict[Tuple[str, int, str], Dict[str, str]]


def rows(folders: List[str], forms: Dict[str, str]) -> Rows:
    """Every row by kind, session and form. A row that was played in two runs has to be the same in both."""
    got: Rows = {}
    name = {v: k for k, v in forms.items()}
    for folder in folders:
        for path in sorted(glob.glob(os.path.join(folder, "*.csv"))):
            with open(path, newline="") as f:
                for r in csv.DictReader(f):
                    if r["arm"] not in name:
                        raise SystemExit(f"a form that wasn't named: {r['arm']}")
                    key = (r["table"], int(r["session"]), name[r["arm"]])
                    if (r["tables"], r["seed"], r["hands"]) != (PLAYERS, CARDS[r["table"]], "300"):
                        raise SystemExit(f"not of this plan: {key}")
                    if got.setdefault(key, r) != r:
                        raise SystemExit(f"played twice, and not the same: {key}")
    return got


def whole(got: Rows, forms: Dict[str, str]) -> Rows:
    want = {(k, s, a) for k, n in SIZES.items() for s in range(n) for a in forms}
    if set(got) != want:
        raise SystemExit(f"not all have played: {len(want - set(got))} rows are missing, {len(set(got) - want)} aren't planned. Nothing is read.")
    bad = sum(int(r["illegal"]) for r in got.values())
    if bad:
        raise SystemExit(f"{bad} moves against the rules")
    return got


def same(old: str, new: str) -> None:
    """The first start's V0 and plain rows against the second's. Says only how many there are and how many differ."""
    def of(folder: str) -> Dict[Tuple[str, str, str], Dict[str, str]]:
        got = {}
        for path in sorted(glob.glob(os.path.join(folder, "*.csv"))):
            with open(path, newline="") as f:
                got.update({(r["table"], r["session"], r["arm"]): r for r in csv.DictReader(f) if r["arm"] in (FORMS["plain"], FORMS["V0"])})
        return got
    a, b = of(old), of(new)
    both = sorted(set(a) & set(b))
    print(f"{len(both)} rows of V0 and the plain file are in both; {sum(a[k] != b[k] for k in both)} differ")


def mean(x: List[float]) -> Tuple[float, float]:
    m = sum(x) / len(x)
    return m, math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x))


def lead(got: Rows, kind: str, a: str, b: str, what: str = "priced", machine: int = -1) -> Tuple[float, float]:
    """``a`` minus ``b`` at one kind, bb/100, paired by session: all of them, or one machine's ten rounds."""
    def won(s: int, arm: str) -> float:
        r = got[kind, s, arm]
        return float(r[what]) * 100 / int(r["hands"])
    ten = 10 * A_ROUND[kind]
    return mean([won(s, a) - won(s, b) for s in (range(SIZES[kind]) if machine < 0 else range(machine * ten, (machine + 1) * ten))])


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
    if sys.argv[1] == "same":
        return same(*sys.argv[2:])
    named = dict(w.split("=", 1) for w in sys.argv[1:] if w.startswith(("V2=", "V2P=", "rounds=")))
    rounds = int(named.pop("rounds", 10))
    SIZES.update({k: rounds * n for k, n in A_ROUND.items()})
    forms = {**FORMS, **named}
    got = whole(rows([w for w in sys.argv[1:] if not w.startswith(("V2=", "V2P=", "rounds="))], forms), forms)
    new = [a for a in forms if a not in ("plain", "V0")]
    pairs = [(a, "V0") for a in new] + [(b, a) for i, a in enumerate(new) for b in new[i + 1:]]
    for title, what, list_ in (("bb/100, played out, by session", "priced", pairs + [(a, "plain") for a in forms if a != "plain"]), ("As the cards fell, not played out", "played", pairs)):
        print(f"| {title} | " + " | ".join(SIZES) + " | The three, each counted once |\n| --- |" + " --- |" * 4)
        for a, b in list_:
            x = [lead(got, k, a, b, what) for k in SIZES]
            print(f"| {a} minus {b} | " + " | ".join(map(fig, x)) + f" | {fig(together(x))} |")
        print()
    if rounds > 10:
        print("| By machine, the mean of the three kinds, played out: it decides nothing | " + " | ".join(f"rounds {10 * m} to {10 * m + 9}" for m in range(rounds // 10)) + " |\n| --- |" + " --- |" * (rounds // 10))
        for a, b in pairs:
            print(f"| {a} minus {b} | " + " | ".join(fig(together([lead(got, k, a, b, machine=m) for k in SIZES])) for m in range(rounds // 10)) + " |")
        print()
    print("| Moves that aren't the plain file's, of 1,000 | " + " | ".join(SIZES) + " |\n| --- |" + " --- |" * 3)
    for a in list(forms)[1:]:
        share = [1000 * sum(int(got[k, s, a]["changed"]) for s in range(n)) / sum(int(got[k, s, a]["moves"]) for s in range(n)) for k, n in SIZES.items()]
        print(f"| {a} | " + " | ".join(f"{x:.0f}" for x in share) + " |")
    print("\n| The chance that the exam adopts it (exam/fourth/chances.py) | If the leads are exactly these | With their errors: rule 4 asks one half |\n| --- | --- | --- |")
    for a in new:
        exact, unsure = chance({k: lead(got, k, a, "V0") for k in SIZES})
        print(f"| {a} | {exact:.2f} | **{unsure:.2f}** |")


if __name__ == "__main__":
    main()
