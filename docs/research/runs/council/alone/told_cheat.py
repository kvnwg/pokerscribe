"""What a cheat takes who knows everything but the cards, if ours are told that they sit alone (SITS_ALONE.md, part 4). On paper: told_cheat.py PAY, the folder `rented/safety/pay` of ../bold/rented/rows.tar.xz.

The evening is worked out by ../bold/safety/paper.py. The strikes are those of the real file, as the pages give them: safer/README.md, and safer/CHECK.md of claude/yardstick-2 (30 December, 02:46 UTC).
bb/100, from all of ours together, more than from plain files in the same seats. The middle, and in brackets the end of the strike's error (1.96 of it) where the pages give one."""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bold", "safety"))
from paper import Paper, form_of

# By form: price, credit, copies, lent. By form and how many of ours sit there: what a hand brings at which all of them are open, and its error.
FORMS = {"today": (0.06, 7.5, 1, 0), "A": (0.19, 60, 2, 1), "B": (0.19, 60, 2, 1)}
STRIKES = {("today", 1): (0.096, 0.038), ("A", 1): (0.175, None), ("B", 1): (0.018, 0.025), ("today", 2): (0.128, None), ("A", 2): (0.338, None), ("B", 2): (0.175, None),
           ("today", 5): (0.364, 0.085), ("A", 5): (1.031, 0.12), ("B", 5): (0.626, None)}
GATE = 10       # hands of each new name spent on opening the gate, as break_it/names.py has it


def worth(papers, form, ours, thought, hands=300, wait=0):
    """`thought`: how many of ours each of them believes there are."""
    pays, credit, copies, lent = FORMS[form]
    m, e = STRIKES[form, ours]
    price, start = pays * thought ** copies, credit / thought ** lent
    out = []
    for strike in (m, m + 1.96 * (e or 0)):
        f = form_of(f"x,many=1,pays={price},credit={start},strike={strike}/0")
        f["many"] = 1
        out.append(float(papers[ours].best(f, pushes=[(0, 0, 0, 0)], hands=hands - wait)[0][0]) * (hands - wait) / hands)
    return f"{out[0]:+6.1f}" + (f" ({out[1]:+.1f})" if e else "")


def main(pay):
    weak = Paper(",".join(os.path.join(pay, k) for k in ("formula", "amateur", "learned")))
    papers = {1: weak, 2: Paper(os.path.join(pay, "five")), 5: Paper(os.path.join(pay, "five"))}
    print("form   ours  each counts   an evening           a new name every 17   ...every 30     ...every 60     ...every 110")
    for form in FORMS:
        for ours, thought in ((1, 1), (1, 5), (2, 2), (2, 1), (5, 5), (5, 1)):
            cells = [worth(papers, form, ours, thought)] + [worth(papers, form, ours, thought, t, GATE) for t in (17, 30, 60, 110)]
            print(f"{form:6} {ours}     {thought}            " + "   ".join(f"{c:16}" for c in cells), flush=True)


main(sys.argv[1])
