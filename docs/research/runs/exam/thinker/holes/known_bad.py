#!/usr/bin/env python3
"""Is the known bad bot found? python3 known_bad.py five-cut2 [ROWS_FOLDER] [--gain MEAN SE]

`cut2`, the file without its rare moves, must be found on the river before anything of the bot under judgement is played: what a perfect opponent wins more
in all from it than from its file, every size, has to be more than 0 by three errors (README.md, the instrument's own test). Else this ends with an error.
It wants 100,000 deals and, without --gain, 200,000 hands among copies.
"""
import glob
import os
import sys

import candidate
from candidate import both


def main(args):
    gain = None
    if "--gain" in args:
        at = args.index("--gain")
        gain, args = tuple(float(x) for x in args[at + 1:at + 3]), args[:at] + args[at + 3:]
    word, folder = args[0], args[1] if len(args) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "rows")
    candidate.NEEDS[word] = {"river": 100, "gain": 400}
    if gain is None:
        rows = both.forks.rows_of(sorted(glob.glob(os.path.join(folder, f"{word}-gain-*.jsonl"))))
        assert len(rows) == 400 == len({r["number"] for r in rows}), f"{len(rows)} of 400 table numbers of the gain"
        gain = both.forks.read(rows, lambda r: r["arms"][-1]["ways"][both.WAY])[:2]
    x = candidate.street(folder, word, "river", gain)
    for _, said in candidate.SIZES:
        y = x[said]
        print(f"{word}, river, {x['deals']:,} deals, {said}: apart {str(y['apart']).strip()}, less {gain[0]:.2f} ± {gain[1]:.2f} among copies, in all {y['all'][0]:+.2f} ± {y['all'][1]:.2f}")
    mean, error = x["every size"]["all"]
    if not mean > 3 * error > 0:
        sys.exit("NOT FOUND: the instrument is blind on this file. Nothing of the bot is played")
    print("FOUND")


if __name__ == "__main__":
    main(sys.argv[1:])
