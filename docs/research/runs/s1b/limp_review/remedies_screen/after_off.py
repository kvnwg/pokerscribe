"""A look made after the off-size test was read (23 Dec 2026). No rule reads it.

    python after_off.py --raw DIR > results/after_off.txt

Limped pots of three or more, both seeds pooled over deals: reach x win a hand, for `off6` beside fcpa6.
Does an arm lose less because it plays these pots better, or because it meets fewer of them?
"""
from __future__ import annotations

import argparse
import os
import tempfile

from after_a import after, cell_line

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    raw = ap.parse_args().raw
    links = tempfile.mkdtemp()  # `after.load` wants off6's files under the screen's names
    os.makedirs(os.path.join(links, "off6"))
    os.symlink(os.path.abspath(os.path.join(raw, "fcpa6")), os.path.join(links, "fcpa6"))
    for a in ("M", "MW", "MWI"):
        for s in (1, 2):
            os.symlink(os.path.abspath(os.path.join(raw, "off6", f"{a}_{s}.lines.csv.gz")),
                       os.path.join(links, "off6", f"{a}_{s}-64M.lines.csv.gz"))
    raw = links
    for folder in ("fcpa6", "off6"):
        for cell in ("limped 3+", "raised 3+"):
            print(f"\n{folder}, {cell}")
            for a in ("M", "MW", "MWI"):
                x, y = (after.load(raw, folder, a, s)[cell] for s in (1, 2))
                print(cell_line(a, (x[0] + y[0]) / 2, (x[1] + y[1]) / 2))
