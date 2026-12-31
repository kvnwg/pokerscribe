"""Step 2 of README.md: bits a decision with the doubles of a smooth crowd in place of the rows', on the same moves.

    python3 bits.py DIR MAKER [MAKER ...] [--practice]

DIR holds what `bits --doubles large,small[,large:1,...]` wrote (bits.sh). The figure: the average of the four kinds, the hand's cards known, by the pot, after 30 to 300 hands,
as in ../reading/README.md. Below 0 the new doubles are better. The error goes by session, and the five kinds of players count alike. Needs numpy.
"""

import importlib.util
import pathlib
import sys

import numpy as np

at = pathlib.Path(__file__).resolve().parent.parent / "reading" / "bits.py"
spec = importlib.util.spec_from_file_location("reading_bits", at)
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)

MEASURE = ["F by the pot"]
WORST = 0.010      # step 2's bar: the difference plus 2.5 errors stays below
ENOUGH = 0.003     # the small shape is taken if it loses at most so much more than the large one


def of(folder, maker):
    """By session: what the average of four loses with each set of doubles, and what each set loses alone."""
    about, sessions = B.load(folder, maker)
    sets = ["D"] + [x for x in about["letters"] if x.islower()]
    bits = lambda groups: B.over(sessions, about, groups, MEASURE, 0, 1.0, 0.0)[:, 0]
    return {s: (bits(["G", "T", s, "R"]), bits([s])) for s in sets}


def main(args):
    practice, args = "--practice" in args, [x for x in args if x != "--practice"]
    folder, makers, names = args[0], args[1:], (pathlib.Path(args[0]) / "sets").read_text().strip().split(",")
    got = dict(zip(makers, B.side_by_side(of, [(folder, m) for m in makers])))
    n = {m: len(got[m]["D"][0]) for m in makers}
    print("sessions: " + ", ".join(f"{m} {n[m]}" for m in makers) + f". Bits a decision, {MEASURE[0][2:]}")
    say = lambda x: f"{x[0]:+.4f} ± {x[1]:.4f}"
    all_ = {}
    for k, what in enumerate(("the average of the four kinds", "the doubles alone")):
        print(f"\n== {what}: bits lost with the rows, and how many more with")
        print(f"{'':18}" + "".join(f"{m:>18}" for m in makers) + f"{'all alike':>18}")
        print(f"{'the rows lose':18}" + "".join(f"{got[m]['D'][k].mean():18.4f}" for m in makers))
        for letter, name in zip("abcdefgh", names):
            each = [B.mean(got[m][letter][k] - got[m]["D"][k]) for m in makers]
            all_[k, name] = B.together(each)
            print(f"{name:18}" + "".join(f"{say(x):>18}" for x in each) + f"{say(all_[k, name]):>18}")
    print()
    if practice:
        more = B.together([B.mean(got[m]["b"][0] - got[m]["a"][0]) for m in makers])
        print(f"the small shape loses {say(more)} more than the large one: " + ("THE SMALL ONE GOES ON" if more[0] <= ENOUGH else "THE LARGE ONE GOES ON"))
    else:
        m, e = all_[0, names[0]]
        print(f"{names[0]}: {m:+.4f} + 2.5 errors = {m + 2.5 * e:+.4f}, below {WORST}: " + ("STEP 2 IS PASSED" if m + 2.5 * e < WORST else "STEP 2 IS NOT PASSED"))


if __name__ == "__main__":
    main(sys.argv[1:])
