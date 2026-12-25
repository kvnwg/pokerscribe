"""The truth test with our best bot's file in the seat, as the last two steps of a rented job (../BIG_TREE.md)::

    python3 play.py --truth PROGRAM --file FILE --table NAME=OTHERS=NUMBERS ... --out DIR --threads N

FILE: the seat's strategy file with its card tables, as the programs know it. OTHERS: a weak kind, KIND:SEED, strong:same or strong:NAME. NUMBERS: how many table
numbers of 30 hands. Every table is one file of its own, DIR/NAME.jsonl, a line for each table number. A table that is there isn't played again, and one that isn't
whole ends in ``.part``. It looks at no figure. Standard library only."""
import argparse
import json
import os
import subprocess
import sys
import time

SEED, HANDS = 1318641, 30
SEAT = "over:streets=river&blind=0.2@blueprint:%s"      # today's search, as in ../TRUTH.md


def table(text: str) -> tuple:
    name, _, rest = text.partition("=")
    others, _, numbers = rest.rpartition("=")       # a file's own words have = in them
    if not name.isalnum() or not others or not numbers.isdigit() or int(numbers) < 1:
        raise argparse.ArgumentTypeError(f"{text}: NAME=OTHERS=NUMBERS")
    return name, others, int(numbers)


def whole(path: str, numbers: int) -> bool:
    with open(path, encoding="utf-8") as f:
        rows = [json.loads(x) for x in f]
    return sorted(r["number"] for r in rows) == list(range(numbers)) and all(r["hands"] == HANDS for r in rows)


def main() -> int:
    p = argparse.ArgumentParser()
    for x in ("truth", "file", "out", "threads"):
        p.add_argument("--" + x, required=True)
    p.add_argument("--table", type=table, action="append", required=True)
    p.add_argument("--numbers", type=int, help="so many at every table: practice and tests")
    p.add_argument("--seed", type=int, default=SEED, help="practice has another")
    a = p.parse_args()
    for name, others, numbers in a.table:
        numbers, path, t0 = a.numbers or numbers, os.path.join(a.out, name + ".jsonl"), time.time()
        if os.path.exists(path):
            continue
        with open(path + ".part", "w", encoding="utf-8") as f:
            subprocess.run([a.truth, SEAT % a.file, others, str(a.seed), "0", str(numbers), str(HANDS), a.threads], stdout=f, check=True)
        if not whole(path + ".part", numbers):
            raise SystemExit(f"{name}: the program didn't give every table number once")
        os.replace(path + ".part", path)
        print(f"{name}: {numbers} table numbers in {time.time() - t0:.0f} s", file=sys.stderr, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
