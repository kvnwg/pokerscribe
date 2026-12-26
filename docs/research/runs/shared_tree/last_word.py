"""LAST_WORD.md's lines, from the rows. Every rule in it stood on DECIDE.md, CHOICE.md or the kit's page before a figure existed.
  last_word.py KIT finer="strangers=+0.90±0.16 formula=... amateur=... learned=..." OUT OUT OUT
KIT: a checkout of claude/next-tree-1 (its chances.py reckons the exam's chance). finer: `wide` minus today's tree with 60 card groups, both machines together, as that test's page gives it.
OUT: the three folders of five_long.sh. Say TREE=five."""
import math, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import decide as D
from read import over, show

LEAD36, BAR60, HALF = 1.26, 0.5, 0.50
PATCH = {"strangers": (0.11, 0.03), "formula": (-0.02, 0.01), "amateur": (0.07, 0.05), "learned": (0.25, 0.10)}      # the big-raise patch on `big-tree` (../preflop_search/README.md, questions 3 to 5)


def chance(kit, figs):
    words = [f"{k}={v[0]:+.2f}±{v[1]:.2f}" for k, v in figs.items()]
    said = subprocess.run([sys.executable, f"{kit}/docs/research/runs/next_tree/one_tree/chances.py", *words, "repeats=10000"], capture_output=True, text=True, check=True).stdout
    return " ".join(words), float(re.search(r"Condition 5: ([0-9.]+)", said)[1])


def main(kit, finer, outs):
    assert D.TREE == "five"
    fine = {k: tuple(map(float, v.split("±"))) for k, v in (w.split("=", 1) for w in finer.split("=", 1)[1].split())}; assert list(fine) == list(PATCH), fine
    d = {k: over([D.against(o, "five", "mwi")[k] for o in outs]) for k in ["among strangers"] + [f"  {t}" for t in ("formula", "amateur", "learned")]}
    lead, (a, e) = fine["strangers"], d["among strangers"]; share = min(1.0, max(0.0, lead[0] / LEAD36))
    five = {"strangers": (share * a, math.hypot(share * e, a * lead[1] / LEAD36 if share < 1 else 0)), **{t: tuple(d[f"  {t}"]) for t in ("formula", "amateur", "learned")}}
    print(f"Finer cards: `wide` leads by {show(lead)} among strangers with 60 card groups, {BAR60} asked: {'HOLDS' if lead[0] >= BAR60 else 'FAILS, so nothing is bought'}. Share of the lead with 36 groups that is left: {share:.2f}\n")
    print("| The exam adopts the file (the row that counts: a quarter of the lead is lost before full size) | Figures put in | Chance | 0.50 asked |\n| --- | --- | --- | --- |")
    for name, figs in (("five", five), ("wide", fine)):
        less = {k: (v[0] - PATCH[k][0], math.hypot(v[1], PATCH[k][1])) for k, v in figs.items()}
        for what, f in ((f"`{name}` against `big-tree`, the kit's rule", figs), (f"`{name}` against `big-tree` with the patch", less)):
            put, p = chance(kit, f); print(f"| {what} | {put} | **{p:.2f}** | {'yes' if p >= HALF else 'NO'} |")


if __name__ == "__main__": main(sys.argv[1], sys.argv[2], sys.argv[3:])
