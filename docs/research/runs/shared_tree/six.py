"""Reads DECIDE.md's quick test: what does knowing a first raise to 6 cost? `rich6` and `rich5` on the cards of PLAN.md's pairs, 40 minutes, 60 card groups.
  six.py one OUT              one machine's figures (OUT is run.sh's folder of results, with six.sh's files in it)
  six.py read OUT OUT ...     the reading, once
Every figure is bb/100 on the same cards, ± one error. The rule is in DECIDE.md, written before the trainings. It can only make the tree smaller."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import read as R

PAIRS = [("rich6", "rich5"), ("rich6", "rich"), ("rich5", "rich"), ("rich6", "mwi"), ("rich5", "mwi")]


def rows(out, table):
    got = {}
    for group in ("first", "six"):
        path = f"{out}/{table}-{group}.jsonl"
        for line in open(path) if os.path.exists(path) else ():
            r = json.loads(line); assert r["illegal"] == 0, (path, r["arm"], "an illegal move"); got[r["arm"]] = r
    return got


R.rows = rows


def behind(f): return any(f[k][0] < -2 * f[k][1] for k in ("weak tables", "among strangers"))


def answer(d):
    """d: the figures by pair. `rich6` is what the main test brings here; each step can only go to the smaller tree."""
    left = "rich5" if behind(d["rich6", "rich5"]) else "rich6"
    return "rich" if behind(d[left, "rich"]) else left


def main(what, outs):
    each = [{p: R.against(o, *p) for p in PAIRS} for o in outs]; names = list(each[0][PAIRS[0]])
    d = {p: {k: R.over([e[p][k] for e in each]) for k in names} for p in PAIRS}
    print(f"{len(outs)} machines, 40 minutes, 60 card groups\n"); R.table({f"{a} minus {b}": d[a, b] for a, b in PAIRS}, [f"{a} minus {b}" for a, b in PAIRS])
    if what == "one": return
    print("\nMachine by machine, weak tables and among strangers:")
    for p in PAIRS[:3]: print(f"  {p[0]} minus {p[1]}: " + "; ".join(", ".join(R.show(e[p][k]) for e in each) for k in ("weak tables", "among strangers")))
    for a in ("rich6", "rich5"): print(f"\n{a} against today's tree, the five points of PLAN.md (shown, no rule):"); [print(f"  {k}: {'not played' if v is None else 'yes' if v else 'NO'}") for k, v in R.rule(d[a, "mwi"]).items()]
    if len(outs) < 2 or any(d[p][k] is None for p in PAIRS[:3] for k in ("weak tables", "among strangers")): print("\nANSWER: none yet, the rule needs two complete machines"); return
    print(f"\nANSWER: if the main test passes rich6, the tree of the proposal is {answer(d)}")


if __name__ == "__main__": main(sys.argv[1], sys.argv[2:])
