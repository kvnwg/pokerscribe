"""Reads "which tree would the full-size training take". The rule is in DECIDE.md, written before any file of it was trained.
  decide.py one OUT              one machine's figures (OUT is decide.sh's folder of results)
  decide.py read OUT OUT ...     the reading, over all machines
Every figure is bb/100, a tree minus the plain bigger tree (`wide`) after the same 80 minutes on the same cards, ± one error."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import read as R

FORMS = ["rich6", "rich"]       # the first that passes is taken, but for DECIDE.md's exception
TOP = "rich6 minus rich"


def figures(out):
    d = {a: R.against(out, a, "wide") for a in FORMS}; d[TOP] = R.against(out, "rich6", "rich")
    for a in FORMS: d[f"{a} minus wide, both after 40 minutes"] = R.against(out, f"{a}-half", "wide-half")
    for a in ["wide"] + FORMS: d[f"{a}: what the second 40 minutes brought"] = R.against(out, a, f"{a}-half")
    return d


def rule(f):
    """The four points of DECIDE.md for one shared tree. None: not played."""
    kinds = [f[f"  {t}"] for t in R.WEAK]; attackers = [f["fcpa6 wins more"], f["wide-T wins more"]]; among, weak = f["among strangers"], f["weak tables"]
    return {"1. among strangers not behind by 2 errors, and its gap less 2 errors is above -0.5": None if among is None else among[0] >= -2 * among[1] and among[0] - 2 * among[1] > -0.5,
            "2. weak tables: not behind by 2 errors on average": None if weak is None else weak[0] >= -2 * weak[1],
            "3. at every weak kind its gap less 2 errors is above -2": None if None in kinds else all(x[0] - 2 * x[1] > -2 for x in kinds),
            "4. fcpa6 and wide-T don't win more by 2 errors": None if None in attackers else all(x[0] <= 2 * x[1] for x in attackers)}


def answer(passed, between):
    """`between` is rich6 minus rich: among strangers and at the weak tables."""
    if not passed: return "wide"
    if len(passed) == 2 and any(x[0] < -2 * x[1] for x in between): return "rich"
    return passed[0]


def show(d):
    print("Minus the plain bigger tree, all after 80 minutes\n"); R.table(d, FORMS + [TOP])
    print("\nThe curve\n"); R.table(d, [k for k in d if k not in FORMS + [TOP]])


def main(what, outs):
    pairs = [figures(o) for o in outs]; d = {a: {k: R.over([p[a][k] for p in pairs]) for k in pairs[0][a]} for a in pairs[0]}
    print(f"{len(pairs)} machines\n"); show(d)
    if what == "one": return
    print("\nMachine by machine, among strangers:"); [print(f"  {a}: " + ", ".join(R.show(p[a]["among strangers"]) for p in pairs)) for a in FORMS + [TOP]]
    passed = []
    for a in FORMS:
        r = rule(d[a]); print(f"\n{a}:"); [print(f"  {k}: {'not played' if v is None else 'yes' if v else 'NO'}") for k, v in r.items()]
        if all(r.values()): passed.append(a)
    if len(pairs) < 3: print("\nANSWER: none yet, the rule needs three machines"); return
    print(f"\nANSWER: the tree to propose for the full-size training is {answer(passed, [d[TOP]['among strangers'], d[TOP]['weak tables']])}")


if __name__ == "__main__": main(sys.argv[1], sys.argv[2:])
