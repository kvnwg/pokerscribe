"""Step 2 of README.md: bits a decision with the drawn types in place of the learned ones, on the same moves.

    python3 bits.py DIR MAKER [MAKER ...] [--practice]

DIR holds what bits.sh wrote: `bits --doubles types,small`, letter a the drawn types and b the doubles of the smooth crowd. The figure: the average of the kinds, the hand's cards
known, by the pot, after 30 to 300 hands, as in ../reading/README.md. Below 0 the drawn types are better. The error goes by session, and the five kinds of players count alike.
Needs numpy.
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
ARMS = {           # what is asked, and what it is held against
    "the average of all four kinds: drawn types less learned ones": ("GaDR", "GTDR"),
    "the same with doubles=small": ("GabR", "GTbR"),
    "no T at all less the learned ones (G, D and R)": ("GDR", "GTDR"),
    "T alone: drawn types less learned ones": ("a", "T"),
}


def of(folder, maker):
    """By session: the bits that each group of kinds loses."""
    about, sessions = B.load(folder, maker)
    return {who: B.over(sessions, about, list(who), MEASURE, 0, 1.0, 0.0)[:, 0] for who in sorted({x for pair in ARMS.values() for x in pair})}


def main(args):
    practice, args = "--practice" in args, [x for x in args if x != "--practice"]
    folder, makers = args[0], args[1:]
    got = dict(zip(makers, B.side_by_side(of, [(folder, m) for m in makers])))
    print("sessions: " + ", ".join(f"{m} {len(got[m]['GTDR'])}" for m in makers) + f". Bits a decision, {MEASURE[0][2:]}")
    say = lambda x: f"{x[0]:+.4f} ± {x[1]:.4f}"
    print(f"\n{'':62}" + "".join(f"{m:>18}" for m in makers) + f"{'all alike':>18}")
    for who, what in (("GTDR", "the four kinds today lose"), ("T", "the learned types alone lose")):
        each = [got[m][who].mean() for m in makers]
        print(f"{what:62}" + "".join(f"{x:18.4f}" for x in each) + f"{np.mean(each):18.4f}")
    first = None
    for what, (new, old) in ARMS.items():
        each = [B.mean(got[m][new] - got[m][old]) for m in makers]
        together = B.together(each)
        first = first or together
        print(f"{what:62}" + "".join(f"{say(x):>18}" for x in each) + f"{say(together):>18}")
    m, e = first
    if not practice:
        print(f"\n{m:+.4f} + 2.5 errors = {m + 2.5 * e:+.4f}, below {WORST}: " + ("STEP 2 IS PASSED" if m + 2.5 * e < WORST else "STEP 2 IS NOT PASSED"))


if __name__ == "__main__":
    main(sys.argv[1:])
