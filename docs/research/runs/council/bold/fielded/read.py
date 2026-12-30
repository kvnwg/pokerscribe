"""Reads the tables of run.sh: every form less the first one, by session, in bb/100 with one standard error.

    python3 read.py FOLDER [FORMS] [--chips]
"""
import csv
import glob
import math
import os
import sys

KINDS = ["formula", "amateur", "learned", "gut", "folk"]


def stats(x):
    n, mean = len(x), sum(x) / len(x)
    return mean, math.sqrt(sum((v - mean) ** 2 for v in x) / (n - 1) / n)


def together(parts):
    """The plain mean over the kinds."""
    return sum(m for m, _ in parts) / len(parts), math.sqrt(sum(e * e for _, e in parts)) / len(parts)


def load(folder, column):
    """{kind: {words of the arm: {session: bb/100}}}"""
    rows = {}
    for path in sorted(glob.glob(os.path.join(folder, "*.csv"))):
        with open(path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                assert r["illegal"] == "0" and r["hands"] == "300", path
                of = rows.setdefault(r["table"], {}).setdefault(r["arm"], {})
                assert r["session"] not in of, "a session twice"
                of[r["session"]] = float(r[column]) / 3
    return rows


def passes(parts):
    """The exam's rule for its three weak kinds: 2.5 errors ahead over them, and none below -2 with two errors counted in."""
    mean, error = together(parts)
    return mean > 2.5 * error, all(m - 2 * e > -2 for m, e in parts)


def main():
    words = [x for x in sys.argv[1:] if not x.startswith("--")]
    folder = words[0]
    forms = words[1] if len(words) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "forms.txt")
    names = [line.split() for line in open(forms, encoding="utf-8") if line.strip()]
    rows = load(folder, "played" if "--chips" in sys.argv else "priced")
    kinds = [k for k in KINDS if k in rows]
    sessions = {k: sorted(rows[k][names[0][1]], key=int) for k in kinds}
    print("sessions: " + ", ".join(f"{k} {len(sessions[k])}" for k in kinds))
    print("| bb/100 | " + " | ".join(kinds) + " | exam's three | all |\n" + "| --- " * (len(kinds) + 3) + "|")
    show = lambda x: f"{x[0]:+.1f} ± {x[1]:.1f}"
    plain = "plain"
    for k, (name, arm) in enumerate(names):
        for base, what in [(plain, "over the file")] + ([(names[0][1], f"less {names[0][0]}")] if k else []):
            parts = {t: stats([rows[t][arm][s] - (rows[t][base][s] if base != plain or "--chips" in sys.argv else 0) for s in sessions[t]]) for t in kinds}
            three = [parts[t] for t in KINDS[:3] if t in parts]
            line = [show(parts[t]) for t in kinds] + [show(together(three)) if len(three) == 3 else "", show(together(list(parts.values())))]
            print(f"| {name}, {what} | " + " | ".join(line) + " |")
            if base != plain and len(three) == 3:
                ahead, none = passes(three)
                print(f"|   the exam's rule | {'ahead by 2.5 errors' if ahead else 'not clearly ahead'}; {'no kind below -2' if none else 'a kind may be below -2'} |")


if __name__ == "__main__":
    main()
