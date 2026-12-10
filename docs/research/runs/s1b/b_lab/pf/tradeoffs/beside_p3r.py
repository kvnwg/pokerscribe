"""Beside the reading, not registered (written after it): E against P3r instead of C.

    POKERSCRIBE_ROOT=<checkout> PFT_FILE=lab_t.bps python beside_p3r.py OUT

P3r is another 20,000-deal draw of C's leaf tables (PREREG.md, "The arms"). Reading item 4 asks
whether P3r moves a group as much as P3 or P1l does. This prints LBR6-wide-T's win against C, P1l
and P3 minus its win against P3r, paired by deal (all-in equity), the same pairing the reading
uses against C. A description of how much of P1l's and P3's E is the tables' draw; no verdict
reads it. Writes OUT/beside_p3r.json.
"""
import glob
import json
import os
import sys

ROOT = os.environ.get("POKERSCRIBE_ROOT") or os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 7))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shards  # noqa: E402
from run_tr import ARMS, N_E  # noqa: E402


def main(out):
    rows = {a: sorted(glob.glob(os.path.join(out, f"e-{a}-[0-9][0-9].csv"))) for a in ARMS}
    res = {}
    for a in ("C", "P1l", "P3"):
        m = shards.merge_lbr6(rows[a], [], minus=rows["P3r"])
        if m["deals"] != N_E:
            raise SystemExit(f"{a}: {m['deals']} deals, not {N_E}")
        d = m["minus"]["all_in_equity"]
        res[a] = {"deals": m["deals"], "against_X_minus_against_P3r": d}
        print(f"  LBR6-wide-T against {a} minus against P3r: {d['bb100']:+.2f} ± {d['se']:.2f} bb/100")
    with open(os.path.join(out, "beside_p3r.json"), "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)


if __name__ == "__main__":
    main(sys.argv[1])
