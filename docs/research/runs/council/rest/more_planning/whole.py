"""python3 -I whole.py FOLDER [NAMES BASES]: the one reading of MORE PLANNING: each table by read.py, then the mean of the three weak kinds, over each of BASES (12:2 and B). NAMES: the councils' names in the order of the columns, by commas."""
import glob, math, os, runpy, sys
NAMES, BASES = sys.argv[2:4] if len(sys.argv) > 2 else ("B,12:2,24:2,12:4,24:4,deals2", "12:2,B")
here = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["read.py", NAMES, sys.argv[1]]
r = runpy.run_path(os.path.join(here, "read.py")); names = r["names"]; mean = r["mean"]; F = sys.argv[2]
tables = {t: sorted(glob.glob(f"{F}/{t}-*.csv")) for t in ("formula", "amateur", "learned", "folk")}
def line(cells): return "  ".join("%+6.2f ± %4.2f" % c for c in cells)
got = {}
for base in BASES.split(","):
    print(f"== over {base}; parts of the hand: all, before the flop, flop, turn, river")
    for t, files in tables.items():
        out, ms, differ, n, e = r["read"](files, base); got[base, t] = out, e
        print(t, e, "evenings", len(files), "files", n, "open decisions")
        for k, name in enumerate(names):
            print("  %-7s" % name, line([mean(out.get((k, p), [0.0] * e)) for p in (None, 0, 3, 4, 5)]), " differs %4.1f  %4.0f ms" % (differ[k], ms[k]))
    print("MEAN of formula, amateur, learned")
    for k, name in enumerate(names):
        cells = []
        for p in (None, 0, 3, 4, 5):
            m = [mean(got[base, t][0].get((k, p), [0.0] * got[base, t][1])) for t in ("formula", "amateur", "learned")]
            cells.append((sum(a for a, _ in m) / 3, math.sqrt(sum(b * b for _, b in m)) / 3))
        print("  %-7s" % name, line(cells), "  z %+.2f" % (cells[0][0] / cells[0][1] if cells[0][1] else 0))
