"""The rows of this page as they lie in rows.tar.xz: only the columns that its programs read, one to three digits after the point, moves left out. README.md here.

    python3 pack.py FROM TO [sums|WITHOUT]      sums: one row an evening, what he won in it (all that keeps5.py reads of the plain hands); WITHOUT: columns to leave out, kinds,bits"""
import csv, os, sys
from collections import defaultdict

KEEP = ("session", "hand", "won", "cost", "open", "sure", "kinds", "bits", "floored", "changed", "his", "our", "each")
ROUND = ("won", "cost", "sure", "kinds", "bits", "floored")
DIGITS = {"cost": 3, "floored": 1}


def short(x, digits):
    return ";".join(f"{float(y):.{digits}f}".rstrip("0").rstrip(".") for y in x.split(";")) if x else x


def main(from_, to, less=""):
    keep = [k for k in KEEP if k not in less.split(",")]
    for folder, _, files in os.walk(from_, followlinks=True):
        for f in sorted(files):
            path = os.path.join(folder, f)
            if not f.endswith(".csv") or f.endswith(".moves.csv") or not os.path.getsize(path):
                continue
            out = os.path.join(to, os.path.relpath(path, from_))
            os.makedirs(os.path.dirname(out), exist_ok=True)
            with open(path) as a, open(out, "w", newline="") as b:
                rows = csv.DictReader(a)
                if less == "sums":
                    by = defaultdict(float)
                    for r in rows:
                        by[r["session"]] += float(r["won"])
                    b.write("session,won\n" + "".join(f"{s},{x:.3f}\n" for s, x in by.items()))
                    continue
                w = csv.DictWriter(b, [k for k in keep if k in rows.fieldnames], extrasaction="ignore", lineterminator="\n")
                w.writeheader()
                w.writerows({k: short(v, DIGITS.get(k, 2)) if k in ROUND else v for k, v in r.items()} for r in rows)


if __name__ == "__main__":
    main(*sys.argv[1:])
