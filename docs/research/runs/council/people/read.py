"""The chips of PLAN.md, from the rows that run.sh here wrote.

    python3 read.py ROWS.csv [ROWS.csv ...]

bb/100, priced (every changed move played out 60 times), the played chips beside it. The session is the unit of every error. Standard library only.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "reading"))
import chips  # noqa: E402

FOUR = {"formula": "TDR", "amateur": "GTD", "learned": "GR"}


def name(kind, arm):
    """An arm in plain words."""
    if arm == "plain":
        return "plain"
    w = dict(p.split("=", 1) for p in arm.split("&"))
    times = f", {w['deals']} times the deals" if "deals" in w else ""
    if "see" in w:
        return "the truth" + times
    letters = w.get("kinds", "GTDR")
    people = ", lent people" if w.get("net") == "folk" else ", our people" if "P" in letters else ""
    who = "P alone" if letters == "P" else "average of all and P" if "P" in letters else "average without P"
    if w.get("agree") != "off":
        who = "all must agree"
    if "voice" in w:
        who = "P with a voice of a half"
    price = f", price {w['pays']}" if "pays" in w else ""
    return who + people + times + price


def read(paths):
    kinds = chips.read(paths)
    return {kind: {name(kind, arm): rows for arm, rows in arms.items()} for kind, arms in kinds.items()}


def main():
    kinds = read([p for p in sys.argv[1:] if not p.endswith(".moves.csv")])
    for kind, arms in kinds.items():
        plain = arms["plain"]
        print(f"\n== {kind}: {len(plain)} sessions, bb/100 more than the plain file (which won {chips.show(chips.cell([float(r['played']) * 100 / float(r['hands']) for r in plain.values()]))})")
        print(f"{'':46} | {'priced':>14} | {'in chips':>14} | {'changed':>7} | {'more than the average without P':>32}")
        for arm, rows in arms.items():
            if arm == "plain":
                continue
            price = arm.split(", price")[1:]
            base = arms.get("average without P" + (", price" + price[0] if price else ""))
            keys = [k for k in rows if base and k in base]
            of = lambda rows, keys, priced: [chips.figure(rows[k], plain[k], priced) for k in keys]
            against = [chips.cell([a - b for a, b in zip(of(rows, keys, p), of(base, keys, p))]) for p in (True, False)] if keys and base is not rows else None
            changed = sum(int(r["changed"]) for r in rows.values()) / sum(int(r["moves"]) for r in rows.values())
            print(f"{arm:46} | {chips.show(chips.cell(of(rows, rows, True)))} | {chips.show(chips.cell(of(rows, rows, False)))} | {changed:7.1%} | "
                  + (f"{chips.show(against[0])} ({against[0][0] / against[0][1]:+.1f})" if against else ""))
        for level in [a for a in arms if a.startswith("average without P, 1.25")]:
            for arm in [a for a in arms if "all and P" in a or "half" in a]:
                if arm.split(", price")[1:] == level.split(", price")[1:]:
                    keys = [k for k in arms[level] if k in arms[arm]]
                    ahead = chips.cell([chips.figure(arms[arm][k], None, True) - chips.figure(arms[level][k], None, True) for k in keys])
                    print(f"at the same number of deals: {arm} less {level}: {chips.show(ahead)} ({ahead[0] / ahead[1]:+.1f})")
    away = [k for k in ("formula", "amateur", "learned", "gut") if k in kinds]
    if len(away) > 1:
        for places in (away, [k for k in away if k != "learned"]):
            print(f"\n== {', '.join(places)}: the plain average of the places' differences, priced")
            arms = [a for a in kinds[away[0]] if a not in ("plain", "average without P, price 0.06")]
            for arm in arms:
                cells = []
                for k in places:
                    base = kinds[k]["average without P, price 0.06"]
                    keys = [x for x in kinds[k][arm] if x in base]
                    cells.append(chips.cell([chips.figure(kinds[k][arm][x], None, True) - chips.figure(base[x], None, True) for x in keys]))
                all_ = chips.together(cells)
                print(f"{arm:46} | {chips.show(all_)} ({all_[0] / all_[1]:+.1f}) | " + " | ".join(f"{k} {chips.show(c)}" for k, c in zip(places, cells)))


if __name__ == "__main__":
    main()
