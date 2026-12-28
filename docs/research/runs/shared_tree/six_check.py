"""Are these the same hands? six_check.py NEW OLD: every table in NEW against the first rows of the table of that name in OLD, digit for digit.
It prints no figure, only what differs. Exit 0: all the same. 1: some differ. 2: they can't be compared."""
import csv, glob, json, os, sys


def rows(path):
    if path.endswith(".csv"): return [r for r in csv.DictReader(open(path))]
    out = []
    for line in open(path):
        r = json.loads(line); out.append((r["arm"], r["seed"], r["illegal"], r["rows"]))
    return out


def differs(new, old):
    a, b = rows(new), rows(old)
    if new.endswith(".csv"):
        by = {r["deal"]: r for r in b}; return sum(by[r["deal"]] != r for r in a), len(a)
    old_arms = {x[0]: x for x in b}; bad = n = 0
    for arm, seed, illegal, mine in a:
        theirs = old_arms[arm]; assert theirs[1] == seed and not illegal and 0 < len(mine) <= len(theirs[3]), (new, arm)
        bad += sum(x != y for x, y in zip(mine, theirs[3])); n += len(mine)
    return bad, n


def main(new, old):
    files = sorted(glob.glob(f"{new}/*.jsonl") + glob.glob(f"{new}/*.csv")); assert files, "nothing to compare"
    total = 0
    for f in files:
        bad, n = differs(f, os.path.join(old, os.path.basename(f))); total += bad; print(f"{os.path.basename(f)}: {n} rows, {bad} differ")
    print(f"{len(files)} tables compared: " + ("the same hands, digit for digit" if not total else f"{total} rows DIFFER, so the finished files play again")); return 1 if total else 0


if __name__ == "__main__":
    try: code = main(*sys.argv[1:3])
    except Exception as e: print(f"can't be compared: {type(e).__name__} {e}"); code = 2
    sys.exit(code)
