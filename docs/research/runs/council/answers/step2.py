"""Reads step 2 (step2.sh): B with the learner less B, session by session, in bb/100 with one standard error.

    python3 step2.py FOLDER

`priced`: every changed move by 60 play-outs against the very players at the table, the figure the rule asks. `played`: the chips. The mean gives every table the same weight.
"""
import csv
import glob
import math
import os
import re
import sys

EXAM = ["formula", "amateur", "learned"]


def stats(x):
    n, mean = len(x), sum(x) / len(x)
    return mean, math.sqrt(sum((v - mean) ** 2 for v in x) / (n - 1) / n)


def together(parts):
    return sum(m for m, _ in parts) / len(parts), math.sqrt(sum(e * e for _, e in parts)) / len(parts)


def load(folder):
    """{table: {the learner's part ("0": B alone): {session: row}}}."""
    rows = {}
    for path in sorted(glob.glob(os.path.join(folder, "*.csv"))):
        table = re.sub(r"-\d+$", "", os.path.basename(path)[:-4])
        with open(path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                assert r["illegal"] == "0" and r["hands"] == "300", path
                part = "plain" if r["arm"] == "plain" else (re.search(r"answers=([\d.]+)", r["arm"]) or [0, "0"])[1]
                of = rows.setdefault(table, {}).setdefault(part, {})
                assert r["session"] not in of, "a session twice"
                of[r["session"]] = r
    return rows


def main():
    rows = load(sys.argv[1])
    for names, title in ((EXAM + ["gut", "folk"], "Five weak ones"), ([f"among{s}-{t}" for s in "34" for t in EXAM], "Two weak ones among three strangers")):
        tables = [t for t in names if t in rows]
        if not tables:
            continue
        print(f"{title}; sessions: " + ", ".join(f"{t} {len(rows[t]['0'])}" for t in tables))
        print("| bb/100 | " + " | ".join(tables) + " | mean | errors |\n" + "| --- " * (len(tables) + 3) + "|")

        def line(name, column, of, less, among):
            parts = [stats([(float(x[column]) - (float(rows[t][less][s][column]) if less else 0)) / 3 for s, x in rows[t][of].items()]) if t in among else None for t in tables]
            mean, error = together([x for x in parts if x])
            print(f"| {name} | " + " | ".join(f"{x[0]:+.1f} ± {x[1]:.1f}" if x else "" for x in parts + [(mean, error)]) + f" | {mean / error:+.1f} |")

        line("B over the plain file, priced", "priced", "0", None, tables)
        for part in sorted({p for t in tables for p in rows[t]} - {"0", "plain"}):
            line(f"**with the learner ({part}) less B, priced**", "priced", part, "0", tables)
            if "folk" in tables:
                line("... the exam's three", "priced", part, "0", EXAM)
            line("... the chips", "played", part, "0", tables)
        print()


if __name__ == "__main__":
    main()
