"""What a kind adds as the last one, in bits (README.md, step 2): reads what engine/crates/council/examples/bits.rs writes with --wrong.

    python3 w_bits.py DIR MAKER [MAKER ...]

Bits lost a decision against the truth, less those of the average without the kind: below 0 is better. The related kind never counts.
The session is the unit of every error; "together" is the plain mean of the makers. The notes after 30 hands and more. Needs numpy.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reading"))
import bits  # noqa: E402

WANTED = ["F by the pot", "P in the hand"]


def of(folder, maker):
    """By measure: the average of the strangers, each kind alone, and each kind added to the strangers among the others."""
    about, sessions = bits.load(folder, maker)
    letters = about.get("letters", bits.KINDS)
    old = [k for k in letters if k not in bits.RELATED[maker] and k != "W"]
    over = lambda groups: bits.over(sessions, about, groups, WANTED, 0, 1.0, 0.0)
    base = over(old)
    out = {"the strangers": base, **{f"{k} alone": over([k]) for k in old + ["W"] * ("W" in letters)}}
    if "W" in letters:
        out["+W"] = over(old + ["W"]) - base
    if len(old) > 1:
        out.update({f"+{k}": base - over([x for x in old if x != k]) for k in old})
    return out


def main(folder, makers):
    data = dict(zip(makers, bits.side_by_side(of, [(folder, m) for m in makers])))
    for i, measure in enumerate(WANTED):
        print(f"\n== {measure}, bits a decision, {', '.join(f'{m}: {len(d["the strangers"])}' for m, d in data.items())} sessions")
        for name in ["the strangers"] + [f"{k} alone" for k in "GTDRW"] + ["+W"] + [f"+{k}" for k in "GTDR"]:
            each = {m: bits.mean(d[name][:, i]) for m, d in data.items() if name in d}
            if not each:
                continue
            show = (lambda m, e: f"{m:+7.4f} ± {e:6.4f}") if name[0] == "+" else bits.cell
            all_ = f" | together {show(*bits.together(list(each.values())))}" if len(each) == len(makers) > 1 else ""
            print(f"{name:14}" + "".join(f" | {m} {show(*each[m])}" if m in each else f" | {m} {'':16}" for m in makers) + all_)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
