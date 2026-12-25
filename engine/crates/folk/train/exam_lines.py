"""The tuning people's kept hands as lines for `exam learn`, so that its 12 types can be fitted to the
very same rows.

    python exam_lines.py LINES DATA PEOPLE OUT
"""
import glob
import sys

from hands import Hands


def main():
    lines, data, people, out = sys.argv[1:]
    hands = Hands(data, people)
    rows = hands.rows_of(0)
    mine = set(zip(hands.time[rows].tolist(), hands.person[rows].tolist()))
    with open(people, encoding="ascii") as f:
        ids = {line.strip().rstrip("*"): i for i, line in enumerate(f)}
    kept = 0
    with open(out, "w", encoding="ascii") as o:
        for path in sorted(glob.glob(lines + "/part-*.txt")):
            with open(path, encoding="ascii") as f:
                for line in f:
                    a = line.rstrip("\n").split("|")
                    who = [ids[p] for p in a[3].split(" ")]
                    counts = [(int(a[2]), p) in mine for p in who]
                    if len(who) != 6 or not any(counts):
                        continue
                    moves = [f"{m[0]}:{m[1]}" + (f":{m[2:]}" if m[1] == "r" else "") for m in a[7].split(" ") if m != "/"]
                    o.write(f"0|{' '.join(map(str, who))}|{' '.join('100' if c else '0' for c in counts)}|{a[5]}|{a[6]}|{' '.join(moves)}\n")
                    kept += sum(counts)
    print(kept, "player-hands of", len(rows))


if __name__ == "__main__":
    main()
