"""After the fact, 24 Dec: looks at the 256M tables that RUNG.md did not register. No rule uses them.
   python3 after_b.py --raw RAW
Strength is bb/100 at the seven tuning tables, seed 1's files at 256M, deck by deck. The SE counts the decks only."""
import argparse

import analyze as an
from rung_analyze import show, table_diff

ap = argparse.ArgumentParser()
ap.add_argument("--raw", required=True)
raw = ap.parse_args().raw


def line(name, folder, a, b):
    print(f"  {name:28s} {show(table_diff(raw, folder, a, b, 1))}")


print("What limps are worth once both sides have the multiway raise")
line("MWI - SW", "tables256", "MWI", "SW")
line("L2W - SW", "tables256", "L2W", "SW")
print("What the multiway raise costs")
line("MW - M", "tables256", "MW", "M")
line("SW - S", "tables256", "SW", None)
print("Both fixes against one, and against the cheap tree")
line("MWI - MW", "tables256", "MWI", "MW")
line("MWI - L2W", "tables256", "MWI", "L2W")
print("The gate's exploiter in total, over SW, at 256M")
d = {y: an.diag.per_deal(f"{raw}/fcpa6/{y}_1-256M.lines.csv.gz")[0] for y in ("M", "MW", "MWI", "L2W", "SW")}
for y in ("M", "MW", "MWI", "L2W"):
    print(f"  {y:4s} total {show(an.figure(d[y]['total'] - d['SW']['total']))}   flops of 3+ "
          f"{show(an.figure(d[y]['players 3+'] - d['SW']['players 3+']))}")
