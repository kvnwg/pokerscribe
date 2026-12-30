"""Reads the tables of run.sh: every form over the plain file, and less the form `as-now`, by session, in bb/100 with one standard error.

    python3 read.py FOLDER FORMS [--chips]

FORMS: a line for each form, its name and its words (`-`: none). The mean gives every table the same weight.
"""
import csv
import glob
import math
import os
import re
import sys

ORDER = ["G", "T", "D", "R", "formula", "amateur", "learned", "gut", "folk"]
BASE = "as-now"


def stats(x):
    n, mean = len(x), sum(x) / len(x)
    return mean, math.sqrt(sum((v - mean) ** 2 for v in x) / (n - 1) / n)


def together(parts):
    return sum(m for m, _ in parts) / len(parts), math.sqrt(sum(e * e for _, e in parts)) / len(parts)


def load(folder, column):
    """{credit: {table: {words of the form: {session: bb/100}}}}, the plain file under every credit."""
    rows = {}
    for path in sorted(glob.glob(os.path.join(folder, "*.csv"))):
        with open(path, encoding="utf-8") as f:
            read = list(csv.DictReader(f))
        credits = {m[1] for m in (re.search(r"credit=(\d+)", r["arm"]) for r in read) if m}
        for r in read:
            assert r["illegal"] == "0" and r["hands"] == "300", path
            own = re.search(r"credit=(\d+)", r["arm"])
            words = re.sub(r"^.*&kinds=[A-Z]+&?", "", r["arm"]) or "-"
            for credit in [own[1]] if own else credits:
                of = rows.setdefault(credit, {}).setdefault(r["table"], {}).setdefault(words, {})
                assert r["session"] not in of, "a session twice"
                of[r["session"]] = float(r[column]) / 3
    return rows


def main():
    folder, forms = [x for x in sys.argv[1:] if not x.startswith("--")]
    chips = "--chips" in sys.argv
    with open(forms, encoding="utf-8") as f:
        names = dict(line.split() for line in f if line.strip())
    for credit, rows in sorted(load(folder, "played" if chips else "priced").items(), reverse=True):
        tables = [t for t in ORDER if t in rows]
        print(f"credit={credit}; sessions: " + ", ".join(f"{t} {len(rows[t][names[BASE]])}" for t in tables))
        print("| bb/100 | " + " | ".join(tables) + " | mean | errors |\n" + "| --- " * (len(tables) + 3) + "|")
        for what in ("over the file", f"less {BASE}"):
            for name, words in names.items():
                if what != "over the file" and name == BASE:
                    continue
                base = "plain" if what == "over the file" else names[BASE]
                parts = [stats([x - (rows[t][base][s] if base != "plain" or chips else 0) for s, x in rows[t][words].items()]) for t in tables]
                mean, error = together(parts)
                print(f"| {name}, {what} | " + " | ".join(f"{m:+.1f} ± {e:.1f}" for m, e in parts + [(mean, error)]) + f" | {mean / error:+.1f} |")


if __name__ == "__main__":
    main()
