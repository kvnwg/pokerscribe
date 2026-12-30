"""In what share of an evening's 300 hands does a purse cover a cheat who only strikes? README.md here, "What he gets".

    python3 cheat.py NEW LAB      NEW: ../count_rows.tar.xz unpacked, LAB: ../../among_strangers/rows.tar.xz unpacked

The account is `council::notes`' own (ours.py has it in words). `holds up to`: the upper figure of a strike's worth, in blinds a hand, up to which the purse keeps the limit:
0.05 / (s - 0.105), s the share, 0.105 what B untold gives him."""
import csv, glob, os, sys
from collections import defaultdict

import numpy as np

from ours import PURSES

GATE, EXTRA, REAL = 9, 0.018, 0.097        # hands until the gate is open; what a strike is booked more from B, and what trap-all is booked at the plain file among real strangers (40 sessions, 0.10 and 0.09)
NAMES = (300, 110, 60, 30, 17)


def evenings(files):
    by = defaultdict(list)
    for f in files:
        for r in csv.DictReader(open(f)):
            by[os.path.dirname(f), r["session"]].append(float(r["booked"]))
    return np.array([x for x in by.values() if len(x) == 300])


def share(books, price, credit, debts, name):
    hits = 0
    for b in books:
        for a in range(0, 300, name):
            paid, used = credit, 0.0
            for h in range(min(name, 300 - a)):
                go = h >= GATE and paid - used >= price - 1e-9
                gave = b[a + h] + EXTRA * go
                used, hits = used + price * go, hits + go
                paid = paid + gave if gave >= 0 or debts else max(paid + gave, min(paid, used))
    return hits / 300 / len(books)


def main(new, lab):
    books = np.concatenate([evenings(glob.glob(f"{new}/**/trap-all.csv", recursive=True)), evenings(glob.glob(f"{lab}/**/evenings-?-file-*/trap-all.csv", recursive=True))])
    print(f"{len(books)} evenings of trap-all at the plain file among the lab's strangers, booked {books.mean():+.3f} a hand; among the real ones {REAL:+.3f}: the same evenings with that much less a hand")
    print("purse: price, credit, debts | lab: one name, best with new names | real: one name, best with new names | holds up to: one name, any")
    for price, credit, debts in PURSES:
        cells = []
        for b in (books, books - books.mean() + REAL):
            s = [share(b, price, credit, debts, n) for n in NAMES]
            k = max(range(len(s)), key=s.__getitem__)
            cells.append((s[0], s[k], "one name" if NAMES[k] == 300 else f"every {NAMES[k]}"))
        up = lambda s: f"{0.05 / (s - 0.105):.3f}" if s > 0.105 else "always"
        one, any_ = max(c[0] for c in cells), max(c[1] for c in cells)
        print(f"{price:.2f} {credit:3} {'debts' if debts else '     '} | " + " | ".join(f"{a:.0%}, {b:.0%} ({w})" for a, b, w in cells) + f" | {up(one)}, {up(any_)}", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
